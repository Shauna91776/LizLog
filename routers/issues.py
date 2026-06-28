from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import SessionLocal
from schemas.issue import IssueCreate, IssueResponse, IssueUpdate
from services.issue_service import (
    create_issue,
    get_issues,
    get_user_issues,
    get_issue_by_id,
    update_issue,
    delete_issue,
)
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


# GET all ISSUES
@router.get("/issues", response_model=list[IssueResponse])
def get_issues_route(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    if current_user.role == "admin":
        return get_issues(db)
    
    return get_user_issues(db, current_user.id)

#GET MY ISSUES
@router.get("/my-issues", response_model=list[IssueResponse])
def get_my_issues_route(
    db: Session = Depends(get_db), 
    current_user = Depends(get_current_user)
    ):
    return get_user_issues(db, current_user.id)

#GET A SPECIFIC USERS ISSUES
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

@router.get("/issues/{issue_id}", response_model=IssueResponse)
def get_issue_route(
    issue_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    issue = get_issue_by_id(db, issue_id)

    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    if current_user.role != "admin" and issue.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed")

    return issue

#allows issues to to be updated
@router.put("/issues/{issue_id}", response_model=IssueResponse)
def update_issue_route(
    issue_id: int,
    updates: IssueUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    issue = get_issue_by_id(db, issue_id)

    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    
    if current_user.role != "admin" and issue.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed")

    return update_issue(db, issue_id, updates)

@router.delete("/issues/{issue_id}")
def delete_issue_route(
    issue_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    issue = get_issue_by_id(db, issue_id)

    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    if current_user.role != "admin" and issue.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed")

    delete_issue(db, issue_id)

    return {"message": "Issue deleted successfully"}