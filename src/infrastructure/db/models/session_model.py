from datetime import datetime
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column
from infrastructure.db.database import Base


class SessionModel(Base):
    __tablename__ = "sessions"

    id: Mapped[str] = mapped_column(
        sa.String(64), primary_key=True
    )
    ip: Mapped[str] = mapped_column(sa.String(45), nullable=False)
    user_agent: Mapped[str] = mapped_column(sa.String(512), nullable=False)
    fingerprint: Mapped[str] = mapped_column(
        sa.String(255), nullable=False, default=""
    )
    country_code: Mapped[str] = mapped_column(
        sa.String(2), nullable=False, default="XX"
    )
    first_seen_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False
    )
    last_seen_at: Mapped[datetime] = mapped_column(
        sa.DateTime(timezone=True), nullable=False
    )
    upload_count: Mapped[int] = mapped_column(
        sa.Integer, nullable=False, default=0
    )
    vote_count: Mapped[int] = mapped_column(
        sa.Integer, nullable=False, default=0
    )