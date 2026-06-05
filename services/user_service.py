from sqlalchemy.orm import Session
from models import UserDB


#creating the request, create the user(this), talking to the database
def create_user(db: Session, name: str, email:str):
    
    db_user = UserDB(
        name=name,
        email=email
    )
    
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


def get_users(db: Session):
    return db.query(UserDB).all()