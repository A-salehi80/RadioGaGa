from uuid import UUID
from application.dtos.track_dto import TrackDTO
from domain.ports.uow.unit_of_work import UnitOfWork
from domain.exceptions.common_exceptions import TrackNotFoundException


class GetTrackUseCase:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def execute(self, track_id: str) -> TrackDTO:
        async with self.uow as uow:
            track = await uow.tracks.get_by_id(UUID(track_id))
            if not track:
                raise TrackNotFoundException(track_id)

        return TrackDTO.from_entity(track)
