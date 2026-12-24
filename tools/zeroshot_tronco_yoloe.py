#!/usr/bin/env python3
"""Item C (ordem Marcos 24/12/2026): zero-shot de TRONCO com YOLOE.

Prompts de texto, um por rodada (comparavel ao prompt unico tree/arvore
ja medido): "tree trunk", "tronco de arvore" (com acento no codigo),
"tronco", "tree trunks" (plural: hipotese de grupo). Modelo
YOLOE-26n-seg local (f1/adendo4/yoloe-26n-seg.pt), imgsz1024,
piso conf 0,01 -- mesmos parametros do diagnostico zero-shot de arvore
de 24/12 (docs/diagnostico_arvore_2026-12-24.md secao 3); contagem
reportada nos limiares 0,10 e 0,25.

Material (held-out/video FORA de treino, nada publicado):
- frames 2 fps existentes, so via: descida t<=42 s (85) + subida
  t>58 s (76) = 161; manobra/mata 42-58 fora.
- fotos held-out unicas da via: lado_{impar,par}_descendo/**/*.jpg
  sem mario_meira (mata ciliar = ledger de area, fora da contagem),
  deduplicadas por SHA-256 (04=05 amoreira) = 22 (14 impar + 8 par).
Referencia conhecida prompt "arvore": video 0 >=0,10 (161 frames);
fotos 12 >=0,10 / 5 >=0,25 em 23 fotos COM a duplicata -- denominador
de foto difere (23 x 22 unicas aqui), declarar ao comparar.

Saida: resumo agregado por prompt x grupo em docs/ (sem frames);
detalhe por imagem em pasta privada de resultados. Contagem zero-shot
de tronco NAO e contagem de individuos sem verdade por arvore:
tronco como alvo de contagem em grupo = gap de dado de treino
(tronco anotado). Geometria: frontal sobrepoe troncos, lateral separa,
melhor angulo na borda do quadro; correcao de captura = lente aberta /
velocidade menor em grupo.

Nota de ambiente: a 1a chamada set_classes() baixa mobileclip2_b.ts
(~242 MB, custo zero) para o diretorio corrente se ausente; rode com
cwd gravavel fora do repo (ex.: /tmp) ou passe --clip-dir.

Uso:
  cd /tmp && f1/.venv-sam/bin/python tools/zeroshot_tronco_yoloe.py
"""
from __future__ import annotations

import argparse
import csv
import glob
import hashlib
import os
import time
from collections import defaultdict

ROOT = os.path.expanduser("~/workspace/brazil-tech-mapeamentos")
FRAMES_2FPS = f"{ROOT}/video_luiz_zanola_2026-12-24/privado/frames"
HELDOUT = f"{ROOT}/heldout_luiz_zanola_2026-12-24"
PESOS = f"{ROOT}/f1/adendo4/yoloe-26n-seg.pt"
CSV_RESUMO = f"{ROOT}/repo-esqueleto/docs/zeroshot_tronco_resumo_2026-12-24.csv"
CSV_DETALHE = (f"{ROOT}/f1/arvore_colapsada_v3/resultados/"
               "zeroshot_tronco_por_imagem.csv")
PROMPTS = ["tree trunk", "tronco de árvore", "tronco", "tree trunks"]


