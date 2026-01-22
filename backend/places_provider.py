# backend/places_provider.py
from __future__ import annotations
import re
import time
from typing import Any, Dict, List, Optional, Tuple
import requests
from requests import Response
from backend.config import settings


class PlacesProviderError(RuntimeError):
    pass


def _safe_json(resp: Response) -> Any:
    try:
        return resp.json()
    except ValueError:
        raise PlacesProviderError(f"Érvénytelen válasz az API-tól (HTTP {resp.status_code})")


class PlacesProvider:
    def __init__(self) -> None:
        self._city_cache: Dict[str, Tuple[float, float]] = {}

    def search(self, city: str, query: str = "") -> List[Dict[str, Any]]:
        # Magyarországra korlátozzuk a várost a biztonság kedvéért
        full_city_query = f"{city}, Hungary"
        lat, lon = self._geocode_city(full_city_query)
        time.sleep(0.3)  # OSM etikett
        return self._overpass_search(lat=lat, lon=lon, query=query)

    def _headers(self) -> Dict[str, str]:
        return {"User-Agent": settings.osm_user_agent, "Accept": "application/json"}

    # ---------- GEOCODING (Város koordináták) ----------
    def _geocode_city(self, city: str) -> Tuple[float, float]:
        key = city.lower()
        if key in self._city_cache: return self._city_cache[key]

        url = f"{settings.nominatim_base_url}/search"
        params = {"q": city, "format": "json", "limit": 1}

        try:
            r = requests.get(url, params=params, headers=self._headers(), timeout=10)
            data = _safe_json(r)
            if not data: raise PlacesProviderError(f"Város nem található: {city}")
            res = (float(data[0]["lat"]), float(data[0]["lon"]))
            self._city_cache[key] = res
            return res
        except Exception as e:
            raise PlacesProviderError(f"Geocoding hiba: {e}")

    # ---------- OVERPASS (Kávézó keresés) ----------
    def _filters(self, query: str) -> List[str]:
        # Ha nincs konkrét keresőszó, akkor kávézókat és boltokat keresünk alapból
        if not query:
            return [
                'node(around:R, LAT, LON)["amenity"="cafe"];',
                'node(around:R, LAT, LON)["shop"];',
            ]

        # Ha van keresőszó (pl. "Lidl"), akkor névre szűrünk
        safe = re.escape(query)
        return [
            f'node(around:R, LAT, LON)["name"~"{safe}",i];',
            f'node(around:R, LAT, LON)["amenity"="cafe"]["name"~"{safe}",i];',
        ]

    def _overpass_query(self, lat: float, lon: float, query: str) -> str:
        radius = 3000  # 3 km körzetben keresünk
        blocks = [
            b.replace("R", str(radius)).replace("LAT", str(lat)).replace("LON", str(lon))
            for b in self._filters(query)
        ]
        return f"[out:json][timeout:25]; ({' '.join(blocks)} ); out center;"

    def _overpass_search(self, lat: float, lon: float, query: str) -> List[Dict[str, Any]]:
        ql = self._overpass_query(lat, lon, query)
        try:
            r = requests.post(settings.overpass_base_url, data={"data": ql}, headers=self._headers(), timeout=15)
            payload = _safe_json(r)
            results = []
            for el in payload.get("elements", []):
                tags = el.get("tags", {})
                if not tags.get("name"): continue
                results.append({
                    "poi_id": f"osm:{el.get('id')}",
                    "name": tags.get("name"),
                    "address": f"{tags.get('addr:street', '')} {tags.get('addr:housenumber', '')}".strip() or "Cím nem ismert",
                    "lat": el.get("lat") or el.get("center", {}).get("lat"),
                    "lon": el.get("lon") or el.get("center", {}).get("lon"),
                })
            return results[:15]
        except Exception as e:
            raise PlacesProviderError(f"Overpass hiba: {e}")