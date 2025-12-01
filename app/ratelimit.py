import asyncio
import time
from collections import defaultdict

class RateLimiter:
    """Simple in-memory per-key sliding window limiter."""
    def __init__(self, max_per_minute: int):
        self.max = max_per_minute
        self.lock = asyncio.Lock()
        self.calls = defaultdict(list)

    async def allow(self, key: str) -> bool:
        now = time.time()
        window_start = now - 60
        async with self.lock:
            arr = self.calls[key]
            # drop old
            while arr and arr[0] < window_start:
                arr.pop(0)
            if len(arr) >= self.max:
                return False
            arr.append(now)
            return True
