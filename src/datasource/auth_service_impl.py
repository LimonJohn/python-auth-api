from __future__ import annotations

from ..domain.auth_service import (
    AuthService,
    JwtRequest,
    JwtResponse,
    RefreshJwtRequest,
    SignUpRequest,
)
from ..domain.jwt_provider import JwtProvider
from ..domain.user import User
from .user_repository import UserRepository


class AuthServiceImpl(AuthService):
    def __init__(self, user_repository: UserRepository, jwt_provider: JwtProvider) -> None:
        self._user_repo = user_repository
        self._jwt_provider = jwt_provider

    def register(self, request: SignUpRequest) -> bool:
        existing = self._user_repo.get_by_login(request.login)
        if existing is not None:
            return False
        user = User.new(login=request.login, password=request.password)
        self._user_repo.save(user)
        return True

    def authorize(self, request: JwtRequest) -> JwtResponse:
        user = self._user_repo.get_by_login(request.login)
        if user is None:
            raise ValueError("Invalid login or password")
        if not user.check_password(request.password):
            raise ValueError("Invalid login or password")
        user_id = str(user.id)
        return JwtResponse(
            access_token=self._jwt_provider.generate_access_token(user_id),
            refresh_token=self._jwt_provider.generate_refresh_token(user_id),
        )

    def refresh_access_token(self, request: RefreshJwtRequest) -> JwtResponse:
        if not self._jwt_provider.validate_refresh_token(request.refresh_token):
            raise ValueError("Invalid refresh token")
        user_id = self._jwt_provider.get_uuid_from_token(request.refresh_token)
        return JwtResponse(
            access_token=self._jwt_provider.generate_access_token(user_id),
            refresh_token=request.refresh_token,
        )

    def refresh_refresh_token(self, request: RefreshJwtRequest) -> JwtResponse:
        if not self._jwt_provider.validate_refresh_token(request.refresh_token):
            raise ValueError("Invalid refresh token")
        user_id = self._jwt_provider.get_uuid_from_token(request.refresh_token)
        return JwtResponse(
            access_token=self._jwt_provider.generate_access_token(user_id),
            refresh_token=self._jwt_provider.generate_refresh_token(user_id),
        )
