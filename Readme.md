# RadioGaGa 📻

RadioGaGa is a collaborative, community-driven internet radio station. Anyone can
upload a track; a moderator accepts or rejects it; and listeners vote for the
tracks they want to hear next. The highest-voted **live** track is streamed to
everyone in real time over Icecast, and a `/stream/now-playing` endpoint reports
what's currently on air.

Built as a Python backend with a clean DDD / hexagonal architecture: domain
entities and use cases stay independent of frameworks and infrastructure, while
FastAPI, PostgreSQL, Redis, S3-compatible storage, and Icecast are plugged in at
the edges as adapters.

> **Status:** active development (`dev` branch). Some pieces described below —
> caching, Alembic migrations, authentication/moderation — are scaffolded in
> config but not fully wired up yet. See [Known limitations](#known-limitations--roadmap).

---

## Table of contents

- [How it works](#how-it-works)
- [Architecture](#architecture)
- [Project structure](#project-structure)
- [Tech stack](#tech-stack)
- [Getting started](#getting-started)
  - [Run with Docker (recommended)](#run-with-docker-recommended)
  - [Run locally](#run-locally)
- [Configuration](#configuration)
- [API overview](#api-overview)
- [Known limitations / roadmap](#known-limitations--roadmap)
- [Contributing](#contributing)

---

## How it works

1. **Upload** — A listener uploads an audio file (`POST /tracks`). Title,
   artist, album, and cover art are auto-extracted from the file's ID3/Vorbis
   tags if not supplied. The raw file is stored in S3-compatible object
   storage (e.g. MinIO).
2. **Moderate** — A moderator lists pending uploads and accepts or rejects
   each one (`PATCH /tracks/{id}/accept` / `.../reject`). Accepted tracks
   become `LIVE` and enter the votable queue.
3. **Vote** — Anonymous listeners are identified by a hashed session derived
   from IP + user-agent + a client fingerprint header, so the same listener
   can't stack votes. They toggle a vote on any live track (`POST
   /votes/{track_id}`).
4. **Play** — A background broadcast worker continuously picks the track
   with the most votes, downloads it from object storage, and pipes it
   through `ffmpeg` to an Icecast server. `GET /stream/now-playing` reports
   the currently airing track for the frontend to display.
5. **Repeat** — Once a track finishes playing it's marked `PLAYED` and the
   worker moves on to the next highest-voted `LIVE` track.

Track lifecycle: `PENDING → LIVE → PLAYING → PLAYED` (or `PENDING → REJECTED`).

## Architecture

The codebase follows a **hexagonal / ports-and-adapters** layout:

- **`domain/`** — Framework-free business logic: entities (`Track`,
  `Session`, `Vote`), value objects (`SessionId`), enums, domain exceptions,
  and *ports* (abstract repository/unit-of-work interfaces). This layer has
  no dependency on FastAPI, SQLAlchemy, or any infra library.
- **`application/`** — Use cases (one class per operation, e.g.
  `UploadTrackUseCase`, `ToggleVoteUseCase`), commands (input DTOs), and
  output DTOs. Use cases orchestrate domain entities through the ports —
  they never talk to a database or storage client directly.
- **`infrastructure/`** — Concrete adapters: SQLAlchemy models & repositories,
  the async Postgres unit of work, the S3 storage adapter, the audio
  metadata extractor (mutagen), the Icecast/ffmpeg broadcast worker, and app
  configuration (`settings.py`, loaded from environment variables).
- **`interface/`** — The HTTP boundary: FastAPI routers, request
  dependencies (wiring use cases to their infrastructure implementations),
  and exception handlers that translate domain/application exceptions into
  JSON responses.

Data flows in one direction: `interface → application → domain`, with
`infrastructure` implementing the ports that `domain`/`application` define.
This keeps business rules (e.g. "only a pending track can be accepted",
"only a live track is votable") testable without a database or web server.

## Project structure

```
RadioGaGa/
├── docker/
│   ├── Dockerfile              # App image (Python + ffmpeg)
│   └── docker-compose.yml      # Full stack: app, db, redis, minio, icecast
├── postgres/
│   └── docker-compose.yml      # Standalone Postgres for local dev
├── initialize/
│   └── radio_initialize.sh     # Container entrypoint (wait-for-db, migrate, run)
├── src/
│   ├── main.py                 # FastAPI app factory / ASGI entrypoint
│   ├── domain/                 # Entities, value objects, enums, ports, exceptions
│   ├── application/            # Use cases, commands, DTOs, application ports
│   ├── infrastructure/         # DB, storage, cache, config, workers, adapters
│   └── interface/               # FastAPI routers, dependencies, exception handlers
├── requirements.txt
├── .env.example
└── README.md
```

## Tech stack

| Concern            | Choice                                             |
|---------------------|-----------------------------------------------------|
| API framework       | FastAPI + Uvicorn                                   |
| Database            | PostgreSQL, SQLAlchemy 2.0 (async), asyncpg         |
| Object storage      | S3-compatible (MinIO in dev), via boto3             |
| Streaming           | Icecast2 + ffmpeg                                   |
| Cache (planned)     | Redis                                               |
| Audio metadata      | mutagen (ID3 / Vorbis / FLAC tag reading)           |
| Config              | environs + dacite (typed, dataclass-based settings) |
| Architecture        | DDD / hexagonal, use-case driven                    |

## Getting started

### Run with Docker (recommended)

This spins up the API, PostgreSQL, Redis, MinIO (S3), and Icecast together.

```bash
git clone -b dev https://github.com/A-salehi80/RadioGaGa.git
cd RadioGaGa
cp .env.example .env
# edit .env if you want to change any credentials/ports

docker compose -f docker/docker-compose.yml up --build
```

Once it's up:

- API docs (Swagger UI): http://localhost:8000/docs
- Icecast stream: http://localhost:8080/stream
- MinIO console: http://localhost:9001

### Run locally

Requires Python 3.11+, a running PostgreSQL instance, an S3-compatible
storage endpoint (e.g. MinIO), and `ffmpeg` installed on your PATH if you
want the broadcast worker to actually stream audio.

```bash
git clone -b dev https://github.com/A-salehi80/RadioGaGa.git
cd RadioGaGa

python -m venv .venv
source .venv/bin/activate        # .venv\Scripts\activate on Windows

pip install -r requirements.txt

cp .env.example .env
# fill in DATABASE_*, S3_*, REDIS_* etc.

# create the schema (no migration tool is wired up yet — see Known limitations)
python -c "
import asyncio
from infrastructure.db.database import engine, Base
import infrastructure.db.models.session_model, infrastructure.db.models.track_model, infrastructure.db.models.vote_model
asyncio.run(engine.begin().__aenter__().then(lambda c: c.run_sync(Base.metadata.create_all)))
"

uvicorn main:app --app-dir src --reload
```

## Configuration

All configuration is environment-variable driven (see `src/infrastructure/config/settings.py`).
Copy `.env.example` to `.env` and adjust as needed:

| Variable | Required | Default | Description |
|---|---|---|---|
| `DATABASE_HOST` | ✅ | — | PostgreSQL host |
| `DATABASE_PORT` | ✅ | — | PostgreSQL port |
| `DATABASE_USER` | ✅ | — | PostgreSQL user |
| `DATABASE_PASSWORD` | ✅ | — | PostgreSQL password |
| `DATABASE_NAME` | ✅ | — | PostgreSQL database name |
| `DB_ECHO` | ❌ | `False` | Log SQL statements |
| `REDIS_SERVER` | ✅ | — | Redis host |
| `REDIS_PASSWORD` | ✅ | — | Redis password |
| `REDIS_PORT` | ❌ | `6379` | Redis port |
| `REDIS_DB` | ❌ | `6` | Redis logical DB index |
| `REDIS_TTL` | ❌ | `86400` | Default cache TTL (seconds) |
| `CACHE_ENABLED` | ❌ | `True` | Toggle the cache layer |
| `CACHE_TTL_PENDING` | ❌ | `600` | TTL for pending-track cache entries |
| `CACHE_TTL_ACTIVE` | ❌ | `3600` | TTL for active/live-track cache entries |
| `CACHE_SYNC_WORKERS` | ❌ | `3` | Background cache sync worker count |
| `CACHE_MAX_RETRIES` | ❌ | `3` | Cache operation retry count |
| `CACHE_CIRCUIT_BREAKER_THRESHOLD` | ❌ | `5` | Failures before the cache circuit breaker opens |
| `S3_BUCKET` | ✅ | — | Bucket for uploaded tracks/covers |
| `S3_ENDPOINT_URL` | ❌ | `None` | Custom endpoint (set this for MinIO) |
| `S3_ACCESS_KEY` | ❌ | `""` | S3/MinIO access key |
| `S3_SECRET_KEY` | ❌ | `""` | S3/MinIO secret key |
| `S3_REGION` | ❌ | `us-east-1` | S3 region |
| `ICECAST_HOST` | ❌ | `localhost` | Icecast server host |
| `ICECAST_PORT` | ❌ | `8080` | Icecast server port |
| `ICECAST_SOURCE_PASSWORD` | ❌ | `radiogaga_source` | Icecast source (broadcast) password |
| `ICECAST_MOUNT` | ❌ | `/stream` | Icecast mount point |

`REDIS_SERVER` and `REDIS_PASSWORD` have no defaults, so the app **will
fail to start** without them even though the cache layer itself isn't wired
into any use case yet — make sure they're set in `.env`.

## API overview

Base path: `/` (no `/api` or version prefix is mounted yet).

| Method | Path | Description |
|---|---|---|
| `POST` | `/sessions/` | Get-or-create an anonymous listener session from IP/UA/fingerprint |
| `POST` | `/tracks/` | Upload a track (multipart form: `file`, optional `title`/`artist`/`album`/`duration`/`size`) |
| `GET` | `/tracks/` | List tracks, optionally filtered by `?status=` |
| `GET` | `/tracks/{track_id}` | Get a single track |
| `PATCH` | `/tracks/{track_id}/accept` | Moderator: accept a pending track into the live queue |
| `PATCH` | `/tracks/{track_id}/reject` | Moderator: reject a pending track |
| `POST` | `/votes/{track_id}` | Toggle the current session's vote on a live track |
| `GET` | `/queue/` | Get the current queue ordered by vote count |
| `GET` | `/stream/now-playing` | Get the track currently on air + the stream URL |

Full interactive docs are available at `/docs` once the app is running.

## Known limitations / roadmap

This is a snapshot of the `dev` branch — a few things are scaffolded but not
finished:

- **No migration tool wired up.** Tables are defined as SQLAlchemy models
  but there's no Alembic setup yet; schema has to be created via
  `Base.metadata.create_all` (see [Run locally](#run-locally)) or added
  manually. Introducing Alembic is a good first contribution.
- **Redis cache is configured but unused.** `CacheConfig`/`RedisConfig`
  exist in settings and `infrastructure/cache/` is scaffolded, but no
  adapter reads/writes Redis yet.
- **No auth/roles.** Anyone can currently hit the `accept`/`reject`
  moderator endpoints — there's no auth layer distinguishing moderators
  from listeners.
- **`docker/Dockerfile` and both `docker-compose.yml` files ship empty** in
  this branch — this PR/README fills them in with a working baseline (see
  the files added alongside this README); double-check ports/credentials
  against your own environment before deploying.
- **`initialize/radio_initialize.sh` was empty** — filled in with a
  wait-for-Postgres + schema-create + `uvicorn` startup script.
- **No automated tests yet.** The hexagonal structure makes the domain and
  application layers easy to unit test in isolation from FastAPI/SQLAlchemy
  — that's a natural next step.

## Contributing

Issues and PRs are welcome. Since the project follows hexagonal
architecture, new features generally mean: a domain change (if needed) →
a use case in `application/` → a repository/adapter in `infrastructure/`
→ a router in `interface/`. Keep `domain/` and `application/` free of
FastAPI/SQLAlchemy imports.