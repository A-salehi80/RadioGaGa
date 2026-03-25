from uuid import UUID
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from domain.ports.vote_repo import VoteRepository
from domain.entities.vote import Vote
from domain.value_objects.sessionid import SessionId
from infrastructure.db.models.vote_model import VoteModel


class VotePostgresRepository(VoteRepository):

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, vote: Vote) -> None:
        model = self._to_model(vote)
        self.session.add(model)

    async def get_by_id(self, vote_id: UUID) -> Vote | None:
        model = await self.session.get(VoteModel, vote_id)
        if not model:
            return None
        return self._to_entity(model)

    async def find_by_session_and_track(
        self,
        session_id: SessionId,
        track_id: UUID,
    ) -> Vote | None:
        result = await self.session.execute(
            select(VoteModel).where(
                VoteModel.session_id == str(session_id),
                VoteModel.track_id == track_id,
            )
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return self._to_entity(model)

    async def delete(self, vote: Vote) -> None:
        await self.session.execute(
            delete(VoteModel).where(VoteModel.id == vote.id)
        )

    async def get_vote_count(self, track_id: UUID) -> int:
        result = await self.session.execute(
            select(VoteModel).where(VoteModel.track_id == track_id)
        )
        return len(result.scalars().all())

    def _to_model(self, vote: Vote) -> VoteModel:
        return VoteModel(
            id=vote.id,
            session_id=str(vote.session_id),
            track_id=vote.track_id,
            voted_at=vote.voted_at,
        )

    def _to_entity(self, model: VoteModel) -> Vote:
        return Vote(
            id=model.id,
            session_id=SessionId(model.session_id),
            track_id=model.track_id,
            voted_at=model.voted_at,
        )