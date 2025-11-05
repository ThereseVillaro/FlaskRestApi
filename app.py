from flask import Flask
from flask_restful import Api, Resource, reqparse
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
api = Api(app)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///books.db'
db = SQLAlchemy(app)

class BookModel(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    author = db.Column(db.String(100))
    genre = db.Column(db.String(50))

#Book request parser
book_parser = reqparse.RequestParser()
book_parser.add_argument("title", type=str, required=True, help="Title cannot be blank")
book_parser.add_argument("author", type=str, required=True, help="Author is required")
book_parser.add_argument("genre", type=str)

# Resource for handling multiple books
class Books(Resource):

    def get(self):
        books = BookModel.query.all()
        return [{"id": b.id, "title": b.title, "author": b.author, "genre": b.genre} for b in books], 200
    
    def post(self):
        data = book_parser.parse_args()
        new_book = BookModel(title=data["title"], author=data["author"], genre=data["genre"])
        db.session.add(new_book)
        db.session.commit()
        return {"message": "Book added successfully!"}, 201

class Book(Resource):
   
    def patch(self, id):
        data = book_parser.parse_args()
        book = BookModel.query.get(id)
        if not book:
            return {"message": "Book not found"}, 404
        
        book.title = data["title"]
        book.author = data["author"]
        book.genre = data["genre"]
        db.session.commit()
        return {"message": "Book updated!"}, 200
    
    def delete(self, id):
        book = BookModel.query.get(id)
        if not book:
            return {"message": "Book not found"}, 404
        db.session.delete(book)
        db.session.commit()
        return {"message": "Book deleted!"}, 200

api.add_resource(Books, "/books")
api.add_resource(Book, "/books/<int:id>")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
