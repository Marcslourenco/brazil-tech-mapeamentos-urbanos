"""Item F (ordem Marcos 24/12/2026): fechar manchete 5 de 8.

1. AP50 de entulho_construcao e lixo_irregular no val v4 SEM as imagens
   full-frame da classe (criterio auditoria_bbox.py: w>=0,999 e h>=0,999),
   computado de UMA passada de predicoes sobre o val completo; o val
   completo e recalculado no mesmo metodo p/ conferir contra o publicado.
2. Decomposicao por prefixo (antes de '__') das caixas >0,8 e full-frame.
3. poste_caido: duplicatas por SHA-256 de imagem, geometria, nome-base
   (sem .rf.<hash>/_augflip) e dHash exato normalizado p/ flip; manifesto
   CSV de removiveis (nada e apagado).
Saidas: docs/itemF_resumo_2026-12-24.json,
        docs/poste_caido_duplicatas_removiveis_2026-12-24.csv
Uso: f1/.venv-sam/bin/python tools/itemF_manchete_2026-12-24.py
"""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import pathlib
import re

ROOT = pathlib.Path.home() / "workspace/brazil-tech-mapeamentos"
DS = ROOT / "f1/v4_work/dataset_unificado_v4"
PESOS = ROOT / "f1/resultados_f12/resultados_f12/best.pt"
DOCS = ROOT / "repo-esqueleto/docs"

# indices no dataset bruto de 14 classes (data.yaml do v4)
RAW = {"lixo_irregular": 8, "entulho_construcao": 11, "poste_caido": 7}
# indices no modelo F1.2 de 13 classes (placa_danificada=9 removida)
MODEL = {"lixo_irregular": 8, "entulho_construcao": 10, "poste_caido": 7}
IMGSZ, CONF, NMS_IOU, AP_IOU = 640, 0.001, 0.7, 0.5


def ler_labels(split: str) -> dict[str, list[tuple[int, float, float, float, float]]]:
    out = {}
    for p in sorted((DS / "labels" / split).glob("*.txt")):
        rows = []
        for line in p.read_text().splitlines():
            t = line.split()
            if len(t) >= 5:
                rows.append((int(float(t[0])), *(float(x) for x in t[1:5])))
        out[p.stem] = rows
    return out


def xyxy(cx, cy, w, h):
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    area = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / area if area > 0 else 0.0


def ap50(preds, gts_por_img):
    """preds: [(conf, stem, xyxy)] ; gts_por_img: stem -> [xyxy].
    Greedy por conf desc, IoU>=0,5, GT unico; AP interpolado 101 pontos
    (mesmo metodo do ultralytics compute_ap, method='interp')."""
    n_gt = sum(len(v) for v in gts_por_img.values())
    if n_gt == 0:
        return None, 0, 0, 0
    usados = {s: [False] * len(v) for s, v in gts_por_img.items()}
    tp, fp = [], []
    for conf, stem, box in sorted(preds, key=lambda x: -x[0]):
        gts = gts_por_img.get(stem, [])
        melhor, melhor_iou = -1, AP_IOU
        for i, g in enumerate(gts):
            if usados[stem][i]:
                continue
            v = iou(box, g)
            if v >= melhor_iou:
                melhor, melhor_iou = i, v
        if melhor >= 0:
            usados[stem][melhor] = True
            tp.append(1)
            fp.append(0)
        else:
            tp.append(0)
            fp.append(1)
    if not tp:
        return 0.0, 0, 0, n_gt
    import numpy as np
    tpc, fpc = np.cumsum(tp), np.cumsum(fp)
    rec = tpc / n_gt
    prec = tpc / (tpc + fpc)
    mrec = np.concatenate(([0.0], rec, [1.0]))
    mpre = np.concatenate(([1.0], prec, [0.0]))
    mpre = np.maximum.accumulate(mpre[::-1])[::-1]
    x = np.linspace(0, 1, 101)
    ap = float(np.trapezoid(np.interp(x, mrec, mpre), x))
    return ap, int(tpc[-1]), int(fpc[-1]), n_gt


def prefixo(stem: str) -> str:
    return stem.split("__", 1)[0] if "__" in stem else "(sem __)"


def base_nome(stem: str) -> str:
    s = stem.split("__", 1)[1] if "__" in stem else stem
    s = re.sub(r"_augflip$", "", s)
    s = re.sub(r"\.rf\.[0-9a-f]+$", "", s)
    s = re.sub(r"_augflip$", "", s)
    return s.lower()


