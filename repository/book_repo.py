from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from models.book import BookModel
from uuid import UUID
from typing import List, Optional

class BookRepository:
    async def get_all(
        self, 
        db: AsyncSession, 
        limit: int, 
        cursor: Optional[UUID] = None, 
        status=None
    ) -> List[BookModel]:
        query = select(BookModel).order_by(BookModel.id).limit(limit)
        
        if cursor:
            query = query.where(BookModel.id > cursor)
            
        if status:
            query = query.where(BookModel.status == status)
        
        result = await db.execute(query)
        return result.scalars().all()

    async def get_by_id(self, db: AsyncSession, book_id: UUID) -> Optional[BookModel]:
        query = select(BookModel).where(BookModel.id == book_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    async def add(self, db: AsyncSession, book_data: dict) -> BookModel:
        new_book = BookModel(**book_data)
        db.add(new_book)
        await db.commit()
        await db.refresh(new_book)
        return new_book

    async def delete(self, db: AsyncSession, book_id: UUID) -> bool:
        query = delete(BookModel).where(BookModel.id == book_id)
        result = await db.execute(query)
        await db.commit()
        return result.rowcount > 0