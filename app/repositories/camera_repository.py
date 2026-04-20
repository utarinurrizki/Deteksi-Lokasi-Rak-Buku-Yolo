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

    def get_active_by_rack(self, rack_id: int) -> list[Camera]:
        query = text(
            """
            SELECT id_kamera, nama_kamera, ip_address, id_rak, priority, is_active
            FROM kamera
            WHERE id_rak = :rack_id AND is_active = 1
            ORDER BY priority ASC, id_kamera ASC
            """
        )
        with self.engine.connect() as connection:
            rows = connection.execute(query, {"rack_id": rack_id}).mappings().all()
        return [Camera(**row) for row in rows]

    def get_active_by_id_and_rack(self, camera_id: int, rack_id: int) -> Camera | None:
        query = text(
            """
            SELECT id_kamera, nama_kamera, ip_address, id_rak, priority, is_active
            FROM kamera
            WHERE id_kamera = :camera_id AND id_rak = :rack_id AND is_active = 1
            LIMIT 1
            """
        )
        with self.engine.connect() as connection:
            row = connection.execute(
                query, {"camera_id": camera_id, "rack_id": rack_id}
            ).mappings().first()
        if not row:
            return None
        return Camera(**row)
