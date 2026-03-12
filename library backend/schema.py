from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

class BookBase(BaseModel):
    title : str
    author : str
    isbn : str
    published_date : datetime
    genre : str
    description : str

class Book(BookBase):
    id : int 
    class Config:
        from_attributes = True

class BookCreate(BookBase):
    pass 


class BaseUser(BaseModel):
    email:EmailStr
    password:str = Field(..., min_length=6,max_length=64)

class CreateUser(BaseUser):
    pass

class Login(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True

class Login(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: int | None = None

class Like(BaseModel):
    book_id : int

class LikeResponse(BaseModel):
    id: int
    book_id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class RecommendationRequest(BaseModel):
    book_titles: list[str]