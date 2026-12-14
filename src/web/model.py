from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, field_validator


class BoardSchema(BaseModel):
    cells: list[list[int]]

    @field_validator("cells")
    @classmethod
    def validate_cells(cls, v: list[list[int]]) -> list[list[int]]:
        if len(v) != 3 or any(len(row) != 3 for row in v):
            raise ValueError("Board must be 3x3")
        if not all(c in (0, 1, 2) for row in v for c in row):
            raise ValueError("Cell values must be 0, 1, or 2")
        return v


class GameRequest(BaseModel):
    id: UUID
    board: BoardSchema


class GameResponse(BaseModel):
    id: UUID
    board: BoardSchema
    status: str
    player1_id: str | None = None
    player2_id: str | None = None
    player1_symbol: str = "X"
    player2_symbol: str = "O"
    created_at: datetime | None = None


class CreateGameResponse(BaseModel):
    id: UUID


class CreateGameRequest(BaseModel):
    opponent: str = "computer"


class AvailableGamesResponse(BaseModel):
    games: list[GameResponse]


class UserResponse(BaseModel):
    id: UUID
    login: str


class GameHistoryResponse(BaseModel):
    games: list[GameResponse]


class LeaderboardEntry(BaseModel):
    uuid: str
    login: str
    win_ratio: float


class LeaderboardResponse(BaseModel):
    entries: list[LeaderboardEntry]
