from dataclasses import dataclass


@dataclass(frozen=True)
class GetOrCreateSessionCommand:
    ip: str
    user_agent: str
    fingerprint: str = ""
