from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class VoteDTO:
    track_id: UUID
    voted: bool
    vote_count: int
