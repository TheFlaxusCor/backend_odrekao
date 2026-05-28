import os
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import jwt, JWTError
from passlib.context import CryptContext
from datetime import datetime, timedelta

from db.models.users import User, UserDB
from db.client import db_client
from db.schemas.user import user_schema

# 1. CARGAMOS LAS VARIABLES DEL ENTORNO
load_dotenv()

ALGORITHM = "HS256"
ACCES_TOKEN_DURATION = 60 

# 2. LLAMAMOS AL SECRETO DESDE EL .ENV
SECRET = os.getenv("SECRET_KEY")

if not SECRET:
    raise ValueError("¡Error de Seguridad! No se encontró SECRET_KEY en el archivo .env")

router = APIRouter()
oauth2 = OAuth2PasswordBearer(tokenUrl="login")
crypt = CryptContext(schemes=["bcrypt"], deprecated="auto")

def search_user_db(username_or_email: str):
    clean_text = username_or_email.strip()
    # 3. CAMBIAMOS LA BÚSQUEDA A LA BD 'ODREKAO'
    user_data = db_client.odrekao.users.find_one({
        "$or": [
            {"username": clean_text},
            {"email": clean_text}
        ]
    })
    if user_data:
        return UserDB(**user_schema(user_data))
    return None

def search_user(username: str):
    # 3. CAMBIAMOS LA BÚSQUEDA A LA BD 'ODREKAO'
    user_data = db_client.odrekao.users.find_one({"username": username})
    if user_data:
        return User(**user_schema(user_data))
    return None

async def auth_user(token: str = Depends(oauth2)):
    exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
             detail="El token es inválido",
             headers={"www-authenticate": "Bearer"})
    try:
        username = jwt.decode(token, SECRET, algorithms=[ALGORITHM]).get("sub")
        if username is None:
            raise exception
    except JWTError:
        raise exception
    
    return search_user(username)

async def current_user(user: User = Depends(auth_user)):
    if user.disabled:
        raise HTTPException(status_code=400, detail="El ciudadano se encuentra inactivo o baneado del T.C.")
    return user

# ==========================================
# GUARDIAS DE SEGURIDAD (ROLES ODREKAO)
# ==========================================

async def current_admin(user: User = Depends(current_user)):
    if user.role != "administrador":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Acceso denegado: Se requieren privilegios de administrador del T.C."
        )
    return user

# Sustituimos el guardia de meseros por uno de dueños de negocios
async def current_emprendedor_or_admin(user: User = Depends(current_user)):
    if user.role not in ["administrador", "emprendedor"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Acceso denegado: Exclusivo para emprendedores y administradores"
        )
    return user

# ==========================================
# RUTAS DE AUTENTICACIÓN
# ==========================================
@router.post("/login")
async def login(form: OAuth2PasswordRequestForm = Depends()):
    user = search_user_db(form.username) 
    
    if not user:
        raise HTTPException(status_code=400, detail="Identificación no válida en Odrekao")
        
    if not crypt.verify(form.password.strip(), user.password):
        raise HTTPException(status_code=400, detail="La contraseña no es correcta")
        
    access_token = { 
        "sub": user.username,
        "exp": datetime.utcnow() + timedelta(minutes=ACCES_TOKEN_DURATION)
    }
    
    return {  
        "access_token": jwt.encode(access_token, SECRET, algorithm=ALGORITHM), 
        "token_type": "bearer"
    }

@router.get("/users/me")
async def me(user: User = Depends(current_user)):
    return user