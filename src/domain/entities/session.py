from domain.value_objects.sessionid import SessionId
from dataclasses import dataclass
from datetime import datetime, UTC


@dataclass
class Session:
    id: SessionId
    ip: str
    user_agent: str
    country_code: str
    first_seen_at: datetime
    last_seen_at: datetime
    is_banned: bool = False
    upload_count: int = 0
    vote_count: int = 0
    fingerprint: str | None = None

    @staticmethod
    def create(
        ip: str, user_agent: str, fingerprint: str = "", country_code: str = "XX"
    ) -> "Session":
        now = datetime.now(UTC)
        return Session(
            id=SessionId.from_request(ip, user_agent, fingerprint),
            ip=ip,
            user_agent=user_agent,
            fingerprint=fingerprint,
            country_code=country_code,
            first_seen_at=now,
            last_seen_at=now,
        )

    def touch(self):
        self.last_seen_at = datetime.now(UTC)

    def record_upload(self):
        self.upload_count += 1

    def record_vote(self):
        self.vote_count += 1
