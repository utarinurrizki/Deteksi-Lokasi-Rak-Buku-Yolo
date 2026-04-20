from typing import Any

from ultralytics import YOLO


class YoloDetector:
    def __init__(self, model_path: str) -> None:
        self.model = YOLO(model_path)

    def detect(self, frame: Any) -> list[dict]:
        results = self.model.predict(frame, verbose=False)
        detections: list[dict] = []

        for result in results:
            names = result.names
            for box in result.boxes:
                class_id = int(box.cls[0].item())
                confidence = float(box.conf[0].item())
                xyxy = [float(value) for value in box.xyxy[0].tolist()]
                detections.append(
                    {
                        "class_id": class_id,
                        "class_name": names.get(class_id, str(class_id)),
                        "confidence": confidence,
                        "bbox_xyxy": xyxy,
                    }
                )
        return detections
