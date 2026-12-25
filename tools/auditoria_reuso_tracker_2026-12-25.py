#!/usr/bin/env python3
"""Auditoria de reuso 25/12/2026: tracker nativo Ultralytics + ObjectCounter.

Mesmo material ja analisado, sem treino, sem publicar frames (LGPD):
fotos held-out Luiz Zanola (22 unicas da via), frames 2 fps do video
Luiz Zanola (descida/subida) e avenida original 1080p (passo 12, ate
290,9 s). Modelo v3 diagnostico (arvore idx14), conf>=0,10, iou=0,45,
imgsz=640 -- mesmos parametros das rodadas anteriores.

Comparacao: predict (NMS padrao) x track nativo
(ultralytics-tracker.yaml, padrao da 8.4.250) x bytetrack.yaml.
Previsao falsificavel: se a subcontagem em grupo (n.75/n.40, 4 arvores
-> 1-2) era supressao por NMS, o tracker nativo devolve mais caixas
simultaneas nas janelas de grupo. Janelas de grupo sao estimativa de
posicao (HIPOTESE, fachada nao lida em 1024x576), como em
fps_grupos_10fps_v3.py. IDF1/ID-switch NAO computaveis sem identidade
ground-truth por arvore.

ObjectCounter: duas linhas verticais (esq/dir), varredura de posicao,
contagem de cruzamentos por passada Luiz Zanola, comparada aos tracks
manuais descida 17 / subida 13. Ressalvas: canteiro_central pode nao
cruzar; oclusao no cruzamento perde; troca de ID cruza duas vezes.

Uso:
  PYTHONPATH=<ultralytics 8.4.250> f1/.venv-sam/bin/python \
    tools/auditoria_reuso_tracker_2026-12-25.py [--secoes fotos,luiz,avenida,contador]
Saida: JSON agregado em stdout (sem frames, sem GPS).
"""
from __future__ import annotations

import argparse
import collections
import glob
import hashlib
import json
import os
import time

ROOT = os.path.expanduser("~/workspace/brazil-tech-mapeamentos")
V3 = (f"{ROOT}/f1/arvore_colapsada_v3/runs/"
      "arvore_v3_e20_416_b16_m02/weights/best.pt")
FRAMES_LUIZ = f"{ROOT}/video_luiz_zanola_2026-12-24/privado/frames"
AVENIDA = f"{ROOT}/avenida_2026-12-24/privado/original/VID_20261224_165010.mp4"
CONF, IOU, IMGSZ = 0.10, 0.45, 640
TRACKERS = {"nativo": "ultralytics-tracker.yaml",
            "nativo_calibrado": os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                             "ultralytics_tracker_calibrado.yaml"),
            "bytetrack": "bytetrack.yaml"}
# janelas de grupo estimadas: (passada, t0, t1, metade) -- HIPOTESE posicao
GRUPOS = [("n75", "descida", 13.2, 17.2, "esq"), ("n40", "descida", 6.1, 10.1, "dir"),
          ("n75", "subida", 80.2, 84.2, "dir"), ("n40", "subida", 86.7, 90.7, "esq")]


def caixas(result):
    """[(conf, cx_rel, track_id|None)] da classe arvore."""
    out = []
    if result.boxes is None or len(result.boxes) == 0:
        return out
    w = result.orig_shape[1]
    ids = result.boxes.id
    for i, b in enumerate(result.boxes):
        x1, _, x2, _ = [float(v) for v in b.xyxy[0].tolist()]
        out.append((float(b.conf), ((x1 + x2) / 2) / w,
                    int(ids[i]) if ids is not None else None))
    return out


