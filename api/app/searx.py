import httpx

from .schemas import SearchResponse, SearchResult


class SearxError(Exception):
    pass


async def searx_search(
    client: httpx.AsyncClient, q: str, category: str, page: int, language: str
) -> SearchResponse:
    params = {
        "q": q,
        "format": "json",
        "categories": category,
        "pageno": page,
        "language": language,
    }
    try:
        resp = await client.get("/search", params=params)
        resp.raise_for_status()
    except httpx.HTTPError as exc:
        raise SearxError(str(exc)) from exc

    data = resp.json()
    results = [
        SearchResult(
            title=r.get("title") or r.get("url", ""),
            url=r["url"],
            content=r.get("content") or None,
            engine=r.get("engine"),
            thumbnail=r.get("thumbnail") or r.get("img_src") or None,
        )
        for r in data.get("results", [])
        if r.get("url")
    ]
    return SearchResponse(
        query=data.get("query", q),
        results=results,
        suggestions=data.get("suggestions", []),
        number_of_results=int(data.get("number_of_results") or len(results)),
    )
