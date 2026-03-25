from dataclasses import dataclass
from domain.enums.track_status import TrackStatusEnums
from domain.value_objects.sessionid import SessionId
from datetime import datetime, UTC
from uuid import UUID, uuid4


@dataclass
class Track:
    id: UUID
    duration: int
    title: str
    artist: str
    album: str
    size: int
    uploaded_by: SessionId
    uploaded_at: datetime
    status: TrackStatusEnums
    file_url: str
    vote_count: int = 0
    cover_url: str | None = None

    @classmethod
    def create(
        cls,
        duration: int,
        title: str,
        artist: str,
        album: str,
        size: int,
        uploaded_by: SessionId,
        file_url: str,
        cover_url: str,
    ):
        return cls(
            id=uuid4(),
            duration=duration,
            title=title.strip(),
            artist=artist,
            album=album,
            size=size,
            uploaded_by=uploaded_by,
            uploaded_at=datetime.now(UTC),
            file_url=file_url,
            status=TrackStatusEnums.PENDING,
            cover_url=cover_url,
        )

    def accept(self):
        if self.status == TrackStatusEnums.PENDING:
            self.status = TrackStatusEnums.LIVE
        else:
            raise ValueError("Only pending tracks can be accepted")

    def reject(self):
        if self.status == TrackStatusEnums.PENDING:
            self.status = TrackStatusEnums.REJECTED
        else:
            raise ValueError("Only pending tracks can be accepted ")

    def increment_votes(self):
        if not self.status == TrackStatusEnums.LIVE:
            raise ValueError("Track is not in a votable state")
        self.vote_count += 1

    def decrement_votes(self):
        self.vote_count = max(0, self.vote_count - 1)

    def start_playing(self):
        if self.status == TrackStatusEnums.LIVE:
            self.status = TrackStatusEnums.PLAYING
        else:
            raise ValueError("Track is not Live")

    def mark_played(self):
        self.status = TrackStatusEnums.PLAYED

    def is_votable(self):
        if self.status == TrackStatusEnums.LIVE:
            return True
        else:
            return False
