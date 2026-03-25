from dataclasses import dataclass
from domain.entities.session import Session


@dataclass(frozen=True)
class SessionDTO:
    session_id: str
    ip: str
    country_code: str
    upload_count: int
    vote_count: int

    @staticmethod
    def from_entity(session: Session) -> "SessionDTO":
        return SessionDTO(
            session_id=session.id.value,
            ip=session.ip,
            country_code=session.country_code,
            upload_count=session.upload_count,
            vote_count=session.vote_count,
        )
