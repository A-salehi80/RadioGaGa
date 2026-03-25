from application.dtos.track_dto import TrackDTO
from domain.ports.uow.unit_of_work import UnitOfWork
from domain.enums.track_status import TrackStatusEnums


class ListTracksUseCase:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def execute(self, status: str | None = None) -> list[TrackDTO]:
        async with self.uow as uow:
            if status == TrackStatusEnums.PENDING:
                tracks = await uow.tracks.list_pending()
            else:
                tracks = await uow.tracks.list_live()

        return [TrackDTO.from_entity(t) for t in tracks]
