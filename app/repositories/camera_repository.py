from sqlalchemy import text
from sqlalchemy.engine import Engine

from domain.entities.camera import Camera


class CameraRepository:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def get_primary_by_rack(self, rack_id: int) -> Camera | None:
        query = text(
            """
            SELECT id_kamera, nama_kamera, ip_address, id_rak, priority, is_active
            FROM kamera
            WHERE id_rak = :rack_id AND is_active = 1
            ORDER BY priority ASC, id_kamera ASC
            LIMIT 1
            """
        )
        with self.engine.connect() as connection:
            row = connection.execute(query, {"rack_id": rack_id}).mappings().first()

        if not row:
            return None
        return Camera(**row)
