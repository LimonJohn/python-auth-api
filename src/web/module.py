from typing import List, Optional
from uuid import UUID

from ..datasource.repository import GameRepository
from ..datasource.service import GameServiceWithRepository
from ..datasource.user_repository import UserRepository
from ..domain.model import Game
from ..domain.service import GameNotFoundError
from .mapper import GameWebMapper
from .model import (
    AvailableGamesResponse,
    CreateGameRequest,
    CreateGameResponse,
    GameHistoryResponse,
    GameRequest,
    GameResponse,
    LeaderboardResponse,
    UserResponse,
)


class GameHandler:
    def __init__(
        self,
        service: GameServiceWithRepository,
        repository: GameRepository,
        user_repository: UserRepository,
    ) -> None:
        self._service = service
        self._repository = repository
        self._user_repo = user_repository

    def create_game(self, player1_id: str, opponent: str = "computer") -> CreateGameResponse:
        game = self._service.create_game(player1_id, opponent)
        return GameWebMapper.to_create_response(game.id)

    def handle_move(self, game_id: UUID, player_id: str, request: GameRequest) -> GameResponse:
        new_board = GameWebMapper.to_domain_board(request)
        final_game = self._service.process_move(str(game_id), player_id, new_board)
        return GameWebMapper.to_response(final_game)

    def get_available_games(self) -> AvailableGamesResponse:
        games = self._service.get_available_games()
        return GameWebMapper.to_game_list_response(games)

    def join_game(self, game_id: UUID, player2_id: str) -> GameResponse:
        game = self._service.join_game(str(game_id), player2_id)
        return GameWebMapper.to_response(game)

    def get_game(self, game_id: UUID) -> GameResponse:
        game = self._service.get_game(str(game_id))
        return GameWebMapper.to_response(game)

    def get_user(self, user_id: UUID) -> UserResponse:
        user = self._user_repo.get(str(user_id))
        if user is None:
            raise GameNotFoundError(f"User {user_id} not found")
        return GameWebMapper.to_user_response(user)

    def get_game_history(self, user_id: str) -> GameHistoryResponse:
        games = self._service.get_user_game_history(user_id)
        return GameWebMapper.to_game_history_response(games)

    def get_leaderboard(self, n: int) -> LeaderboardResponse:
        entries = self._service.get_leaderboard(n)
        user_uuids = [uuid for uuid, _ in entries]
        users = {}
        for uuid in user_uuids:
            user = self._user_repo.get(uuid)
            if user is not None:
                users[uuid] = user
        return GameWebMapper.to_leaderboard_response(entries, users)
