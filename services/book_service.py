from repository.book_repo import BookRepository
from schemas.book import BookCreate
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional

class BookService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.repo = BookRepository(db)

    async def get_books(self, limit: int, offset: int, status: Optional[str] = None):
        return await self.repo.get_all(limit, offset, status)

    async def get_book(self, book_id: str):
        return await self.repo.get_by_id(book_id)

    async def create_book(self, book_in: BookCreate):
        return await self.repo.add(book_in.model_dump())

    async def delete_book(self, book_id: str):
        return await self.repo.delete(book_id)