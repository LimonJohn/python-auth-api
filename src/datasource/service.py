from typing import List, Optional, Tuple

from ..domain.model import Board, Game
from ..domain.service import GameNotFoundError, GameOverError, GameService, InvalidMoveError, NotYourTurnError
from .repository import GameRepository


class GameServiceWithRepository(GameService):
    def __init__(self, repository: GameRepository, ai_service: GameService) -> None:
        self._repository = repository
        self._ai = ai_service

    def get_next_move(self, board: Board) -> Tuple[int, int]:
        try:
            return self._ai.get_next_move(board)
        except ValueError as e:
            raise GameOverError(str(e)) from e

    def validate_move(self, original_board: Board, new_board: Board, player: int = 1) -> None:
        self._ai.validate_move(original_board, new_board, player)

    def check_game_over(self, board: Board) -> str:
        return self._ai.check_game_over(board)

    def create_game(self, player_id: str, opponent_type: str) -> Game:
        game = Game.new(player1_id=player_id, opponent_type=opponent_type)
        self._repository.save(game)
        return game

    def join_game(self, game_id: str, player2_id: str) -> Game:
        current = self._repository.get(game_id)
        if current is None:
            raise GameNotFoundError(f"Game {game_id} not found")
        if current.status != "WAITING_FOR_PLAYERS":
            raise InvalidMoveError("Game is not waiting for players")
        if current.player1_id == player2_id:
            raise InvalidMoveError("Cannot join your own game")

        game = Game(
            id=current.id,
            board=current.board,
            status=f"TURN_OF_{current.player1_id}",
            player1_id=current.player1_id,
            player2_id=player2_id,
            player1_symbol=current.player1_symbol,
            player2_symbol=current.player2_symbol,
        )
        self._repository.save(game)
        return game

    def get_available_games(self) -> List[Game]:
        return self._repository.get_all_by_status("WAITING_FOR_PLAYERS")

    def get_user_game_history(self, user_uuid: str) -> List[Game]:
        return self._repository.get_completed_games_by_user(user_uuid)

    def get_leaderboard(self, n: int) -> List[tuple[str, float]]:
        return self._repository.get_leaderboard(n)

    def get_game(self, game_id: str) -> Game:
        game = self._repository.get(game_id)
        if game is None:
            raise GameNotFoundError(f"Game {game_id} not found")
        return game

    def process_move(self, game_id: str, player_id: str, human_board: Board) -> Game:
        current = self._repository.get(game_id)
        if current is None:
            raise GameNotFoundError(f"Game {game_id} not found")

        if current.status in ("DRAW", "PLAYER_WON", "COMPUTER_WON") or current.status.startswith("VICTORY_"):
            raise GameOverError("Game is already over")

        is_pvp = current.player2_id is not None

        if is_pvp:
            expected_turn = f"TURN_OF_{player_id}"
            if current.status != expected_turn:
                raise NotYourTurnError("It is not your turn")
            player_num = 1 if player_id == current.player1_id else 2
        else:
            if current.status != "IN_PROGRESS":
                raise GameOverError("Game is already over")
            if player_id != current.player1_id:
                raise NotYourTurnError("It is not your turn")
            player_num = 1

        self.validate_move(current.board, human_board, player_num)

        result = self.check_game_over(human_board)

        if result == "IN_PROGRESS":
            if is_pvp:
                next_turn_uuid = current.player2_id if player_id == current.player1_id else current.player1_id
                if next_turn_uuid is None:
                    raise GameOverError("No next player")
                final_game = Game(
                    id=current.id,
                    board=human_board,
                    status=f"TURN_OF_{next_turn_uuid}",
                    player1_id=current.player1_id,
                    player2_id=current.player2_id,
                    player1_symbol=current.player1_symbol,
                    player2_symbol=current.player2_symbol,
                )
            else:
                row, col = self.get_next_move(human_board)
                board_after_ai = human_board.place(row, col, 2)
                result = self.check_game_over(board_after_ai)
                status = self._format_status(result, current.player1_id, None)
                final_game = Game(
                    id=current.id,
                    board=board_after_ai,
                    status=status,
                    player1_id=current.player1_id,
                    player2_id=None,
                    player1_symbol=current.player1_symbol,
                    player2_symbol=current.player2_symbol,
                )
        else:
            status = self._format_status(result, current.player1_id, current.player2_id)
            final_game = Game(
                id=current.id,
                board=human_board,
                status=status,
                player1_id=current.player1_id,
                player2_id=current.player2_id,
                player1_symbol=current.player1_symbol,
                player2_symbol=current.player2_symbol,
            )

        self._repository.save(final_game)
        return final_game

    @staticmethod
    def _format_status(result: str, player1_id: str, player2_id: Optional[str]) -> str:
        if result == "WIN_1":
            return f"VICTORY_{player1_id}"
        if result == "WIN_2":
            return f"VICTORY_{player2_id}" if player2_id else "COMPUTER_WON"
        if result == "DRAW":
            return "DRAW"
        return "IN_PROGRESS"
