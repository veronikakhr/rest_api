import pytest
from httpx import AsyncClient, ASGITransport
from main import app
from db import get_db
from services.auth_service import hash_password
from motor.motor_asyncio import AsyncIOMotorClient
import os

TEST_MONGO_URL = os.getenv("MONGO_URL", "mongodb://mongo_admin:password@localhost:27017")
TEST_DB_NAME = "test_books_db"


@pytest.fixture
async def async_client():
    client = AsyncIOMotorClient(TEST_MONGO_URL)
    test_db = client[TEST_DB_NAME]

    async def override_get_db():
        yield test_db

    app.dependency_overrides[get_db] = override_get_db

    await test_db["books"].delete_many({})
    await test_db["users"].delete_many({})

    await test_db["users"].insert_one({
        "username": "testuser",
        "email": "test@test.com",
        "hashed_password": hash_password("testpass")
    })

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
    await test_db["books"].delete_many({})
    await test_db["users"].delete_many({})
    client.close()


async def get_token(ac: AsyncClient) -> str:
    res = await ac.post("/auth/login", data={
        "username": "testuser",
        "password": "testpass"
    })
    return res.json()["access_token"]


@pytest.mark.asyncio
async def test_create_and_get_book(async_client):
    token = await get_token(async_client)
    headers = {"Authorization": f"Bearer {token}"}

    post_res = await async_client.post("/books/", json={
        "title": "Тигролови",
        "author": "Іван Багряний",
        "year": 1944,
        "status": "наявна"
    }, headers=headers)
    assert post_res.status_code == 201
    book = post_res.json()
    assert book["title"] == "Тигролови"

    book_id = book["_id"]
    get_res = await async_client.get(f"/books/{book_id}")
    assert get_res.status_code == 200
    assert get_res.json()["_id"] == book_id


@pytest.mark.asyncio
async def test_get_books_pagination(async_client):
    token = await get_token(async_client)
    headers = {"Authorization": f"Bearer {token}"}

    for i in range(3):
        await async_client.post("/books/", json={
            "title": f"Книга {i}",
            "author": "Автор",
            "year": 2000 + i,
            "status": "наявна"
        }, headers=headers)

    res = await async_client.get("/books/", params={"limit": 2, "offset": 0})
    assert res.status_code == 200
    assert len(res.json()) == 2

    res2 = await async_client.get("/books/", params={"limit": 2, "offset": 2})
    assert res2.status_code == 200
    assert len(res2.json()) == 1


@pytest.mark.asyncio
async def test_get_book_not_found(async_client):
    res = await async_client.get("/books/000000000000000000000000")
    assert res.status_code == 404


@pytest.mark.asyncio
async def test_create_book_unauthorized(async_client):
    res = await async_client.post("/books/", json={
        "title": "Без токена",
        "author": "Автор",
        "year": 2020,
        "status": "наявна"
    })
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_delete_book(async_client):
    token = await get_token(async_client)
    headers = {"Authorization": f"Bearer {token}"}

    post_res = await async_client.post("/books/", json={
        "title": "Книга для видалення",
        "author": "Автор",
        "year": 2020,
        "status": "наявна"
    }, headers=headers)
    book_id = post_res.json()["_id"]

    del_res = await async_client.delete(f"/books/{book_id}", headers=headers)
    assert del_res.status_code == 204

    get_res = await async_client.get(f"/books/{book_id}")
    assert get_res.status_code == 404


@pytest.mark.asyncio
async def test_delete_book_not_found(async_client):
    token = await get_token(async_client)
    headers = {"Authorization": f"Bearer {token}"}

    res = await async_client.delete("/books/000000000000000000000000", headers=headers)
    assert res.status_code == 404