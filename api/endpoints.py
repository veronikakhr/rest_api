# api/endpoints.py
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.security import OAuth2PasswordBearer
from db import get_db
from schemas.book import Book, BookCreate
from repository.book_repo import BookRepository
from typing import List
from motor.motor_asyncio import AsyncIOMotorDatabase
from services.auth_service import verify_token

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невалідний токен",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = await db["users"].find_one({"username": payload.get("sub")})
    if user is None:
        raise HTTPException(status_code=401, detail="Користувача не знайдено")
    return user

@router.get("/", response_model=List[Book])
async def read_books(
    limit: int = Query(10, ge=1),
    offset: int = Query(0, ge=0),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    repo = BookRepository(db)
    return await repo.get_all(limit, offset)

@router.get("/{book_id}", response_model=Book)
async def read_book(book_id: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    repo = BookRepository(db)
    book = await repo.get_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Книгу не знайдено")
    return book

@router.post("/", response_model=Book, status_code=status.HTTP_201_CREATED)
async def create_book(
    book: BookCreate,
    db: AsyncIOMotorDatabase = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    repo = BookRepository(db)
    return await repo.add(book.model_dump())

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    repo = BookRepository(db)
    if not await repo.delete(book_id):
        raise HTTPException(status_code=404, detail="Книгу не знайдено")