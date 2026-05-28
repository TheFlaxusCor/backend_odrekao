from pydantic import BaseModel
from typing import Optional

class Product(BaseModel):
    id: Optional[str] = None
    name: str
    description: Optional[str] = None
    price: float
    category: Optional[str] = "General"
    available: bool = True
    image_url: Optional[str] = None  # NUEVO CAMPO