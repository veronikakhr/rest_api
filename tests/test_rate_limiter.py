import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException
from middleware.rate_limiter import RateLimiterMiddleware, AUTHENTICATED_LIMIT, ANONYMOUS_LIMIT
from jose import jwt
import os

SECRET_KEY = os.getenv("SECRET_KEY", "fallback_secret")
ALGORITHM = os.getenv("ALGORITHM", "HS256")


def make_token(username: str) -> str:
    return jwt.encode({"sub": username, "type": "access"}, SECRET_KEY, algorithm=ALGORITHM)


def make_request(token: str = None, ip: str = "127.0.0.1"):
    request = MagicMock()
    request.client.host = ip
    if token:
        request.headers = {"Authorization": f"Bearer {token}"}
    else:
        request.headers = {}
    return request


def make_redis(current_count: int):
    redis = AsyncMock()
    redis.get = AsyncMock(return_value=str(current_count))
    pipe = AsyncMock()
    pipe.incr = AsyncMock()
    pipe.expire = AsyncMock()
    pipe.execute = AsyncMock()
    redis.pipeline = MagicMock(return_value=pipe)
    return redis

@pytest.mark.asyncio
async def test_authenticated_under_limit():
    """Авторизований юзер ще не досяг ліміту — статус 200"""
    token = make_token("testuser")
    request = make_request(token=token)
    redis = make_redis(current_count=5)  

    middleware = RateLimiterMiddleware(app=MagicMock(), redis_client=redis)

    call_next = AsyncMock(return_value=MagicMock(status_code=200))
    response = await middleware.dispatch(request, call_next)

    assert response.status_code == 200
    call_next.assert_called_once()


@pytest.mark.asyncio
async def test_authenticated_over_limit():
    """Авторизований юзер досяг ліміту — статус 429"""
    token = make_token("testuser")
    request = make_request(token=token)
    redis = make_redis(current_count=10) 

    middleware = RateLimiterMiddleware(app=MagicMock(), redis_client=redis)

    with pytest.raises(HTTPException) as exc_info:
        await middleware.dispatch(request, AsyncMock())

    assert exc_info.value.status_code == 429

@pytest.mark.asyncio
async def test_anonymous_under_limit():
    """Анонімний юзер ще не досяг ліміту — статус 200"""
    request = make_request(ip="192.168.1.1")
    redis = make_redis(current_count=1) 

    middleware = RateLimiterMiddleware(app=MagicMock(), redis_client=redis)

    call_next = AsyncMock(return_value=MagicMock(status_code=200))
    response = await middleware.dispatch(request, call_next)

    assert response.status_code == 200
    call_next.assert_called_once()


@pytest.mark.asyncio
async def test_anonymous_over_limit():
    """Анонімний юзер досяг ліміту — статус 429"""
    request = make_request(ip="192.168.1.1")
    redis = make_redis(current_count=2)  

    middleware = RateLimiterMiddleware(app=MagicMock(), redis_client=redis)

    with pytest.raises(HTTPException) as exc_info:
        await middleware.dispatch(request, AsyncMock())

    assert exc_info.value.status_code == 429