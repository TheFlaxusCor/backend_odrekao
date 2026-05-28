from fastapi import APIRouter, UploadFile, File, HTTPException
import cloudinary
import cloudinary.uploader

router = APIRouter(
    prefix="/uploads",
    tags=["Subida de Archivos"]
)

# --- RUTA EXISTENTE PARA IMÁGENES ---
@router.post("/imagen/")
async def subir_imagen(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="El archivo debe ser una imagen")
    try:
        resultado = cloudinary.uploader.upload(file.file, folder="bita_menu")
        return {"mensaje": "Imagen subida", "url": resultado.get("secure_url")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al subir imagen: {str(e)}")


# ⬇⬇⬇ NUEVA RUTA PARA VIDEOS ⬇⬇⬇
@router.post("/video/")
async def subir_video(file: UploadFile = File(...)):
    """
    Recibe un video (mp4) desde React, lo sube a Cloudinary y devuelve la URL.
    """
    # 1. Validar que sea un video
    if not file.content_type.startswith("video/"):
        raise HTTPException(status_code=400, detail="El archivo debe ser un video válido")

    try:
        # 2. Leer el archivo y enviarlo a Cloudinary
        # 🚨 CLAVE: resource_type="video" es obligatorio para que Cloudinary no colapse
        resultado = cloudinary.uploader.upload(
            file.file, 
            folder="bita_assets", # Carpeta diferente para organizar mejor
            resource_type="video" 
        )
        
        url_segura = resultado.get("secure_url")
        
        return {
            "mensaje": "Video subido con éxito",
            "url": url_segura
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al subir video: {str(e)}")