from abc import ABC, abstractmethod
from domain.entities.track import Track
from uuid import UUID


class TrackRepository(ABC):
    @abstractmethod
    async def save(self, track: Track) -> None:
        pass

    @abstractmethod
    async def get_by_id(self, track_id: UUID) -> Track | None:
        pass

    @abstractmethod
    async def list_live(self) -> list[Track]:
        pass

    @abstractmethod
    async def list_pending(self) -> list[Track]:
        pass

    @abstractmethod
    async def get_vote_counts(self) -> dict[str, int]:
        pass

    @abstractmethod
    async def get_queue(self) -> list[tuple[Track, int]]:
        pass

