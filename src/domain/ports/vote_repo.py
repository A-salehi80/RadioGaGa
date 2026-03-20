from abc import ABC, abstractmethod
from uuid import UUID
from src.domain.entities.vote import Vote
from src.domain.value_objects.sessionid import SessionId


class VoteRepository(ABC):
    @abstractmethod
    async def save(self, vote: Vote) -> None:
        pass

    @abstractmethod
    async def get_by_id(self, vote_id: UUID) -> Vote | None:
        pass

    @abstractmethod
    async def find_by_session_and_track(
        self,
        session_id: SessionId,
        track_id: UUID,
    ) -> Vote | None:
        pass

    @abstractmethod
    async def get_vote_count(self, track_id: UUID) -> int:
        pass
