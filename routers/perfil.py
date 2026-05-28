from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from db.client import db_client
import cloudinary.uploader
from routers.jwt_auth_users import current_user

router = APIRouter(prefix="/perfil", tags=["Perfil de Usuario"])

@router.put("/actualizar")
async def actualizar_perfil(
    full_name: str = Form(None),
    image: UploadFile = File(None),
    cover_image: UploadFile = File(None), # ─── NUEVO: PARÁMETRO PARA LA PORTADA ───
    user = Depends(current_user) 
):
    try:
        update_data = {}
        
        if full_name:
            update_data["full_name"] = full_name

        # 1. Procesar Foto de Perfil
        if image:
            if not image.content_type.startswith("image/"):
                raise HTTPException(status_code=400, detail="El archivo de perfil debe ser una imagen válida.")
            
            resultado = cloudinary.uploader.upload(image.file, folder="bita_perfiles")
            update_data["profile_picture"] = resultado.get("secure_url")

        # 2. Procesar Foto de Portada (NUEVO)
        if cover_image:
            if not cover_image.content_type.startswith("image/"):
                raise HTTPException(status_code=400, detail="El archivo de portada debe ser una imagen válida.")
            
            resultado_portada = cloudinary.uploader.upload(cover_image.file, folder="bita_portadas")
            update_data["cover_picture"] = resultado_portada.get("secure_url")

        if not update_data:
            return {"message": "No se enviaron datos para actualizar."}

        # Extraemos el username del objeto User
        username_actual = getattr(user, "username", None)
        
        if not username_actual:
            raise HTTPException(status_code=401, detail="No se pudo identificar la sesión del usuario.")

        # Actualizamos en MongoDB
        db_client.bita.users.update_one(
            {"username": username_actual},
            {"$set": update_data}
        )

        return {"message": "Perfil actualizado exitosamente", "actualizado": update_data}

    except Exception as e:
        print(f"CRÍTICO: Error en actualizar perfil: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Fallo interno en el servidor: {str(e)}")