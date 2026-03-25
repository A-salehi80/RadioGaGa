from fastapi import APIRouter, Depends, Request, status
from application.use_cases.session.session_get_or_create import GetOrCreateSessionUseCase
from application.commands.session_commands import GetOrCreateSessionCommand
from interface.api.dependencies import get_session_use_case


router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.post("/", status_code=status.HTTP_200_OK)
async def get_or_create_session(
    request: Request,
    use_case: GetOrCreateSessionUseCase = Depends(get_session_use_case),
):
    cmd = GetOrCreateSessionCommand(
        ip=request.client.host,
        user_agent=request.headers.get("user-agent", ""),
        fingerprint=request.headers.get("x-fingerprint", ""),
    )
    return await use_case.execute(cmd)