def resumo_seq(seq):
    """seq: [(t, [(conf,cx,id)])] -> agregados >=0,25 e >=0,10."""
    out = {}
    for lim in (0.25, 0.10):
        sel = [(t, [c for c in cs if c[0] >= lim]) for t, cs in seq]
        por_frame = [len(cs) for _, cs in sel]
        ids = collections.Counter(c[2] for _, cs in sel for c in cs
                                  if c[2] is not None)
        out[f"conf>={lim}"] = {
            "deteccoes": sum(por_frame),
            "frames": len(sel),
            "frames_com_det": sum(1 for n in por_frame if n),
            "max_simultaneas": max(por_frame, default=0),
            "max_simult_esq": max((sum(1 for c in cs if c[1] < 0.5)
                                   for _, cs in sel), default=0),
            "max_simult_dir": max((sum(1 for c in cs if c[1] >= 0.5)
                                   for _, cs in sel), default=0),
            "ids_unicos": len(ids),
            "ids_ge2_obs": sum(1 for v in ids.values() if v >= 2),
        }
    return out


def rodar_sequencia(modelo, frames, modo):
    """frames: [(t, imagem)]; modo: predict|nativo|bytetrack."""
    seq = []
    for t, img in frames:
        if modo == "predict":
            r = modelo.predict(img, conf=CONF, iou=IOU, imgsz=IMGSZ,
                               verbose=False)[0]
        else:
            r = modelo.track(img, persist=True, tracker=TRACKERS[modo],
                             conf=CONF, iou=IOU, imgsz=IMGSZ,
                             verbose=False)[0]
        seq.append((t, caixas(r)))
    return seq


def fotos_heldout():
    paths = sorted(glob.glob(f"{ROOT}/heldout_luiz_zanola_2026-12-24/"
                             "lado_*/*/*.jpg"))
    vias, vistos = [], set()
    for p in paths:
        if "mario_meira" in os.path.basename(p):
            continue  # ledger de area, nao via
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        if h in vistos:
            continue  # amoreira close == contexto (mesmo SHA)
        vistos.add(h)
        vias.append(p)
    return vias


def secao_fotos(YOLO):
    out = {}
    fotos = fotos_heldout()
    for modo in ("predict", "nativo", "nativo_calibrado"):
        modelo = YOLO(V3)
        por_foto = {}
        for p in fotos:
            seq = rodar_sequencia(modelo, [(0.0, p)], modo)
            nome = os.path.basename(p)
            por_foto[nome] = {
                "ge025": sum(1 for c in seq[0][1] if c[0] >= 0.25),
                "ge010": len(seq[0][1]),
            }
            # reset de tracker entre fotos: foto isolada nao e sequencia
            if hasattr(modelo, "predictor") and modelo.predictor is not None:
                modelo.predictor.trackers = []
        grupo = {k: v for k, v in por_foto.items()
                 if "quatro_arvores" in k}
        out[modo] = {
            "n_fotos_unicas_via": len(fotos),
            "total_ge025": sum(v["ge025"] for v in por_foto.values()),
            "total_ge010": sum(v["ge010"] for v in por_foto.values()),
            "grupo_4_arvores": grupo,
            "duplicatas_conhecidas": {
                k: por_foto[k] for k in por_foto
                if "palmeira" in k or "mamoeiro" in k},
        }
    return out


def frames_luiz(passada):
    import cv2
    paths = sorted(glob.glob(f"{FRAMES_LUIZ}/f_*.jpg"))
    out = []
    for i, p in enumerate(paths, 1):
        t = (i - 1) / 2.0
        if passada == "descida" and t > 42.0:
            continue
        if passada == "subida" and t <= 58.0:
            continue
        out.append((t, cv2.imread(p)))
    return out


def secao_luiz(YOLO):
    out = {}
    for passada in ("descida", "subida"):
        frames = frames_luiz(passada)
        out[passada] = {}
        for modo in ("predict", "nativo", "nativo_calibrado", "bytetrack"):
            modelo = YOLO(V3)
            seq = rodar_sequencia(modelo, frames, modo)
            r = resumo_seq(seq)
            grupos = {}
            for nome, pas, t0, t1, metade in GRUPOS:
                if pas != passada:
                    continue
                jan = [(t, [c for c in cs
                            if (c[1] < 0.5) == (metade == "esq")])
                       for t, cs in seq if t0 <= t <= t1]
                grupos[nome] = {
                    "janela_s": [t0, t1], "metade": metade,
                    "max_simult_ge025": max(
                        (sum(1 for c in cs if c[0] >= 0.25)
                         for _, cs in jan), default=0),
                    "max_simult_ge010": max((len(cs) for _, cs in jan),
                                            default=0),
                }
            r["grupos_janela_estimada"] = grupos
            out[passada][modo] = r
    return out


