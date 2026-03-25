from fastapi import Request
from fastapi.responses import JSONResponse
from domain.exceptions.common_exceptions import (
    TrackNotFoundException,
    TrackNotVotableException,
)
from domain.exceptions.common_exceptions import (
    InvalidMimeTypeException,
    UploadLimitExceededException,
)


async def track_not_found_handler(
    request: Request,
    exc: TrackNotFoundException,
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)},
    )


async def track_not_votable_handler(
    request: Request,
    exc: TrackNotVotableException,
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={"detail": str(exc)},
    )


async def invalid_mime_type_handler(
    request: Request,
    exc: InvalidMimeTypeException,
) -> JSONResponse:
    return JSONResponse(
        status_code=415,
        content={"detail": str(exc)},
    )


async def upload_limit_handler(
    request: Request,
    exc: UploadLimitExceededException,
) -> JSONResponse:
    return JSONResponse(
        status_code=429,
        content={"detail": str(exc)},
    )