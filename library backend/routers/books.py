from fastapi import Body, status , HTTPException,APIRouter
from database import get_db
from sqlalchemy.orm import Session
import schema
import models
from service import recommendationService
from fastapi.params import Depends
import vectordb
import Oauth2

router = APIRouter(
    prefix="/books",tags=["Books"]
    , dependencies=[Depends(Oauth2.get_current_user)]
)

@router.get("/" , response_model=list[schema.Book])
def get_all_books(db : Session = Depends(get_db)):   
    return db.query(models.Book).all()


@router.get("/{book_id}",response_model=schema.Book)
def get_book_by_id(book_id : int , db : Session = Depends(get_db)):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"Book with id {book_id} not found")
    return book

@router.post("/" , status_code=status.HTTP_201_CREATED)
def create_book(book : schema.BookCreate , db : Session = Depends(get_db)):
    new_book = models.Book(**book.dict())
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    vectordb.push_data([new_book])
    return new_book

@router.put("/{book_id}" , response_model=schema.Book)
def update_book(book_id : int , update_book : schema.BookCreate , db : Session = Depends(get_db)):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()

    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Book with id {book_id} not found"
        )

    for key, value in update_book.dict().items():
        setattr(book, key, value)

    db.commit()
    db.refresh(book)
    vectordb.push_data(book)
    return book

@router.delete("/{book_id}" , status_code=status.HTTP_200_OK)
def delete_book(book_id : int , db : Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail=f"Book with id {book_id} not found")
    db.delete(book)
    db.commit()
    return {"message" : "Book deleted successfully"}

@router.post("/recommendations")
def get_recommendations(request : schema.RecommendationRequest ,db : Session = Depends(get_db)):
    liked_books = db.query(models.Book).filter(models.Book.title.in_(request.book_titles)).all()
    if not liked_books:
        return []
    return recommendationService.get_recommendations(liked_books ,db )

@router.post("/inject-books")
def inject_books(db : Session = Depends(get_db)):
    vectordb.inject_books_to_pinecone(db)
    return {"message" : "Books injected successfully"}

