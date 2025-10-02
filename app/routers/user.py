from fastapi import status, HTTPException, Depends, APIRouter
from ..import schemas, models, utils, Oauth2
from ..database import get_db 
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

router = APIRouter(
    prefix="/user",
    tags=['Users']
)

#Create new user post request
@router.post("/create", status_code=status.HTTP_201_CREATED, response_model=schemas.CreateUserResponse)
def create_post(user : schemas.UserCreate, db: Session = Depends(get_db)):

    #Hashing password that is stored in models user.password
    hased_password = utils.hashing(user.password)
    user.password=hased_password

    new_user=models.User(**user.dict())

    #This way of using try and except block along with IntegrityError request will check if user exists or not if user already exists it will not give interval server error on frontend

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User with email {user.email} already exists")

#Get user request using ID
@router.get("/{id}", response_model=schemas.CreateUserResponse)
def get_user(id: int, db: Session = Depends(get_db), get_current_user: int = Depends(Oauth2.get_current_user)):
    requested_user=db.query(models.User).filter(models.User.id==id).first()
    if not requested_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"User with {id} doesn't exist")
    
    return requested_user