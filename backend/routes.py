from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session
from backend.db import get_db
from backend.models import CoffeeObservation
from backend.schemas import CoffeeCreate, CoffeeOut
from backend.places_provider import PlacesProvider
from backend.stats import get_brand_averages, get_shop_averages, get_price_trend, get_city_averages, get_top_5_cheapest

router = APIRouter()
provider = PlacesProvider()


@router.get("/search-shops")
def search_shops(city: str, query: str = "cafe"):
    # Magyarországra korlátozzuk a keresést a provideren belül vagy itt
    full_query = f"{city}, Hungary"
    return {"results": provider.search(city=full_query, query=query)}


@router.post("/observations", response_model=CoffeeOut)
def add_observation(payload: CoffeeCreate, db: Session = Depends(get_db)):
    existing = db.query(CoffeeObservation).filter(
        CoffeeObservation.city == payload.city,
        CoffeeObservation.shop_name == payload.shop_name,
        CoffeeObservation.coffee_brand == payload.coffee_brand,
        CoffeeObservation.weight_gram == payload.weight_gram,
        CoffeeObservation.coffee_type == payload.coffee_type
    ).first()

    if existing:
        existing.price = payload.price
        existing.observed_at = func.now()
        db.commit()
        db.refresh(existing)
        return existing
    else:
        obs = CoffeeObservation(**payload.model_dump())
        db.add(obs)
        db.commit()
        db.refresh(obs)
        return obs


@router.get("/observations", response_model=list[CoffeeOut])
def list_observations(
        city: str | None = Query(None),
        db: Session = Depends(get_db)
):
    query = db.query(CoffeeObservation)
    if city and city.strip():
        query = query.filter(CoffeeObservation.city.ilike(f"%{city}%"))

    results = query.order_by(CoffeeObservation.observed_at.desc()).all()
    return results


@router.patch("/observations/{obs_id}/favorite")
def toggle_favorite(obs_id: int, db: Session = Depends(get_db)):
    obs = db.query(CoffeeObservation).filter(CoffeeObservation.id == obs_id).first()
    if not obs:
        raise HTTPException(status_code=404, detail="Nem található")

    obs.is_favorite = not obs.is_favorite
    db.commit()
    return {"id": obs.id, "is_favorite": obs.is_favorite}


@router.put("/observations/{obs_id}", response_model=CoffeeOut)
def update_observation(obs_id: int, payload: CoffeeCreate, db: Session = Depends(get_db)):
    db_obs = db.query(CoffeeObservation).filter(CoffeeObservation.id == obs_id).first()

    if not db_obs:
        raise HTTPException(status_code=404, detail="Az észlelés nem található")

    for key, value in payload.model_dump().items():
        setattr(db_obs, key, value)

    db_obs.observed_at = func.now()

    db.commit()
    db.refresh(db_obs)
    return db_obs


@router.delete("/observations/{obs_id}")
def delete_observation(obs_id: int, db: Session = Depends(get_db)):
    db_obs = db.query(CoffeeObservation).filter(CoffeeObservation.id == obs_id).first()
    if not db_obs:
        raise HTTPException(status_code=404, detail="Nem található")
    db.delete(db_obs)
    db.commit()
    return {"status": "success"}


@router.get("/stats/top-5")
def stats_top_5(city: str | None = Query(None), db: Session = Depends(get_db)):
    return get_top_5_cheapest(db, city=city)


@router.get("/stats/city-averages")
def stats_cities(db: Session = Depends(get_db)):
    return get_city_averages(db)


@router.get("/stats/brand-averages")
def stats_brands(db: Session = Depends(get_db)):
    return get_brand_averages(db)


@router.get("/stats/shop-averages")
def stats_shops(city: str = Query(...), db: Session = Depends(get_db)):
    return get_shop_averages(db, city=city)


@router.get("/stats/price-trend")
def stats_trend(db: Session = Depends(get_db)):
    return get_price_trend(db)
