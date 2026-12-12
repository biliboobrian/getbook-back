import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request

from .config import get_settings


class RateLimiter:
    """Limite en mémoire, fenêtre glissante, par adresse IP cliente."""

    def __init__(self, limit: int, window: float) -> None:
        self.limit = limit
        self.window = window
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str) -> float | None:
        """Enregistre un appel ; renvoie le délai d'attente si la limite est atteinte."""
        now = time.monotonic()
        hits = self.hits[key]
        while hits and hits[0] <= now - self.window:
            hits.popleft()
        if len(hits) >= self.limit:
            return self.window - (now - hits[0])
        hits.append(now)
        if len(self.hits) > 10_000:  # évite une croissance sans fin
            for k in [k for k, v in self.hits.items() if not v]:
                del self.hits[k]
        return None


_settings = get_settings()
limiter = RateLimiter(_settings.rate_limit, _settings.rate_window)


async def rate_limit(request: Request) -> None:
    if limiter.limit <= 0:
        return
    ip = request.client.host if request.client else "unknown"
    retry = limiter.check(ip)
    if retry is not None:
        raise HTTPException(
            status_code=429,
            detail="Trop de requêtes, réessayez plus tard",
            headers={"Retry-After": str(int(retry) + 1)},
        )
