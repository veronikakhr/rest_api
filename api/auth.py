from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from db import get_db
from motor.motor_asyncio import AsyncIOMotorDatabase
from services.auth_service import hash_password, verify_password, create_tokens, verify_refresh_token
from pydantic import BaseModel, EmailStr

router = APIRouter(prefix="/auth", tags=["auth"])

class UserRegister(BaseModel):
    username: str
    email: EmailStr
    password: str

@router.post("/register", status_code=201)
async def register(user_data: UserRegister, db: AsyncIOMotorDatabase = Depends(get_db)):
    existing_user = await db["users"].find_one({"username": user_data.username})
    if existing_user:
        raise HTTPException(status_code=400, detail="Користувач з таким ім'ям вже існує")
    
    new_user = {
        "username": user_data.username,
        "email": user_data.email,
        "hashed_password": hash_password(user_data.password)
    }
    await db["users"].insert_one(new_user)
    return {"message": "Реєстрація успішна"}

@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncIOMotorDatabase = Depends(get_db)):
    user = await db["users"].find_one({"username": form_data.username})
    
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Невірний логін або пароль"
        )
    
    access_token, refresh_token = create_tokens({"sub": user["username"]})
    return {
        "access_token": access_token, 
        "refresh_token": refresh_token, 
        "token_type": "bearer"
    }

@router.post("/refresh")
async def refresh(refresh_token: str, db: AsyncIOMotorDatabase = Depends(get_db)):
    payload = verify_refresh_token(refresh_token)
    if not payload:
        raise HTTPException(status_code=401, detail="Невалідний або прострочений refresh токен")
    
    user = await db["users"].find_one({"username": payload.get("sub")})
    if not user:
        raise HTTPException(status_code=401, detail="Користувача не знайдено")
    
    new_access, new_refresh = create_tokens({"sub": user["username"]})
    return {
        "access_token": new_access, 
        "refresh_token": new_refresh, 
        "token_type": "bearer"
    }