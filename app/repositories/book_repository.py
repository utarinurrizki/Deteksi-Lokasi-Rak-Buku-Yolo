from sqlalchemy import text
from sqlalchemy.engine import Engine

from domain.entities.book import Book


class BookRepository:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def search(self, keyword: str) -> list[Book]:
        query = text(
            """
            SELECT id_buku, judul, pengarang, penerbit, id_rak
            FROM buku
            WHERE judul LIKE :keyword OR pengarang LIKE :keyword
            ORDER BY judul ASC
            LIMIT 50
            """
        )
        with self.engine.connect() as connection:
            rows = connection.execute(query, {"keyword": f"%{keyword}%"}).mappings().all()
        return [Book(**row) for row in rows]

    def get_by_id(self, book_id: int) -> Book | None:
        query = text(
            """
            SELECT b.id_buku, b.judul, b.pengarang, b.penerbit, b.id_rak,
                   r.nama_rak, r.posisi AS posisi_rak
            FROM buku b
            LEFT JOIN rak r ON r.id_rak = b.id_rak
            WHERE b.id_buku = :book_id
            LIMIT 1
            """
        )
        with self.engine.connect() as connection:
            row = connection.execute(query, {"book_id": book_id}).mappings().first()

        if not row:
            return None
        return Book(**row)
