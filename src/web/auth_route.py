from flask import Blueprint, jsonify, request
from pydantic import ValidationError

from ..domain.service import UserNotFoundError
from .auth_model import JwtRequestSchema, RefreshJwtRequestSchema, SignUpRequestSchema

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/sign-up", methods=["POST"])
def sign_up():
    handler = auth_bp.handler
    try:
        data = request.get_json(silent=True)
        if data is None:
            return jsonify({"error": "Request body must be JSON"}), 400
        req = SignUpRequestSchema(**data)
        result = handler.sign_up(req)
        if result.success:
            return jsonify(result.model_dump()), 201
        return jsonify({"error": "Login already exists"}), 409
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@auth_bp.route("/login", methods=["POST"])
def login():
    handler = auth_bp.handler
    try:
        data = request.get_json(silent=True)
        if data is None:
            return jsonify({"error": "Request body must be JSON"}), 400
        req = JwtRequestSchema(**data)
        result = handler.login(req)
        return jsonify(result.model_dump()), 200
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 401
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@auth_bp.route("/refresh-access", methods=["POST"])
def refresh_access():
    handler = auth_bp.handler
    try:
        data = request.get_json(silent=True)
        if data is None:
            return jsonify({"error": "Request body must be JSON"}), 400
        req = RefreshJwtRequestSchema(**data)
        result = handler.refresh_access_token(req)
        return jsonify(result.model_dump()), 200
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 401
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@auth_bp.route("/refresh-refresh", methods=["POST"])
def refresh_refresh():
    handler = auth_bp.handler
    try:
        data = request.get_json(silent=True)
        if data is None:
            return jsonify({"error": "Request body must be JSON"}), 400
        req = RefreshJwtRequestSchema(**data)
        result = handler.refresh_refresh_token(req)
        return jsonify(result.model_dump()), 200
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 401
    except Exception:
        return jsonify({"error": "Internal server error"}), 500


@auth_bp.route("/user-info", methods=["GET"])
def user_info():
    handler = auth_bp.handler
    authenticator = auth_bp.authenticator
    try:
        user_id = authenticator.authenticate()
        if user_id is None:
            return jsonify({"error": "Unauthorized"}), 401
        from uuid import UUID
        result = handler.get_user(UUID(user_id))
        return jsonify(result.model_dump()), 200
    except UserNotFoundError as e:
        return jsonify({"error": str(e)}), 404
    except Exception:
        return jsonify({"error": "Internal server error"}), 500
