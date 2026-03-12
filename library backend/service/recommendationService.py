from langchain_google_genai import ChatGoogleGenerativeAI , GoogleGenerativeAIEmbeddings 
from collections import defaultdict
import vectordb
import schema
from database import get_db
from fastapi.params import Depends
from sqlalchemy.orm import Session
import models


def get_recommendations(liked_books: list[schema.Book], db , start=0, end=10 ):

    raw_results = vectordb.get_recommendation(liked_books)

    ranked = rank_books(raw_results)

    # pagination
    ranked = ranked[start:end]

    res = []
    

    for book in ranked:
        book_id = int(book["id"])
        res.append(get_book_by_id(book_id , db))

    return res

def rank_books(results):
    book_scores = defaultdict(lambda: {"score": 0, "title": None})

    for r in results:
        book_id = r["id"]

        book_scores[book_id]["score"] += r["score"]
        book_scores[book_id]["title"] = r["title"]

    ranked = sorted(
        [
            {"id": book_id, "title": data["title"], "score": data["score"]}
            for book_id, data in book_scores.items()
        ],
        key=lambda x: x["score"],
        reverse=True
    )

    return ranked

def get_book_by_id(book_id : int ,db : Session):
    return db.query(models.Book).filter(models.Book.id == book_id).first()