from sqlalchemy.orm import Session
from models import IssueDB


def create_issue(db: Session, reference_number, title, description, location, user_id):
    db_issue = IssueDB(
        reference_number=reference_number,
        title=title,
        description=description,
        location=location,
        user_id=user_id
    )

    db.add(db_issue)
    db.commit()
    db.refresh(db_issue)
    return db_issue


def get_issues(db: Session):
    return db.query(IssueDB).all()


def get_user_issues(db: Session, user_id: int):
    return db.query(IssueDB).filter(IssueDB.user_id == user_id).all()