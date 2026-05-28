from pydantic import BaseModel, Field # 1. Importamos Field
from typing import Optional, List
from datetime import datetime # 2. Importamos datetime

class TransactionItem(BaseModel):
    product_id: str
    name: str
    quantity: int
    price_at_moment: float

class Transaction(BaseModel):
    id: Optional[str] = None
    table_number: int
    items: List[TransactionItem]
    total: float
    payment_method: str
    amount_received: Optional[float] = 0.0
    change_given: Optional[float] = 0.0
    # 3. LA MAGIA: Usamos default_factory sin los paréntesis en datetime.now
    timestamp: datetime = Field(default_factory=datetime.now)