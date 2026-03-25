from datetime import datetime
from uuid import UUID
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from infrastructure.db.database import Base
from domain.enums.track_status import TrackStatusEnums


class TrackModel(Base):
    __tablename__ = "tracks"

    id: Mapped[UUID] = mapped_column(
        sa.UUID(as_uuid=True), primary_key=True
    )
    title: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    artist: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    album: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    duration: Mapped[int] = mapped_column(sa.Integer, nullable=False)
    size: Mapped[int] = mapped_column(sa.Integer, nullable=False)
    file_url: Mapped[str] = mapped_column(sa.String(500), nullable=False)
    uploaded_by: Mapped[str] = mapped_column(sa.String(64), nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False
    )
    status: Mapped[str] = mapped_column(
        sa.Enum(TrackStatusEnums), nullable=False
    )
    vote_count: Mapped[int] = mapped_column(
        sa.Integer, nullable=False, default=0
    )
    cover_url: Mapped[str | None] = mapped_column(
        sa.String(500), nullable=True
    )