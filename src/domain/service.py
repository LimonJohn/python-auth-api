from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Tuple

from .model import Board


class GameError(Exception):
    pass


class InvalidMoveError(GameError):
    pass


class GameOverError(GameError):
    pass


class GameNotFoundError(GameError):
    pass


class NotYourTurnError(GameError):
    pass


class GameFullError(GameError):
    pass


class UserNotFoundError(GameError):
    pass


class GameService(ABC):
    @abstractmethod
    def get_next_move(self, board: Board) -> Tuple[int, int]:
        ...

    @abstractmethod
    def validate_move(self, original_board: Board, new_board: Board, player: int = 1) -> None:
        ...

    @abstractmethod
    def check_game_over(self, board: Board) -> str:
        ...
