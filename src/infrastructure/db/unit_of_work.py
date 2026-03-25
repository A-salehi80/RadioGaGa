from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from domain.ports.uow.unit_of_work import UnitOfWork
from infrastructure.repo.track_repo import TrackPostgresRepository
from infrastructure.repo.vote_repo import VotePostgresRepository
from infrastructure.repo.session_repo import SessionPostgresRepository


class PostgresUnitOfWork(UnitOfWork):

    def __init__(self, session_factory: async_sessionmaker[AsyncSession]):
        self.session_factory = session_factory

    async def __aenter__(self) -> "PostgresUnitOfWork":
        self.session: AsyncSession = self.session_factory()
        self.tracks = TrackPostgresRepository(self.session)
        self.votes = VotePostgresRepository(self.session)
        self.sessions = SessionPostgresRepository(self.session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.rollback()
        await self.session.close()

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()