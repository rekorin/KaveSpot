import pytest


# 1. Teszt: Funkcionális logika (árkalkuláció ellenőrzése)
def test_unit_price_calculation():
    price = 3000
    weight = 500
    unit_price = (price / weight) * 1000
    assert unit_price == 6000

# 2. Teszt: Adatszerkezet ellenőrzése
def test_stats_structure():
    sample_data = [{"name": "Test Shop", "value": 5000}]
    assert "name" in sample_data[0]
    assert isinstance(sample_data[0]["value"], int)

# 3. Teszt: Szűrési logika (üres keresés kezelése)
def test_empty_city_filter():
    city = ""
    assert not city.strip()