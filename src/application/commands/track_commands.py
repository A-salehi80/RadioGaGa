from dataclasses import dataclass


# application/commands/track_commands.py
@dataclass(frozen=True)
class UploadTrackCommand:
    file_bytes: bytes
    filename: str
    mime_type: str
    ip: str
    user_agent: str
    title: str = None        # optional — falls back to file tags
    artist: str = None    # optional — falls back to file tags
    album: str = None    # optional — falls back to file tags
    duration: int = 0        # optional — read from file
    size: int = 0            # optional — computed from bytes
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
