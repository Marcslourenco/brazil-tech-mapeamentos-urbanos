"""Deteccao+tracking em video held-out (nunca treino).

Uso: python tools/detectar_video_heldout.py VIDEO.mp4 MODELO.pt SAIDA.csv
Frames a 2 fps em diretorio temporario privado; a saida e so CSV
(sem imagem: LGPD, placas/rostos nao saem do armazenamento privado).
Requer ultralytics no ambiente de treino, nao no CI.
"""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path


def main() -> int:
    video, modelo, saida = sys.argv[1], sys.argv[2], sys.argv[3]
    from ultralytics import YOLO

    model = YOLO(modelo)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            ["ffmpeg", "-v", "error", "-i", video, "-vf", "fps=2",
             f"{tmp}/f_%04d.jpg"],
            check=True,
        )
        frames = sorted(Path(tmp).glob("f_*.jpg"))
        for i, fr in enumerate(frames):
            r = model.track(str(fr), persist=True, conf=0.10, iou=0.45,
                            imgsz=640, tracker="bytetrack.yaml",
                            verbose=False)[0]
            if r.boxes is None or len(r.boxes) == 0:
                continue
            ids = (r.boxes.id.int().tolist() if r.boxes.id is not None
                   else [-1] * len(r.boxes))
            for box, tid in zip(r.boxes, ids, strict=True):
                x1, y1, x2, y2 = [round(v, 1) for v in box.xyxy[0].tolist()]
                rows.append({
                    "t_s": i * 0.5, "frame": i + 1,
                    "classe": model.names[int(box.cls)],
                    "conf": round(float(box.conf), 3), "track_id": tid,
                    "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                })
    with open(saida, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["t_s", "frame", "classe", "conf",
                                          "track_id", "x1", "y1", "x2", "y2"])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} deteccoes conf>=0.10 -> {saida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
