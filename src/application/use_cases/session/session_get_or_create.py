from application.commands.session_commands import GetOrCreateSessionCommand
from application.dtos.session_dto import SessionDTO
from domain.ports.uow.unit_of_work import UnitOfWork
from domain.value_objects.sessionid import SessionId


class GetOrCreateSessionUseCase:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def execute(self, cmd: GetOrCreateSessionCommand) -> SessionDTO:
        session_id = SessionId.from_request(cmd.ip, cmd.user_agent, cmd.fingerprint)

        async with self.uow as uow:
            session = await uow.sessions.get_or_create(
                session_id=session_id,
                ip=cmd.ip,
                user_agent=cmd.user_agent,
                fingerprint=cmd.fingerprint,
            )
            session.touch()
            await uow.sessions.save(session)
            await uow.commit()

        return SessionDTO.from_entity(session)