def main() -> None:
    labels = {sp: ler_labels(sp) for sp in ("train", "val")}
    resumo: dict = {"metodo": {
        "imgsz": IMGSZ, "conf_min_pred": CONF, "nms_iou": NMS_IOU,
        "ap_iou": AP_IOU, "ap_metodo": "101 pontos interpolado (ultralytics)",
        "full_frame": "w>=0.999 e h>=0.999 (auditoria_bbox.py)",
        "subset_primario": "val completo menos imagens com caixa full-frame da classe",
        "pesos": str(PESOS.relative_to(ROOT)),
        "dataset": str(DS.relative_to(ROOT)),
    }}

    # ---- 2. prefixos entulho/lixo ----
    resumo["prefixos"] = {}
    for nome in ("entulho_construcao", "lixo_irregular"):
        cls = RAW[nome]
        entrada = {}
        for kind in ("total", "area_maior_08", "full_frame"):
            c = collections.Counter()
            for sp in ("train", "val"):
                for stem, rows in labels[sp].items():
                    for cl, cx, cy, w, h in rows:
                        if cl != cls:
                            continue
                        ok = (kind == "total" or (kind == "area_maior_08" and w * h > 0.8)
                              or (kind == "full_frame" and w >= 0.999 and h >= 0.999))
                        if ok:
                            c[(prefixo(stem), sp)] += 1
            total = sum(c.values())
            entrada[kind] = {"n": total, "por_prefixo_split": [
                {"prefixo": p, "split": sp, "n": n,
                 "pct_do_total": round(100 * n / total, 2) if total else None}
                for (p, sp), n in sorted(c.items())]}
        # padrao apos '__' (origem nao codificada no prefixo)
        pad = {}
        for kind in ("total", "area_maior_08", "full_frame"):
            c = collections.Counter()
            for sp in ("train", "val"):
                for stem, rows in labels[sp].items():
                    resto = stem.split("__", 1)[1] if "__" in stem else stem
                    b = re.sub(r"\.rf\.[0-9a-f]+(_augflip)?$", "", resto)
                    if re.fullmatch(r"\d+(_jpg|_png|_jpeg|_JPG)?", b):
                        pat = "numerico"
                    elif re.fullmatch(r"[0-9a-f]{8}-[0-9a-f-]{20,}.*", b):
                        pat = "uuid"
                    else:
                        pat = "texto/outro"
                    for cl, cx, cy, w, h in rows:
                        if cl != cls:
                            continue
                        ok = (kind == "total" or (kind == "area_maior_08" and w * h > 0.8)
                              or (kind == "full_frame" and w >= 0.999 and h >= 0.999))
                        if ok:
                            c[pat] += 1
            pad[kind] = dict(c)
        entrada["padrao_apos_prefixo"] = pad
        resumo["prefixos"][nome] = entrada

    # ---- 1. predicoes no val completo ----
    import torch
    torch.set_num_threads(2)
    from ultralytics import YOLO
    model = YOLO(str(PESOS))
    resumo["modelo_names"] = {str(k): v for k, v in model.names.items()}
    stems_val = sorted(labels["val"])
    paths = [str(DS / "images" / "val" / f"{s}.jpg") for s in stems_val]
    preds: dict[str, list] = {n: [] for n in MODEL}
    inv = {v: k for k, v in MODEL.items()}
    # chunks de 32: lista inteira estoura RAM do loader (OOM verificado);
    # classes=[8,10]: NMS e por classe; equivalencia conferida em amostra
    # entulho/lixo (predicoes identicas com/sem filtro)
    import gc
    for ini in range(0, len(paths), 32):
        chunk_stems = stems_val[ini:ini + 32]
        for stem, r in zip(chunk_stems, model.predict(
                paths[ini:ini + 32], imgsz=IMGSZ, conf=CONF, iou=NMS_IOU,
                device="cpu", batch=4, stream=True, verbose=False,
                classes=[MODEL["lixo_irregular"], MODEL["entulho_construcao"]])):
            if r.boxes is None or len(r.boxes) == 0:
                continue
            xyxyn = r.boxes.xyxyn.cpu().numpy()
            confs = r.boxes.conf.cpu().numpy()
            clss = r.boxes.cls.cpu().numpy().astype(int)
            for box, cf, cl in zip(xyxyn, confs, clss):
                if cl in inv:
                    preds[inv[cl]].append(
                        (float(cf), stem, tuple(float(x) for x in box)))
        gc.collect()

    resumo["ap50"] = {}
    for nome in ("entulho_construcao", "lixo_irregular"):
        cls = RAW[nome]
        gt_all, gt_sem_ff_img, gt_ff_only, gt_box_only = {}, {}, {}, {}
        excluidas = []
        for stem, rows in labels["val"].items():
            boxes = [xyxy(cx, cy, w, h) for cl, cx, cy, w, h in rows if cl == cls]
            ff = [xyxy(cx, cy, w, h) for cl, cx, cy, w, h in rows
                  if cl == cls and w >= 0.999 and h >= 0.999]
            nao_ff = [xyxy(cx, cy, w, h) for cl, cx, cy, w, h in rows
                      if cl == cls and not (w >= 0.999 and h >= 0.999)]
            if boxes:
                gt_all[stem] = boxes
            if ff:
                excluidas.append(stem)
                gt_ff_only[stem] = boxes
            elif boxes:
                gt_sem_ff_img[stem] = boxes
            if nao_ff:
                gt_box_only[stem] = nao_ff
        excl = set(excluidas)
        variantes = {
            "val_completo_recalculo": (preds[nome], gt_all, len(stems_val)),
            "primario_sem_imagens_full_frame": (
                [p for p in preds[nome] if p[1] not in excl],
                gt_sem_ff_img, len(stems_val) - len(excl)),
            "sensibilidade_remove_so_caixa_ff": (preds[nome], gt_box_only, len(stems_val)),
            "diagnostico_so_imagens_ff": (
                [p for p in preds[nome] if p[1] in excl], gt_ff_only, len(excl)),
            "sensibilidade_so_imagens_com_classe_sem_ff": (
                [p for p in preds[nome] if p[1] in gt_sem_ff_img],
                gt_sem_ff_img, len(gt_sem_ff_img)),
        }
        entrada = {"imagens_ff_excluidas": len(excluidas),
                   "gt_val": sum(len(v) for v in gt_all.values())}
        for vnome, (pp, gg, nimgs) in variantes.items():
            ap, tp, fp, ngt = ap50(pp, gg)
            # TP/FP/FN operacionais em conf>=0,25
            ap25, tp25, fp25, _ = ap50([p for p in pp if p[0] >= 0.25], gg)
            entrada[vnome] = {
                "ap50": round(ap, 6) if ap is not None else None,
                "imagens": nimgs, "gt": ngt, "preds_conf001": len(pp),
                "tp_conf001": tp, "fp_conf001": fp,
                "conf025": {"tp": tp25, "fp": fp25, "fn": ngt - tp25},
            }
        resumo["ap50"][nome] = entrada

    # ---- 3. poste_caido duplicatas ----
    from PIL import Image
    recs = []
    for sp in ("train", "val"):
        for stem, rows in sorted(labels[sp].items()):
            boxes = [tuple(round(v, 4) for v in (cx, cy, w, h))
                     for cl, cx, cy, w, h in rows if cl == RAW["poste_caido"]]
            if not boxes:
                continue
            img = DS / "images" / sp / f"{stem}.jpg"
            sha = hashlib.sha256(img.read_bytes()).hexdigest()
            im = Image.open(img).convert("L")
            if stem.endswith("_augflip"):
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            px = list(im.resize((9, 8)).getdata())
            bits = 0
            for r_ in range(8):
                for c_ in range(8):
                    bits = (bits << 1) | (1 if px[r_ * 9 + c_] > px[r_ * 9 + c_ + 1] else 0)
            recs.append({"split": sp, "stem": stem, "boxes": boxes,
                         "sha256": sha, "dhash": bits, "base": base_nome(stem),
                         "prefixo": prefixo(stem)})
    # union-find: mesma base OU mesmo dhash exato (flip-normalizado)
    pai = list(range(len(recs)))

    def find(i):
        while pai[i] != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i

    def union(i, j):
        ri, rj = find(i), find(j)
        if ri != rj:
            pai[rj] = ri

    for chave in ("base", "dhash"):
        grupos = collections.defaultdict(list)
        for i, r in enumerate(recs):
            grupos[r[chave]].append(i)
        for idxs in grupos.values():
            for j in idxs[1:]:
                union(idxs[0], j)
    clusters = collections.defaultdict(list)
    for i in range(len(recs)):
        clusters[find(i)].append(i)

    def manter_key(i):
        r = recs[i]
        # manter: nao-augflip primeiro; prefixo poste_caido antes de f12_;
        # mais caixas; nome estavel
        return (r["stem"].endswith("_augflip"),
                0 if r["prefixo"] == "poste_caido" else 1,
                -len(r["boxes"]), r["stem"])

    linhas_csv = []
    efetivo = {}
    for sp in ("train", "val"):
        idx_sp = [i for i, r in enumerate(recs) if r["split"] == sp]
        efetivo[sp] = {"imagens_com_poste": len(idx_sp),
                       "caixas": sum(len(recs[i]["boxes"]) for i in idx_sp)}
    # nivel 1: copia do mesmo nome-base (fonte provada pelo nome);
    # nivel 2: keeper do seu nome-base, removivel so pelo dhash exato
    # entre bases distintas (revisar visualmente antes de remover)
    por_base: dict = collections.defaultdict(list)
    for i, r in enumerate(recs):
        por_base[(r["split"], r["base"])].append(i)
    base_keepers = {min(v, key=manter_key) for v in por_base.values()}
    removiveis = []
    for cid, idxs in enumerate(sorted(clusters.values(), key=lambda v: recs[v[0]]["stem"])):
        if len(idxs) == 1:
            continue
        splits = {recs[i]["split"] for i in idxs}
        # dedup dentro de cada split (cluster cross-split nao ocorre p/ dhash
        # exato/base; se ocorrer, nao marcar removivel automatico)
        for sp in sorted(splits):
            sub = [i for i in idxs if recs[i]["split"] == sp]
            if len(sub) == 1:
                continue
            manter = min(sub, key=manter_key)
            for i in sub:
                if i == manter:
                    continue
                r = recs[i]
                motivos = []
                if r["stem"].endswith("_augflip"):
                    motivos.append("augflip_da_mesma_fonte")
                if r["base"] == recs[manter]["base"]:
                    motivos.append("mesmo_nome_base_rf")
                if r["dhash"] == recs[manter]["dhash"]:
                    motivos.append("dhash_exato_flip_normalizado")
                if r["sha256"] == recs[manter]["sha256"]:
                    motivos.append("sha256_identico")
                removiveis.append(i)
                linhas_csv.append({
                    "cluster": cid, "split": sp, "arquivo_removivel": r["stem"] + ".jpg",
                    "manter": recs[manter]["stem"] + ".jpg",
                    "motivos": ";".join(motivos),
                    "caixas_poste_no_arquivo": len(r["boxes"]),
                    "sha256": r["sha256"], "dhash_flip_norm": f"{r['dhash']:016x}",
                    "nome_base": r["base"],
                    "nivel_dedup": ("2_dhash_entre_bases_revisar" if i in base_keepers
                                    else "1_mesmo_nome_base"),
                })
    for sp in ("train", "val"):
        rem = [i for i in removiveis if recs[i]["split"] == sp]
        efetivo[sp]["imagens_removiveis_cluster"] = len(rem)
        efetivo[sp]["imagens_efetivas_pos_dedup"] = efetivo[sp]["imagens_com_poste"] - len(rem)
        efetivo[sp]["caixas_efetivas_pos_dedup"] = (
            efetivo[sp]["caixas"] - sum(len(recs[i]["boxes"]) for i in rem))
    geo = collections.Counter(b for r in recs for b in r["boxes"])
    geo_por_split = {}
    for sp in ("train", "val"):
        g = collections.Counter(b for r in recs if r["split"] == sp for b in r["boxes"])
        geo_por_split[sp] = {"caixas": sum(g.values()), "geometrias_unicas": len(g),
                             "excesso_geometria": sum(g.values()) - len(g)}
    sha_grupos = collections.Counter(r["sha256"] for r in recs)
    collections.Counter((r["split"], r["base"]) for r in recs)
    # pares near-dup cross-split (hamming 1..4, bases distintas): suspeitos
    cross = []
    tr = [r for r in recs if r["split"] == "train"]
    va = [r for r in recs if r["split"] == "val"]
    for a in va:
        for b in tr:
            d = bin(a["dhash"] ^ b["dhash"]).count("1")
            if 0 < d <= 4 and a["base"] != b["base"]:
                cross.append({"hamming": d, "val": a["stem"], "train": b["stem"]})
    resumo["poste_caido"] = {
        "imagens_com_poste": len(recs),
        "caixas": sum(len(r["boxes"]) for r in recs),
        "sha256_unicos": len(sha_grupos),
        "sha256_duplicados_excesso": sum(v - 1 for v in sha_grupos.values() if v > 1),
        "geometrias_unicas_total": len(geo),
        "excesso_geometria_total": sum(geo.values()) - len(geo),
        "geometria_por_split": geo_por_split,
        "nome_base_unicos_por_split": {
            sp: len({r["base"] for r in recs if r["split"] == sp}) for sp in ("train", "val")},
        "augflip_train": sum(1 for r in recs if r["split"] == "train"
                             and r["stem"].endswith("_augflip")),
        "clusters_base_ou_dhash_exato": len(clusters),
        "clusters_com_duplicata": sum(1 for v in clusters.values() if len(v) > 1),
        "efetivo_por_split": efetivo,
        "near_dup_cross_split_hamming_1_4": cross,
        "nota_geometria": ("excesso de geometria sozinho NAO prova duplicata "
                           "(mesma caixa em imagens distintas); removivel exige "
                           "mesma fonte: nome-base e/ou dhash exato"),
    }

    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "itemF_resumo_2026-12-24.json").write_text(
        json.dumps(resumo, indent=1, ensure_ascii=False) + "\n")
    with open(DOCS / "poste_caido_duplicatas_removiveis_2026-12-24.csv",
              "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas_csv[0].keys()))
        w.writeheader()
        w.writerows(sorted(linhas_csv, key=lambda r: (r["split"], r["arquivo_removivel"])))
    print(json.dumps(resumo, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
