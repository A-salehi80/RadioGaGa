# interface/dependencies.py
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.db.database import AsyncSessionLocal
from infrastructure.db.unit_of_work import PostgresUnitOfWork
from infrastructure.storage.storage import S3StorageAdapter
from infrastructure.config.settings import settings
from application.use_cases.track.upload_track import UploadTrackUseCase
from application.use_cases.track.get_track import GetTrackUseCase
from application.use_cases.track.list_tracks import ListTracksUseCase
from application.use_cases.track.accept_track import AcceptTrackUseCase
from application.use_cases.track.reject_track import RejectTrackUseCase
from application.use_cases.vote.toggle_vote import ToggleVoteUseCase
from application.use_cases.session.session_get_or_create import GetOrCreateSessionUseCase
from application.use_cases.queue.get_queue_tracks import GetQueueUseCase


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


def get_uow() -> PostgresUnitOfWork:
    return PostgresUnitOfWork(AsyncSessionLocal)


def get_storage() -> S3StorageAdapter:
    print(f"DEBUG: bucket={settings.storage.bucket} endpoint={settings.storage.endpoint_url} key={settings.storage.access_key}")
    return S3StorageAdapter(
        bucket=settings.storage.bucket,
        endpoint_url=settings.storage.endpoint_url,

        access_key=settings.storage.access_key,
        secret_key=settings.storage.secret_key,
    )




def get_queue_use_case() -> GetQueueUseCase:
    return GetQueueUseCase(uow=get_uow())

def get_upload_track_use_case() -> UploadTrackUseCase:
    return UploadTrackUseCase(uow=get_uow(), storage=get_storage())


def get_get_track_use_case() -> GetTrackUseCase:
    return GetTrackUseCase(uow=get_uow())


def get_list_tracks_use_case() -> ListTracksUseCase:
    return ListTracksUseCase(uow=get_uow())


def get_accept_track_use_case() -> AcceptTrackUseCase:
    return AcceptTrackUseCase(uow=get_uow())


def get_reject_track_use_case() -> RejectTrackUseCase:
    return RejectTrackUseCase(uow=get_uow())


def get_toggle_vote_use_case() -> ToggleVoteUseCase:
    return ToggleVoteUseCase(uow=get_uow())


def get_session_use_case() -> GetOrCreateSessionUseCase:
    return GetOrCreateSessionUseCase(uow=get_uow())