from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from schemas.user import UserCreate, UserResponse
from services.user_service import create_user, get_users


router = APIRouter()


# DB dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
@router.post("/users", response_model=UserResponse)
def create_user_route(user: UserCreate, db: Session = Depends(get_db)):
    print("PASSWORD RECEIVED:", user.password)
    print("PASSWORD LENGTH:", len(user.password))
    
    return create_user(db, user.name, user.email, user.password)
        
@router.get("/users", response_model=list[UserResponse])
def get_users_route(db: Session = Depends(get_db)):
    return get_users(db)

# @router.get("/users/{user_id}/issues")
# def get_user_issues(user_id: int, db: Session = Depends(get_db)):

#     issues = db.query(IssueDB).filter(IssueDB.user_id == user_id).all()

#     return {
#         "user_id": user_id,
#         "issues": issues
#     }



