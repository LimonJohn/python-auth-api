from uuid import UUID

from ..domain.model import Board, Game
from .model import GameRecord


class GameDataMapper:
    @staticmethod
    def to_record(game: Game) -> GameRecord:
        return GameRecord(
            id=str(game.id),
            board=game.board.grid,
            status=game.status,
            player1_id=game.player1_id,
            player2_id=game.player2_id,
            player1_symbol=game.player1_symbol,
            player2_symbol=game.player2_symbol,
            created_at=game.created_at,
        )

    @staticmethod
    def to_domain(record: GameRecord) -> Game:
        return Game(
            id=UUID(record.id),
            board=Board(record.board),
            status=record.status,
            player1_id=record.player1_id,
            player2_id=record.player2_id,
            player1_symbol=record.player1_symbol,
            player2_symbol=record.player2_symbol,
            created_at=record.created_at,
        )
