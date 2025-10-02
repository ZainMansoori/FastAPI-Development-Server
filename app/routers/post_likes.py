from fastapi import Response, status, HTTPException, Depends, APIRouter
from .. import database, schemas, models, Oauth2
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/vote",
    tags=["Likes and Votes"]
)

@router.post("/", status_code=status.HTTP_201_CREATED)
def votes(vote: schemas.Vote, db: Session = Depends(database.get_db), get_current_user: int = Depends(Oauth2.get_current_user)):

    post = db.query(models.Post).filter(models.Post.id == vote.post_id).first()
    if post == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post doesn't exists with id {vote.post_id}")
    
    vote_query= db.query(models.PostLikes).filter(models.PostLikes.post_id == vote.post_id, models.PostLikes.user_id==get_current_user.id)

    found_vote= vote_query.first()

    if vote.direction==1:
        if found_vote:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                                detail=f"User {get_current_user.id} has already voted on post {vote.post_id}")
        new_vote = models.PostLikes(post_id=vote.post_id, user_id=get_current_user.id)
        db.add(new_vote)
        db.commit()
        return {"message" : "successfully added a vote"}

    else:
        if found_vote == None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail=f"Vote doesn't exist for post {vote.post_id}")
        vote_query.delete(synchronize_session=False)
        db.commit()
        return {"message" : "successfully deleted a vote"}