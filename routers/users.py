from fastapi import APIRouter,HTTPException #Importar excepciones
from pydantic import BaseModel
#Tu clase User hereda de BaseModel

router =APIRouter(prefix= "", 
                  tags=["Users"],
                  responses= {404: {"message": "No Usuario No encontrado"}})

# iniciar el server: py -m uvicorn users:app --reload
# Especificar arch:  cd FastAPI/

#Entidad Users
# cuidado no usar "=" se usa ":"

#Método	Cómo se envían los datos
#GET	Query (?id=4)
#POST	Body JSON
#PUT	Body JSON
#DELETE	Query o Path


class User(BaseModel):
    id: int
    name: str
    surname: str
    age: int
    
#  Python es sensible a mayúsculas y minúsculas.


users_list =[User( id= 1, name= "Miguel", surname= "Angel",age= 21),
        User( id= 2, name="alejandro", surname= "Belazques", age= 19),
        User( id= 3, name= "sebastian", surname= "montealegre", age =20),
        User( id= 4, name= "rafael", surname= "olaya",age=30)]


    
#se llama operación
@router.get("/users")
async def users():
    return users_list

#cada nueva funcion, un nuevo nombre

#Path (obligatorio)
@router.get("/user/{id}")
async def user(id: int):#asignar un nombre distinto a la funcion, Una operación asíncrona 
    return search_user(id)
    

#Querry
@router.get("/user/")
async def users(id: int): #hay que cambiar siempre el "users" #Una operación asíncrona 
    return search_user(id)


@router.post("/user/", response_model=User, status_code=201) # Crear usuario
async def create_user(user: User):

    if type(search_user(user.id)) == User:
        raise HTTPException(
            status_code=409, # usuario ya existe
            detail="El usuario ya existe"
        )

    users_list.append(user)

    return user



@router.put("/user/", response_model=User, status_code=201) # Put = Actualizar #200 OK porque se actualiza un recurso existente
async def update_user(user: User): # se recibe un objeto User desde el body (JSON)

    # recorremos la lista de usuarios guardados
    for index, saved_user in enumerate(users_list):

        # comparamos el id del usuario guardado con el id del usuario recibido
        if saved_user.id == user.id:  # antes el error era (user.ide)

            # si coincide, reemplazamos el usuario antiguo por el nuevo
            users_list[index] = user

            # return devuelve el usuario actualizado
            # response_model=User asegura que la respuesta tenga la estructura del modelo User
            return user

    # si termina el for y no encuentra el usuario
    # se lanza una excepción HTTP
    raise HTTPException(
        status_code=404, # 404 Not Found porque el usuario no existe
        detail="Usuario no encontrado" # mensaje que verá el cliente
    )

@router.delete("/user/") #delate = Eliminar
async def user(id: int):# misma sincronía que get, busca "id"en especifico para poder eliminarlo
    return search_user(id)
     
     
def search_user(id: int):
    users = filter(lambda user: user.id == id, users_list)
    try:
        return list(users)[0]
    except IndexError:
        return {"error": "No se ha encontrado usuario"}
    
    

