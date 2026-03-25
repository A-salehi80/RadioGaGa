# Radio GaGa — Backend

> Vote-powered internet radio. Users upload music, cast votes, and the most popular track plays next — live, synchronized for every listener.

---

## Overview

Radio GaGa is a real-time music streaming service where the queue is entirely controlled by listener votes. There are no accounts or authentication — every visitor gets an anonymous session derived from their IP, user agent, and browser fingerprint. Upload a track, vote for your favorites, and watch the queue reorder live.

---

## Architecture

Built with **Domain-Driven Design (DDD)** and **Hexagonal Architecture (Ports & Adapters)**. The domain layer has zero knowledge of FastAPI, SQLAlchemy, Redis, or S3 — it is pure Python business logic.

```
src/
├── domain/               # Pure business logic — no framework imports
│   ├── entities/         # Track, Vote, Session aggregates
│   ├── value_objects/    # SessionId — derived from request metadata
│   ├── enums/            # TrackStatus lifecycle
│   ├── exceptions/       # Domain and application exceptions
│   └── ports/            # Abstract repository contracts
│
├── application/          # Use cases — orchestrate domain + ports
│   ├── use_cases/        # One file per use case
│   ├── commands/         # Input data objects
│   ├── dtos/             # Output data objects
│   └── ports/            # StoragePort contract
│
├── infrastructure/       # Concrete implementations
│   ├── db/               # SQLAlchemy models, UoW, migrations
│   ├── repo/             # PostgreSQL repository implementations
│   ├── storage/          # S3/MinIO adapter
│   ├── audio/            # Mutagen metadata extractor
│   ├── workers/          # Broadcast worker (ffmpeg → Icecast)
│   └── config/           # Typed settings via environs + dacite
│
└── interface/            # FastAPI layer — thin HTTP adapters
    ├── routers/          # Track, vote, session, stream endpoints
    ├── schemas/          # Pydantic request/response models
    ├── dependencies.py   # Dependency injection wiring
    └── exception_handlers.py
```

### Dependency rule

```
interface → application → domain ← infrastructure
```

Nothing points outward from the domain. Infrastructure implements domain ports — it never imports from the domain's concrete classes, only from its interfaces.

---

## Tech Stack

| Concern | Technology |
|---|---|
| API framework | FastAPI + Uvicorn |
| Database | PostgreSQL (via asyncpg + SQLAlchemy 2.x async) |
| Migrations | Alembic |
| File storage | MinIO (S3-compatible) |
| Audio streaming | Icecast 2 |
| Stream encoding | ffmpeg |
| Audio metadata | Mutagen |
| Settings | environs + dacite |
| Containerization | Docker + Docker Compose |

---

## Domain Model

### Aggregates

**Session** — Anonymous identity. Derived deterministically from `sha256(ip + user_agent + fingerprint)`. No login, no JWT. The same visitor always gets the same session.

**Track** — A song submitted to Radio GaGa. Lifecycle: `pending → live → playing → played`. Uploaded by a `SessionId`. Carries title, artist, album, duration, file URL, and cover URL extracted from ID3 tags.

**Vote** — A single vote cast by a session for a track. One vote per session per track enforced at both the application layer and the database (unique constraint). Toggle — cast it again to revoke it.

### Session-based identity

```python
SessionId = sha256(ip | user_agent | fingerprint)
```

No registration required. Sessions are created automatically on every request and persist vote and upload history.

---

## How Radio Works

```
1. Track uploaded → metadata extracted from ID3 tags → stored in MinIO
2. Track auto-approved → status set to live → enters the queue
3. Queue ordered by vote_count descending — highest voted plays next
4. BroadcastWorker runs as a background task on startup
5. Worker picks top-voted track → downloads from MinIO → pushes to Icecast via ffmpeg
6. All listeners connected to Icecast hear the same moment of the same song
7. Track ends → worker picks next highest voted track → repeat
8. Votes change in real time → affect what plays next, not the current song
```

---

## API Endpoints

### Tracks

```
POST   /api/v1/tracks/                Upload a track (multipart/form-data)
GET    /api/v1/tracks/                List tracks (optional ?status= filter)
GET    /api/v1/tracks/{id}            Get track by ID
PATCH  /api/v1/tracks/{id}/accept     Accept a pending track
PATCH  /api/v1/tracks/{id}/reject     Reject a pending track
```

### Votes

```
POST   /api/v1/votes/{track_id}       Toggle vote (cast or revoke)
```

