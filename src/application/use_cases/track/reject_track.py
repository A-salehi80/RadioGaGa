from uuid import UUID
from application.commands.track_commands import RejectTrackCommand
from application.dtos.track_dto import TrackDTO
from domain.ports.uow.unit_of_work import UnitOfWork
from domain.exceptions.common_exceptions import TrackNotFoundException


class RejectTrackUseCase:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def execute(self, cmd: RejectTrackCommand) -> TrackDTO:
        async with self.uow as uow:
            track = await uow.tracks.get_by_id(UUID(cmd.track_id))
            if not track:
                raise TrackNotFoundException(cmd.track_id)

            track.reject()
            await uow.tracks.save(track)
            await uow.commit()

        return TrackDTO.from_entity(track)
