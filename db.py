import os
from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = os.getenv("MONGO_URL", "mongodb://mongo_admin:password@localhost:27017")

client = AsyncIOMotorClient(MONGO_URL)
db = client["books_db"]  

async def get_db():
    yield db