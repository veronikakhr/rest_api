import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from main import app
from db import Base, get_db

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture
async def async_client():
    engine = create_async_engine(TEST_DATABASE_URL)
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.mark.asyncio
async def test_create_and_get_book(async_client):
    payload = {
        "title": "Тигролови",
        "author": "Іван Багряний",
        "year": 1944,
        "status": "наявна"
    }
    post_res = await async_client.post("/books/", json=payload)
    assert post_res.status_code == 201
    book = post_res.json()
    assert book["title"] == "Тигролови"
    assert book["author"] == "Іван Багряний"

    book_id = book["id"]
    get_res = await async_client.get(f"/books/{book_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == book_id


@pytest.mark.asyncio
async def test_get_books_pagination(async_client):
    for i in range(3):
        await async_client.post("/books/", json={
            "title": f"Книга {i}",
            "author": "Автор",
            "year": 2000 + i,
            "status": "наявна"
        })

    res = await async_client.get("/books/", params={"limit": 2, "offset": 0})
    assert res.status_code == 200
    assert len(res.json()) == 2

    res2 = await async_client.get("/books/", params={"limit": 2, "offset": 2})
    assert res2.status_code == 200
    assert len(res2.json()) == 1


@pytest.mark.asyncio
async def test_get_book_not_found(async_client):
    fake_id = "550e8400-e29b-41d4-a716-446655440000"
    res = await async_client.get(f"/books/{fake_id}")
    assert res.status_code == 404


@pytest.mark.asyncio
async def test_delete_book(async_client):
    post_res = await async_client.post("/books/", json={
        "title": "Книга для видалення",
        "author": "Автор",
        "year": 2020,
        "status": "наявна"
    })
    book_id = post_res.json()["id"]

    del_res = await async_client.delete(f"/books/{book_id}")
    assert del_res.status_code == 204

    get_res = await async_client.get(f"/books/{book_id}")
    assert get_res.status_code == 404


@pytest.mark.asyncio
async def test_delete_book_idempotent(async_client):
    fake_id = "550e8400-e29b-41d4-a716-446655440000"
    res1 = await async_client.delete(f"/books/{fake_id}")
    assert res1.status_code == 204
    res2 = await async_client.delete(f"/books/{fake_id}")
    assert res2.status_code == 204