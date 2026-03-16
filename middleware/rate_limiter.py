from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from jose import jwt, JWTError
import os

SECRET_KEY = os.getenv("SECRET_KEY", "fallback_secret")
ALGORITHM = os.getenv("ALGORITHM", "HS256")

AUTHENTICATED_LIMIT = 10
ANONYMOUS_LIMIT = 2
WINDOW_SECONDS = 60


class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, redis_client):
        super().__init__(app)
        self.redis = redis_client

    async def dispatch(self, request: Request, call_next):
        user_key, limit = await self._get_key_and_limit(request)

        current = await self.redis.get(user_key)
        current = int(current) if current else 0

        if current >= limit:
            raise HTTPException(
                status_code=429,
                detail=f"Забагато запитів. Ліміт: {limit} за хвилину."
            )

        pipe = self.redis.pipeline()
        await pipe.incr(user_key)
        await pipe.expire(user_key, WINDOW_SECONDS)
        await pipe.execute()

        return await call_next(request)

    async def _get_key_and_limit(self, request: Request):
        token = None
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

        if token:
            try:
                payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
                username = payload.get("sub")
                if username:
                    return f"rate_limit:user:{username}", AUTHENTICATED_LIMIT
            except JWTError:
                pass

        client_ip = request.client.host
        return f"rate_limit:anon:{client_ip}", ANONYMOUS_LIMIT