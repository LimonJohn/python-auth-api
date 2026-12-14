from typing import Optional

from ..domain.user import User
from .database import SessionFactory
from .model import UserRecord
from .user_mapper import UserDataMapper
from .user_repository import UserRepository


class SqlAlchemyUserRepository(UserRepository):
    def save(self, user: User) -> User:
        record = UserDataMapper.to_record(user)
        with SessionFactory() as session:
            session.add(record)
            session.commit()
        return user

    def get(self, uuid: str) -> Optional[User]:
        with SessionFactory() as session:
            record = session.get(UserRecord, uuid)
            if record is None:
                return None
            return UserDataMapper.to_domain(record)

    def get_by_login(self, login: str) -> Optional[User]:
        with SessionFactory() as session:
            record = session.query(UserRecord).filter_by(login=login).first()
            if record is None:
                return None
            return UserDataMapper.to_domain(record)
