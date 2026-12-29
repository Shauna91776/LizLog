from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from old.database import SessionLocal
from old.schemas.user import UserCreate, UserResponse
from old.services.user_service import create_user, get_user_by_email
from old.models import UserDB
from old.auth.dependencies import get_current_user
from old.auth.permissions import require_admin

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/users", response_model=UserResponse)
def create_user_route(user: UserCreate, db: Session = Depends(get_db)):
    if get_user_by_email(db, user.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    try:
        return create_user(db, user.name, user.email, user.password)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )


@router.get("/admin/users", response_model=list[UserResponse])
def get_all_users_admin(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    require_admin(user)
    return db.query(UserDB).all()
