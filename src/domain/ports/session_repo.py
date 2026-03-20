from abc import ABC, abstractmethod
from domain.entities.session import Session
from domain.value_objects.sessionid import SessionId


class SessionRepository(ABC):
    @abstractmethod
    async def save(self, session: Session) -> None:
        pass

    @abstractmethod
    async def get_by_id(self, session_id: SessionId) -> Session | None:
        pass

    @abstractmethod
    async def get_or_create(
        self,
        session_id: SessionId,
        ip: str,
        user_agent: str,
        fingerprint: str,
    ) -> Session:
        pass
