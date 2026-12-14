from ..datasource.auth_service_impl import AuthServiceImpl
from ..datasource.repository_impl import SqlAlchemyGameRepository
from ..datasource.service import GameServiceWithRepository
from ..datasource.user_repository_impl import SqlAlchemyUserRepository
from ..domain.jwt_provider import JwtProvider
from ..domain.service_impl import GameServiceImpl
from ..web.auth_middleware import UserAuthenticator
from ..web.auth_module import AuthHandler
from ..web.module import GameHandler


class Container:
    @property
    def jwt_provider(self) -> JwtProvider:
        return JwtProvider()

    @property
    def repository(self) -> SqlAlchemyGameRepository:
        return SqlAlchemyGameRepository()

    @property
    def ai_service(self) -> GameServiceImpl:
        return GameServiceImpl()

    @property
    def service(self) -> GameServiceWithRepository:
        return GameServiceWithRepository(self.repository, self.ai_service)

    @property
    def user_repository(self) -> SqlAlchemyUserRepository:
        return SqlAlchemyUserRepository()

    @property
    def handler(self) -> GameHandler:
        return GameHandler(self.service, self.repository, self.user_repository)

    @property
    def auth_service(self) -> AuthServiceImpl:
        return AuthServiceImpl(self.user_repository, self.jwt_provider)

    @property
    def auth_handler(self) -> AuthHandler:
        return AuthHandler(self.auth_service, self.user_repository)

    @property
    def authenticator(self) -> UserAuthenticator:
        return UserAuthenticator(self.jwt_provider)
