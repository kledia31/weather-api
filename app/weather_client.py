import httpx
from .config import settings

class WeatherClientError(Exception):
    pass

class WeatherClient:
    def __init__(self, api_key: str, base_url: str = None, forecast_url: str = None):
        self.api_key = api_key
        self.base_url = base_url or settings.openweather_api_key
        self.forecast_url = forecast_url or settings.forecast_base_url
        self._client = httpx.AsyncClient(timeout=10.0)

    async def fetch_by_city(self, city: str) -> dict:
        params = {"q": city, "appid": self.api_key, "units": "metric"}
        try:
            r = await self._client.get(self.base_url, params=params)
        except httpx.RequestError as exc:
            raise WeatherClientError(f"Network error: {exc}")

        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            raise WeatherClientError("city_not_found")
        raise WeatherClientError(f"api_error_{r.status_code}")

    async def fetch_forecast_by_city(self, city: str, cnt: int = 24) -> dict:

        params = {"q": city, "appid": self.api_key, "units": "metric", "cnt": cnt}
        try:
            r = await self._client.get(self.forecast_url, params=params)
        except httpx.RequestError as exc:
            raise WeatherClientError(f"Network error: {exc}")

        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            raise WeatherClientError("city_not_found")
        raise WeatherClientError(f"api_error_{r.status_code}")

    async def close(self):
        await self._client.aclose()
