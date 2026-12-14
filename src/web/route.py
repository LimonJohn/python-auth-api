from uuid import UUID

from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from ..domain.service import (
    GameError,
    GameFullError,
    GameNotFoundError,
    GameOverError,
    InvalidMoveError,
    NotYourTurnError,
    UserNotFoundError,
)
from .model import CreateGameRequest, GameRequest

game_bp = Blueprint("game", __name__)
user_bp = Blueprint("user", __name__)

_ERROR_STATUS = {
    InvalidMoveError: 400,
    GameOverError: 400,
    NotYourTurnError: 403,
    GameFullError: 400,
    GameNotFoundError: 404,
    UserNotFoundError: 404,
}


@game_bp.errorhandler(GameError)
def handle_game_error(e: GameError):
    status = _ERROR_STATUS.get(type(e), 500)
    return jsonify({"error": str(e)}), status


@game_bp.errorhandler(ValidationError)
def handle_validation_error(e: ValidationError):
    return jsonify({"error": str(e)}), 400


@game_bp.before_request
def require_auth():
    authenticator = game_bp.authenticator
    user_id = authenticator.authenticate()
    if user_id is None:
        return jsonify({"error": "Unauthorized"}), 401
    g.user_id = user_id


@game_bp.route("/", methods=["POST"])
def create_game():
    handler = game_bp.handler
    data = request.get_json(silent=True) or {}
    opponent = data.get("opponent", "computer")
    result = handler.create_game(player1_id=g.user_id, opponent=opponent)
    return jsonify({"id": str(result.id)}), 201


@game_bp.route("/available", methods=["GET"])
def available_games():
    handler = game_bp.handler
    result = handler.get_available_games()
    return jsonify(result.model_dump()), 200


@game_bp.route("/<uuid:game_id>/join", methods=["POST"])
def join_game(game_id: UUID):
    handler = game_bp.handler
    result = handler.join_game(game_id, g.user_id)
    return jsonify(result.model_dump()), 200


@game_bp.route("/<uuid:game_id>", methods=["GET"])
def get_game(game_id: UUID):
    handler = game_bp.handler
    result = handler.get_game(game_id)
    return jsonify(result.model_dump()), 200


@game_bp.route("/<uuid:game_id>", methods=["POST"])
def make_move(game_id: UUID):
    handler = game_bp.handler
    data = request.get_json()
    if data is None:
        return jsonify({"error": "Request body must be JSON"}), 400
    game_req = GameRequest(**data)
    result = handler.handle_move(game_id, g.user_id, game_req)
    return jsonify(result.model_dump()), 200


@game_bp.route("/history", methods=["GET"])
def game_history():
    handler = game_bp.handler
    result = handler.get_game_history(g.user_id)
    return jsonify(result.model_dump()), 200


@game_bp.route("/leaderboard", methods=["GET"])
def leaderboard():
    handler = game_bp.handler
    n_str = request.args.get("n", "10")
    try:
        n = int(n_str)
    except (ValueError, TypeError):
        return jsonify({"error": "Parameter 'n' must be a positive integer"}), 400
    if n < 1:
        return jsonify({"error": "Parameter 'n' must be a positive integer"}), 400
    result = handler.get_leaderboard(n)
    return jsonify(result.model_dump()), 200


@user_bp.before_request
def require_auth_user():
    authenticator = user_bp.authenticator
    user_id = authenticator.authenticate()
    if user_id is None:
        return jsonify({"error": "Unauthorized"}), 401
    g.user_id = user_id


@user_bp.errorhandler(GameError)
def handle_user_error(e: GameError):
    status = _ERROR_STATUS.get(type(e), 500)
    return jsonify({"error": str(e)}), status


@user_bp.errorhandler(ValidationError)
def handle_user_validation_error(e: ValidationError):
    return jsonify({"error": str(e)}), 400


@user_bp.route("/<uuid:user_id>", methods=["GET"])
def get_user(user_id: UUID):
    handler = user_bp.handler
    result = handler.get_user(user_id)
    return jsonify(result.model_dump()), 200
