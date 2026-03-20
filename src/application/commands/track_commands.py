from dataclasses import dataclass


@dataclass(frozen=True)
class UploadTrackCommand:
    title: str
    artist: str
    album: str
    duration: int
    size: int
    file_bytes: bytes
    filename: str
    mime_type: str
    ip: str
    user_agent: str
    fingerprint: str = ""


@dataclass(frozen=True)
class AcceptTrackCommand:
    track_id: str


@dataclass(frozen=True)
class RejectTrackCommand:
    track_id: str


@dataclass(frozen=True)
class GetTrackCommand:
    track_id: str


@dataclass(frozen=True)
class ListTracksCommand:
    status: str | None = None
