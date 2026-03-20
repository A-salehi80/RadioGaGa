from domain.ports.uow.unit_of_work import UnitOfWork
from domain.ports.storage_port import StoragePort


class UploadTrackUseCase:
    def __init__(self, uow: UnitOfWork, storage: StoragePort):
        self.uow = uow
        self.storage = storage

    async def execute(self, cmd: UploadTrackCommand) -> TrackDTO: ...
