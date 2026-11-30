from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCredentials(BaseModel):
    model_config = ConfigDict(extra='forbid')

    email: EmailStr
    password: str = Field(min_length=8)


class UserRegister(UserCredentials):
    pass


class UserLogin(UserCredentials):
    pass


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: Literal['user', 'admin']
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal['bearer'] = 'bearer'