from __future__ import annotations

import copy
from datetime import datetime, timezone
from typing import List, Optional, Tuple
from uuid import UUID, uuid4


class Board:
    def __init__(self, grid: List[List[int]]) -> None:
        if len(grid) != 3 or any(len(row) != 3 for row in grid):
            raise ValueError("Board must be 3x3")
        if any(cell not in (0, 1, 2) for row in grid for cell in row):
            raise ValueError("Cell values must be 0 (empty), 1 (X), or 2 (O)")
        self._grid = copy.deepcopy(grid)

    @property
    def grid(self) -> List[List[int]]:
        return copy.deepcopy(self._grid)

    @staticmethod
    def empty() -> Board:
        return Board([[0, 0, 0], [0, 0, 0], [0, 0, 0]])

    def get_winner(self) -> Optional[int]:
        for i in range(3):
            if self._grid[i][0] != 0 and self._grid[i][0] == self._grid[i][1] == self._grid[i][2]:
                return self._grid[i][0]
            if self._grid[0][i] != 0 and self._grid[0][i] == self._grid[1][i] == self._grid[2][i]:
                return self._grid[0][i]
        if self._grid[0][0] != 0 and self._grid[0][0] == self._grid[1][1] == self._grid[2][2]:
            return self._grid[0][0]
        if self._grid[0][2] != 0 and self._grid[0][2] == self._grid[1][1] == self._grid[2][0]:
            return self._grid[0][2]
        return None

    def is_full(self) -> bool:
        return all(cell != 0 for row in self._grid for cell in row)

    def get_empty_cells(self) -> List[Tuple[int, int]]:
        return [(r, c) for r in range(3) for c in range(3) if self._grid[r][c] == 0]

    def place(self, row: int, col: int, player: int) -> Board:
        if not (0 <= row <= 2 and 0 <= col <= 2):
            raise ValueError("Cell out of bounds")
        if self._grid[row][col] != 0:
            raise ValueError(f"Cell ({row}, {col}) is already occupied")
        if player not in (1, 2):
            raise ValueError("Player must be 1 (X) or 2 (O)")
        new_grid = copy.deepcopy(self._grid)
        new_grid[row][col] = player
        return Board(new_grid)


class Game:
    def __init__(
        self,
        id: UUID,
        board: Board,
        status: str,
        player1_id: Optional[str] = None,
        player2_id: Optional[str] = None,
        player1_symbol: str = "X",
        player2_symbol: str = "O",
        created_at: Optional[datetime] = None,
    ) -> None:
        self.id = id
        self.board = board
        self.status = status
        self.player1_id = player1_id
        self.player2_id = player2_id
        self.player1_symbol = player1_symbol
        self.player2_symbol = player2_symbol
        self.created_at = created_at or datetime.now(timezone.utc)

    @staticmethod
    def new(player1_id: str, opponent_type: str = "computer") -> Game:
        if opponent_type == "user":
            return Game(
                id=uuid4(),
                board=Board.empty(),
                status="WAITING_FOR_PLAYERS",
                player1_id=player1_id,
                player1_symbol="X",
                player2_symbol="O",
            )
        return Game(
            id=uuid4(),
            board=Board.empty(),
            status="IN_PROGRESS",
            player1_id=player1_id,
            player1_symbol="X",
            player2_symbol="O",
        )
