import os
import requests
import random
import string
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pydantic import BaseModel
from fastapi import APIRouter, HTTPException, status, Depends, BackgroundTasks
from bson import ObjectId
from passlib.context import CryptContext 
from db.models.users import User, UserDB, UserRole
from db.schemas.user import user_schema, users_schema
from db.client import db_client

# IMPORTAMOS EL GUARDIA DE ÉLITE
from routers.jwt_auth_users import current_admin 

router = APIRouter(prefix="/userdb", 
                   tags=["Userdb"],
                   responses={status.HTTP_404_NOT_FOUND: {"message": "Usuario No encontrado"}})

crypt = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ==========================================
# MODELOS AUXILIARES
# ==========================================
class VerifyEmailReq(BaseModel):
    email: str
    codigo: str

# ==========================================
# UTILIDADES Y FUNCIONES DE FONDO
# ==========================================
def search_user(field: str, key):
    try:
        user = db_client.odrekao.users.find_one({field: key})
        if user:
            return User(**user_schema(user))
        return None
    except:
        return {"error": "Error al buscar usuario"}

def notificar_nuevo_ciudadano(nombre, raza, ciudad, insignias):
    url_bot = os.getenv("WP_BOT_URL", "https://odrebot-production.up.railway.app")
    TARGET_GROUP_ID = "120363425904619012@g.us"
    
    payload = {
        "mensaje": f"🌟 *NUEVA IDENTIDAD REGISTRADA Y VERIFICADA* 🌟\n\n👤 *Nombre de Rol:* {nombre}\n🛡️ *Raza:* {raza}\n🏙️ *Ciudad:* {ciudad}\n🏅 *Insignias:* {insignias}\n\n¡Un nuevo ciudadano ha despertado en Odrekao! 🌒",
        "grupoId": TARGET_GROUP_ID
    }
    try:
        response = requests.post(f"{url_bot}/notificar", json=payload, timeout=10)
        if response.status_code == 200:
            print(f"✅ Alerta de WhatsApp enviada exitosamente para {nombre}")
        else:
            print(f"⚠️ El bot rechazó la petición: {response.text}")
    except Exception as e:
        print(f"⚠️ Error conectando con el Bot de WhatsApp: {e}")

def enviar_correo_verificacion(email_destino: str, codigo: str):
    remitente = os.getenv("EMAIL_USER") 
    password = os.getenv("EMAIL_PASS")  

    if not remitente or not password:
        print("❌ Faltan las variables de entorno EMAIL_USER y EMAIL_PASS")
        return

    msg = MIMEMultipart()
    msg['From'] = remitente
    msg['To'] = email_destino
    msg['Subject'] = "🔐 Tu código de acceso a Odrekao"

    body = f"Bienvenido a la PDA de Odrekao.\n\nTu código de seguridad de 10 dígitos es:\n\n{codigo}\n\nPor favor, introdúcelo en la pantalla de registro para verificar tu identidad y despertar."
    msg.attach(MIMEText(body, 'plain'))

    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(remitente, password)
        server.send_message(msg)
        server.quit()
        print(f"📧 Correo de verificación enviado a {email_destino}")
    except Exception as e:
        print(f"❌ Error al enviar el correo a {email_destino}: {e}")

# ==========================================
# ENDPOINTS
# ==========================================

@router.get("/", response_model=list[User])
async def get_users(): 
    return users_schema(db_client.odrekao.users.find())

