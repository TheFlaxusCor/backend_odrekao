from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from pydantic import BaseModel
from db.client import db_client
from bson import ObjectId
from datetime import datetime
import cloudinary.uploader
from routers.jwt_auth_users import current_user, current_admin

router = APIRouter(prefix="/blog", tags=["Blog Interno"])

# GET para TODOS los usuarios (Meseros, Cocina, Admin)
@router.get("/")
async def obtener_publicaciones(user = Depends(current_user)):
    posts = list(db_client.bita.blog.find().sort("fecha_creacion", -1)) # Los más recientes primero
    for post in posts:
        post["id"] = str(post.pop("_id"))
    return posts

# POST solo para Administradores
@router.post("/")
async def crear_publicacion(
    titulo: str = Form(...),
    contenido: str = Form(...),
    media: UploadFile = File(None), # El archivo ahora viaja por aquí
    admin = Depends(current_admin)
):
    try:
        media_url_final = ""

        # 1. Si el admin adjuntó un archivo, lo subimos a Cloudinary
        if media:
            # resource_type="auto" es VITAL para que acepte tanto fotos como videos
            resultado = cloudinary.uploader.upload(
                media.file, 
                folder="bita_blog_media",
                resource_type="auto" 
            )
            media_url_final = resultado.get("secure_url")

        # 2. Obtenemos el nombre y LA FOTO del autor
        full_name = getattr(admin, "full_name", None)
        username = getattr(admin, "username", None)
        foto_perfil = getattr(admin, "profile_picture", None) # ─── NUEVO: Extraemos la foto
        
        autor_nombre = full_name if (full_name and full_name != "Usuario_Bita") else (username or "Administrador")

        # 3. Armamos el documento para MongoDB
        post_dict = {
            "titulo": titulo,
            "contenido": contenido,
            "media_url": media_url_final,
            "autor": autor_nombre,
            "autor_avatar": foto_perfil, # ─── NUEVO: Se guarda en la base de datos
            "fecha_creacion": datetime.now().isoformat()
        }
        
        nuevo_id = db_client.bita.blog.insert_one(post_dict).inserted_id
        return {"message": "Publicación creada", "id": str(nuevo_id), "media_url": media_url_final}
        
    except Exception as e:
        print(f"CRÍTICO: Error al publicar post multimedia: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Fallo interno en el servidor: {str(e)}")
    
# DELETE solo para Administradores
@router.delete("/{id}")
async def borrar_publicacion(id: str, admin = Depends(current_admin)):
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="ID inválido")
    
    res = db_client.bita.blog.delete_one({"_id": ObjectId(id)})
    if res.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Post no encontrado")
    return {"message": "Publicación eliminada"}