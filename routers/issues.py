from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from models import IssueDB
from schemas.issue import IssueCreate, IssueResponse

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/issues", response_model=IssueResponse)
def create_issue(issue: IssueCreate, db: Session = Depends(get_db)):

    db_issue = IssueDB(
        reference_number=issue.reference_number,
        title=issue.title,
        description=issue.description,
        location=issue.location,
        user_id=issue.user_id
    )

    db.add(db_issue)
    db.commit()
    db.refresh(db_issue)

    return db_issue


@router.get("/issues", response_model=list[IssueResponse])
def get_issues(db: Session = Depends(get_db)):

    return db.query(IssueDB).all()