from fastapi import APIRouter, HTTPException, Depends, status, Response
from ..database import get_db
from fastapi.security import OAuth2PasswordRequestForm
from ..import models, utils, Oauth2, schemas
from sqlalchemy.orm import Session

router = APIRouter(
    tags=["Authentication"]
)

@router.post("/login", response_model=schemas.Token)
def user_login(user_creds: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):

    # in OAuth2PasswordRequestForm we don't have email key instead we have username, so we have to check against usernames
    login_req = db.query(models.User).filter(models.User.email == user_creds.username).first()
    if not login_req:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials!")
    
    if not utils.verify(user_creds.password, login_req.password):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid Credentials!")
    
    access_token = Oauth2.create_access_token({"user_id": login_req.id})
    
    return {"access_token": access_token, "token_type": "bearer"}
    