from contextlib import asynccontextmanager
from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .ratelimit import rate_limit
from .schemas import SearchResponse
from .searx import SearxError, searx_search

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.searx = httpx.AsyncClient(
        base_url=settings.searxng_url, timeout=settings.request_timeout
    )
    yield
    await app.state.searx.aclose()


app = FastAPI(title="getbook API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/search", response_model=SearchResponse, dependencies=[Depends(rate_limit)])
async def search(
    request: Request,
    q: Annotated[str, Query(min_length=1, max_length=500)],
    category: str = "general",
    page: Annotated[int, Query(ge=1, le=50)] = 1,
    language: str = "fr",
) -> SearchResponse:
    try:
        return await searx_search(request.app.state.searx, q, category, page, language)
    except SearxError as exc:
        raise HTTPException(status_code=502, detail=f"SearXNG indisponible: {exc}")
