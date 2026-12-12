from pydantic import BaseModel


class SearchResult(BaseModel):
    title: str
    url: str
    content: str | None = None
    engine: str | None = None
    thumbnail: str | None = None


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResult]
    suggestions: list[str] = []
    number_of_results: int = 0
