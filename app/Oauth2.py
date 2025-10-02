import jwt
from jwt import PyJWTError
from dotenv import load_dotenv
import os
from datetime import datetime, timedelta
from .import schemas
from fastapi import Depends, status, HTTPException
from fastapi.security import OAuth2PasswordBearer

oauth_password=OAuth2PasswordBearer(tokenUrl='login')

load_dotenv("config.env")

key=os.getenv("SECRET_KEY")
algorithm="HS256"
ACCESS_TOKEN_EXPIRATION=60


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRATION)
    to_encode.update({"exp": expire})
    encoded = jwt.encode(to_encode, key, algorithm=algorithm)

    return encoded

def verify_access_token(token: str, credentials_exception):
    try:
        payload = jwt.decode(token, key, algorithms=[algorithm])
        id: str = payload.get("user_id")

        if id is None:
            raise credentials_exception
        
        token_data=schemas.TokenData(id=id)

    except PyJWTError:
        raise credentials_exception
    
    return token_data
    
def get_current_user(token: str = Depends(oauth_password)):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                                          detail=f"Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})
    
    return verify_access_token(token, credentials_exception)