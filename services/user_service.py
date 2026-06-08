from sqlalchemy.orm import Session
from models import UserDB
from auth.security import hash_password
from auth.security import verify_password
# from services.user_service import get_user_by_email

#creating the request, create the user(this), talking to the database
def create_user(db: Session, name: str, email:str, password:str):
    
    db_user = UserDB(
        name=name,
        email=email,
        password= hash_password(password),
        role = "user"
        
    )
    
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

def get_users(db: Session):
    return db.query(UserDB).all()


def get_user_by_email(db: Session, email:str):
    return db.query(UserDB).filter(UserDB.email==email).first()

def authenticate_user(db, email:str, password:str):
    user= get_user_by_email(db, email)
    
    if not user:
        return None
    
    if not verify_password(password, user.password):
        return None
    
    return user