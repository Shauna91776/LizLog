from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from old.database import SessionLocal
from old.schemas.auth import LoginRequest
from old.services.user_service import authenticate_user
from old.auth.jwt import create_access_token

router =APIRouter()

def get_db():
    db= SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
@router.post("/login")
def login(data: LoginRequest, db: Session=Depends(get_db)):
    user = authenticate_user(db, data.email, data.password)
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token({
    "sub": user.email,
    "role": user.role
    })
    
    return {
        "access_token": token,
        "token_type": "bearer"
    }
