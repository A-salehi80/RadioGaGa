from dataclasses import dataclass


@dataclass(frozen=True)
class ToggleVoteCommand:
    track_id: str
    ip: str
    user_agent: str
    fingerprint: str = ""
