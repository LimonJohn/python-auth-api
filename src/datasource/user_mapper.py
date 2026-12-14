from uuid import UUID

from ..domain.user import User
from .model import UserRecord


class UserDataMapper:
    @staticmethod
    def to_record(user: User) -> UserRecord:
        return UserRecord(
            id=str(user.id),
            login=user.login,
            password_hash=user.password_hash,
        )

    @staticmethod
    def to_domain(record: UserRecord) -> User:
        return User(
            id=UUID(record.id),
            login=record.login,
            password_hash=record.password_hash,
        )
