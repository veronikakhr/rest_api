from flask_restful import Resource, reqparse
from flask import request
from db import db
from bson import ObjectId

parser = reqparse.RequestParser()
parser.add_argument('title', type=str, required=True, location='json')
parser.add_argument('author', type=str, required=True, location='json')
parser.add_argument('year', type=int, required=True, location='json')
parser.add_argument('description', type=str, required=False, location='json')
parser.add_argument('status', type=str, default="наявна", location='json')

class BookList(Resource):
    def get(self):
        """
        Get list of books
        ---
        parameters:
          - name: limit
            in: query
            type: integer
            default: 10
          - name: offset
            in: query
            type: integer
            default: 0
        responses:
          200:
            description: Success
        """
        limit = int(request.args.get('limit', 10))
        offset = int(request.args.get('offset', 0))

        books_cursor = db["books"].find().skip(offset).limit(limit)
        books = list(books_cursor)
        
        for b in books:
            b['_id'] = str(b['_id'])
        return books, 200

    def post(self):
        """
        Create a new book
        ---
        parameters:
          - name: body
            in: body
            required: true
            schema:
              properties:
                title: {type: string}
                author: {type: string}
                year: {type: integer}
                description: {type: string}
                status: {type: string}
        responses:
          201:
            description: Created
        """
        args = parser.parse_args()
        result = db["books"].insert_one(args)
        args['_id'] = str(result.inserted_id)
        return args, 201

class BookDetail(Resource):
    def delete(self, book_id):
        """
        Delete book
        ---
        parameters:
          - name: book_id
            in: path
            type: string
            required: true
        responses:
          204:
            description: Deleted
        """
        res = db["books"].delete_one({"_id": ObjectId(book_id)})
        if res.deleted_count > 0:
            return '', 204
        return {"message": "Not found"}, 404