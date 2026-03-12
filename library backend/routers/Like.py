from fastapi import Body, status , HTTPException,APIRouter
from database import get_db
from sqlalchemy.orm import Session
import schema
import models
from service import recommendationService
from fastapi.params import Depends
from fastapi.security import OAuth2PasswordBearer
from Oauth2 import decode_token
import Oauth2

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

router = APIRouter(
    prefix="/likes",
    tags=["Likes"],
    dependencies=[Depends(Oauth2.get_current_user)]
)


@router.get("/")
def get_all_likse(db : Session = Depends(get_db)):
    return db.query(models.Likes).all()

@router.post("/", response_model=schema.LikeResponse, status_code=status.HTTP_201_CREATED)
def create_like(like : schema.Like, db : Session = Depends(get_db),token: str = Depends(oauth2_scheme)):
    book = db.query(models.Book).filter(models.Book.id == like.book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"Book with id {like.book_id} not found")

    user_details = decode_token(token)
    print(user_details)
    new_like = models.Likes(**like.dict(), user_id=user_details["user_id"])
    db.add(new_like)
    db.commit()
    db.refresh(new_like)
    return new_like


@router.delete("/{like_id}",status_code=status.HTTP_200_OK)
def delete_like(like_id : int , db : Session = Depends(get_db)):
    like = db.query(models.Likes).filter(models.Likes.id == like_id).first()
    if not like:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"Like with id {like_id} not found")
    db.delete(like)
    db.commit()
    return {"message" : "Like deleted successfully"}

@router.get("/userLikes", response_model=list[schema.LikeResponse])
def get_liked_books(db : Session = Depends(get_db),token: str = Depends(oauth2_scheme)):
    user_details = decode_token(token)

    likes = db.query(models.Likes).filter(models.Likes.user_id == user_details["user_id"]).all()
    return likes


@router.get("/{like_id}", response_model=schema.LikeResponse)
def get_like_by_id(like_id : int , db : Session = Depends(get_db)):
    like = db.query(models.Likes).filter(models.Likes.id == like_id).first()
    if not like:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"Like with id {like_id} not found")
    return like