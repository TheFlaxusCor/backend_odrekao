from pydantic import BaseModel
from typing import Optional
from enum import Enum

class TableStatus(str, Enum):
    libre = "Libre"
    pedido_enviado = "Pedido Enviado"
    listo = "Listo para Entregar"
    cuenta_pedida = "Cuenta Pedida"

class Table(BaseModel):
    id: Optional[str] = None
    number: int
    status: TableStatus = TableStatus.libre