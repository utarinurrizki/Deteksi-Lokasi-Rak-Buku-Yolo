from dataclasses import asdict

from app.repositories.book_repository import BookRepository


class BookService:
    def __init__(self, repository: BookRepository) -> None:
        self.repository = repository

    def search_books(self, keyword: str) -> list[dict]:
        if not keyword.strip():
            return []
        books = self.repository.search(keyword)
        return [asdict(book) for book in books]

    def get_book(self, book_id: int) -> dict | None:
        book = self.repository.get_by_id(book_id)
        if not book:
            return None
        return asdict(book)

    def get_book_detail(self, book_id: int) -> dict | None:
        return self.get_book(book_id)
