import asyncio
import boto3
import tempfile
import os
from botocore.config import Config
from infrastructure.config.settings import settings
from infrastructure.db.database import AsyncSessionLocal
from infrastructure.db.unit_of_work import PostgresUnitOfWork


class BroadcastWorker:

    def __init__(self):
        self.current_process: asyncio.subprocess.Process | None = None
        self.current_track_id: str | None = None
        self.is_running = False

    async def start(self):
        self.is_running = True
        print("BroadcastWorker started")
        while self.is_running:
            try:
                await self._play_next_track()
            except Exception as e:
                print(f"BroadcastWorker error: {e}")
                await asyncio.sleep(5)

    async def stop(self):
        self.is_running = False
        if self.current_process:
            self.current_process.terminate()
            await self.current_process.wait()

    async def _get_top_track(self):
        async with PostgresUnitOfWork(AsyncSessionLocal) as uow:
            vote_counts = await uow.tracks.get_vote_counts()
            if not vote_counts:
                return None
            top_id = max(vote_counts, key=vote_counts.get)
            track = await uow.tracks.get_by_id(top_id)
            return track

    def _download_from_minio(self, file_url: str, destination: str):
        """Download audio file from MinIO to a temp file."""
        client = boto3.client(
            "s3",
            endpoint_url=settings.storage.endpoint_url,
            aws_access_key_id=settings.storage.access_key,
            aws_secret_access_key=settings.storage.secret_key,
            region_name=settings.storage.region,
            config=Config(signature_version="s3v4"),
        )
        key = file_url.replace(f"s3://{settings.storage.bucket}/", "")
        client.download_file(settings.storage.bucket, key, destination)

    async def _play_next_track(self):
        track = await self._get_top_track()

        if not track:
            print("No tracks available — waiting...")
            await asyncio.sleep(10)
            return

        print(f"Now playing: {track.title} by {track.artist}")
        self.current_track_id = str(track.id)

        # download to temp file
        with tempfile.NamedTemporaryFile(
            suffix=".mp3", delete=False
        ) as tmp:
            tmp_path = tmp.name

        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: self._download_from_minio(track.file_url, tmp_path)
            )

            icecast_url = (
                f"icecast://source:{settings.icecast.source_password}"
                f"@{settings.icecast.host}:{settings.icecast.port}"
                f"{settings.icecast.mount}"
            )

            self.current_process = await asyncio.create_subprocess_exec(
                "ffmpeg",
                "-re",
                "-i", tmp_path,
                "-vn",
                "-acodec", "libmp3lame",
                "-ab", "128k",
                "-ar", "44100",
                "-f", "mp3",
                "-content_type", "audio/mpeg",
                "-ice_name", "RadioGaGa",
                "-ice_description", f"Now playing: {track.title}",
                icecast_url,
                # stdout=asyncio.subprocess.DEVNULL,
                # stderr=asyncio.subprocess.DEVNULL,
            )

            await self.current_process.wait()
            print(f"Finished: {track.title}")

        finally:
            # clean up temp file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)


# singleton
broadcast_worker = BroadcastWorker()