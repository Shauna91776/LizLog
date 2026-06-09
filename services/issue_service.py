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


def get_user_issues(db, user_id: int):
    return db.query(IssueDB).filter(IssueDB.user_id == user_id).all()

def get_issue_by_id(db, issue_id: int):
    return db.query(IssueDB).filter(IssueDB.id == issue_id).first()


#allow for user to not entire information that is not necessary
def update_issue(db, issue_id: int, updates):
    issue = db.query(IssueDB).filter(IssueDB.id == issue_id).first()

    if not issue:
        return None

    if updates.title is not None:
        issue.title = updates.title

    if updates.description is not None:
        issue.description = updates.description

    if updates.location is not None:
        issue.location = updates.location

    if updates.status is not None:
        issue.status = updates.status

    db.commit()
    db.refresh(issue)

    return issue

def delete_issue(db, issue_id: int):
    issue = db.query(IssueDB).filter(IssueDB.id == issue_id).first()

    if not issue:
        return False
    
    db.delete(issue)
    db.commit()

    return True