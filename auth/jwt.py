from datetime import datetime, timedelta
from jose import jwt, JWTError
from fastapi import HTTPException

#create signed token
#expires after 30 minutes
#containing user data(like email or id)

SECRET_KEY = "super-secret-key-change-this"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data:dict):
    to_encode = data.copy()
    
    expire = datetime.utcnow() + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    return jwt.encode(to_encode, SECRET_KEY, algorithm =ALGORITHM)

def decode_access_token(token: str):
    try:
        print("DECODE TOKEN:", token)
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        print("PAYLOAD:", payload)
        return payload
    except Exception as e:
        print("JWT ERROR:", e)
        return None