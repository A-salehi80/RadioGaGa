from dataclasses import dataclass
import hashlib


@dataclass(frozen=True)
class SessionId:
    value: str  # sha256

    @staticmethod
    def from_request(ip: str, user_agent: str, extra: str = "") -> "SessionId":
        raw = f"{ip}|{user_agent}|{extra}"
        digest = hashlib.sha256(raw.encode()).hexdigest()
        return SessionId(digest)

    def short(self) -> str:
        return self.value[:12]

    def __str__(self) -> str:
        return self.value
