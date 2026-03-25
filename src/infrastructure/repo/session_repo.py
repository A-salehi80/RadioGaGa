from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from domain.ports.session_repo import SessionRepository
from domain.entities.session import Session
from domain.value_objects.sessionid import SessionId
from infrastructure.db.models.session_model import SessionModel
from datetime import datetime, UTC


class SessionPostgresRepository(SessionRepository):

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, session: Session) -> None:
        model = await self.session.get(SessionModel, session.id.value)
        if model:
            model.last_seen_at = session.last_seen_at
            model.upload_count = session.upload_count
            model.vote_count = session.vote_count
        else:
            self.session.add(self._to_model(session))

    async def get_by_id(self, session_id: SessionId) -> Session | None:
        model = await self.session.get(SessionModel, session_id.value)
        if not model:
            return None
        return self._to_entity(model)

    async def get_or_create(
        self,
        session_id: SessionId,
        ip: str,
        user_agent: str,
        fingerprint: str,
    ) -> Session:
        model = await self.session.get(SessionModel, session_id.value)
        if model:
            return self._to_entity(model)

        session = Session.create(
            ip=ip,
            user_agent=user_agent,
            fingerprint=fingerprint,
        )
        self.session.add(self._to_model(session))
        return session

    def _to_model(self, session: Session) -> SessionModel:
        return SessionModel(
            id=session.id.value,
            ip=session.ip,
            user_agent=session.user_agent,
            fingerprint=session.fingerprint,
            country_code=session.country_code,
            first_seen_at=session.first_seen_at,
            last_seen_at=session.last_seen_at,
            upload_count=session.upload_count,
            vote_count=session.vote_count,
        )

    def _to_entity(self, model: SessionModel) -> Session:
        return Session(
            id=SessionId(model.id),
            ip=model.ip,
            user_agent=model.user_agent,
            fingerprint=model.fingerprint,
            country_code=model.country_code,
            first_seen_at=model.first_seen_at,
            last_seen_at=model.last_seen_at,
            upload_count=model.upload_count,
            vote_count=model.vote_count,
        )