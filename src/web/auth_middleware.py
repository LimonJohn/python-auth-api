from __future__ import annotations

from typing import Optional

from flask import request

from ..domain.jwt_provider import JwtProvider


class UserAuthenticator:
    def __init__(self, jwt_provider: JwtProvider) -> None:
        self._jwt_provider = jwt_provider

    def authenticate(self) -> Optional[str]:
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return None
        token = auth_header[len("Bearer "):]
        if not self._jwt_provider.validate_access_token(token):
            return None
        try:
            return self._jwt_provider.get_uuid_from_token(token)
        except Exception:
            return None