def itens():
    """[(path, grupo)] video via 161 + fotos unicas via 22."""
    out = []
    frames = sorted(glob.glob(f"{FRAMES_2FPS}/f_*.jpg"))
    for i, p in enumerate(frames, 1):
        t = (i - 1) / 2.0
        if t <= 42:
            out.append((p, "video_descida"))
        elif t > 58:
            out.append((p, "video_subida"))
    vistos = set()
    for lado in ("impar", "par"):
        for p in sorted(glob.glob(
                f"{HELDOUT}/lado_{lado}_descendo/**/*.jpg", recursive=True)):
            if "mario_meira" in os.path.basename(p).lower():
                continue  # mata ciliar: ledger de area, fora da contagem
            with open(p, "rb") as fh:
                sha = hashlib.sha256(fh.read()).hexdigest()
            if sha in vistos:
                print("duplicata excluida:", os.path.basename(p))
                continue
            vistos.add(sha)
            out.append((p, f"foto_{lado}"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip-dir", default="/tmp",
                    help="cwd p/ mobileclip2_b.ts (baixado se ausente)")
    args = ap.parse_args()
    os.chdir(args.clip_dir)
    os.environ.setdefault("OMP_NUM_THREADS", "2")
    os.environ.setdefault("MKL_NUM_THREADS", "2")
    import torch
    torch.set_num_threads(2)
    from ultralytics import YOLOE

    lista = itens()
    contagem = defaultdict(int)
    for _, g in lista:
        contagem[g] += 1
    print("itens:", dict(contagem), "total", len(lista))
    assert contagem["video_descida"] == 85 and contagem["video_subida"] == 76
    assert contagem["foto_impar"] + contagem["foto_par"] == 22

    modelo = YOLOE(PESOS)
    print("modelo", PESOS, modelo.task)
    detalhe = []
    resumo = []
    for prompt in PROMPTS:
        t0 = time.time()
        modelo.set_classes([prompt])
        por_grupo = defaultdict(list)  # grupo -> [confs por imagem]
        B = 8
        for s in range(0, len(lista), B):
            lote = lista[s:s + B]
            res = modelo.predict([p for p, _ in lote], conf=0.01,
                                 imgsz=1024, device="cpu", verbose=False,
                                 batch=B)
            for (p, grupo), r in zip(lote, res):
                confs = ([] if r.boxes is None
                         else [round(c, 4) for c in r.boxes.conf.tolist()])
                por_grupo[grupo].append(confs)
                detalhe.append(dict(
                    prompt=prompt, grupo=grupo,
                    arquivo=os.path.basename(p),
                    n_001=len(confs),
                    n_010=sum(c >= 0.10 for c in confs),
                    n_025=sum(c >= 0.25 for c in confs),
                    conf_max=max(confs, default=0.0),
                    confs_json=";".join(str(c) for c in confs)))
        # agregados: grupos + video_via + fotos_via
        agregados = dict(por_grupo)
        agregados["video_via"] = (por_grupo["video_descida"]
                                  + por_grupo["video_subida"])
        agregados["fotos_via"] = por_grupo["foto_impar"] + por_grupo["foto_par"]
        for grupo in ("video_descida", "video_subida", "video_via",
                      "foto_impar", "foto_par", "fotos_via"):
            imgs = agregados[grupo]
            linha = dict(
                metodo="YOLOE-26n-seg imgsz1024 piso_conf0.01",
                prompt=prompt, grupo=grupo, imagens=len(imgs))
            for limiar, sufixo in ((0.10, "010"), (0.25, "025")):
                ns = [sum(c >= limiar for c in confs) for confs in imgs]
                linha[f"total_{sufixo}"] = sum(ns)
                linha[f"media_por_imagem_{sufixo}"] = round(
                    sum(ns) / len(ns), 3) if ns else 0
                linha[f"imagens_com_ge1_{sufixo}"] = sum(n >= 1 for n in ns)
                linha[f"max_simultaneo_{sufixo}"] = max(ns, default=0)
            linha["conf_max"] = max(
                [c for confs in imgs for c in confs], default=0.0)
            resumo.append(linha)
            print(f"{prompt!r} {grupo}: imgs={linha['imagens']} "
                  f">=0.10 total={linha['total_010']} "
                  f"media={linha['media_por_imagem_010']} "
                  f"imgs>=1={linha['imagens_com_ge1_010']} "
                  f"max={linha['max_simultaneo_010']} | "
                  f">=0.25 total={linha['total_025']} "
                  f"media={linha['media_por_imagem_025']} "
                  f"imgs>=1={linha['imagens_com_ge1_025']} "
                  f"max={linha['max_simultaneo_025']} "
                  f"conf_max={linha['conf_max']}")
        print(f" prompt {prompt!r}: {time.time() - t0:.1f}s "
              f"({len(lista)} imagens)", flush=True)

    # referencia conhecida (diagnostico 24/12, prompt arvore) p/ comparacao
    for grupo, imagens, t010, t025, cmax in (
            ("video_descida", 85, 0, 0, 0.055),
            ("video_subida", 76, 0, 0, 0.0651),
            ("video_via", 161, 0, 0, 0.0651),
            ("foto_impar", 15, 6, 2, 0.284),
            ("foto_par", 8, 6, 3, 0.4783),
            ("fotos_via", 23, 12, 5, 0.4783)):
        resumo.append(dict(
            metodo="REFERENCIA_conhecida_YOLOE-26n_imgsz1024_fotos_com_duplicata",
            prompt="árvore", grupo=grupo, imagens=imagens,
            total_010=t010, media_por_imagem_010=round(t010 / imagens, 3),
            imagens_com_ge1_010="", max_simultaneo_010="",
            total_025=t025, media_por_imagem_025=round(t025 / imagens, 3),
            imagens_com_ge1_025="", max_simultaneo_025="",
            conf_max=cmax))

    with open(CSV_DETALHE, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(detalhe[0]))
        w.writeheader()
        w.writerows(detalhe)
    with open(CSV_RESUMO, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(resumo[0]))
        w.writeheader()
        w.writerows(resumo)
    print("detalhe privado:", CSV_DETALHE)
    print("resumo:", CSV_RESUMO)


if __name__ == "__main__":
    main()
