from __future__ import annotations

from typing import Optional
from uuid import UUID, uuid4

from werkzeug.security import check_password_hash, generate_password_hash


class User:
    def __init__(self, id: UUID, login: str, password_hash: str) -> None:
        self.id = id
        self.login = login
        self.password_hash = password_hash

    @staticmethod
    def new(login: str, password: str) -> User:
        return User(
            id=uuid4(),
            login=login,
            password_hash=generate_password_hash(password),
        )

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @staticmethod
    def from_record(id: str, login: str, password_hash: str) -> User:
        return User(id=UUID(id), login=login, password_hash=password_hash)
