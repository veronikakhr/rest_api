from repository.book_repo import BookRepository
from schemas.book import BookCreate
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional
from models.book import BookModel

class BookService:
    def __init__(self):
        self.repo = BookRepository()

    async def get_books(self, db: AsyncSession, limit: int, cursor: Optional[UUID] = None, status=None):
        return await self.repo.get_all(db, limit, cursor, status)

    async def get_book(self, db: AsyncSession, book_id: UUID) -> Optional[BookModel]:
        return await self.repo.get_by_id(db, book_id)

    async def create_book(self, db: AsyncSession, book_in: BookCreate):
        return await self.repo.add(db, book_in.model_dump())

    async def delete_book(self, db: AsyncSession, book_id: UUID):
        return await self.repo.delete(db, book_id)