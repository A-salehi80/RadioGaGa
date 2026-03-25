from dataclasses import dataclass
from uuid import UUID
from domain.enums.track_status import TrackStatusEnums
from domain.entities.track import Track


@dataclass(frozen=True)
class TrackDTO:
    id: UUID
    title: str
    artist: str
    album: str
    duration: int
    size: int
    status: TrackStatusEnums
    vote_count: int
    file_url: str
    cover_url: str | None
    uploaded_by: str
    uploaded_at: str

    @staticmethod
    def from_entity(track: Track) -> "TrackDTO":
        return TrackDTO(
            id=track.id,
            title=track.title,
            artist=track.artist,
            album=track.album,
            duration=track.duration,
            size=track.size,
            status=track.status,
            vote_count=track.vote_count,
            file_url=track.file_url,
            cover_url=track.cover_url,
            uploaded_by=track.uploaded_by.value,
            uploaded_at=track.uploaded_at.isoformat(),
        )