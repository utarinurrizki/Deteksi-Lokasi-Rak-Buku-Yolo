import os

from flask import Flask
from dotenv import load_dotenv

from app.controllers.book_controller import book_blueprint
from app.controllers.detection_controller import detection_blueprint
from infrastructure.database.mysql_client import DatabaseConfig, init_engine


def create_app() -> Flask:
    load_dotenv()
    app = Flask(__name__, template_folder="app/templates", static_folder="app/static")

    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret")
    app.config["DB_HOST"] = os.getenv("DB_HOST", "127.0.0.1")
    app.config["DB_PORT"] = int(os.getenv("DB_PORT", "3306"))
    app.config["DB_USER"] = os.getenv("DB_USER", "root")
    app.config["DB_PASSWORD"] = os.getenv("DB_PASSWORD", "")
    app.config["DB_NAME"] = os.getenv("DB_NAME", "perpustakaan")
    app.config["YOLO_MODEL_PATH"] = os.getenv("YOLO_MODEL_PATH", "weights/best.pt")

    db_cfg = DatabaseConfig(
        host=app.config["DB_HOST"],
        port=app.config["DB_PORT"],
        username=app.config["DB_USER"],
        password=app.config["DB_PASSWORD"],
        db_name=app.config["DB_NAME"],
    )
    app.config["DB_ENGINE"] = init_engine(db_cfg)

    app.register_blueprint(book_blueprint)
    app.register_blueprint(detection_blueprint)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


if __name__ == "__main__":
    flask_app = create_app()
    flask_app.run(host="0.0.0.0", port=5000, debug=True)
