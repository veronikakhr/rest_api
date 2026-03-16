import pytest
import httpx

PRISM_URL = "http://prism:4010"


def test_get_books():
    res = httpx.get(f"{PRISM_URL}/books/")
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list)
    assert "_id" in data[0]
    assert "title" in data[0]


def test_get_book_by_id():
    res = httpx.get(f"{PRISM_URL}/books/507f1f77bcf86cd799439011")
    assert res.status_code == 200
    data = res.json()
    assert data["_id"] == "507f1f77bcf86cd799439011"


def test_get_book_not_found():
    res = httpx.get(
        f"{PRISM_URL}/books/000000000000000000000000",
        headers={"Prefer": "code=404"} 
    )
    assert res.status_code == 404


def test_create_book_unauthorized():
    res = httpx.post(
        f"{PRISM_URL}/books/",
        json={"title": "Тест", "author": "Автор", "year": 2024},
        headers={"Prefer": "code=401"}
    )
    assert res.status_code == 401


def test_create_book_authorized():
    res = httpx.post(
        f"{PRISM_URL}/books/",
        json={"title": "Кобзар", "author": "Шевченко", "year": 1840},
        headers={
            "Authorization": "Bearer faketoken",
            "Prefer": "code=201"
        }
    )
    assert res.status_code == 201
    data = res.json()
    assert "_id" in data


def test_register():
    res = httpx.post(f"{PRISM_URL}/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "secret123"
    })
    assert res.status_code == 201


def test_login():
    res = httpx.post(f"{PRISM_URL}/auth/login", data={
        "username": "testuser",
        "password": "secret123"
    })
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert "refresh_token" in data


def test_rate_limit():
    res = httpx.get(
        f"{PRISM_URL}/books/",
        headers={"Prefer": "code=429"}
    )
    assert res.status_code == 429