### Stream

```
GET    /api/v1/stream/now-playing     Current track info + Icecast stream URL
GET    /api/v1/stream/queue           Full queue ordered by votes
```

### Sessions

```
POST   /api/v1/sessions/              Get or create anonymous session
```

### Docs

```
GET    /docs                          Swagger UI
GET    /redoc                         ReDoc
GET    /openapi.json                  OpenAPI schema
```

---

## Upload Behavior

- Accepted formats: `audio/mpeg`, `audio/flac`, `audio/wav`, `audio/ogg`
- Metadata (`title`, `artist`, `album`, `duration`) is extracted automatically from file tags
- User-provided metadata takes priority over file tags
- Cover art is extracted from ID3 `APIC` frame and stored separately in MinIO
- Covers are publicly accessible — no presigning needed
- Audio files require a presigned URL to stream

---

## Getting Started

### Prerequisites

```
Python 3.13+
PostgreSQL 16+
Redis 7+
MinIO (or any S3-compatible storage)
Icecast 2
ffmpeg
Docker + Docker Compose
```

### 1. Clone and install

```bash
git clone https://vault.hive.dotone.ir/ali.salehi140/radio-gaga.git
cd radio-gaga
pip install uv
uv sync
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```bash
# database
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_USER=postgres
DATABASE_PASSWORD=postgres
DATABASE_NAME=radiogaga
DB_ECHO=false

# redis
REDIS_SERVER=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=6

# storage (MinIO)
S3_BUCKET=radio-gaga
S3_ENDPOINT_URL=http://localhost:9000
S3_ACCESS_KEY=minioadmin
S3_SECRET_KEY=minioadmin

# icecast
ICECAST_HOST=localhost
ICECAST_PORT=8080
ICECAST_SOURCE_PASSWORD=radiogaga_source
ICECAST_MOUNT=/stream
```

### 3. Start infrastructure

```bash
docker-compose up -d
```

This starts MinIO and Icecast. PostgreSQL and Redis run locally or can be uncommented in `docker-compose.yml`.

### 4. Run migrations

```bash
cd src
alembic upgrade head
```

### 5. Start the API

```bash
cd src
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

Visit `http://localhost:8000/docs` for the interactive API documentation.

---

## Docker Services

| Service | Port | Purpose |
|---|---|---|
| MinIO API | 9000 | S3-compatible file storage |
| MinIO Console | 9001 | Web UI for bucket management |
| Icecast | 8080 | Audio stream server |
| FastAPI | 8000 | REST API |

---

## Project Structure — Key Files

```
src/
├── main.py                                      # App factory, startup/shutdown hooks
├── domain/entities/track.py                     # Track aggregate root
├── domain/entities/vote.py                      # Vote aggregate
├── domain/entities/session.py                   # Session aggregate (anonymous identity)
├── domain/value_objects/sessionid.py            # SHA-256 derived session identity
├── application/use_cases/track/upload_track.py  # Upload + metadata extraction
├── application/use_cases/vote/toggle_vote.py    # Cast or revoke vote
├── infrastructure/workers/broadcast_worker.py   # ffmpeg → Icecast broadcast loop
├── infrastructure/audio/metadata_extractor.py   # Mutagen ID3 tag reader
├── infrastructure/storage/storage.py            # S3/MinIO adapter
└── infrastructure/db/unit_of_work.py            # SQLAlchemy async Unit of Work
```

---

## DDD Concepts Used

| Concept | Where |
|---|---|
| Aggregate root | `Track`, `Vote`, `Session` |
| Value object | `SessionId` — immutable, no identity, validated on construction |
| Repository port | `TrackRepository`, `VoteRepository`, `SessionRepository` — abstract interfaces in domain |
| Unit of Work | `PostgresUnitOfWork` — atomic multi-repo transactions |
| Use case | One class per business operation in `application/use_cases/` |
| DTO | Crosses layer boundaries — API never touches domain entities directly |
| Adapter | `PostgresTrackRepository`, `S3StorageAdapter` — implement domain ports |

---

## Anonymous Identity Model

Radio GaGa has no authentication system by design. User identity is derived from request metadata:

```python
session_id = sha256(f"{ip}|{user_agent}|{fingerprint}")
```

- Same visitor = same session ID on every request
- No cookies, no tokens, no registration
- Sessions track upload count (max 3) and vote history
- One vote per session per track, enforced at app + DB level

---

## License

MIT