from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    env: str = "local"
    database_url: str = "sqlite:///./data/coffee.db"

    osm_user_agent: str = "KaveSpotApp/1.0"
    nominatim_base_url: str = "https://nominatim.openstreetmap.org"
    overpass_base_url: str = "https://overpass-api.de/api/interpreter"
    backend_base_url: str = "http://127.0.0.1:8000"

    country_filter: str = "Hungary"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()