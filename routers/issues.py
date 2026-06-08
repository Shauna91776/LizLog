from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from schemas.issue import IssueCreate, IssueResponse
from services.issue_service import create_issue, get_issues, get_user_issues
from auth.dependencies import get_current_user

router = APIRouter()


# DB dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# CREATE ISSUE (SECURED)
@router.post("/issues", response_model=IssueResponse)
def create_issue_route(
    issue: IssueCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):

    return create_issue(
        db=db,
        reference_number=issue.reference_number,
        title=issue.title,
        description=issue.description,
        location=issue.location,
        user_id=current_user.id
    )


# GET ALL ISSUES
@router.get("/issues", response_model=list[IssueResponse])
def get_my_issues_route(
    db: Session = Depends(get_db), 
    current_user = Depends(get_current_user)
    ):
    return get_user_issues(db, current_user.id)


# # GET USER ISSUES
# @router.get("/users/{user_id}/issues", response_model=list[IssueResponse])
# def get_user_issues_route(user_id: int, db: Session = Depends(get_db)):
#     return get_user_issues(db, user_id)


# TEST AUTH
@router.get("/protected-test")
def protected_route(current_user=Depends(get_current_user)):
    return {
        "message": "You are logged in",
        "user": current_user.email
    }