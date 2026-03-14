import pytest
from httpx import AsyncClient, ASGITransport
from main import app
from db import db
import asyncio

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
async def async_client():
    await db["books"].delete_many({})
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

@pytest.mark.asyncio
async def test_create_and_get_books_mongo(async_client):
    payload = {
        "title": "Mongo Test Book",
        "author": "Ivan Bahrianyi",
        "year": 1944,
        "status": "наявна"
    }
    post_res = await async_client.post("/books/", json=payload)
    assert post_res.status_code == 201
    
    data = post_res.json()
    book_id = data.get("id") or data.get("_id") 
    assert book_id is not None

    get_res = await async_client.get("/books/", params={"limit": 10, "offset": 0})
    assert get_res.status_code == 200
    assert len(get_res.json()) >= 1