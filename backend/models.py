from __future__ import annotations
from typing import Optional
from sqlalchemy import DateTime, Integer, String, Float, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass


class CoffeeObservation(Base):
    __tablename__ = "coffee_observations"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    city: Mapped[str] = mapped_column(String(80), index=True)
    shop_name: Mapped[str] = mapped_column(String(240))
    address: Mapped[Optional[str]] = mapped_column(String(400), nullable=True)

    # Új mező a márkának
    coffee_brand: Mapped[str] = mapped_column(String(100), default="Ismeretlen")

    coffee_type: Mapped[str] = mapped_column(String(100))
    price: Mapped[int] = mapped_column(Integer)
    weight_gram: Mapped[int] = mapped_column(Integer, default=1000)
    lat: Mapped[float] = mapped_column(Float)
    lon: Mapped[float] = mapped_column(Float)
    is_favorite: Mapped[bool] = mapped_column(default=False)
    observed_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())

class WeeklyReport(Base):
    __tablename__ = "weekly_reports"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    generated_at: Mapped[object] = mapped_column(DateTime(timezone=True), server_default=func.now())
    payload_json: Mapped[str] = mapped_column(String)