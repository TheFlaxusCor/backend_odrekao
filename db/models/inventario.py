from pydantic import BaseModel
from typing import Optional

class InventoryRecord(BaseModel):
    id: Optional[str] = None
    product_id: str      # ID del producto en la colección Menú
    product_name: str    # Nombre del producto (para no tener que buscarlo siempre)
    total_ordered: int = 0   # Total de veces que los clientes lo pidieron
    total_prepared: int = 0  # Total de veces que salió bien de cocina
    total_cancelled: int = 0 # Total de veces que se dio de baja (merma/cancelado)