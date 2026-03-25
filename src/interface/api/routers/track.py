from fastapi import APIRouter, Depends, UploadFile, File, Form, Request, status
from fastapi.responses import JSONResponse
from uuid import UUID
from application.use_cases.track.upload_track import UploadTrackUseCase
from application.use_cases.track.get_track import GetTrackUseCase
from application.use_cases.track.list_tracks import ListTracksUseCase
from application.use_cases.track.accept_track import AcceptTrackUseCase
from application.use_cases.track.reject_track import RejectTrackUseCase
from application.commands.track_commands import (
    UploadTrackCommand,
    AcceptTrackCommand,
    RejectTrackCommand,
)
from interface.api.dependencies import (
    get_upload_track_use_case,
    get_get_track_use_case,
    get_list_tracks_use_case,
    get_accept_track_use_case,
    get_reject_track_use_case,
)


router = APIRouter(prefix="/tracks", tags=["tracks"])


# interface/api/routers/track.py
@router.post("/", status_code=status.HTTP_201_CREATED)
async def upload_track(
    request: Request,
    file: UploadFile = File(...),
    title: str | None = Form(None),          # ← optional
    artist: str | None = Form(None),         # ← optional
    album: str | None = Form(None),          # ← optional
    duration: int | None = Form(None),       # ← optional, read from file
    size: int | None = Form(None),           # ← optional, read from file
    use_case: UploadTrackUseCase = Depends(get_upload_track_use_case),
):
    file_bytes = await file.read()
    cmd = UploadTrackCommand(
        title=title or "",
        artist=artist or "",
        album=album or "",
        duration=duration or 0,
        size=size or len(file_bytes),
        file_bytes=file_bytes,
        filename=file.filename,
        mime_type=file.content_type,
        ip=request.client.host,
        user_agent=request.headers.get("user-agent", ""),
        fingerprint=request.headers.get("x-fingerprint", ""),
    )
    return await use_case.execute(cmd)


@router.get("/", status_code=status.HTTP_200_OK)
async def list_tracks(
    status: str | None = None,
    use_case: ListTracksUseCase = Depends(get_list_tracks_use_case),
):
    return await use_case.execute(status=status)


@router.get("/{track_id}", status_code=status.HTTP_200_OK)
async def get_track(
    track_id: UUID,
    use_case: GetTrackUseCase = Depends(get_get_track_use_case),
):
    return await use_case.execute(str(track_id))


@router.patch("/{track_id}/accept", status_code=status.HTTP_200_OK)
async def accept_track(
    track_id: UUID,
    use_case: AcceptTrackUseCase = Depends(get_accept_track_use_case),
):
    cmd = AcceptTrackCommand(track_id=str(track_id))
    return await use_case.execute(cmd)


@router.patch("/{track_id}/reject", status_code=status.HTTP_200_OK)
async def reject_track(
    track_id: UUID,
    use_case: RejectTrackUseCase = Depends(get_reject_track_use_case),
):
    cmd = RejectTrackCommand(track_id=str(track_id))
    return await use_case.execute(cmd)