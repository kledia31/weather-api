from pydantic import BaseSettings

class Settings(BaseSettings):
    openweather_api_key: str
    openweather_base_url: str = "https://api.openweathermap.org/data/2.5/weather"
    forecast_base_url: str = "https://api.openweathermap.org/data/2.5/forecast"
    data_dir: str = "./data"
    sqlite_path: str = "./data/logs.db"
    cache_ttl_seconds: int = 300  # 5 minutes
    rate_limit_per_minute: int = 30

    class Config:
        env_file = ".env"

settings = Settings()
