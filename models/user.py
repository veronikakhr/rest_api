from pydantic import BaseModel, EmailStr
from typing import Optional
from pydantic_mongo import PydanticObjectId

class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserInDB(UserBase):
    id: Optional[PydanticObjectId] = None
    hashed_password: str

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str