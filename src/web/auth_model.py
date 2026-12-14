from uuid import UUID

from pydantic import BaseModel


class SignUpRequestSchema(BaseModel):
    login: str
    password: str


class SignUpResponse(BaseModel):
    success: bool


class JwtRequestSchema(BaseModel):
    login: str
    password: str


class JwtResponseSchema(BaseModel):
    access_token: str
    refresh_token: str
    type: str = "Bearer"


class RefreshJwtRequestSchema(BaseModel):
    refresh_token: str


class UserResponse(BaseModel):
    id: UUID
    login: str
