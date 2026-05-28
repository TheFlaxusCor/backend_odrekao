def user_schema(user) -> dict:
    return {
        "id": str(user["_id"]),
        "username": user.get("username", ""),
        "email": user.get("email", ""),
        
        # --- Datos de Rol (Odrekao) ---
        "nombre_de_roll": user.get("nombre_de_roll", ""),
        "raza": user.get("raza", ""),
        "ciudad_de_roll": user.get("ciudad_de_roll", ""),
        "insignias": user.get("insignias", ""),
        "genero": user.get("genero", "otros"),
        
        # --- Permisos y Sistema ---
        "role": user.get("role", "civil"),
        "disabled": user.get("disabled", False),
        "saldo": user.get("saldo", 0.0),
        
        # --- Multimedia ---
        "foto_perfil": user.get("foto_perfil"),
        "foto_portada": user.get("foto_portada"),
        
        # ¡AQUÍ ESTABA EL ERROR! Necesitamos extraer la contraseña encriptada 
        # para que el login pueda verificarla.
        "password": user.get("password") 
    }

def users_schema(users) -> list:
    return [user_schema(user) for user in users]