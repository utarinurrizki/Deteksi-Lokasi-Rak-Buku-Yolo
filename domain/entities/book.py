from dataclasses import dataclass


@dataclass
class Book:
    id_buku: int
    judul: str
    pengarang: str
    penerbit: str
    id_rak: int
    nama_rak: str | None = None
    posisi_rak: str | None = None
