import random
from datetime import datetime, timedelta
from backend.db import SessionLocal, init_db
from backend.models import CoffeeObservation


def seed_database():
    db = SessionLocal()
    init_db()

    brands = ["Tchibo", "Segafredo", "Lavazza", "Omnia", "Dallmayr", "Bellarom", "Jacobs", "Nespresso"]
    cities = ["Eger", "Budapest", "Debrecen", "Szeged", "Győr", "Pécs", "Miskolc"]
    shops = ["Lidl", "Aldi", "Spar", "Tesco", "Penny"]

    for i in range(1000):
        price = random.randint(1100, 5500)
        weight = random.choice([250, 500, 1000])
        obs = CoffeeObservation(
            city=random.choice(cities),
            shop_name=random.choice(shops),
            coffee_brand=random.choice(brands),
            coffee_type=random.choice(["Szemes", "Őrölt", "Kapszulás"]),
            price=price,
            weight_gram=weight,
            address=f"Példa utca {random.randint(1, 100)}.",
            lat=47.0 + random.uniform(-0.6, 0.6),
            lon=19.0 + random.uniform(-0.6, 0.6),
            observed_at=datetime.now() - timedelta(days=random.randint(0, 60))
        )
        db.add(obs)
    db.commit()
    print("Sikeresen legenerálva 1000+ kávé márkanévvel!")


if __name__ == "__main__":
    seed_database()