# ⭐ PASO 1: ESTE ERA EL BLOQUE QUE HABÍAS BORRADO POR ACCIDENTE (Crea usuario y manda correo)
@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserDB, background_tasks: BackgroundTasks):
    if type(search_user("email", user.email)) == User:
        raise HTTPException(status_code=400, detail="El correo ya está registrado en el T.C.")
    if type(search_user("username", user.username)) == User:
        raise HTTPException(status_code=400, detail="El nombre de usuario ya existe")
            
    user_dict = dict(user)
    if "id" in user_dict:
        del user_dict["id"]
        
    user_dict["password"] = crypt.hash(user_dict["password"])
    
    if user_dict.get("ciudad_de_roll", "").lower() == "odrekao":
        user_dict["saldo"] = 500.0
    else:
        user_dict["saldo"] = 100.0
        
    codigo_secreto = ''.join(random.choices(string.digits, k=10))
    user_dict["is_verified"] = False
    user_dict["verification_code"] = codigo_secreto
    
    nuevo_id = db_client.odrekao.users.insert_one(user_dict).inserted_id
    usuario_db = db_client.odrekao.users.find_one({"_id": ObjectId(nuevo_id)})
    
    background_tasks.add_task(enviar_correo_verificacion, user.email, codigo_secreto)

    return User(**user_schema(usuario_db))


# ⭐ PASO 1.5: La Verificación de Correo
@router.post("/verify")
async def verify_user_email(req: VerifyEmailReq):
    usuario_db = db_client.odrekao.users.find_one({"email": req.email})
    
    if not usuario_db:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
        
    if usuario_db.get("is_verified"):
        return {"mensaje": "Este usuario ya está verificado.", "id": str(usuario_db["_id"])}
        
    if usuario_db.get("verification_code") != req.codigo:
        raise HTTPException(status_code=400, detail="Código de verificación incorrecto")
        
    db_client.odrekao.users.update_one(
        {"_id": usuario_db["_id"]},
        {"$set": {"is_verified": True}, "$unset": {"verification_code": ""}}
    )
    
    return {"mensaje": "✅ Identidad verificada con éxito.", "id": str(usuario_db["_id"])}


# ⭐ PASO 2: La Actualización Final (Única versión de PUT, eliminé el duplicado erróneo)
@router.put("/", response_model=User)
async def update_user(user: User, background_tasks: BackgroundTasks): 
    try:
        # ✅ Solo actualizamos los campos de Step2, sin tocar el password
        db_client.odrekao.users.update_one(
            {"_id": ObjectId(user.id)},
            {"$set": {
                "nombre_de_roll": user.nombre_de_roll,
                "raza": user.raza,
                "genero": user.genero,
                "ciudad_de_roll": user.ciudad_de_roll,
                "insignias": user.insignias,
                "is_verified": True,
                "role": user.role,
            }}
        )
        
        usuario_actualizado = db_client.odrekao.users.find_one({"_id": ObjectId(user.id)})
        
        background_tasks.add_task(
            notificar_nuevo_ciudadano,
            usuario_actualizado.get("nombre_de_roll", "Desconocido"),
            usuario_actualizado.get("raza", "Desconocida"),
            usuario_actualizado.get("ciudad_de_roll", "Desconocida"),
            usuario_actualizado.get("insignias", "👁️")
        )
        
        return search_user("_id", ObjectId(user.id))
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar: {str(e)}")

# ==========================================
# RUTAS PROTEGIDAS POR ADMINISTRADOR
# ==========================================

@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT) 
async def delete_user(id: str, admin_user: User = Depends(current_admin)): 
    found = db_client.odrekao.users.find_one_and_delete({"_id": ObjectId(id)})
    if not found:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No se ha eliminado el usuario")

@router.put("/cambiar_rol/{id}/{nuevo_rol}", response_model=User)
async def update_user_role(id: str, nuevo_rol: str, admin_user: User = Depends(current_admin)):
    try:
        UserRole(nuevo_rol)
    except ValueError:
        raise HTTPException(status_code=400, detail="Rol no válido. Usa: administrador, emprendedor, civil")

    user_updated = db_client.odrekao.users.find_one_and_update(
        {"_id": ObjectId(id)},
        {"$set": {"role": nuevo_rol}},
        return_document=True 
    )
    if not user_updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
    
    return User(**user_schema(user_updated))