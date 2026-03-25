from dataclasses import dataclass


@dataclass(frozen=True)
class UploadTrackCommand:
    file_bytes: bytes
    filename: str
    mime_type: str
    ip: str
    user_agent: str
    title: str = None
    artist: str = None
    album: str = None
    duration: int = 0
    size: int = 0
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
