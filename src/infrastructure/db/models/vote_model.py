from datetime import datetime
from uuid import UUID
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from infrastructure.db.database import Base


class VoteModel(Base):
    __tablename__ = "votes"

    id: Mapped[UUID] = mapped_column(
        sa.UUID(as_uuid=True), primary_key=True
    )
    session_id: Mapped[str] = mapped_column(
        sa.String(64), nullable=False, index=True
    )
    track_id: Mapped[UUID] = mapped_column(
        sa.UUID(as_uuid=True), nullable=False, index=True
    )
    voted_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False
    )

    __table_args__ = (
        sa.UniqueConstraint(
            "session_id",
            "track_id",
            name="uq_vote_session_track"
        ),
    )