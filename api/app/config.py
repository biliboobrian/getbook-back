from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    searxng_url: str = "http://localhost:8080"
    allowed_origins: str = "*"
    request_timeout: float = 15.0
    rate_limit: int = 30  # requêtes max par IP et par fenêtre (0 = désactivé)
    rate_window: float = 60.0  # secondes

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
