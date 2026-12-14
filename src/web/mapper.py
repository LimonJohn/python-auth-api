from uuid import UUID

from ..domain.model import Board, Game
from ..domain.user import User
from .model import (
    AvailableGamesResponse,
    BoardSchema,
    CreateGameResponse,
    GameHistoryResponse,
    GameRequest,
    GameResponse,
    LeaderboardEntry,
    LeaderboardResponse,
    UserResponse,
)


class GameWebMapper:
    @staticmethod
    def to_response(game: Game) -> GameResponse:
        return GameResponse(
            id=game.id,
            board=BoardSchema(cells=game.board.grid),
            status=game.status,
            player1_id=game.player1_id,
            player2_id=game.player2_id,
            player1_symbol=game.player1_symbol,
            player2_symbol=game.player2_symbol,
            created_at=game.created_at,
        )

    @staticmethod
    def to_domain_board(request: GameRequest) -> Board:
        return Board(request.board.cells)

    @staticmethod
    def to_create_response(id: UUID) -> CreateGameResponse:
        return CreateGameResponse(id=id)

    @staticmethod
    def to_game_list_response(games: list[Game]) -> AvailableGamesResponse:
        return AvailableGamesResponse(
            games=[GameWebMapper.to_response(g) for g in games]
        )

    @staticmethod
    def to_user_response(user: User) -> UserResponse:
        return UserResponse(id=user.id, login=user.login)

    @staticmethod
    def to_game_history_response(games: list[Game]) -> GameHistoryResponse:
        return GameHistoryResponse(
            games=[GameWebMapper.to_response(g) for g in games]
        )

    @staticmethod
    def to_leaderboard_response(entries: list[tuple[str, float]], users: dict[str, User]) -> LeaderboardResponse:
        return LeaderboardResponse(
            entries=[
                LeaderboardEntry(
                    uuid=uuid,
                    login=users[uuid].login if uuid in users else "unknown",
                    win_ratio=ratio,
                )
                for uuid, ratio in entries
            ]
        )
