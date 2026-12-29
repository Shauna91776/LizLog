from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from datetime import datetime
from old.database import Base
from sqlalchemy.orm import relationship



#gatabase fro each user
class UserDB(Base):
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    issues = relationship("IssueDB", back_populates= "user")
    password= Column(String)
    role = Column(String, default="user")
    

#database for each issue
class IssueDB(Base):
    __tablename__ = "issues"

    id = Column(Integer, primary_key=True, index=True)
    reference_number = Column(String, index=True)
    title = Column(String)
    description = Column(String)
    location = Column(String)
    status = Column(String, default="open")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    #foreign key means each issue belongs to a user
    user_id = Column(Integer, ForeignKey("users.id"))
    user= relationship("UserDB", back_populates="issues")