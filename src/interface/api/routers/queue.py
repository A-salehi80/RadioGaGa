from application.use_cases.queue.get_queue_tracks import GetQueueUseCase
from fastapi import APIRouter
from fastapi import APIRouter, Depends

from infrastructure.workers.broadcast_worker import broadcast_worker
from interface.api.dependencies import get_queue_use_case
router = APIRouter(prefix="/queue", tags=["queue"])
@router.get(
    "/",
    summary="Get current radio queue ordered by votes",
)
async def get_queue(
    use_case: GetQueueUseCase = Depends(get_queue_use_case),
):
    return await use_case.execute()