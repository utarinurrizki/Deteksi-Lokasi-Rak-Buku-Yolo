from dataclasses import asdict

from app.repositories.camera_repository import CameraRepository


class CameraService:
    def __init__(self, repository: CameraRepository) -> None:
        self.repository = repository

    def get_primary_camera_by_rack(self, rack_id: int) -> dict | None:
        camera = self.repository.get_primary_by_rack(rack_id)
        if not camera:
            return None
        return asdict(camera)

    def list_active_cameras_by_rack(self, rack_id: int) -> list[dict]:
        return [asdict(camera) for camera in self.repository.get_active_by_rack(rack_id)]

    def get_active_camera_by_id_and_rack(self, camera_id: int, rack_id: int) -> dict | None:
        camera = self.repository.get_active_by_id_and_rack(camera_id, rack_id)
        if not camera:
            return None
        return asdict(camera)
