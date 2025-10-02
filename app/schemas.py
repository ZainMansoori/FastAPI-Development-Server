from typing import Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime
from enum import IntEnum

#Here we are using pydantic model to setup data validation
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class CreateUserResponse(BaseModel):
    email: EmailStr
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: EmailStr
    password: str


class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True

class PostCreate(PostBase):
    pass

class PostUpdate(PostBase):
    pass

class PostResponse(PostBase):
    id : int
    created_at: datetime
    owner_id: int
    post_owner: CreateUserResponse

    class Config:
        from_attributes = True

class PostAndVote(BaseModel):
    Post: PostResponse
    post_like: int

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    id: Optional[int] = None

class Choices(IntEnum):
    remove = 0
    add = 1

class Vote(BaseModel):
    post_id: int
    direction: Choices
