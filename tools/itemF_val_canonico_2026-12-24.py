"""Item F: AP50 canonico (model.val) no val completo e sem full-frame.

Replica o protocolo de origem do F1.2 (notebook treino_f12.ipynb celula 16:
model.val(data, imgsz=640), defaults conf=0,001, NMS IoU=0,7, max_det=300),
com labels remapeados 14->13 classes (placa_danificada=9 removida, >9 -1),
como na celula 10 do notebook. Subconjuntos: val menos imagens com caixa
full-frame da classe (w>=0,999 e h>=0,999, auditoria_bbox.py).
Saida: docs/itemF_val_canonico_2026-12-24.json
Uso: f1/.venv-sam/bin/python tools/itemF_val_canonico_2026-12-24.py
"""
from __future__ import annotations

import json
import os
import pathlib
import shutil

ROOT = pathlib.Path.home() / "workspace/brazil-tech-mapeamentos"
DS = ROOT / "f1/v4_work/dataset_unificado_v4"
NAMES = ["arbusto", "arvore_pequena", "arvore_media", "arvore_grande",
         "arvore_muito_grande", "arvore_caida", "galhos_fios", "poste_caido",
         "lixo_irregular", "mato_alto", "entulho_construcao",
         "buraco_asfalto", "fumaca_incendio"]


def build(tag: str, raw_cls: int | None) -> tuple[pathlib.Path, int, int]:
    out = pathlib.Path(f"/tmp/itemF_val_{tag}")
    if out.exists():
        shutil.rmtree(out)
    (out / "images/val").mkdir(parents=True)
    (out / "labels/val").mkdir(parents=True)
    excl = kept = 0
    for lp in sorted((DS / "labels/val").glob("*.txt")):
        rows = [ln.split() for ln in lp.read_text().splitlines() if len(ln.split()) >= 5]
        if raw_cls is not None and any(
                int(float(r[0])) == raw_cls and float(r[3]) >= 0.999
                and float(r[4]) >= 0.999 for r in rows):
            excl += 1
            continue
        kept += 1
        os.symlink(DS / "images/val" / (lp.stem + ".jpg"),
                   out / "images/val" / (lp.stem + ".jpg"))
        out_rows = []
        for r in rows:
            c = int(float(r[0]))
            if c == 9:
                continue
            if c > 9:
                c -= 1
            out_rows.append(" ".join([str(c)] + r[1:5]))
        (out / "labels/val" / lp.name).write_text(
            "\n".join(out_rows) + ("\n" if out_rows else ""))
    (out / "data.yaml").write_text(
        f"path: {out}\ntrain: images/val\nval: images/val\nnc: 13\nnames:\n"
        + "\n".join(f"  {i}: {n}" for i, n in enumerate(NAMES)) + "\n")
    return out, kept, excl


def main() -> None:
    import torch
    torch.set_num_threads(2)
    from ultralytics import YOLO
    res = {}
    for tag, raw_cls in [("full", None), ("sem_ff_entulho", 11),
                         ("sem_ff_lixo", 8)]:
        out, kept, excl = build(tag, raw_cls)
        model = YOLO(str(ROOT / "f1/resultados_f12/resultados_f12/best.pt"))
        metrics = model.val(data=str(out / "data.yaml"), imgsz=640, batch=4,
                            workers=0, device="cpu", plots=False,
                            save_json=False, verbose=False,
                            project="/tmp/itemF_runs", name=tag, exist_ok=True)
        res[tag] = {
            "imagens": kept, "excluidas_ff": excl,
            "map50_geral": float(metrics.box.map50),
            "ap50": {NAMES[i]: float(metrics.box.ap50[i])
                     for i in range(len(metrics.box.ap50))},
        }
        print(tag, json.dumps(res[tag]), flush=True)
    destino = ROOT / "repo-esqueleto/docs/itemF_val_canonico_2026-12-24.json"
    destino.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    print("DONE", destino)


if __name__ == "__main__":
    main()
