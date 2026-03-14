from flask import Flask
from flask_restful import Api
from flasgger import Swagger
from resources.book_resource import BookList, BookDetail

app = Flask(__name__)
api = Api(app)

app.config['SWAGGER'] = {
    'title': 'Library API (Flask RESTful)',
    'uiversion': 3
}
swagger = Swagger(app)

api.add_resource(BookList, '/books')
api.add_resource(BookDetail, '/books/<string:book_id>')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)