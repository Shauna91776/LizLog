
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException

from old.models import UserDB
from old.auth.security import hash_password, verify_password


def create_user(db: Session, name: str, email: str, password: str):
    existing_user = get_user_by_email(db, email)

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email address is already registered"
        )

    db_user = UserDB(
        name=name,
        email=email,
        password=hash_password(password),
        role="user"
    )

    try:
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email address is already registered"
        )


def get_users(db: Session):
    return db.query(UserDB).all()


def get_user_by_email(db: Session, email: str):
    return db.query(UserDB).filter(UserDB.email == email).first()


def authenticate_user(db, email: str, password: str):
    user = get_user_by_email(db, email)

    if not user:
        return None

    if not verify_password(password, user.password):
        return None

    return user
