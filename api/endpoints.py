from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from db import get_db
from schemas.book import Book, BookCreate, BookStatus
from services.book_service import BookService
from typing import List, Optional
from uuid import UUID

router = APIRouter()
service = BookService()

@router.get("/", response_model=List[Book])
async def read_books(
    limit: int = Query(10, ge=1),
    cursor: Optional[UUID] = Query(None, description="ID останньої книги для пагінації"),
    status: Optional[BookStatus] = None,
    db: AsyncSession = Depends(get_db)
):
    return await service.get_books(db, limit, cursor, status)

@router.get("/{book_id}", response_model=Book)
async def read_book(book_id: UUID, db: AsyncSession = Depends(get_db)):
    book = await service.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Книгу не знайдено")
    return book

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=Book)
async def create_book(book: BookCreate, db: AsyncSession = Depends(get_db)):
    return await service.create_book(db, book)

@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: UUID, db: AsyncSession = Depends(get_db)):
    await service.delete_book(db, book_id)