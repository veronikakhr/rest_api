import pytest
from app.app import app as flask_app
from db import db
from bson import ObjectId


@pytest.fixture
def client():
    flask_app.config['TESTING'] = True
    with flask_app.test_client() as client:
        db["books"].delete_many({})
        yield client


def test_create_book_flask(client):
    payload = {
        "title": "Flask Test Book",
        "author": "Veronika",
        "year": 2026,
        "description": "Tested on Flask-RESTful",
        "status": "наявна"
    }
    response = client.post('/books', json=payload)
    assert response.status_code == 201
    data = response.get_json()
    assert data['title'] == "Flask Test Book"
    assert '_id' in data


def test_get_books_pagination_flask(client):
    db["books"].insert_many([
        {"title": "Book 1", "author": "A1", "year": 2000},
        {"title": "Book 2", "author": "A2", "year": 2001}
    ])

    response = client.get('/books?limit=1&offset=0')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]['title'] == "Book 1"


def test_delete_book_flask(client):
    res = db["books"].insert_one({"title": "To Delete", "author": "A", "year": 2000})
    book_id = str(res.inserted_id)

    response = client.delete(f'/books/{book_id}')
    assert response.status_code == 204

    assert db["books"].count_documents({"_id": ObjectId(book_id)}) == 0