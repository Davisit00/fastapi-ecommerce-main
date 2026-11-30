import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from src.core.config import settings
from src.db.session import get_db
from src.models.user import User
from src.schemas.user import UserRead
from src.services import auth as auth_service

bearer_scheme = HTTPBearer(auto_error=False)


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Credenciales de autenticación inválidas',
        headers={'WWW-Authenticate': 'Bearer'},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if credentials is None:
        raise _unauthorized()

    try:
        claims = jwt.decode(
            credentials.credentials,
            settings.jwt_secret,
            algorithms=['HS256'],
        )
    except jwt.InvalidTokenError:
        raise _unauthorized() from None

    subject = claims.get('sub') if isinstance(claims, dict) else None
    if not isinstance(subject, str):
        raise _unauthorized()

    try:
        user_id = int(subject)
    except ValueError:
        raise _unauthorized() from None

    user = auth_service.get_user_by_id(db, user_id)
    if user is None:
        raise _unauthorized()

    return UserRead.model_validate(user)


def require_admin(
    current_user: UserRead = Depends(get_current_user),
) -> UserRead:
    if current_user.role != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Se requieren permisos de administrador',
        )

    return current_user