def secao_avenida(YOLO):
    import cv2
    cap = cv2.VideoCapture(AVENIDA)
    fps = cap.get(cv2.CAP_PROP_FPS)
    frames, i = [], 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        t = i / fps if fps else 0
        if t >= 290.9:
            break
        if i % 12 == 0:
            frames.append((round(t, 2), fr))
        i += 1
    cap.release()
    out = {"resolucao_origem": "1920x1080", "frames_amostrados": len(frames)}
    for modo in ("predict", "nativo", "nativo_calibrado"):
        modelo = YOLO(V3)
        t0 = time.time()
        seq = rodar_sequencia(modelo, frames, modo)
        r = resumo_seq(seq)
        r["custo_s_total"] = round(time.time() - t0, 1)
        trechos = {}
        for nome, a, b in (("0-45", 0, 45), ("45-185", 45, 185),
                           ("185-290.9", 185, 290.9)):
            jan = [(t, cs) for t, cs in seq if a <= t < b]
            trechos[nome] = resumo_seq(jan)["conf>=0.25"]
        r["trechos_ge025"] = trechos
        out[modo] = r
    return out


def secao_contador():
    """ObjectCounter, 2 linhas verticais, varredura de posicao (Luiz)."""
    from ultralytics.solutions import ObjectCounter
    out = {}
    for passada in ("descida", "subida"):
        frames = frames_luiz(passada)
        h, w = frames[0][1].shape[:2]
        out[passada] = {}
        for rotulo_tracker, fx_esq, fx_dir in (
                ("nativo_calibrado", 0.20, 0.80),
                ("nativo_calibrado", 0.25, 0.75),
                ("nativo_calibrado", 0.30, 0.70),
                ("bytetrack", 0.25, 0.75)):
            total = {}
            for rotulo, fx in (("esq", fx_esq), ("dir", fx_dir)):
                x = int(fx * w)
                contador = ObjectCounter(
                    model=V3, region=[(x, 0), (x, h)], classes=[14],
                    conf=0.25, iou=IOU, imgsz=IMGSZ, verbose=False,
                    tracker=TRACKERS[rotulo_tracker],
                    show=False)
                res = None
                for _, img in frames:
                    res = contador.process(img)
                total[rotulo] = {"in": res.in_count, "out": res.out_count,
                                 "soma": res.in_count + res.out_count}
            total["total_linhas"] = total["esq"]["soma"] + total["dir"]["soma"]
            out[passada][f"{rotulo_tracker} x={fx_esq}/{fx_dir}"] = total
    out["referencia_tracks_manuais"] = {"descida": 17, "subida": 13,
                                        "verdade_campo_total": 27}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--secoes", default="fotos,luiz,avenida,contador")
    args = ap.parse_args()
    import ultralytics
    from ultralytics import YOLO
    resultado = {
        "ultralytics": ultralytics.__version__,
        "parametros": {"conf": CONF, "iou": IOU, "imgsz": IMGSZ,
                       "modelo": "v3 arvore idx14 (diagnostico, privado)",
                       "tracker_nativo": "ultralytics-tracker.yaml (padrao)",
                       "objectcounter_conf": 0.25},
        "idf1_id_switch": "NAO COMPUTAVEL sem identidade ground-truth",
    }
    secoes = args.secoes.split(",")
    if "fotos" in secoes:
        resultado["fotos_heldout"] = secao_fotos(YOLO)
    if "luiz" in secoes:
        resultado["luiz_zanola_2fps"] = secao_luiz(YOLO)
    if "avenida" in secoes:
        resultado["avenida_1080p"] = secao_avenida(YOLO)
    if "contador" in secoes:
        resultado["objectcounter_duas_linhas"] = secao_contador()
    print(json.dumps(resultado, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
