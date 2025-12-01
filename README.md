Weather API (FastAPI) - Candidate Exercise

This project includes:
- /weather endpoint (supports single city and multiple cities)
- async httpx client
- local storage (data/*.json)
- sqlite logging (data/logs.db)
- 5-minute cache based on file timestamps
- simple in-memory rate limiter
- optional forecast support via 'forecast=true'
- Dockerfile and docker-compose.yml
- tests/pytest (note: cannot run here because internet/pip installations are disabled)

To run locally:
1. Copy .env.example -> .env and set OPENWEATHER_API_KEY.
2. docker compose up --build
3. Visit http://localhost:8000/docs for interactive docs.

Notes:
- This environment cannot install dependencies, so tests are not executed here.
- Rate limiter is in-memory; for production use Redis or a dedicated store.
