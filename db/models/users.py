from pydantic import BaseModel
from typing import Optional
from enum import Enum

# ==========================================
# ENUMS (Opciones Cerradas)
# ==========================================
class UserRole(str, Enum):
    visitante = "visitante"       # 👈 NUEVO ROL AÑADIDO
    civil = "civil"
    emprendedor = "emprendedor"
    administrador = "administrador"

class Genero(str, Enum):
    masculino = "masculino"
    femenino = "femenino"
    otros = "otros"

# ==========================================
# MODELOS DE USUARIO
# ==========================================
class User(BaseModel):
    id: Optional[str] = None
    username: str
    email: str
    
    # --- Datos de Rol (Odrekao) ---
    nombre_de_roll: str
    raza: str
    ciudad_de_roll: str
    insignias: str
    genero: Genero
    
    # --- Permisos y Sistema ---
    role: UserRole = UserRole.visitante  # 👈 Cambiado el default a visitante por máxima seguridad
    disabled: bool = False
    saldo: float = 0.0              
    
    # --- Multimedia ---
    foto_perfil: Optional[str] = None
    foto_portada: Optional[str] = None

class UserDB(User):
    password: str