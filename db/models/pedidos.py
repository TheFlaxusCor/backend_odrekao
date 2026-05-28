from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime

class OrderStatus(str, Enum):
    pendiente = "pendiente"
    listo = "listo"
    entregado = "entregado"
    cancelado = "cancelado"

class OrderItem(BaseModel):
    product_id: str
    quantity: int

class OrderItemDetail(BaseModel):
    product_id: str
    name: str
    quantity: int
    price_at_moment: float

class Order(BaseModel):
    id: Optional[str] = None
    table_number: int
    items: List[OrderItemDetail] = []
    status: OrderStatus = OrderStatus.pendiente
    total: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.now)

class CreateOrderRequest(BaseModel):
    table_number: int
    items: List[OrderItem]