#!/usr/bin/env python3
"""Compara v3+F1.2 no original 1080p vs copia 854x480, mesmos instantes.
Amostragem 2 fps ate 290.9 s (corte da queda). Presenca != acuracia.
Saida: CSV privado + JSON agregado (sem frames, sem GPS).
"""
import csv
import json
import time
from collections import Counter, defaultdict
from pathlib import Path

import cv2
from ultralytics import YOLO

BASE = Path("/home/hatch/workspace/brazil-tech-mapeamentos")
V3 = BASE / "f1/arvore_colapsada_v3/runs/arvore_v3_e20_416_b16_m02/weights/best.pt"
F12 = BASE / "avenida_2026-12-24/privado/f12/best.pt"
ORIG = BASE / "avenida_2026-12-24/privado/original/VID_20261224_165010.mp4"
COPY = BASE / "avenida_2026-12-24/privado/video_avenida_whatsapp_854x480.mp4"
OUT = BASE / "avenida_2026-12-24/privado"
CUT = 290.9
STEP_S = 0.5


def trecho(t):
    if t < 45:
        return "0-45_servidao_faixa_esq"
    if t < 185:
        return "45-185_canteiro_central_esq"
    return "185-290.9_faixa_gramada_esq"


def lado(cx):
    return "esquerda" if cx < 1 / 3 else ("centro" if cx < 2 / 3 else "direita")


def run(path, label, models):
    # Mesmo numero de frames (7439) nas duas fontes: amostrar por INDICE
    # (passo 12 ~ 2 fps) pareia exatamente o mesmo frame original x copia.
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    rows, cost = [], Counter()
    frames = 0
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        t = i / fps if fps else 0
        if i % 12 == 0 and t < CUT:
            frames += 1
            h, w = fr.shape[:2]
            for name, m in models.items():
                t0 = time.time()
                r = m.predict(fr, conf=0.10, iou=0.45, imgsz=640, verbose=False)[0]
                cost[name] += time.time() - t0
                if r.boxes is None:
                    continue
                for box in r.boxes:
                    x1, y1, x2, y2 = [float(v) for v in box.xyxy[0].tolist()]
                    rows.append({
                        "fonte": label, "t_s": round(t, 2), "modelo": name,
                        "classe": m.names[int(box.cls)],
                        "conf": round(float(box.conf), 3),
                        "cx_rel": round(((x1 + x2) / 2) / w, 4),
                        "area_rel": round(((x2 - x1) * (y2 - y1)) / (w * h), 5),
                        "lado": lado(((x1 + x2) / 2) / w), "trecho": trecho(t),
                    })
        i += 1
        if t >= CUT:
            break
    cap.release()
    return rows, {"fps_container": fps, "frames_amostrados": frames,
                  "custo_s": {k: round(v, 1) for k, v in cost.items()}}


def agg(rows, frames, dist_m):
    out = {}
    for conf_min in (0.25, 0.10):
        sel = [r for r in rows if r["conf"] >= conf_min]
        by = {}
        for modelo in ("v3", "f12"):
            s = [r for r in sel if r["modelo"] == modelo]
            ts = {r["t_s"] for r in s}
            per_frame = Counter(r["t_s"] for r in s)
            by[modelo] = {
                "deteccoes": len(s),
                "det_por_frame": round(len(s) / frames, 3),
                "frames_com_det": len(ts),
                "pct_frames_presenca": round(100 * len(ts) / frames, 1),
                "det_por_100m": round(len(s) / dist_m * 100, 2),
                "max_simultaneas": max(per_frame.values(), default=0),
                "por_classe": dict(Counter(r["classe"] for r in s).most_common()),
                "por_lado": dict(Counter(r["lado"] for r in s)),
                "por_trecho": dict(Counter(r["trecho"] for r in s)),
                "pequenas_area_rel_lt_0.005": sum(1 for r in s if r["area_rel"] < 0.005),
                "conf_media": round(sum(r["conf"] for r in s) / len(s), 3) if s else None,
            }
            # por trecho: presenca
            pt = {}
            # frames amostrados por indice (passo 12 a ~23,718 fps)
            tempos = [i / 23.718027018379267 for i in range(0, 10000, 12)
                      if i / 23.718027018379267 < CUT]
            for tr in sorted({trecho(t) for t in tempos}):
                fr_tr = sum(1 for t in tempos if trecho(t) == tr)
                s_tr = [r for r in s if r["trecho"] == tr]
                pt[tr] = {"frames": fr_tr, "deteccoes": len(s_tr),
                          "pct_presenca": round(100 * len({r['t_s'] for r in s_tr}) / fr_tr, 1) if fr_tr else None,
                          "max_simultaneas": max(Counter(r['t_s'] for r in s_tr).values(), default=0)}
            by[modelo]["trecho_detalhe"] = pt
        out[f"conf>={conf_min}"] = by
    return out


if __name__ == "__main__":
    models = {"v3": YOLO(str(V3)), "f12": YOLO(str(F12))}
    print("classes v3", models["v3"].names)
    print("classes f12", models["f12"].names)
    dist_m = 2518.9  # GPS 1 Hz na janela util, ver relatorio (dist dentro dos pontos)
    all_rows, meta = [], {}
    for path, label in ((ORIG, "original_1080p"), (COPY, "copia_854x480")):
        rows, m = run(path, label, models)
        all_rows += rows
        meta[label] = {**m, **agg(rows, m["frames_amostrados"], dist_m)}
        print(label, m)
    with open(OUT / "deteccoes_comparacao_1080_vs_854.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        w.writeheader()
        w.writerows(all_rows)
    (OUT / "comparacao_1080_vs_854.json").write_text(
        json.dumps(meta, indent=1, ensure_ascii=False))
    print(json.dumps(meta, indent=1, ensure_ascii=False))
