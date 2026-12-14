from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class GameRecord(Base):
    __tablename__ = "games"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    board: Mapped[list] = mapped_column(JSON)
    status: Mapped[str] = mapped_column(String)
    player1_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    player2_id: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    player1_symbol: Mapped[str] = mapped_column(String)
    player2_symbol: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(
        default=lambda: datetime.now(timezone.utc)
    )


class UserRecord(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    login: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
