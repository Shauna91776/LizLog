from fastapi import FastAPI, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from database import engine, Base, SessionLocal
from models import IssueDB
from sqlalchemy.orm import Session

import models


#handles database being open, do work and close lifecycle
def get_db():
    db= SessionLocal()
    try:
        yield db
    finally:
        db.close()

#create database tables
#creates issues.db (database file)
#shift from python list(temporary) ---> real sql database
Base.metadata.create_all(bind=engine)
app =FastAPI()

#venv\Scripts\Activate.ps1
#python -m uvicorn main:app --reload

@app.get("/")
def home():
    return {"message": "LizLog API is running"}


#craete issue shape
class IssueCreate(BaseModel):
    reference_number : str
    title:str
    description: str
    location : str
    #status field
    status: str = "open"
    created_at: datetime = datetime.now()
    updated_at: Optional[datetime]=None
    user_id : int
    
    
class UserCreate(BaseModel):
    name:str
    email: str
    
    
@app.post("/users")
def create_user(user:UserCreate, db: Session = Depends(get_db)):
    
    db_user= UserDB(
        name=user.name,
        email=user.email
    )
    
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return {"message": "user created",
            "id": db_user.id
            }
    
    
#create temp storage    


#create issue endpoint(post)
#create IssueDb object
#add to database
#save permanently .commit
#reload object .refresh
@app.post("/issues")
def create_issue(issue: IssueCreate, db: Session= Depends(get_db)):
    db_issue=IssueDB(
        reference_number = issue.reference_number,
        title = issue.title,
        description=issue.description,
        location = issue.location,
        user_id=issue.user_id
    )
    
    db.add(db_issue)
    db.commit()
    db.refresh(db_issue)
    # issues.append(issue)
    return {
        "message": "Issue logged successfully",
        "id": db_issue.id
    }
    
#view all issues   
@app.get("/issues")
def get_issues(db: Session = Depends(get_db)):
    issues =db.query(IssueDB).all()
    return {
        "count": len(issues),
        "issues": issues
    }