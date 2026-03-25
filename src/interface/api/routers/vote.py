from fastapi import APIRouter, Depends, Request, status
from uuid import UUID
from application.use_cases.vote.toggle_vote import ToggleVoteUseCase
from application.commands.vote_commands import ToggleVoteCommand
from interface.api.dependencies import get_toggle_vote_use_case


router = APIRouter(prefix="/votes", tags=["votes"])


@router.post("/{track_id}", status_code=status.HTTP_200_OK)
async def toggle_vote(
    track_id: UUID,
    request: Request,
    use_case: ToggleVoteUseCase = Depends(get_toggle_vote_use_case),
):
    cmd = ToggleVoteCommand(
        track_id=str(track_id),
        ip=request.client.host,
        user_agent=request.headers.get("user-agent", ""),
        fingerprint=request.headers.get("x-fingerprint", ""),
    )
    return await use_case.execute(cmd)