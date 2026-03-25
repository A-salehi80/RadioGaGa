from uuid import UUID
from application.commands.vote_commands import ToggleVoteCommand
from application.dtos.vote_dto import VoteDTO
from domain.ports.uow.unit_of_work import UnitOfWork
from domain.entities.vote import Vote
from domain.value_objects.sessionid import SessionId
from domain.exceptions.common_exceptions import (
    TrackNotFoundException,
    TrackNotVotableException,
)


class ToggleVoteUseCase:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def execute(self, cmd: ToggleVoteCommand) -> VoteDTO:
        session_id = SessionId.from_request(cmd.ip, cmd.user_agent, cmd.fingerprint)
        track_id = UUID(cmd.track_id)

        async with self.uow as uow:
            track = await uow.tracks.get_by_id(track_id)
            if not track:
                raise TrackNotFoundException(cmd.track_id)
            if not track.is_votable():
                raise TrackNotVotableException(cmd.track_id)

            existing = await uow.votes.find_by_session_and_track(session_id, track_id)

            if existing:
                await uow.votes.delete(existing)
                track.decrement_votes()
                voted = False
            else:
                vote = Vote.create(session_id, track_id)
                await uow.votes.save(vote)
                track.increment_votes()
                voted = True

            await uow.tracks.save(track)
            await uow.commit()

        return VoteDTO(
            track_id=track_id,
            voted=voted,
            vote_count=track.vote_count,
        )
