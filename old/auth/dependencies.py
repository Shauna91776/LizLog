from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session

from old.database import SessionLocal
from old.auth.jwt import decode_access_token
from old.models import UserDB

security = HTTPBearer()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
        
def get_current_user(token=Depends(security), db: Session = Depends(get_db)):
    raw_token = token.credentials
    payload = decode_access_token(raw_token)

    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    email = payload.get("sub")

    if not email:
        raise HTTPException(status_code=401, detail="Missing subject")

    user = db.query(UserDB).filter(UserDB.email == email).first()

    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user

def get_current_user_data(user = Depends(get_current_user)):
    return {
        "id":user.id,
        "email":user.email,
        "role": user.role
    }