from typing import Any

import cv2


class CameraStream:
    def read_frame(self, source: str) -> Any | None:
        capture = cv2.VideoCapture(source)
        if not capture.isOpened():
            return None

        ok, frame = capture.read()
        capture.release()
        if not ok:
            return None
        return frame

    def open_stream(self, source: str) -> cv2.VideoCapture:
        return cv2.VideoCapture(source)
