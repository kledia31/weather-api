import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_missing_params():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        r = await ac.get("/weather")
        assert r.status_code == 400

@pytest.mark.asyncio
async def test_single_city_validation():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        r = await ac.get("/weather?city=   ")
        assert r.status_code == 400
