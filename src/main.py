from fastapi import FastAPI
from interface.api.routers import track, vote, session,now_playing,queue
from interface.exception_handlers import (
    track_not_found_handler,
    track_not_votable_handler,
    invalid_mime_type_handler,
    upload_limit_handler,
)
from fastapi.middleware.cors import CORSMiddleware
import asyncio
from infrastructure.workers.broadcast_worker import BroadcastWorker,broadcast_worker
from domain.exceptions.common_exceptions import (
    TrackNotFoundException,
    TrackNotVotableException,
)
# from src.domain.exceptions.application_exceptions import (
#     InvalidMimeTypeException,
#     UploadLimitExceededException,
# )


def create_app() -> FastAPI:
    app = FastAPI(
        title="Radio GaGa",
        description="Vote-powered music streaming",
        version="0.1.0",
    )
    @app.on_event("startup")
    async def start_broadcast():
        asyncio.create_task(broadcast_worker.start())
        print("Broadcast worker started")

    @app.on_event("shutdown")
    async def stop_broadcast():
        await broadcast_worker.stop()
        print("Broadcast worker stopped")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:3001",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # routers
    app.include_router(track.router, prefix="/api/v1")
    app.include_router(vote.router, prefix="/api/v1")
    app.include_router(session.router, prefix="/api/v1")
    app.include_router(now_playing.router, prefix="/api/v1")
    app.include_router(queue.router,prefix="/api/v1")

    # exception handlers
    app.add_exception_handler(TrackNotFoundException, track_not_found_handler)
    app.add_exception_handler(TrackNotVotableException, track_not_votable_handler)
    # app.add_exception_handler(InvalidMimeTypeException, invalid_mime_type_handler)
    # app.add_exception_handler(UploadLimitExceededException, upload_limit_handler)

    return app


app = create_app()
