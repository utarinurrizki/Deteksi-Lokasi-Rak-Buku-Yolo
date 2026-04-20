from dataclasses import dataclass


@dataclass
class Camera:
    id_kamera: int
    nama_kamera: str
    ip_address: str
    id_rak: int
    priority: int = 1
    is_active: bool = True
