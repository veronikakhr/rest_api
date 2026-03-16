from fastapi import FastAPI
from api.endpoints import router as book_router
from api.auth import router as auth_router
from middleware.rate_limiter import RateLimiterMiddleware
import redis.asyncio as aioredis
import os

app = FastAPI(
    title="Library API (MongoDB + Auth Edition)",
    description="API для бібліотеки з авторизацією та rate limiter",
    version="3.0.0"
)

redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
redis_client = aioredis.from_url(redis_url, decode_responses=True)

app.add_middleware(RateLimiterMiddleware, redis_client=redis_client)

app.include_router(auth_router)
app.include_router(book_router, prefix="/books", tags=["books"])

@app.get("/")
async def root():
    return {"message": "Welcome to the Secure MongoDB Library API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)