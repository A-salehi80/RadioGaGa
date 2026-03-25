from application.commands.track_commands import UploadTrackCommand
from application.dtos.track_dto import TrackDTO
from domain.ports.uow.unit_of_work import UnitOfWork
from application.ports.storage_port import StoragePort
from domain.entities.track import Track
from domain.value_objects.sessionid import SessionId
from domain.exceptions.common_exceptions import InvalidMimeTypeException


ALLOWED_MIME_TYPES = {"audio/mpeg", "audio/flac", "audio/wav", "audio/ogg"}


# application/use_cases/track/upload_track.py
from infrastructure.tools.audio.metadata_extractor import AudioMetadataExtractor


class UploadTrackUseCase:

    def __init__(self, uow: UnitOfWork, storage: StoragePort):
        self.uow = uow
        self.storage = storage
        self.extractor = AudioMetadataExtractor()

    async def execute(self, cmd: UploadTrackCommand) -> TrackDTO:
        if cmd.mime_type not in ALLOWED_MIME_TYPES:
            raise InvalidMimeTypeException(cmd.mime_type)

        # extract metadata from file
        metadata = self.extractor.extract(cmd.file_bytes, cmd.filename)
        print(f"DEBUG use case: cmd.title={cmd.title!r} metadata.title={metadata.title!r}")

        # user input takes priority — fall back to file tags
        title = cmd.title or metadata.title or cmd.filename
        artist = cmd.artist or metadata.artist or "Unknown"
        album = cmd.album or metadata.album or "Unknown"
        duration = cmd.duration or metadata.duration or 0
        size = cmd.size or len(cmd.file_bytes)

        session_id = SessionId.from_request(
            cmd.ip, cmd.user_agent, cmd.fingerprint
        )

        # upload audio file
        file_url = await self.storage.upload(
            data=cmd.file_bytes,
            filename=cmd.filename,
            mime_type=cmd.mime_type,
        )

        # upload cover image if exists in tags
        cover_url = None
        if metadata.cover_image:
            ext = "jpg" if metadata.cover_mime == "image/jpeg" else "png"
            cover_url = await self.storage.upload_image(
                data=metadata.cover_image,
                filename=f"cover.{ext}",
                mime_type=metadata.cover_mime,
            )

        async with self.uow as uow:
            session = await uow.sessions.get_or_create(
                session_id=session_id,
                ip=cmd.ip,
                user_agent=cmd.user_agent,
                fingerprint=cmd.fingerprint,
            )

            track = Track.create(
                title=title,
                artist=artist,
                album=album,
                duration=duration,
                size=size,
                uploaded_by=session_id,
                file_url=file_url,
                cover_url=cover_url,
            )

            track.accept()
            await uow.tracks.save(track)
            await uow.commit()

        return TrackDTO.from_entity(track)
