# getbook-back

Backend de getbook : **SearXNG** (métamoteur de recherche) + **API Python (FastAPI)** qui sert les requêtes du front [getbook-front](../getbook-front), le tout via Docker Compose.

```
front (PWA) ──► api (FastAPI :8000) ──► searxng (:8080, réseau interne)
```

## Démarrage

```bash
cp .env.example .env    # puis définir SEARXNG_SECRET (openssl rand -hex 32)
docker compose up -d --build
curl "http://localhost:8000/api/search?q=python"
```

Documentation interactive : http://localhost:8000/docs

## Endpoints

| Méthode | Route          | Paramètres                                                   |
|---------|----------------|--------------------------------------------------------------|
| GET     | `/api/health`  | —                                                            |
| GET     | `/api/search`  | `q` (requis), `category` (`general`), `page` (1), `language` (`fr`) |

## Configuration (`.env`)

| Variable          | Rôle                                            |
|-------------------|-------------------------------------------------|
| `SEARXNG_SECRET`  | Clé secrète SearXNG (obligatoire)               |
| `ALLOWED_ORIGINS` | Origines CORS autorisées, séparées par `,`      |
| `API_PORT`        | Port exposé de l'API (8000)                     |
| `RATE_LIMIT` / `RATE_WINDOW` | Recherches max par IP par fenêtre (30 / 60 s, `0` = désactivé) |
| `FORWARDED_ALLOW_IPS` | IP du reverse proxy / tunnel autorisées à transmettre `X-Forwarded-For` |

SearXNG se configure dans `searxng/settings.yml` (le format `json` doit rester activé).

## Exposition publique (front sur GitHub Pages)

Le front est servi par GitHub Pages (`https://biliboobrian.github.io/getbook-front/`) et appelle cette API depuis le navigateur. Il faut donc :

1. **HTTPS avec un nom de domaine** devant l'API (navigateur : pas de HTTP ni d'IP locale depuis une page HTTPS). Options : Cloudflare Tunnel, Tailscale Funnel, ou Caddy + Let's Encrypt.
2. `ALLOWED_ORIGINS` contenant `https://biliboobrian.github.io`.
3. `FORWARDED_ALLOW_IPS` réglé sur l'IP du proxy/tunnel, pour que la limite de requêtes s'applique à l'IP réelle des visiteurs.
4. Dans le dépôt getbook-front, la variable GitHub `VITE_API_URL` = URL publique de l'API.

## Développement de l'API sans Docker

```bash
cd api
python -m venv .venv && . .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest
SEARXNG_URL=http://localhost:8080 uvicorn app.main:app --reload
```

## CI : image Docker Hub

Le workflow [.github/workflows/docker.yml](.github/workflows/docker.yml) lance les tests puis construit l'image de l'API (amd64 + arm64) et la pousse sur Docker Hub sous `<DOCKERHUB_USERNAME>/getbook-api`. SearXNG utilise l'image officielle `searxng/searxng`.

- push sur `main` → tags `latest` et `sha-xxxxxxx`
- tag `v1.2.3` → tags `1.2.3` et `1.2`
- pull request → tests + build seul, sans push

À configurer dans *Settings → Secrets and variables → Actions* :

| Type     | Nom                  | Valeur                                 |
|----------|----------------------|----------------------------------------|
| Variable | `DOCKERHUB_USERNAME` | ton nom d'utilisateur Docker Hub       |
| Secret   | `DOCKERHUB_TOKEN`    | access token Docker Hub (Read & Write) |

Pour utiliser l'image publiée au lieu de la construire, remplacer `build: ./api` par `image: <user>/getbook-api:latest` dans `docker-compose.yml`.
