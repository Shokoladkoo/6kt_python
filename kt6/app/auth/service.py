from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User
from app.security import hash_password, verify_password


def get_by_email(db: Session, email: str):
    return db.scalar(select(User).where(User.email == email))


def create_user(db: Session, email: str, password: str) -> User:
    first = db.scalar(select(User.id).limit(1)) is None  # first user becomes admin
    user = User(email=email, hashed_password=hash_password(password),
                role="admin" if first else "user")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate(db: Session, email: str, password: str):
    user = get_by_email(db, email)
    return user if user and verify_password(password, user.hashed_password) else None
