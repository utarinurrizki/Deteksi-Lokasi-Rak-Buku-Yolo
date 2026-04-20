from typing import Any

import cv2

from app.services.book_service import BookService
from app.services.camera_service import CameraService
from infrastructure.camera.stream import CameraStream
from infrastructure.yolo.detector import YoloDetector


class DetectionService:
    def __init__(
        self,
        book_service: BookService,
        camera_service: CameraService,
        detector: YoloDetector,
        stream: CameraStream,
    ) -> None:
        self.book_service = book_service
        self.camera_service = camera_service
        self.detector = detector
        self.stream = stream

    def resolve_target(self, book_id: int) -> dict:
        book = self.book_service.get_book(book_id)
        if not book:
            return {"status": "error", "message": "Buku tidak ditemukan"}

        camera = self.camera_service.get_primary_camera_by_rack(book["id_rak"])
        if not camera:
            return {"status": "error", "message": "Kamera untuk rak tidak ditemukan"}

        target_name = f"rak_{book['id_rak']}"
        return {"status": "ok", "book": book, "camera": camera, "target_class": target_name}

    def annotate_frame(
        self, frame: Any, target_class: str, min_confidence: float = 0.5
    ) -> tuple[Any, list[dict], int]:
        detections = self.detector.detect(frame)
        matched: list[dict] = []

        for item in detections:
            if item["confidence"] < min_confidence:
                continue

            x1, y1, x2, y2 = [int(value) for value in item["bbox_xyxy"]]
            is_target = item["class_name"] == target_class
            color = (0, 200, 0) if is_target else (0, 0, 220)
            label = f"{item['class_name']} ({item['confidence']:.2f})"

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(
                frame,
                label,
                (x1, max(y1 - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                color,
                2,
            )

            if is_target:
                matched.append(item)

        return frame, matched, len(detections)

    def detect_by_book_id(self, book_id: int) -> dict:
        context = self.resolve_target(book_id)
        if context["status"] == "error":
            return context

        frame = self.stream.read_frame(context["camera"]["ip_address"])
        if frame is None:
            return {"status": "error", "message": "Gagal membaca frame kamera"}

        _, matched, total = self.annotate_frame(frame, context["target_class"])

        return {
            "status": "ok",
            "book": context["book"],
            "camera": context["camera"],
            "target_class": context["target_class"],
            "total_detections": total,
            "matched_detections": matched,
        }
