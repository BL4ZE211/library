from pinecone import Pinecone, ServerlessSpec
from langchain_google_genai import ChatGoogleGenerativeAI , GoogleGenerativeAIEmbeddings 
from dotenv import load_dotenv
import schema
import os
from fastapi.params import Depends
from sqlalchemy.orm import Session
from database import get_db
import models

load_dotenv()

pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

index = pc.Index("library")
embeddings = GoogleGenerativeAIEmbeddings(model="gemini-embedding-2-preview")


def push_data(data : list[schema.Book]):
    for each in data:
        embeded_value = embeddings.embed_query(each.description)
        index.upsert(
            vectors=[
                {
                    "id": str(each.id),
                    "values": embeded_value,
                    "metadata": {
                        "title": each.title,
                        "author": each.author,
                        "genre": each.genre,
                        "description": each.description,
                        "price": each.price,
                        "stock": each.stock,
                    },
                }
            ]
        )

def get_recommendation(data : list[schema.BookBase] , top_k = 10 ):
    results = []
    
    for book in data:
        text = f"""
        Title: {book.title}
        Author: {book.author}
        Genre: {book.genre}
        Description: {book.description}
        """
        query_embedding = embeddings.embed_query(text)
        response = index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True
        )
        
        # collect results
        for match in response["matches"]:
            results.append({
                "title": match["metadata"]["title"],
                "score": match["score"],
                "id": match["id"]
            })
    
    return results

def inject_books_to_pinecone(db ):

    books = db.query(models.Book).all()

    vectors = []

    for book in books:

        text = f"""
        Title: {book.title}
        Author: {book.author}
        Genre: {book.genre}
        Description: {book.description}
        """

        embedding = embeddings.embed_query(text)

        vectors.append({
            "id": str(book.id),
            "values": embedding,
            "metadata": {
                "title": book.title,
                "author": book.author,
                "genre": book.genre
            }
        })

    index.upsert(vectors)

    print("Books injected into Pinecone")