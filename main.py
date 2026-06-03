from fastapi import FastAPI, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from database import engine, Base, SessionLocal
from models import IssueDB, UserDB
from sqlalchemy.orm import Session


#python -m uvicorn main:app --reload

#check running server
#netstat -ano | findstr :8000
#taskkill /PID 24724 /F``

app =FastAPI()
Base.metadata.create_all(bind=engine)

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
    print("USER ENDPOINT HIT")
    
    db_user= UserDB(
        name=user.name,
        email=user.email
    )
    
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return {"message": "user created successfully",
            "id": db_user.id
            }
    
#filters data per user
@app.get("/users/{user_id}/issues")
def get_user_issues(user_id: int, db: Session =Depends(get_db)):
    
    issues =db.query(IssueDB).filter(IssueDB.user_id == user_id).all()
    
    return {
        "user_id": user_id,
        "issues": [
        {
            "id": i.id,
            "reference_number": i.reference_number,
            "title": i.title,
            "description": i.description,
            "location": i.location,
            "status": i.status,
            "user_id": i.user_id
        }
        for i in issues
    ]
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
        "issues":  [
        {
            "id": i.id,
            "reference_number": i.reference_number,
            "title": i.title,
            "description": i.description,
            "location": i.location,
            "status": i.status,
            "user_id": i.user_id
        }
        for i in issues
    ]
    }