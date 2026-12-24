#!/usr/bin/env python3
"""Tracking + fusao descida/subida das deteccoes v3 (Luiz Zanola, 24/12/2026).

Sem GPS (sincronia impossivel neste material): estacao = tempo-no-passe
como PROXY declarado, nunca posicao. Lado por metade da imagem com faixa
central cx em [0,42, 0,58] EXCLUIDA da contagem (perto do ponto de fuga as
duas calcadas convergem; deteccao central de arvore real vira lateral ao
aproximar). Descendo direita=par/esquerda=impar; subindo inverte.

Associacao frame a frame (2 fps): gap <= 2 frames, mesmo lado, IoU >= 0,20
ou distancia de centro <= 0,15. Track confirmado = >= 2 deteccoes;
singletons reportados a parte (sensibilidade do teto). Fusao entre
passadas: mesmo lado, |delta estacao-proxy| <= 0,12, guloso pelo menor
delta; similaridade visual = intersecao de histograma RGB 4x4x4 do recorte
de maior area (frames privados, nunca publicados) reportada, sem veto —
copa verde e parecida demais para vetar.

Piso/teto (B5): piso = soma por lado do max(descida, subida) (sobreposicao
maxima possivel); teto = soma das duas passadas; pontual = uniao apos
casamento. Largura do intervalo e KPI. IDF1/ID-switch NAO computaveis:
nao ha identidade ground-truth por arvore no video, so contagem por lado.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import math
import os

CONF_MIN = 0.25
CENTRAL = (0.42, 0.58)
MAX_GAP = 2
MIN_IOU = 0.20
MAX_DIST = 0.15
MAX_DELTA_S = 0.12


def carregar_deteccoes(csv_path: str) -> list[dict]:
    dets = []
    with open(csv_path, newline="") as fh:
        for r in csv.DictReader(fh):
            if r["grupo"] != "video" or r["lado_ou_passada"] not in (
                    "descida", "subida"):
                continue
            frame = int(r["arquivo"].split("_")[1].split(".")[0])
            t = (frame - 1) / 2.0
            passada = r["lado_ou_passada"]
            for d in json.loads(r["deteccoes_json"]):
                if d["conf"] < CONF_MIN:
                    continue
                cx, cy, w, h = d["xywhn"]
                direita = cx >= 0.5
                if passada == "descida":
                    lado = "par" if direita else "impar"
                    s = t / 42.0
                else:
                    lado = "impar" if direita else "par"
                    s = 1.0 - (t - 58.5) / 37.5
                dets.append({
                    "frame": frame, "arquivo": r["arquivo"], "t": t,
                    "passada": passada, "conf": d["conf"], "cx": cx,
                    "cy": cy, "w": w, "h": h, "lado": lado,
                    "central": CENTRAL[0] <= cx <= CENTRAL[1], "s": s,
                })
    return dets


def iou(a: dict, b: dict) -> float:
    ax1, ay1 = a["cx"] - a["w"] / 2, a["cy"] - a["h"] / 2
    ax2, ay2 = a["cx"] + a["w"] / 2, a["cy"] + a["h"] / 2
    bx1, by1 = b["cx"] - b["w"] / 2, b["cy"] - b["h"] / 2
    bx2, by2 = b["cx"] + b["w"] / 2, b["cy"] + b["h"] / 2
    inter = (max(0.0, min(ax2, bx2) - max(ax1, bx1))
             * max(0.0, min(ay2, by2) - max(ay1, by1)))
    union = a["w"] * a["h"] + b["w"] * b["h"] - inter
    return inter / union if union else 0.0


def rastrear(dets: list[dict], passada: str) -> list[list[dict]]:
    """Tracks confirmados e singletons, faixa central excluida."""
    ds = [d for d in dets if d["passada"] == passada and not d["central"]]
    tracks: list[list[dict]] = []
    for d in sorted(ds, key=lambda x: (x["frame"], -x["conf"])):
        best, best_score = None, -1e9
        for i, tr in enumerate(tracks):
            last = tr[-1]
            gap = d["frame"] - last["frame"]
            if gap <= 0 or gap > MAX_GAP or last["lado"] != d["lado"]:
                continue
            dist = math.hypot(d["cx"] - last["cx"], d["cy"] - last["cy"])
            ov = iou(d, last)
            if ov >= MIN_IOU or dist <= MAX_DIST:
                score = ov - 0.5 * dist
                if score > best_score:
                    best, best_score = i, score
        if best is None:
            tracks.append([d])
        else:
            tracks[best].append(d)
    return tracks


def histograma_recorte(frames_dir: str, det: dict) -> list[float] | None:
    try:
        from PIL import Image
    except ImportError:
        return None
    path = os.path.join(frames_dir, det["arquivo"])
    if not os.path.isfile(path):
        return None
    with Image.open(path) as img:
        W, H = img.size
        x1 = max(0, int((det["cx"] - det["w"] / 2) * W))
        x2 = min(W, int((det["cx"] + det["w"] / 2) * W))
        y1 = max(0, int((det["cy"] - det["h"] / 2) * H))
        y2 = min(H, int((det["cy"] + det["h"] / 2) * H))
        if x2 <= x1 or y2 <= y1:
            return None
        crop = img.crop((x1, y1, x2, y2)).resize((32, 32)).convert("RGB")
    hist = [0.0] * 64
    for r, g, b in crop.getdata():
        hist[(r // 64) * 16 + (g // 64) * 4 + (b // 64)] += 1
    total = sum(hist) or 1.0
    return [v / total for v in hist]


def resumir_track(tr: list[dict], frames_dir: str | None) -> dict:
    maior = max(tr, key=lambda d: d["w"] * d["h"])
    return {
        "lado": tr[0]["lado"], "n_dets": len(tr),
        "frames": [tr[0]["frame"], tr[-1]["frame"]],
        "s_maior_area": round(maior["s"], 4),
        "s_span": round(max(d["s"] for d in tr) - min(d["s"] for d in tr), 4),
        "conf_max": max(d["conf"] for d in tr),
        "_hist": histograma_recorte(frames_dir, maior) if frames_dir else None,
    }


def fundir(descida: list[dict], subida: list[dict]) -> list[dict]:
    pares = []
    for i, a in enumerate(descida):
        for j, b in enumerate(subida):
            if a["lado"] != b["lado"]:
                continue
            delta = abs(a["s_maior_area"] - b["s_maior_area"])
            if delta <= MAX_DELTA_S:
                sim = None
                if a["_hist"] and b["_hist"]:
                    sim = sum(min(x, y) for x, y in zip(a["_hist"], b["_hist"]))
                pares.append((delta, i, j, sim))
    pares.sort()
    usados_a, usados_b, casamentos = set(), set(), []
    for delta, i, j, sim in pares:
        if i in usados_a or j in usados_b:
            continue
        usados_a.add(i)
        usados_b.add(j)
        casamentos.append({
            "lado": descida[i]["lado"], "delta_s": round(delta, 4),
            "sim_visual": round(sim, 4) if sim is not None else None,
            "s_descida": descida[i]["s_maior_area"],
            "s_subida": subida[j]["s_maior_area"],
        })
    return casamentos


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_deteccoes")
    ap.add_argument("--frames-dir", default=None,
                    help="frames privados p/ similaridade visual (opcional)")
    args = ap.parse_args()
    dets = carregar_deteccoes(args.csv_deteccoes)
    resultado = {"deteccoes_ge_025": len(dets),
                 "centrais_excluidas": sum(d["central"] for d in dets)}
    confirmados = {}
    for passada in ("descida", "subida"):
        tracks = rastrear(dets, passada)
        conf = [resumir_track(t, args.frames_dir)
                for t in tracks if len(t) >= 2]
        confirmados[passada] = conf
        resultado[passada] = {
            "tracks_confirmados": len(conf),
            "por_lado": dict(collections.Counter(t["lado"] for t in conf)),
            "singletons": sum(1 for t in tracks if len(t) == 1),
            "singletons_por_lado": dict(collections.Counter(
                t[0]["lado"] for t in tracks if len(t) == 1)),
            "tracks": [{k: v for k, v in t.items() if k != "_hist"}
                       for t in conf],
        }
    casamentos = fundir(confirmados["descida"], confirmados["subida"])
    resultado["casamentos_entre_passadas"] = casamentos
    piso = teto = pontual = 0
    por_lado = {}
    for lado in ("impar", "par"):
        d = resultado["descida"]["por_lado"].get(lado, 0)
        s = resultado["subida"]["por_lado"].get(lado, 0)
        m = sum(1 for c in casamentos if c["lado"] == lado)
        por_lado[lado] = {"descida": d, "subida": s, "casados": m,
                          "piso": max(d, s), "teto": d + s,
                          "pontual": d + s - m}
        piso += max(d, s)
        teto += d + s
        pontual += d + s - m
    resultado["fusao_por_lado"] = por_lado
    resultado["fusao_total"] = {"piso": piso, "pontual": pontual,
                                "teto": teto, "largura": teto - piso}
    resultado["verdade_campo"] = {"impar": 13, "par": 14, "total": 27}
    resultado["idf1_id_switch"] = (
        "NAO COMPUTAVEL: sem identidade ground-truth por arvore no video")
    print(json.dumps(resultado, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
