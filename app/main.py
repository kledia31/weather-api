from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from datetime import datetime
import asyncio


from .config import settings
from .storage import LocalStorage, StorageError
from .logger import SQLiteLogger
from .weather_client import WeatherClient, WeatherClientError
from .ratelimit import RateLimiter

app = FastAPI(title="Weather API (async)")

storage = LocalStorage(settings.data_dir)
logger = SQLiteLogger(settings.sqlite_path)
weather_client = WeatherClient(
    api_key=settings.openweather_api_key,
    base_url=settings.openweather_base_url,
    forecast_url=settings.forecast_base_url
)
rate_limiter = RateLimiter(settings.rate_limit_per_minute)

CACHE_TTL = settings.cache_ttl_seconds

@app.on_event("shutdown")
async def _shutdown():
    await weather_client.close()

def _now_ts():
    return datetime.utcnow()

async def _serve_city(city: str):

    path, ts = await storage.latest_for_city(city)
    if path and ts:
        age = datetime.utcnow() - ts
        if age.total_seconds() <= CACHE_TTL:
            try:
                payload = await storage.read_json(path)
            except Exception:
                payload = None
            if payload is not None:
                await logger.log(city, datetime.utcnow(), path)
                return {"source": "cache", "data": payload}


    try:
        payload = await weather_client.fetch_by_city(city)
    except WeatherClientError as exc:
        msg = str(exc)
        if msg == "city_not_found":
            raise HTTPException(status_code=404, detail="City not found in external API")
        raise HTTPException(status_code=502, detail=f"External API error: {msg}")

    try:
        saved_path = await storage.save_json(city, payload)
    except StorageError as exc:
        await logger.log(city, datetime.utcnow(), f"failed_to_save: {exc}")
        return {"source": "live", "warning": "failed_to_save", "data": payload}

    await logger.log(city, datetime.utcnow(), saved_path)
    return {"source": "live", "data": payload}

@app.get("/weather")
async def get_weather(request: Request, city: str = Query(None, description="City name, e.g. London"), cities: str = Query(None, description="Comma-separated cities"), forecast: bool = Query(False, description="Return 3-day forecast")):
    client_ip = request.client.host if request.client else "unknown"
    allowed = await rate_limiter.allow(client_ip)
    if not allowed:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")

    if not city and not cities:
        raise HTTPException(status_code=400, detail="city or cities parameter is required")

    city_list = []
    if cities:
        city_list = [c.strip() for c in cities.split(",") if c.strip()]
    if city:
        city_list.insert(0, city.strip())

    results = {}
    tasks = []
    for c in city_list:
        tasks.append(_serve_city(c))


    try:
        res = await asyncio.gather(*tasks, return_exceptions=True)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

    for i, c in enumerate(city_list):
        item = res[i]
        if isinstance(item, Exception):
            results[c] = {"error": repr(item)}
        else:
            results[c] = item


    if forecast:
        forecasts = {}
        for c in city_list:
            try:
                f = await weather_client.fetch_forecast_by_city(c)
                # store forecast too
                try:
                    p = await storage.save_json(f"{c}_forecast", f)
                except Exception:
                    p = "failed_to_save"
                await logger.log(c + "_forecast", datetime.utcnow(), p)
                forecasts[c] = {"data": f, "path": p}
            except WeatherClientError as exc:
                forecasts[c] = {"error": str(exc)}
        return JSONResponse(content={"results": results, "forecasts": forecasts})

    return JSONResponse(content={"results": results})
