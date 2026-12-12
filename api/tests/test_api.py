import httpx
from fastapi.testclient import TestClient

from app.main import app

SEARX_PAYLOAD = {
    "query": "python",
    "number_of_results": 0,
    "results": [
        {"title": "Python", "url": "https://python.org", "content": "Le site", "engine": "duckduckgo"},
        {"title": "Sans URL"},
    ],
    "suggestions": ["python 3"],
}


def make_client(handler) -> TestClient:
    client = TestClient(app)
    client.__enter__()
    app.state.searx = httpx.AsyncClient(
        base_url="http://searxng", transport=httpx.MockTransport(handler)
    )
    return client


def test_health():
    with TestClient(app) as c:
        assert c.get("/api/health").json() == {"status": "ok"}


def test_search_ok():
    def handler(req: httpx.Request):
        assert req.url.params["format"] == "json"
        assert req.url.params["q"] == "python"
        return httpx.Response(200, json=SEARX_PAYLOAD)

    c = make_client(handler)
    r = c.get("/api/search", params={"q": "python"})
    assert r.status_code == 200
    body = r.json()
    assert len(body["results"]) == 1
    assert body["results"][0]["url"] == "https://python.org"
    assert body["suggestions"] == ["python 3"]


def test_search_upstream_error():
    c = make_client(lambda req: httpx.Response(500))
    assert c.get("/api/search", params={"q": "x"}).status_code == 502


def test_search_requires_query():
    with TestClient(app) as c:
        assert c.get("/api/search").status_code == 422


def test_rate_limit():
    from app.ratelimit import limiter

    old = limiter.limit
    limiter.limit, limiter.hits = 2, type(limiter.hits)(limiter.hits.default_factory)
    try:
        c = make_client(lambda req: httpx.Response(200, json=SEARX_PAYLOAD))
        codes = [c.get("/api/search", params={"q": "x"}).status_code for _ in range(3)]
        assert codes == [200, 200, 429]
    finally:
        limiter.limit = old
        limiter.hits.clear()
