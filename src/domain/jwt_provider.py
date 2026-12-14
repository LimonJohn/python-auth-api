from __future__ import annotations

from flask_jwt_extended import create_access_token, create_refresh_token, decode_token


class JwtProvider:
    def generate_access_token(self, user_id: str) -> str:
        return create_access_token(identity=user_id)

    def generate_refresh_token(self, user_id: str) -> str:
        return create_refresh_token(identity=user_id)

    def validate_access_token(self, token: str) -> bool:
        try:
            decoded = decode_token(token)
            return decoded.get("type") == "access"
        except Exception:
            return False

    def validate_refresh_token(self, token: str) -> bool:
        try:
            decoded = decode_token(token)
            return decoded.get("type") == "refresh"
        except Exception:
            return False

    def get_uuid_from_token(self, token: str) -> str:
        decoded = decode_token(token)
        return decoded["sub"]
