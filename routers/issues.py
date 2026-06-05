from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from models import IssueDB
from schemas.issue import IssueCreate, IssueResponse
from services.issue_service import create_issue, get_issues, get_user_issues

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/issues", response_model=IssueResponse)
def create_issue_route(issue: IssueCreate, db: Session = Depends(get_db)):

    return create_issue(
        db,
        issue.reference_number,
        issue.title,
        issue.description,
        issue.location,
        issue.user_id
    )


@router.get("/issues", response_model=list[IssueResponse])
def get_issues_route(db: Session = Depends(get_db)):

    return get_issues(db)


@router.get("/users/{user_id}/issues", response_model=list[IssueResponse])
def get_user_issues_route(user_id: int, db: Session = Depends(get_db)):
    return get_user_issues(db, user_id)