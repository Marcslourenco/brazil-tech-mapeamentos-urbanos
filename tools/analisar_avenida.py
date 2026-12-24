#!/usr/bin/env python3
"""Analise videos avenida 24/12: integridade, regimes (queda), deteccao v3+F1.2.
Saida: JSON agregado + CSV deteccoes. Nenhum frame sai do privado (LGPD).
Uso: python analisar_avenida.py VIDEO1 VIDEO2 OUTDIR
"""
import csv, hashlib, json, subprocess, sys, time
from pathlib import Path

V3 = "/home/hatch/workspace/brazil-tech-mapeamentos/f1/arvore_colapsada_v3/runs/arvore_v3_e20_416_b16_m02/weights/best.pt"
F12_DIR = Path("/home/hatch/workspace/brazil-tech-mapeamentos/avenida_2026-12-24/privado/f12")

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_format", "-show_streams",
                        "-of", "json", p], capture_output=True, text=True)
    d = json.loads(r.stdout or "{}")
    boxes = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration", "-of", "csv=p=0", p],
                           capture_output=True, text=True)
    # moov atom scan (top-level boxes)
    atoms = []
    with open(p, "rb") as f:
        size = Path(p).stat().st_size
        off = 0
        while off + 8 <= size and len(atoms) < 30:
            f.seek(off); hdr = f.read(8)
            if len(hdr) < 8: break
            sz = int.from_bytes(hdr[:4], "big"); typ = hdr[4:8].decode("latin1")
            if sz == 1:
                sz = int.from_bytes(f.read(8), "big")
            elif sz == 0:
                sz = size - off
            atoms.append({"type": typ, "offset": off, "size": sz})
            if sz < 8: break
            off += sz
    vs = next((s for s in d.get("streams", []) if s["codec_type"] == "video"), {})
    fmt = d.get("format", {})
    return {"atoms": atoms, "moov": any(a["type"] == "moov" for a in atoms),
            "duration_s": float(fmt.get("duration", 0) or 0),
            "tags": fmt.get("tags", {}), "stream_tags": vs.get("tags", {}),
            "width": vs.get("width"), "height": vs.get("height"),
            "codec": vs.get("codec_name"), "r_frame_rate": vs.get("r_frame_rate"),
            "avg_frame_rate": vs.get("avg_frame_rate"),
            "nb_frames": vs.get("nb_frames"), "bit_rate": fmt.get("bit_rate")}

def frame_diffs(p, fps=2):
    """Mean abs diff between consecutive sampled frames (queda = pico)."""
    import cv2, numpy as np
    cap = cv2.VideoCapture(p)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, round(src_fps / fps))
    prev, out, i = None, [], 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        if i % step == 0:
            g = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (160, 90)).astype("float32")
            if prev is not None:
                out.append((round(i / src_fps, 2), round(float(np.abs(g - prev).mean()), 2),
                            round(float(g.mean()), 1)))
            prev = g
        i += 1
    cap.release()
    return {"frames_decodificados": i, "src_fps": src_fps, "diffs": out}

def detect(p, out_csv, fps=2):
    from ultralytics import YOLO
    import cv2
    models = {"v3": YOLO(V3), "f12": YOLO(str(F12_DIR / "best.pt"))}
    cap = cv2.VideoCapture(p)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30
    step = max(1, round(src_fps / fps))
    rows, i, nframes, cost = [], 0, 0, {"v3": 0.0, "f12": 0.0}
    while True:
        ok, fr = cap.read()
        if not ok: break
        if i % step == 0:
            nframes += 1
            for name, m in models.items():
                t0 = time.time()
                r = m.predict(fr, conf=0.10, iou=0.45, imgsz=640, verbose=False)[0]
                cost[name] += time.time() - t0
                if r.boxes is None: continue
                for box in r.boxes:
                    x1, y1, x2, y2 = [round(v, 1) for v in box.xyxy[0].tolist()]
                    rows.append({"t_s": round(i / src_fps, 2), "modelo": name,
                                 "classe": m.names[int(box.cls)],
                                 "conf": round(float(box.conf), 3),
                                 "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                                 "w_img": fr.shape[1], "h_img": fr.shape[0]})
        i += 1
    cap.release()
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else
                           ["t_s", "modelo", "classe", "conf", "x1", "y1", "x2", "y2", "w_img", "h_img"])
        w.writeheader(); w.writerows(rows)
    return {"frames_amostrados": nframes, "deteccoes": len(rows),
            "custo_s": {k: round(v, 1) for k, v in cost.items()}}

if __name__ == "__main__":
    outdir = Path(sys.argv[-1]); outdir.mkdir(parents=True, exist_ok=True)
    result = {}
    for p in sys.argv[1:-1]:
        name = Path(p).stem
        info = {"arquivo": Path(p).name, "bytes": Path(p).stat().st_size,
                "sha256": sha(p), "probe": probe(p)}
        info["movimento"] = frame_diffs(p)
        diffs = info["movimento"].pop("diffs")
        top = sorted(diffs, key=lambda x: -x[1])[:12]
        info["movimento"]["picos_diff"] = top
        info["movimento"]["diff_mediana"] = sorted(d[1] for d in diffs)[len(diffs)//2] if diffs else None
        info["deteccao"] = detect(p, outdir / f"deteccoes_{name}.csv")
        result[name] = info
        print(name, json.dumps({k: info[k] for k in ("bytes", "probe", "deteccao")})[:600])
    (outdir / "resumo.json").write_text(json.dumps(result, indent=1, ensure_ascii=False))
    print("OK", outdir / "resumo.json")
