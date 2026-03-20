from abc import ABC, abstractmethod
from domain.ports.track_repo import TrackRepository
from domain.ports.vote_repo import VoteRepository
from domain.ports.session_repo import SessionRepository


class UnitOfWork(ABC):
    tracks: TrackRepository
    votes: VoteRepository
    sessions: SessionRepository

    @abstractmethod
    async def commit(self) -> None:
        pass

    @abstractmethod
    async def rollback(self) -> None:
        pass

    @abstractmethod
    async def __aenter__(self) -> "UnitOfWork":
        pass

    @abstractmethod
    async def __aexit__(self, *args) -> None:
        pass
