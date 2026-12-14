from abc import ABC, abstractmethod
from typing import Optional

from ..domain.user import User


class UserRepository(ABC):
    @abstractmethod
    def save(self, user: User) -> User:
        ...

    @abstractmethod
    def get(self, uuid: str) -> Optional[User]:
        ...

    @abstractmethod
    def get_by_login(self, login: str) -> Optional[User]:
        ...
