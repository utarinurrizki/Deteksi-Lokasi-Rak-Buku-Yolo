import cv2
from flask import Blueprint, Response, current_app, jsonify, render_template, request

from app.repositories.book_repository import BookRepository
from app.repositories.camera_repository import CameraRepository
from app.services.book_service import BookService
from app.services.camera_service import CameraService
from app.services.detection_service import DetectionService
from infrastructure.camera.stream import CameraStream
from infrastructure.yolo.detector import YoloDetector

detection_blueprint = Blueprint("detection", __name__, url_prefix="/detect")


def _build_detection_service() -> DetectionService:
    engine = current_app.config["DB_ENGINE"]
    book_service = BookService(BookRepository(engine))
    camera_service = CameraService(CameraRepository(engine))
    detector = YoloDetector(current_app.config["YOLO_MODEL_PATH"])
    stream = CameraStream()
    return DetectionService(book_service, camera_service, detector, stream)


@detection_blueprint.get("/target")
def detect_target():
    raw_book_id = request.args.get("book_id", "").strip()
    if not raw_book_id.isdigit():
        return jsonify({"error": "book_id harus berupa angka"}), 400

    raw_camera_id = request.args.get("camera_id", "").strip()
    if raw_camera_id and not raw_camera_id.isdigit():
        return jsonify({"error": "camera_id harus berupa angka"}), 400

    camera_id = int(raw_camera_id) if raw_camera_id else None
    result = _build_detection_service().detect_by_book_id(int(raw_book_id), camera_id)
    return jsonify(result)


@detection_blueprint.get("/live")
def live_page():
    raw_book_id = request.args.get("book_id", "").strip()
    if not raw_book_id.isdigit():
        return render_template("book_detail.html", error="book_id harus berupa angka", book=None), 400

    raw_camera_id = request.args.get("camera_id", "").strip()
    if raw_camera_id and not raw_camera_id.isdigit():
        return render_template("book_detail.html", error="camera_id harus berupa angka", book=None), 400

    camera_id = int(raw_camera_id) if raw_camera_id else None
    detection_service = _build_detection_service()
    context = detection_service.resolve_target(int(raw_book_id), camera_id)
    if context["status"] == "error":
        return render_template("book_detail.html", error=context["message"], book=None), 404

    return render_template(
        "detect_live.html",
        book=context["book"],
        camera=context["camera"],
        cameras=context["cameras"],
        target_class=context["target_class"],
    )


@detection_blueprint.get("/video_feed")
def video_feed():
    raw_book_id = request.args.get("book_id", "").strip()
    if not raw_book_id.isdigit():
        return jsonify({"error": "book_id harus berupa angka"}), 400

    raw_camera_id = request.args.get("camera_id", "").strip()
    if raw_camera_id and not raw_camera_id.isdigit():
        return jsonify({"error": "camera_id harus berupa angka"}), 400

    camera_id = int(raw_camera_id) if raw_camera_id else None
    detection_service = _build_detection_service()
    context = detection_service.resolve_target(int(raw_book_id), camera_id)
    if context["status"] == "error":
        return jsonify(context), 404

    def stream_frames():
        capture = detection_service.stream.open_stream(context["camera"]["ip_address"])
        if not capture.isOpened():
            return

        try:
            while True:
                ok, frame = capture.read()
                if not ok:
                    break

                annotated, _, _ = detection_service.annotate_frame(frame, context["target_class"])
                success, encoded = cv2.imencode(".jpg", annotated)
                if not success:
                    continue

                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n" + encoded.tobytes() + b"\r\n"
                )
        finally:
            capture.release()

    return Response(stream_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")
