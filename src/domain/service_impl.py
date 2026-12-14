from __future__ import annotations

from typing import Tuple

from .model import Board
from .service import GameService, InvalidMoveError


class GameServiceImpl(GameService):
    def get_next_move(self, board: Board) -> Tuple[int, int]:
        best_score = float("-inf")
        best_move = None
        for row, col in board.get_empty_cells():
            new_board = board.place(row, col, 2)
            score = self._minimax(new_board, 0, False)
            if score > best_score:
                best_score = score
                best_move = (row, col)
        if best_move is None:
            raise ValueError("No available moves")
        return best_move

    def _minimax(self, board: Board, depth: int, is_maximizing: bool) -> int:
        winner = board.get_winner()
        if winner == 2:
            return 10 - depth
        if winner == 1:
            return depth - 10
        if board.is_full():
            return 0
        if is_maximizing:
            best = float("-inf")
            for row, col in board.get_empty_cells():
                new_board = board.place(row, col, 2)
                score = self._minimax(new_board, depth + 1, False)
                best = max(best, score)
            return best
        else:
            best = float("inf")
            for row, col in board.get_empty_cells():
                new_board = board.place(row, col, 1)
                score = self._minimax(new_board, depth + 1, True)
                best = min(best, score)
            return best

    def validate_move(self, original_board: Board, new_board: Board, player: int = 1) -> None:
        differences = []
        for r in range(3):
            for c in range(3):
                if original_board.grid[r][c] != new_board.grid[r][c]:
                    differences.append((r, c, original_board.grid[r][c], new_board.grid[r][c]))
        if len(differences) != 1:
            raise InvalidMoveError("Exactly one cell must be changed")
        r, c, old_val, new_val = differences[0]
        if old_val != 0:
            raise InvalidMoveError("Cannot change an occupied cell")
        if new_val != player:
            raise InvalidMoveError(f"Player must place {'cross (value 1)' if player == 1 else 'nought (value 2)'}")

    def check_game_over(self, board: Board) -> str:
        winner = board.get_winner()
        if winner == 1:
            return "WIN_1"
        elif winner == 2:
            return "WIN_2"
        elif board.is_full():
            return "DRAW"
        return "IN_PROGRESS"
