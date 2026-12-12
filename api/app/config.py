from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    searxng_url: str = "http://localhost:8080"
    allowed_origins: str = "*"
    request_timeout: float = 15.0

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
