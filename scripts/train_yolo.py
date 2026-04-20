from __future__ import annotations

import argparse
from pathlib import Path

from ultralytics import YOLO


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Training model YOLO untuk deteksi rak.")
    parser.add_argument("--data", default="dataset/data.yaml", help="Path file data.yaml")
    parser.add_argument("--model", default="yolov8n.pt", help="Model awal/pretrained")
    parser.add_argument("--epochs", type=int, default=50, help="Jumlah epoch training")
    parser.add_argument("--imgsz", type=int, default=640, help="Ukuran input gambar")
    parser.add_argument("--batch", type=int, default=16, help="Batch size")
    parser.add_argument("--project", default="runs/train", help="Folder output training")
    parser.add_argument("--name", default="rak_detector", help="Nama eksperimen")
    parser.add_argument("--device", default="cpu", help="Device, contoh: cpu, 0, 0,1")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    data_path = Path(args.data)
    if not data_path.exists():
        raise FileNotFoundError(f"File dataset tidak ditemukan: {data_path}")

    model = YOLO(args.model)
    model.train(
        data=str(data_path),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        project=args.project,
        name=args.name,
        device=args.device,
    )

    print("Training selesai. Cek hasil di folder runs/train.")


if __name__ == "__main__":
    main()
