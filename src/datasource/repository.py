from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from ..domain.model import Game


class GameRepository(ABC):
    @abstractmethod
    def save(self, game: Game) -> Game:
        ...

    @abstractmethod
    def get(self, uuid: str) -> Optional[Game]:
        ...

    @abstractmethod
    def get_all_by_status(self, status: str) -> List[Game]:
        ...

    @abstractmethod
    def get_completed_games_by_user(self, user_uuid: str) -> List[Game]:
        ...

    @abstractmethod
    def get_leaderboard(self, n: int) -> List[Tuple[str, float]]:
        ...
