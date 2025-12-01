import json
import os
from datetime import datetime
from typing import Any

class StorageError(Exception):
    pass

class LocalStorage:
    def __init__(self, data_dir: str):
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)

    async def save_json(self, city: str, payload: Any) -> str:
        ts = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
        safe_city = city.replace(" ", "_")
        filename = f"{safe_city}_{ts}.json"
        path = os.path.join(self.data_dir, filename)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2)
            return path
        except Exception as exc:
            raise StorageError(str(exc))

    async def latest_for_city(self, city: str):
        safe_city = city.replace(" ", "_")
        prefix = f"{safe_city}_"
        try:
            files = [f for f in os.listdir(self.data_dir) if f.startswith(prefix) and f.endswith('.json')]
        except FileNotFoundError:
            return None, None
        if not files:
            return None, None
        files.sort(reverse=True)
        latest = files[0]
        path = os.path.join(self.data_dir, latest)
        try:
            ts_str = latest[len(prefix):-5]
            timestamp = datetime.strptime(ts_str, "%Y%m%dT%H%M%SZ")
        except Exception:
            return path, None
        return path, timestamp

    async def read_json(self, path: str):
        with open(path, "r", encoding="utf-8") as f:
            import json
            return json.load(f)
