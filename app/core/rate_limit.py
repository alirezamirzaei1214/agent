"""Simple in-process rate limiting (replaced by Redis in docker/prod)."""
import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, per_minute: int = 120):
        self.per_minute = per_minute
        self._hits: dict[str, deque] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        now = time.time()
        q = self._hits[key]
        while q and now - q[0] > 60:
            q.popleft()
        if len(q) >= self.per_minute:
            return False
        q.append(now)
        return True


limiter = RateLimiter()


def check_rate(key: str) -> bool:
    return limiter.allow(key)
