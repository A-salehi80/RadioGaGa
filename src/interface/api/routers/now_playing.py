from fastapi import APIRouter, Depends
from infrastructure.workers.broadcast_worker import broadcast_worker
from application.use_cases.queue.get_queue_tracks import GetQueueUseCase
from interface.api.dependencies import get_queue_use_case
from infrastructure.db.database import AsyncSessionLocal
from infrastructure.db.unit_of_work import PostgresUnitOfWork
from uuid import UUID
router = APIRouter(prefix="/stream", tags=["stream"])


@router.get("/now-playing")
async def now_playing():
    track_id = broadcast_worker.current_track_id

    if not track_id:
        return {
            "track": None,
            "stream_url": "http://localhost:8080/stream",
        }

    async with PostgresUnitOfWork(AsyncSessionLocal) as uow:
        track = await uow.tracks.get_by_id(UUID(track_id))

    if not track:
        return {
            "track": None,
            "stream_url": "http://localhost:8080/stream",
        }

    return {
        "track": {
            "id": str(track.id),
            "title": track.title,
            "artist": track.artist,
            "album": track.album,
            "duration": track.duration,
            "vote_count": track.vote_count,
            "cover_url": track.cover_url,
        },
        "stream_url": "http://localhost:8080/stream",
    }
