from pydantic import BaseModel, Field
from pydantic_mongo import PydanticObjectId
from typing import Optional
from enum import Enum

class BookStatus(str, Enum):
    AVAILABLE = "наявна"
    ISSUED = "видана"

class BookBase(BaseModel):
    title: str
    author: str
    description: Optional[str] = None
    year: int
    status: BookStatus = BookStatus.AVAILABLE

class BookCreate(BookBase):
    pass

class Book(BookBase):
    id: PydanticObjectId = Field(alias="_id") # Mongo використовує _id

    class Config:
        populate_by_name = True