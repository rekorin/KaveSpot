from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict

class CoffeeCreate(BaseModel):
    city: str = Field(..., min_length=1)
    shop_name: str = Field(..., min_length=1)
    address: Optional[str] = None
    coffee_brand: str
    coffee_type: str
    price: int = Field(..., gt=0)
    weight_gram: int = Field(1000, gt=0)
    lat: float
    lon: float

class CoffeeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    city: str
    shop_name: str
    address: Optional[str]
    coffee_brand: str
    coffee_type: str
    price: int
    weight_gram: int
    lat: float
    lon: float
    is_favorite: bool
    observed_at: datetime
    # Számított mező az API válaszban
    @property
    def price_per_kg(self) -> float:
        return (self.price / self.weight_gram) * 1000