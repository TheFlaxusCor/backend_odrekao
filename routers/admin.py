from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from bson import ObjectId
from db.client import db_client

# Importamos la dependencia que verifica si el token es válido Y si el usuario es administrador
from routers.jwt_auth_users import current_admin 

router = APIRouter(
    prefix="/admin",
    tags=["Administración de Usuarios"],
    responses={404: {"message": "Usuario no encontrado"}}
)

# ─── SCHEMAS (Seguros) ────────────────────────────────────────────────────────

def user_schema_safe(user) -> dict:
    """
    Convierte el objeto de MongoDB a un diccionario de Python.
    OMITIMOS la contraseña por seguridad, pero EXCLUIMOS las fotos para la UI.
    """
    return {
        "id": str(user["_id"]),
        "username": user.get("username"),
        "email": user.get("email"),
        "full_name": user.get("full_name", ""),
        "disabled": user.get("disabled", False),
        "role": user.get("role", "mesero"),
        "profile_picture": user.get("profile_picture"), # <-- AÑADIDO
        "cover_picture": user.get("cover_picture")      # <-- AÑADIDO
    }

def users_schema_safe(users) -> list:
    return [user_schema_safe(user) for user in users]


# ─── MODELOS PYDANTIC ─────────────────────────────────────────────────────────

class UserUpdateStatus(BaseModel):
    """
    Modelo estricto para el PUT. Solo permite enviar estos dos campos.
    """
    role: str
    disabled: bool


# ─── ENDPOINTS ────────────────────────────────────────────────────────────────

# 1. GET: Leer la base de datos (Listar usuarios)
@router.get("/users", response_model=list[dict])
async def get_all_users(admin: dict = Depends(current_admin)):
    # Obtenemos todos los usuarios de la colección bita.users
    users = db_client.bita.users.find()
    # Los pasamos por el schema seguro y los enviamos al frontend
    return users_schema_safe(users)


# 2. PUT: Actualizar rol y "congelar/descongelar" (disable)
@router.put("/users/{id}", status_code=status.HTTP_200_OK)
async def update_user_status(
    id: str, 
    update_data: UserUpdateStatus, 
    admin: dict = Depends(current_admin)
):
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="El ID proporcionado no es válido.")

    update_result = db_client.bita.users.update_one(
        {"_id": ObjectId(id)},
        {"$set": {
            "role": update_data.role,
            "disabled": update_data.disabled
        }}
    )

    if update_result.matched_count == 0:
        raise HTTPException(status_code=404, detail="El usuario no existe.")

    return {
        "message": "Usuario actualizado exitosamente", 
        "id": id, 
        "role": update_data.role, 
        "disabled": update_data.disabled
    }


# 3. DELETE: Eliminar un usuario por completo
@router.delete("/users/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(id: str, admin: dict = Depends(current_admin)):
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="El ID proporcionado no es válido.")
    
    if str(admin.get("_id", "")) == id:
        raise HTTPException(status_code=403, detail="No puedes eliminar tu propia cuenta de administrador.")

    delete_result = db_client.bita.users.delete_one({"_id": ObjectId(id)})

    if delete_result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Usuario no encontrado o ya fue eliminado.")

    return