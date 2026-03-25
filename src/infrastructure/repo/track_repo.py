from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from domain.ports.track_repo import TrackRepository
from domain.entities.track import Track
from domain.enums.track_status import TrackStatusEnums
from domain.value_objects.sessionid import SessionId
from infrastructure.db.models.track_model import TrackModel


class TrackPostgresRepository(TrackRepository):

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, track: Track) -> None:
        model = await self.session.get(TrackModel, track.id)
        if model:
            self._update_model(model, track)
        else:
            model = self._to_model(track)
            self.session.add(model)

    async def get_by_id(self, track_id: UUID) -> Track | None:
        model = await self.session.get(TrackModel, track_id)
        if not model:
            return None
        return self._to_entity(model)

    async def list_live(self) -> list[Track]:
        result = await self.session.execute(
            select(TrackModel).where(
                TrackModel.status == TrackStatusEnums.LIVE
            )
        )
        return [self._to_entity(m) for m in result.scalars().all()]

    # infrastructure/repo/track_repo.py
    async def get_queue(self) -> list[tuple[Track, int]]:
        result = await self.session.execute(
            select(TrackModel)
            .where(TrackModel.status == TrackStatusEnums.LIVE)
            .order_by(TrackModel.vote_count.desc())
        )
        models = result.scalars().all()
        return [(self._to_entity(m), m.vote_count) for m in models]

    async def list_pending(self) -> list[Track]:
        result = await self.session.execute(
            select(TrackModel).where(
                TrackModel.status == TrackStatusEnums.PENDING
            )
        )
        return [self._to_entity(m) for m in result.scalars().all()]

    async def get_vote_counts(self) -> dict[str, int]:
        result = await self.session.execute(
            select(TrackModel.id, TrackModel.vote_count).where(
                TrackModel.status == TrackStatusEnums.LIVE
            )
        )
        return {str(row.id): row.vote_count for row in result.all()}

    def _to_model(self, track: Track) -> TrackModel:
        return TrackModel(
            id=track.id,
            title=track.title,
            artist=track.artist,
            album=track.album,
            duration=track.duration,
            size=track.size,
            file_url=track.file_url,
            uploaded_by=str(track.uploaded_by),
            uploaded_at=track.uploaded_at,
            status=track.status,
            vote_count=track.vote_count,
        )

    def _update_model(self, model: TrackModel, track: Track) -> None:
        model.title = track.title
        model.artist = track.artist
        model.album = track.album
        model.duration = track.duration
        model.size = track.size
        model.file_url = track.file_url
        model.status = track.status
        model.vote_count = track.vote_count

    def _to_entity(self, model: TrackModel) -> Track:
        return Track(
            id=model.id,
            title=model.title,
            artist=model.artist,
            album=model.album,
            duration=model.duration,
            size=model.size,
            file_url=model.file_url,
            uploaded_by=SessionId(model.uploaded_by),
            uploaded_at=model.uploaded_at,
            status=TrackStatusEnums(model.status),
            vote_count=model.vote_count,
        )