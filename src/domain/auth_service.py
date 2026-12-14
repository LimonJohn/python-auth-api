from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class SignUpRequest:
    login: str
    password: str


@dataclass
class JwtRequest:
    login: str
    password: str


@dataclass
class JwtResponse:
    access_token: str
    refresh_token: str
    type: str = "Bearer"


@dataclass
class RefreshJwtRequest:
    refresh_token: str


class AuthService(ABC):
    @abstractmethod
    def register(self, request: SignUpRequest) -> bool:
        ...

    @abstractmethod
    def authorize(self, request: JwtRequest) -> JwtResponse:
        ...

    @abstractmethod
    def refresh_access_token(self, request: RefreshJwtRequest) -> JwtResponse:
        ...

    @abstractmethod
    def refresh_refresh_token(self, request: RefreshJwtRequest) -> JwtResponse:
        ...
