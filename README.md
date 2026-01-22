# ☕ KávéSpot – Multi-Paradigm Kávéfigyelő Rendszer

A **KávéSpot** egy modern, microservice-szemléletű Python alkalmazás, amelynek célja a kávéárak nyomon követése és vizualizálása Magyarország városaiban. A projekt az Eszterházy Károly Katolikus Egyetem Multi-paradigma programozási nyelvek kurzusára készült.



## 🚀 Funkciók
- **Új észlelések rögzítése:** Külső OpenStreetMap (Overpass API) integráció a boltok pontos helyének meghatározásához.
- **Intelligens Adatkezelés:** Automatikus felismerés: ha egy meglévő termék árát rögzítjük újra, a rendszer frissíti a régi rekordot új létrehozása helyett.
- **Térképes Vizualizáció:** Interaktív térkép a rögzített árakról.
- **Dinamikus Statisztika:** Országos és városszintű elemzések (Top 5 legolcsóbb hely, ártrendek, boltok összehasonlítása).

## 🛠️ Technikai Felépítés
A projekt három fő rétegre tagolódik:
1. **Frontend (Streamlit):** Felhasználói felület és adatvizualizáció.
2. **Backend (FastAPI):** Üzleti logika és REST API végpontok.
3. **Adatbázis (SQLite + SQLAlchemy):** Perzisztens adattárolás.

### Alkalmazott Paradigmák:
- **Objektumorientált (OOP):** SQLAlchemy modellek és Pydantic sémák.
- **Procedurális:** Statisztikai számítások és API útvonalak.
- **Funkcionális:** Lambda kifejezések, list comprehension-ök és szűrések.

## 📦 Telepítés és Futtatás

1. **Virtuális környezet létrehozása:**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   
2. **Függőségek telepítése:**
   ```bash
   pip install -r requirements.txt

3. **Indítás:**
   
   *   Backend
   ```bash
   uvicorn backend.main:app --reload
   ```
   *   Frontend
   ```bash
   streamlit run frontend/app.py

## 📂 Projektstruktúra
* `backend/`: API logic, modellek, adatbázis kezelés.


* `frontend/`: Streamlit UI kód.


* `data/`: SQLite adatbázis fájl.


* `tests/`: Pytest egységtesztek.

## 🧪 Tesztelés
Futtassa a következő parancsot a gyökérkönyvtárban:
   ```bash
   pytest
```

## ↗️ Továbbfejlesztési lehetőségek
*  Felhasználói bejelentkezés
*  Automatizált értesítés kedvencelt felhasználóknak kedvenc kávék árcsökkenéséről
*  Elfogyott jelzés a boltoknál adott kávéhoz - restock esetén újratöltve gomb
