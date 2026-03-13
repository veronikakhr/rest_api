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
async def test_cursor_pagination(async_client):
    created_books = []
    for i in range(3):
        res = await async_client.post("/books/", json={
            "title": f"Book {i}", "author": "Author", "year": 2000, "status": "наявна"
        })
        created_books.append(res.json())
    
    created_books.sort(key=lambda x: x["id"])

    res1 = await async_client.get("/books/", params={"limit": 1})
    assert len(res1.json()) == 1
    first_id = res1.json()[0]["id"]
    assert first_id == created_books[0]["id"]

    res2 = await async_client.get("/books/", params={"limit": 1, "cursor": first_id})
    assert len(res2.json()) == 1
    assert res2.json()[0]["id"] == created_books[1]["id"]