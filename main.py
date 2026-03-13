from fastapi import FastAPI
from api.endpoints import router as book_router
from db import engine, Base

app = FastAPI()

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

app.include_router(book_router, prefix="/books", tags=["Books"])