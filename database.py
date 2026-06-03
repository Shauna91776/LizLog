# from sqlalchemy import create_engine
# from sqlalchemy.orm import sessionmaker, declarative_base
# from database import Base
# from sqlalchemy import Column, Integer, String, DateTime
# from datetime import datetime

# #CREATE ISSUE TABLE(ral database model)
# class IssueDB(Base):
#     __tablename__ = "issues"

#     id = Column(Integer, primary_key=True, index=True)
#     reference_number = Column(String, index=True)
#     title = Column(String)
#     description = Column(String)
#     location = Column(String)
#     status = Column(String, default="open")
#     created_at = Column(DateTime, default=datetime.utcnow)

# #set up database connection
# DATABASE_URL ="sqlite:///./issues.db"

# engine = create_engine(DATABASE_URL, connect_args= {"check_same_thread": False})

# #session system to talk to database
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# #for tables
# Base = declarative_base()

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./issues.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()