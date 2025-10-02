from fastapi import Response, status, HTTPException, Depends, APIRouter
from typing import List, Optional
from ..import schemas, models, Oauth2
from ..database import get_db 
from sqlalchemy.orm import Session
from sqlalchemy import func

router = APIRouter(
    prefix="/post",
    tags=['Posts']
)
 
#Creating get posts reaquest
@router.get("s/", response_model=List[schemas.PostAndVote])
def get_posts(db: Session = Depends(get_db) , get_current_user: int = Depends(Oauth2.get_current_user), limit: int = 10, skip: int = 0, search: Optional[str] = ""):

    post_and_vote=db.query(models.Post, func.count(models.PostLikes.post_id).label("post_like")).join(models.PostLikes, models.PostLikes.post_id == models.Post.id, isouter=True).group_by(models.Post.id).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()


    return post_and_vote


#Creating create post request
#In post request we need to setup data validation, we are using pydantic to do that
@router.post("/create", status_code=status.HTTP_201_CREATED, response_model=schemas.PostResponse)
def create_post(post : schemas.PostCreate, db: Session = Depends(get_db), get_current_user: int = Depends(Oauth2.get_current_user)):
    new_created_post=models.Post(owner_id=get_current_user.id, **post.dict())
    db.add(new_created_post)
    db.commit()
    db.refresh(new_created_post)
    return new_created_post

#Creating get individual/specific post request
@router.get("/{id}", response_model=schemas.PostAndVote) #this id fields represents path parameter, it always return in string so manually we gotta convert it into int depending on usecase if id is str then we can leave it on default
def indvPosts(id: int, db: Session = Depends(get_db) , get_current_user: int = Depends(Oauth2.get_current_user)): 

    requested_post = db.query(models.Post, func.count(models.PostLikes.post_id).label("post_like")).join(models.PostLikes, models.PostLikes.post_id == models.Post.id, isouter=True).group_by(models.Post.id).filter(models.Post.id==id).first()
    if requested_post:
        return requested_post
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"404 Not Found")
    
#Deleting post request
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_posts(id: int, db: Session = Depends(get_db), get_current_user: int = Depends(Oauth2.get_current_user)):
        post_request=db.query(models.Post).filter(models.Post.id==id)

        post= post_request.first()

        if post==None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail=f"404 Not Found, post with {id} doesn't exist")
        
        if post.owner_id != get_current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Not authorized to perform requested action")

        post_request.delete(synchronize_session=False)
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

#Update post request
@router.put("/{id}", status_code=status.HTTP_200_OK, response_model=schemas.PostResponse)
def updated_posts(id: int, post : schemas.PostUpdate, db: Session = Depends(get_db) , get_current_user: int = Depends(Oauth2.get_current_user)):

    post_request=db.query(models.Post).filter(models.Post.id==id)

    update_request=post_request.first()

    if update_request == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"404 Not Found")
    
    if update_request.owner_id != get_current_user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Not authorized to perform requested action")

    post_request.update(post.dict(), synchronize_session=False)
    db.commit()

    return post_request.first()