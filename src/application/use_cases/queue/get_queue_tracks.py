# application/use_cases/track/get_queue.py
from application.dtos.queue_dto import QueueDTO, QueueEntryDTO
from infrastructure.db.unit_of_work import UnitOfWork
from infrastructure.workers.broadcast_worker import broadcast_worker
from uuid import UUID


class GetQueueUseCase:

    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def execute(self) -> QueueDTO:
        async with self.uow as uow:
            queue = await uow.tracks.get_queue()

        if not queue:
            return QueueDTO(
                now_playing=None,
                up_next=[],
                total_tracks=0,
            )

        current_track_id = broadcast_worker.current_track_id

        entries = [
            QueueEntryDTO(
                position=i + 1,
                track_id=track.id,
                title=track.title,
                artist=track.artist,
                album=track.album,
                duration=track.duration,
                vote_count=vote_count,
                cover_url=track.cover_url,
            )
            for i, (track, vote_count) in enumerate(queue)
        ]

        # split into now playing and up next
        now_playing = None
        up_next = entries

        if current_track_id:
            for entry in entries:
                if str(entry.track_id) == current_track_id:
                    now_playing = entry
                    up_next = [e for e in entries if str(e.track_id) != current_track_id]
                    break

        return QueueDTO(
            now_playing=now_playing,
            up_next=up_next,
            total_tracks=len(entries),
        )