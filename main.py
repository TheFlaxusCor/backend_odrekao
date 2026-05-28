import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from routers import escritorio

# --- 1. APIS DE ROUTERS (Reconectamos solo lo esencial) ---
# Importa aquí los routers que manejaban tus usuarios en BITA
from routers import jwt_auth_users, users_db, uploads, perfil 

# 1. PRIMERO CREAMOS LA APP
app = FastAPI(title="Odrekao T.C. Backend")

# 2. CONFIGURAMOS LOS ORÍGENES (CORS)
origin = [
    "http://localhost:5173", # Puerto por defecto de Vite (React)
    "http://127.0.0.1:5173",
    "http://localhost:3000", # Por si usas otro puerto
]

# En tu archivo main.py del backend:
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Permite temporalmente cualquier origen para que React (local o en Vercel) se conecte sin trabas
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# 3. MONTAMOS LA CARPETA ESTÁTICA
app.mount("/static", StaticFiles(directory="static"), name="static")

# 4. INCLUIMOS LOS ROUTERS (El motor de arranque del Login)
app.include_router(jwt_auth_users.router) # El que genera el Token
app.include_router(users_db.router)       # El que busca al usuario en MongoDB
app.include_router(uploads.router)        # Para las fotos de perfil (Cloudinary)
app.include_router(perfil.router)         # Para ver los datos del civil
app.include_router(escritorio.router)

# 5. RUTAS RAÍZ
@app.get("/")
async def root():
    return {"message": "¡Servidor del Telecomunicador Odrekao en línea!"}

@app.get("/hola")
async def url():
    return {"mensaje": "Saludos ciudadano de las dos lunas"}


# a url local: http://127.0.0.1:8000/url

# iniciar el server: py -m uvicorn main:app --reload
# mongod --dbpath "C:\Program Files\MongoDB\Server\8.2\data"

#detener el server: CTRL + C

#Documentacion con Swagger: http://127.0.0.1:8000/docs
#Documentacion con Redocly: http://127.0.0.1:8000/redoc


# npm run dev
# fastapi deploy
#ctr + s

#subir archivo en github
#git add .
#git commit -m "Actualización del proyecto: configuración de base de datos"
#git push origin main