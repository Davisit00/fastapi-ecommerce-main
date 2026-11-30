from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    Integer,
    String,
    UniqueConstraint,
    func,
)

from src.db.session import Base


class User(Base):
    __tablename__ = 'users'

    __table_args__ = (
        UniqueConstraint('email', name='uq_users_email'),
        CheckConstraint(
            "role IN ('user', 'admin')",
            name='ck_users_role',
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(
        String(50),
        nullable=False,
        default='user',
        server_default='user',
    )
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
