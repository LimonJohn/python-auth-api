from __future__ import annotations

from typing import Optional
from uuid import UUID

from ..datasource.user_repository import UserRepository
from ..domain.auth_service import AuthService, JwtRequest, RefreshJwtRequest, SignUpRequest
from ..domain.service import UserNotFoundError
from .auth_model import (
    JwtRequestSchema,
    JwtResponseSchema,
    RefreshJwtRequestSchema,
    SignUpRequestSchema,
    SignUpResponse,
    UserResponse,
)


class AuthHandler:
    def __init__(self, auth_service: AuthService, user_repository: UserRepository) -> None:
        self._auth_service = auth_service
        self._user_repo = user_repository

    def sign_up(self, request_data: SignUpRequestSchema) -> SignUpResponse:
        domain_request = SignUpRequest(
            login=request_data.login,
            password=request_data.password,
        )
        success = self._auth_service.register(domain_request)
        return SignUpResponse(success=success)

    def login(self, request_data: JwtRequestSchema) -> JwtResponseSchema:
        domain_request = JwtRequest(
            login=request_data.login,
            password=request_data.password,
        )
        result = self._auth_service.authorize(domain_request)
        return JwtResponseSchema(
            access_token=result.access_token,
            refresh_token=result.refresh_token,
            type=result.type,
        )

    def refresh_access_token(self, request_data: RefreshJwtRequestSchema) -> JwtResponseSchema:
        domain_request = RefreshJwtRequest(refresh_token=request_data.refresh_token)
        result = self._auth_service.refresh_access_token(domain_request)
        return JwtResponseSchema(
            access_token=result.access_token,
            refresh_token=result.refresh_token,
            type=result.type,
        )

    def refresh_refresh_token(self, request_data: RefreshJwtRequestSchema) -> JwtResponseSchema:
        domain_request = RefreshJwtRequest(refresh_token=request_data.refresh_token)
        result = self._auth_service.refresh_refresh_token(domain_request)
        return JwtResponseSchema(
            access_token=result.access_token,
            refresh_token=result.refresh_token,
            type=result.type,
        )

    def get_user(self, user_id: UUID) -> UserResponse:
        user = self._user_repo.get(str(user_id))
        if user is None:
            raise UserNotFoundError(f"User {user_id} not found")
        return UserResponse(id=user.id, login=user.login)
