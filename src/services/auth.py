from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from src.core.config import settings
from src.models.user import User
from src.repositories import user as user_repository
from src.schemas.user import TokenResponse, UserLogin, UserRegister


def register_user(db: Session, payload: UserRegister):
    password = payload.password.encode('utf-8')
    if len(password) > 72:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail='La contraseña no puede superar 72 bytes',
        )

    hashed_password = bcrypt.hashpw(password, bcrypt.gensalt()).decode('utf-8')
    user = user_repository.create(db, payload.email, hashed_password)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        constraint = getattr(getattr(exc.orig, 'diag', None), 'constraint_name', None)
        if constraint == 'uq_users_email':
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail='El correo ya está registrado',
            ) from exc
        raise

    db.refresh(user)
    return user


def login_user(db: Session, payload: UserLogin) -> TokenResponse:
    user = user_repository.get_by_email(db, payload.email)
    password = payload.password.encode('utf-8')

    if (
        user is None
        or len(password) > 72
        or not bcrypt.checkpw(password, user.hashed_password.encode('utf-8'))
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Correo o contraseña incorrectos',
        )

    token = jwt.encode(
        {
            'sub': str(user.id),
            'exp': datetime.now(timezone.utc) + timedelta(minutes=30),
        },
        settings.jwt_secret,
        algorithm='HS256',
    )
    return TokenResponse(access_token=token)


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return user_repository.get_by_id(db, user_id)