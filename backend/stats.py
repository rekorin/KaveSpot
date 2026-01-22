from sqlalchemy import func
from sqlalchemy.orm import Session
from backend.models import CoffeeObservation


def get_price_trend(db: Session):
    rows = db.query(
        func.date(CoffeeObservation.observed_at).label("d"),
        func.avg((CoffeeObservation.price * 1000.0) / CoffeeObservation.weight_gram).label("avg_val")
    ).group_by("d").order_by("d").all()
    return [{"date": str(r.d), "value": round(float(r.avg_val or 0), 0)} for r in rows]


def get_top_5_cheapest(db: Session, city: str | None = None):
    query = db.query(CoffeeObservation)
    if city and city.strip():
        query = query.filter(CoffeeObservation.city.ilike(f"%{city}%"))

    rows = query.order_by(
        ((CoffeeObservation.price * 1000.0) / CoffeeObservation.weight_gram).asc()
    ).limit(5).all()

    return [{
        "Város": r.city,
        "Bolt": r.shop_name,
        "Márka": r.coffee_brand,
        "Típus": r.coffee_type,
        "Egységár (Ft/kg)": int((r.price / r.weight_gram) * 1000)
    } for r in rows]


def get_shop_averages(db: Session, city: str):
    rows = db.query(
        CoffeeObservation.shop_name.label("n"),
        func.avg((CoffeeObservation.price * 1000.0) / CoffeeObservation.weight_gram).label("v")
    ).filter(CoffeeObservation.city.ilike(f"%{city}%")).group_by(CoffeeObservation.shop_name).all()
    return [{"name": r.n, "value": round(float(r.v or 0), 0)} for r in rows]


def get_brand_averages(db: Session):
    rows = db.query(
        CoffeeObservation.coffee_brand.label("n"),
        func.avg((CoffeeObservation.price * 1000.0) / CoffeeObservation.weight_gram).label("v")
    ).group_by(CoffeeObservation.coffee_brand).all()
    return [{"name": r.n, "value": round(float(r.v or 0), 0)} for r in rows]


def get_city_averages(db: Session):
    rows = db.query(
        CoffeeObservation.city.label("n"),
        func.avg((CoffeeObservation.price * 1000.0) / CoffeeObservation.weight_gram).label("v")
    ).group_by(CoffeeObservation.city).all()
    return [{"name": r.n, "value": round(float(r.v or 0), 0)} for r in rows]