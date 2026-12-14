import os

from flask import Flask, jsonify
from flask_jwt_extended import JWTManager

from .datasource.database import init_db
from .di import Container
from .web.auth_route import auth_bp
from .web.route import game_bp, user_bp


def create_app() -> Flask:
    init_db()

    container = Container()

    game_bp.handler = container.handler
    game_bp.authenticator = container.authenticator
    user_bp.handler = container.handler
    user_bp.authenticator = container.authenticator
    auth_bp.handler = container.auth_handler
    auth_bp.authenticator = container.authenticator

    app = Flask(__name__)
    jwt_secret = os.getenv("JWT_SECRET_KEY")
    if not jwt_secret:
        raise RuntimeError("JWT_SECRET_KEY is required")
    app.config["JWT_SECRET_KEY"] = jwt_secret
    JWTManager(app)

    @app.errorhandler(Exception)
    def handle_unexpected_error(e: Exception):
        return jsonify({"error": "Internal server error"}), 500

    app.register_blueprint(game_bp, url_prefix="/game")
    app.register_blueprint(user_bp, url_prefix="/user")
    app.register_blueprint(auth_bp, url_prefix="/auth")
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
