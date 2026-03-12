from fastapi import FastAPI
import models
from database import engine
from routers import books,User,Like
from pinecone import Pinecone
from fastapi import HTTPException
from fastapi.responses import JSONResponse
from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware

pc = Pinecone(api_key="pcsk_6icLYb_A7p5JigH1xvBQpgMXnN2CNKQGNCC9NX4DEAkUMvQ7v1FzSPR3ain4vrwfCs3gnx")


print(pc.list_indexes().names())
app = FastAPI()
app.include_router(books.router)
app.include_router(User.router)
app.include_router(Like.router)
origins = [
    "http://localhost:3000",  # React / Next frontend
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

models.Base.metadata.create_all(bind = engine)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "detail": exc.detail
        }
    )