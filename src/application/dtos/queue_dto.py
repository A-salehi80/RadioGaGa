
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class QueueEntryDTO:
    position: int
    track_id: UUID
    title: str
    artist: str
    album: str
    duration: int
    vote_count: int
    cover_url: str | None


@dataclass(frozen=True)
class QueueDTO:
    now_playing: QueueEntryDTO | None
    up_next: list[QueueEntryDTO]
    total_tracks: int