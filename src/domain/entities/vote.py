from dataclasses import dataclass
from src.domain.value_objects.sessionid import SessionId
from uuid import UUID, uuid4
from datetime import datetime, UTC


@dataclass
class Vote:
    id: UUID
    session_id: SessionId
    track_id: UUID
    voted_at: datetime
    is_revoked: bool = False

    @classmethod
    def create(cls, session_id: SessionId, track_id: UUID) -> "Vote":
        return cls(
            id=uuid4(),
            session_id=session_id,
            track_id=track_id,
            voted_at=datetime.now(UTC),
        )

    def revoke(self):
        if self.is_revoked:
            raise ValueError("vote has been rovoked already")
        else:
            self.is_revoked = True
