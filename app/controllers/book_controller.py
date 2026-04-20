from flask import Blueprint, current_app, render_template, request

from app.repositories.book_repository import BookRepository
from app.services.book_service import BookService

book_blueprint = Blueprint("book", __name__)


def _build_book_service() -> BookService:
    engine = current_app.config["DB_ENGINE"]
    repository = BookRepository(engine)
    return BookService(repository)


@book_blueprint.get("/")
def index():
    keyword = request.args.get("q", "").strip()
    books = []
    if keyword:
        books = _build_book_service().search_books(keyword)

    return render_template("search.html", books=books, keyword=keyword)


@book_blueprint.get("/books/<int:book_id>")
def book_detail(book_id: int):
    book = _build_book_service().get_book_detail(book_id)
    if not book:
        return render_template("book_detail.html", error="Buku tidak ditemukan", book=None)
    return render_template("book_detail.html", error=None, book=book)
