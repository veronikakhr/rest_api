from fastapi import FastAPI
from api.endpoints import router as book_router

app = FastAPI(title="Library API (MongoDB Edition)")

app.include_router(book_router, prefix="/books", tags=["books"])

@app.get("/")
async def root():
    return {"message": "Welcome to the MongoDB Library API"}