from enum import Enum


class TrackStatusEnums(Enum):
    PENDING = "pending"  # not yet in queue
    LIVE = "live"  # in queue
    PLAYING = "playing"  # on air
    PLAYED = "played"
    REJECTED = "rejected"
