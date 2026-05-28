from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import Optional, List
from bson import ObjectId
from db.models.users import User, UserRole # 👈 Asegúrate de importar UserRole
from db.schemas.user import user_schema
from db.client import db_client
from routers.jwt_auth_users import current_user 
#perfil
from fastapi import File, UploadFile, Form
import cloudinary.uploader



router = APIRouter(
    prefix="/escritorio", 
    tags=["Escritorio PDA"],
    responses={status.HTTP_404_NOT_FOUND: {"message": "Identidad no encontrada en el T.C."}}
)

# ==========================================
# DICCIONARIO DE PERMISOS (TAGS)
# ==========================================
# Aquí el cerebro decide a qué tags tiene acceso cada rol. 
# Si en el futuro creas un rol "policía", solo lo añades aquí.
PERMISOS_POR_ROL = {
    UserRole.visitante: [],
    UserRole.civil: ["evento_odrekao"],
    UserRole.emprendedor: ["evento_odrekao", "tienda"],
    UserRole.administrador: ["evento_odrekao", "tienda", "administrador"]
}

class ProfileUpdate(BaseModel):
    nombre_de_roll: Optional[str] = None
    raza: Optional[str] = None
    ciudad_de_roll: Optional[str] = None
    genero: Optional[str] = None
    foto_perfil: Optional[str] = None
    foto_portada: Optional[str] = None

# ==========================================
# ENDPOINTS DEL ESCRITORIO
# ==========================================

@router.get("/me", response_model=dict)
async def get_my_desktop_data(user: User = Depends(current_user)):
    user_dict = dict(user)
    rol_actual = user_dict.get("role", UserRole.visitante)
    
    # Generamos la lista de tags en tiempo real según el rol
    tags_acceso = PERMISOS_POR_ROL.get(rol_actual, [])
    
    return {
        "nombre_de_roll": user_dict.get("nombre_de_roll", ""),
        "raza": user_dict.get("raza", ""),
        "ciudad_de_roll": user_dict.get("ciudad_de_roll", ""),
        "insignias": user_dict.get("insignias", ""),
        "genero": user_dict.get("genero", "otros"),
        
        "role": rol_actual,
        "tags_acceso": tags_acceso, # 👈 AQUÍ ENVIAMOS LOS PERMISOS AL FRONTEND
        "disabled": user_dict.get("disabled", False),
        "saldo": user_dict.get("saldo", 0.0),
        
        "foto_perfil": user_dict.get("foto_perfil"),
        "foto_portada": user_dict.get("foto_portada"),
    }
    
    
# ENDPOINTS DEL ESCRITORIO
# ==========================================

# 👁️ 1. GET: Cargar datos de la PDA
@router.get("/me", response_model=dict)
async def get_my_desktop_data(user: User = Depends(current_user)):
    """
    Extrae quirúrgicamente solo la información necesaria para renderizar 
    el escritorio del ciudadano autenticado.
    """
    user_dict = dict(user)
    
    return {
        # --- Datos de Rol (Odrekao) ---
        "nombre_de_roll": user_dict.get("nombre_de_roll", ""),
        "raza": user_dict.get("raza", ""),
        "ciudad_de_roll": user_dict.get("ciudad_de_roll", ""),
        "insignias": user_dict.get("insignias", ""),
        "genero": user_dict.get("genero", "otros"),
        
        # --- Permisos y Sistema ---
        "role": user_dict.get("role", "civil"),
        "disabled": user_dict.get("disabled", False),
        "saldo": user_dict.get("saldo", 0.0),
        
        # --- Multimedia ---
        "foto_perfil": user_dict.get("foto_perfil"),
        "foto_portada": user_dict.get("foto_portada"),
    }


# ✍️ 2. PUT: Actualizar perfil desde la PDA
@router.put("/me/update", response_model=User)
async def update_my_desktop_data(update_data: ProfileUpdate, user: User = Depends(current_user)):
    """
    Permite al ciudadano modificar su información pública.
    Filtra los datos para actualizar solo los campos enviados (no nulos).
    """
    # Convertimos a diccionario y eliminamos los valores que no se enviaron (None)
    update_dict = {k: v for k, v in update_data.dict().items() if v is not None}

    if not update_dict:
        raise HTTPException(status_code=400, detail="No hay datos válidos para actualizar.")

    try:
        updated_db_user = db_client.odrekao.users.find_one_and_update(
            {"_id": ObjectId(user.id)},
            {"$set": update_dict},
            return_document=True # Devuelve el documento ya actualizado
        )
        
        if not updated_db_user:
            raise HTTPException(status_code=404, detail="Error de sincronización con el núcleo.")
            
        return User(**user_schema(updated_db_user))
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Falla crítica en la actualización: {str(e)}")


# 🗑️ 3. DELETE: Formatear/Destruir identidad
@router.delete("/me/delete", status_code=status.HTTP_204_NO_CONTENT)
async def delete_my_account(user: User = Depends(current_user)):
    """
    Permite a un ciudadano eliminar su propia existencia del T.C. Odrekao.
    """
    found = db_client.odrekao.users.find_one_and_delete({"_id": ObjectId(user.id)})
    
    if not found:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="La identidad ya no existe en el sistema.")
    
    
# ==========================================
# ENDPOINT MULTIMEDIA (FOTOS DE PERFIL Y PORTADA)
# ==========================================

@router.put("/me/multimedia")
async def actualizar_multimedia_escritorio(
    foto_perfil: UploadFile = File(None),
    foto_portada: UploadFile = File(None),
    user: User = Depends(current_user) 
):

    try:
        update_data = {}

        # 1. Procesar Foto de Perfil
        if foto_perfil:
            if not foto_perfil.content_type.startswith("image/"):
                raise HTTPException(status_code=400, detail="El archivo de perfil debe ser una imagen.")
            
            # Subimos a Cloudinary en una carpeta específica para Odrekao
            resultado_perfil = cloudinary.uploader.upload(foto_perfil.file, folder="odrekao_perfiles")
            update_data["foto_perfil"] = resultado_perfil.get("secure_url")

        # 2. Procesar Foto de Portada
        if foto_portada:
            if not foto_portada.content_type.startswith("image/"):
                raise HTTPException(status_code=400, detail="El archivo de portada debe ser una imagen.")
            
            resultado_portada = cloudinary.uploader.upload(foto_portada.file, folder="odrekao_portadas")
            update_data["foto_portada"] = resultado_portada.get("secure_url")

        # Si no se envió ninguna imagen, cortamos el proceso
        if not update_data:
            raise HTTPException(status_code=400, detail="No se detectaron imágenes para actualizar.")

        # 3. Actualizamos en la base de datos de Odrekao usando el ID
        db_client.odrekao.users.update_one(
            {"_id": ObjectId(user.id)},
            {"$set": update_data}
        )

        return {
            "message": "Archivos multimedia enlazados exitosamente", 
            "multimedia": update_data
        }

    except Exception as e:
        print(f"CRÍTICO: Error en carga multimedia: {str(e)}")
        raise HTTPException(status_code=500, detail="Fallo en la sincronización con los servidores de imagen.")