#!/usr/bin/env python3
"""Item B (ordem Marcos 24/12/2026): FPS em grupos/copa continua.

Reextrai frames a 10 fps SELETIVAMENTE nos trechos de copa continua/grupo
do video privado Rua Luiz Zanola (ida e volta) e roda o modelo v3
diagnostico (classe unica arvore idx14, conf>=0.10, imgsz640), comparando
antes (2 fps, deteccoes existentes em eval_depois_v3.csv) x depois (10 fps)
por janela/trecho.

Selecao de janelas (criterio declarado, reproduzivel):
1. ExG por frame 2 fps existente: pixel verde se (2G-R-B)>30 e G>R e G>B
   (frame reduzido a 256x144); fracao de verde por metade (esq/dir).
   Trecho de copa continua = corrida contigua, numa serie
   passada x metade, com fracao >=0,10, duracao >=2,0 s, tolerando
   1 frame (0,5 s) abaixo do limiar dentro da corrida; margem +-0,5 s.
   So via: descida t<=42 s, subida t>58 s (manobra/mata 42-58 fora).
2. Janelas estimadas dos grupos conhecidos (HIPOTESE de posicao):
   numeracao proporcional ao longo da rua, escala 207 (ultimo numero
   impar relatado na base); descida 0-42 s, subida 58-96 s invertida.
   n.75 impar: fracao 75/207=0,362 -> descida t=15,2 s, subida t=82,2 s.
   n.40 par:   fracao 40/207=0,193 -> descida t=8,1 s,  subida t=88,7 s.
   Janela = centro +-2,0 s. Numero de fachada NAO lido nos frames
   1024x576: atribuicao ao grupo e estimativa, nao confirmacao.
   Candidatas da mesma passada+metade que se sobrepoem sao fundidas.
3. Extracao: uniao das janelas (frames extraidos uma vez), ffmpeg
   fps=10 por segmento da uniao; t_aprox = inicio_segmento + k/10
   (incerteza declarada +-0,1 s). Frames em pasta PRIVADA, nunca
   publicados (LGPD: placas/rosto).

Metricas por janela x fps x limiar (0,10/0,25) x escopo (lado de
interesse da janela / total do frame): n_frames, total de deteccoes,
media/frame, deteccoes/segundo de janela, maximo simultaneo por frame,
p90 simultaneo, frames com >=1/2/3/4 simultaneas, conf maxima.
Total bruto cresce com o fps por construcao: a leitura e media/frame,
distribuicao de simultaneas e maximo (separacao do grupo), NAO total.
Deteccao por frame repetido nao e arvore unica; sem tracking/fusao aqui.
Held-out/video fora de treino. Nao regravar nada. Sem commit.

Uso (venv existente com torch/ultralytics CPU):
  f1/.venv-sam/bin/python tools/fps_grupos_10fps_v3.py
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import os
import subprocess
import time

ROOT = os.path.expanduser("~/workspace/brazil-tech-mapeamentos")
VIDEO = f"{ROOT}/video_luiz_zanola_2026-12-24/privado/Rua_luiz_zanola_ida_e_volta.mp4"
FRAMES_2FPS = f"{ROOT}/video_luiz_zanola_2026-12-24/privado/frames"
DIR_10FPS = f"{ROOT}/video_luiz_zanola_2026-12-24/privado/frames_10fps_grupos"
EVAL_2FPS = f"{ROOT}/f1/arvore_colapsada_v3/resultados/eval_depois_v3.csv"
MODELO_V3 = (f"{ROOT}/f1/arvore_colapsada_v3/runs/"
             "arvore_v3_e20_416_b16_m02/weights/best.pt")
CSV_RESUMO = f"{ROOT}/repo-esqueleto/docs/fps_grupos_10fps_v3_resumo_2026-12-24.csv"
CSV_DETALHE = (f"{ROOT}/video_luiz_zanola_2026-12-24/privado/"
               "deteccoes_10fps_grupos_v3.csv")

EXG_LIMIAR_FRACAO = 0.10
EXG_DUR_MIN_S = 2.0
MARGEM_EXG_S = 0.5
MARGEM_EST_S = 2.0
DESCIDA = (0.0, 42.0)
SUBIDA = (58.0, 96.28)


def fracoes_verde_2fps():
    """[(t, frac_esq, frac_dir)] dos frames 2 fps existentes."""
    import numpy as np
    from PIL import Image

    frames = sorted(glob.glob(f"{FRAMES_2FPS}/f_*.jpg"))
    out = []
    for i, p in enumerate(frames, 1):
        t = (i - 1) / 2.0
        im = np.asarray(Image.open(p).convert("RGB").resize((256, 144)),
                        dtype=np.int16)
        r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
        verde = ((2 * g - r - b) > 30) & (g > r) & (g > b)
        out.append((t, float(verde[:, :128].mean()),
                    float(verde[:, 128:].mean())))
    return out


def corridas_exg(dados):
    """Janelas candidatas ExG: dict passada/metade -> [(t0, t1, pico)]."""
    series = {
        ("descida", "esq"): [(t, e) for t, e, d in dados if t <= DESCIDA[1]],
        ("descida", "dir"): [(t, d) for t, e, d in dados if t <= DESCIDA[1]],
        ("subida", "esq"): [(t, e) for t, e, d in dados if t > SUBIDA[0]],
        ("subida", "dir"): [(t, d) for t, e, d in dados if t > SUBIDA[0]],
    }
    candidatas = []
    for (passada, metade), s in series.items():
        idx = [i for i, (_, v) in enumerate(s) if v >= EXG_LIMIAR_FRACAO]
        grupos = []
        for i in idx:
            if grupos and i - grupos[-1][-1] <= 2:  # tolera 1 frame abaixo
                grupos[-1].append(i)
            else:
                grupos.append([i])
        lo, hi = DESCIDA if passada == "descida" else SUBIDA
        for gr in grupos:
            t0, t1 = s[gr[0]][0], s[gr[-1]][0]
            if t1 - t0 >= EXG_DUR_MIN_S:
                candidatas.append(dict(
                    t0=max(lo, t0 - MARGEM_EXG_S),
                    t1=min(hi, t1 + MARGEM_EXG_S),
                    passada=passada, metade=metade,
                    origem=(f"exg_frac>={EXG_LIMIAR_FRACAO:.2f} "
                            f"{t0:.1f}-{t1:.1f}s pico="
                            f"{max(s[i][1] for i in gr):.3f}")))
    return candidatas


def janelas_estimadas():
    """Grupos conhecidos n.75 impar / n.40 par: posicao HIPOTESE."""
    out = []
    for nome, numero, metade_desc in (("n75_impar", 75, "esq"),
                                      ("n40_par", 40, "dir")):
        frac = numero / 207.0
        t_desc = frac * DESCIDA[1]
        t_sub = SUBIDA[0] + (1 - frac) * (96.0 - SUBIDA[0])
        metade_sub = "dir" if metade_desc == "esq" else "esq"
        out.append(dict(t0=t_desc - MARGEM_EST_S, t1=t_desc + MARGEM_EST_S,
                        passada="descida", metade=metade_desc,
                        origem=f"estimada_{nome} centro={t_desc:.1f}s"))
        out.append(dict(t0=t_sub - MARGEM_EST_S, t1=t_sub + MARGEM_EST_S,
                        passada="subida", metade=metade_sub,
                        origem=f"estimada_{nome} centro={t_sub:.1f}s"))
    return out


def fundir(candidatas):
    """Funde sobrepostas da mesma passada+metade; nomeia as janelas."""
    candidatas = sorted(candidatas,
                        key=lambda c: (c["passada"], c["metade"], c["t0"]))
    fundidas = []
    for c in candidatas:
        if (fundidas and fundidas[-1]["passada"] == c["passada"]
                and fundidas[-1]["metade"] == c["metade"]
                and c["t0"] <= fundidas[-1]["t1"]):
            f = fundidas[-1]
            f["t1"] = max(f["t1"], c["t1"])
            f["origem"] += " + " + c["origem"]
        else:
            fundidas.append(dict(c))
    lado_rua = {("descida", "esq"): "impar", ("descida", "dir"): "par",
                ("subida", "esq"): "par", ("subida", "dir"): "impar"}
    for i, f in enumerate(sorted(fundidas, key=lambda c: c["t0"]), 1):
        f["id"] = f"J{i}"
        f["lado_rua_interesse"] = lado_rua[(f["passada"], f["metade"])]
    return sorted(fundidas, key=lambda c: c["t0"])


def uniao(janelas):
    segs = []
    for t0, t1 in sorted((j["t0"], j["t1"]) for j in janelas):
        if segs and t0 <= segs[-1][1]:
            segs[-1][1] = max(segs[-1][1], t1)
        else:
            segs.append([t0, t1])
    return [(a, b) for a, b in segs]


def extrair_10fps(segmentos, forcar=False):
    """Extrai a uniao a 10 fps p/ pasta privada. Retorna [(path, t_aprox)]."""
    manifesto = f"{DIR_10FPS}/manifest.csv"
    if os.path.exists(manifesto) and not forcar:
        with open(manifesto) as fh:
            return [(r["arquivo"], float(r["t_aprox_s"]))
                    for r in csv.DictReader(fh)], 0.0
    os.makedirs(DIR_10FPS, exist_ok=True)
    t_ini = time.time()
    itens = []
    for si, (a, b) in enumerate(segmentos, 1):
        padrao = f"{DIR_10FPS}/u{si}_%04d.jpg"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-ss", f"{a:.2f}", "-i", VIDEO,
             "-t", f"{b - a:.2f}", "-vf", "fps=10", "-q:v", "3",
             "-y", padrao], check=True)
        arquivos = sorted(glob.glob(f"{DIR_10FPS}/u{si}_*.jpg"))
        for k, p in enumerate(arquivos):
            itens.append((p, round(a + k / 10.0, 2)))
    with open(manifesto, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["arquivo", "t_aprox_s"])
        w.writerows(itens)
    return itens, time.time() - t_ini


def deteccoes_2fps():
    """[(t, {limiar: (n_esq, n_dir, n_total)}, conf_max)] do CSV v3."""
    out = []
    with open(EVAL_2FPS) as fh:
        for r in csv.DictReader(fh):
            if r["grupo"] != "video":
                continue
            idx = int(r["arquivo"][2:6])
            t = (idx - 1) / 2.0
            out.append((t, {
                0.10: (int(r["esq_010"]), int(r["dir_010"]),
                       int(r["n_arvore_010"])),
                0.25: (int(r["esq_025"]), int(r["dir_025"]),
                       int(r["n_arvore_025"])),
            }, float(r["max_conf_arvore"])))
    return sorted(out)


def inferir_v3(itens):
    """Roda v3 conf>=0.10 imgsz640. Retorna (por_frame, tempo_s)."""
    os.environ.setdefault("OMP_NUM_THREADS", "2")
    os.environ.setdefault("MKL_NUM_THREADS", "2")
    import torch
    torch.set_num_threads(2)
    from ultralytics import YOLO

    modelo = YOLO(MODELO_V3)
    print("modelo", MODELO_V3, modelo.task, modelo.names)
    por_frame = []
    t_ini = time.time()
    B = 8
    for s in range(0, len(itens), B):
        lote = itens[s:s + B]
        res = modelo.predict([p for p, _ in lote], conf=0.10, imgsz=640,
                             device="cpu", verbose=False, batch=B)
        for (p, t), r in zip(lote, res):
            dets = []
            if r.boxes is not None and len(r.boxes):
                for cls, conf, xywhn in zip(r.boxes.cls.tolist(),
                                            r.boxes.conf.tolist(),
                                            r.boxes.xywhn.tolist()):
                    if int(cls) == 14:
                        dets.append(dict(conf=round(conf, 4),
                                         cx=round(xywhn[0], 4)))
            por_frame.append((t, p, dets))
        print(f"inferencia {min(s + B, len(itens))}/{len(itens)}",
              flush=True)
    return por_frame, time.time() - t_ini


def contagens_10fps(por_frame):
    out = []
    for t, _p, dets in por_frame:
        d = {}
        for limiar in (0.10, 0.25):
            sel = [x for x in dets if x["conf"] >= limiar]
            d[limiar] = (sum(x["cx"] < 0.5 for x in sel),
                         sum(x["cx"] >= 0.5 for x in sel), len(sel))
        out.append((t, d, max([x["conf"] for x in dets], default=0.0)))
    return out


def metricas(janela, fps_nominal, contagens):
    """Linhas de resumo: limiar x escopo (lado_interesse/total)."""
    dentro = [(t, d, cm) for t, d, cm in contagens
              if janela["t0"] <= t <= janela["t1"]]
    dur = janela["t1"] - janela["t0"]
    linhas = []
    for limiar in (0.10, 0.25):
        for escopo in ("lado_interesse", "total_frame"):
            if escopo == "lado_interesse":
                pos = 0 if janela["metade"] == "esq" else 1
                ns = [d[limiar][pos] for _, d, _ in dentro]
            else:
                ns = [d[limiar][2] for _, d, _ in dentro]
            ns_ord = sorted(ns)
            p90 = (ns_ord[min(len(ns_ord) - 1,
                              math.ceil(0.9 * len(ns_ord)) - 1)]
                   if ns_ord else 0)
            linhas.append(dict(
                janela=janela["id"], t0_s=round(janela["t0"], 2),
                t1_s=round(janela["t1"], 2), duracao_s=round(dur, 2),
                passada=janela["passada"], metade_interesse=janela["metade"],
                lado_rua_interesse=janela["lado_rua_interesse"],
                origem=janela["origem"], fps=fps_nominal, limiar=limiar,
                escopo=escopo, n_frames=len(ns), total_deteccoes=sum(ns),
                media_por_frame=round(sum(ns) / len(ns), 3) if ns else 0,
                deteccoes_por_segundo_janela=round(sum(ns) / dur, 3),
                max_simultaneo=max(ns, default=0), p90_simultaneo=p90,
                frames_ge1=sum(n >= 1 for n in ns),
                frames_ge2=sum(n >= 2 for n in ns),
                frames_ge3=sum(n >= 3 for n in ns),
                frames_ge4=sum(n >= 4 for n in ns),
                pct_frames_ge3=(round(100 * sum(n >= 3 for n in ns) / len(ns), 1)
                                if ns else 0),
                conf_max_janela=max([cm for _, _, cm in dentro],
                                    default=0.0)))
    return linhas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--forcar-extracao", action="store_true")
    args = ap.parse_args()

    dados = fracoes_verde_2fps()
    janelas = fundir(corridas_exg(dados) + janelas_estimadas())
    segmentos = uniao(janelas)
    print("JANELAS")
    for j in janelas:
        print(f" {j['id']} {j['t0']:.2f}-{j['t1']:.2f}s {j['passada']} "
              f"{j['metade']}={j['lado_rua_interesse']} :: {j['origem']}")
    print("UNIAO extracao:", [(round(a, 2), round(b, 2))
                              for a, b in segmentos],
          "duracao_total_s=", round(sum(b - a for a, b in segmentos), 2))

    itens, t_extracao = extrair_10fps(segmentos, args.forcar_extracao)
    print(f"frames 10fps extraidos/reutilizados: {len(itens)} "
          f"em {DIR_10FPS} (tempo extracao {t_extracao:.1f}s)")
    por_frame, t_infer = inferir_v3(itens)
    print(f"CUSTO: {len(itens)} frames, inferencia {t_infer:.1f}s "
          f"({t_infer / max(len(itens), 1):.3f}s/frame); extrapolacao "
          f"linear video inteiro 10fps (~963 frames): "
          f"{t_infer / max(len(itens), 1) * 963:.0f}s")

    with open(CSV_DETALHE, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["arquivo", "t_aprox_s", "n_010", "n_025",
                    "deteccoes_json"])
        for t, p, dets in por_frame:
            w.writerow([os.path.basename(p), t, len(dets),
                        sum(d["conf"] >= 0.25 for d in dets),
                        json.dumps(dets)])
    print("detalhe privado:", CSV_DETALHE)

    antes = deteccoes_2fps()
    depois = contagens_10fps(por_frame)
    linhas = []
    for j in janelas:
        linhas += metricas(j, 2, antes)
        linhas += metricas(j, 10, depois)
    with open(CSV_RESUMO, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)
    print("resumo:", CSV_RESUMO)
    for ln in linhas:
        if ln["escopo"] == "lado_interesse":
            print(f"{ln['janela']} {ln['fps']}fps >={ln['limiar']:.2f} "
                  f"frames={ln['n_frames']} total={ln['total_deteccoes']} "
                  f"media/frame={ln['media_por_frame']} "
                  f"max_simult={ln['max_simultaneo']} "
                  f"p90={ln['p90_simultaneo']} "
                  f"frames>=3={ln['frames_ge3']} ({ln['pct_frames_ge3']}%) "
                  f"frames>=4={ln['frames_ge4']}")


if __name__ == "__main__":
    main()
