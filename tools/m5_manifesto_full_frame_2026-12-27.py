"""M5 (27/12/2026): manifesto por arquivo das caixas full-frame do dataset v4.

Critério exato da auditoria (auditoria_bbox.py): w >= 0,999 e h >= 0,999 nos
labels YOLO do dataset bruto de 14 classes
(f1/v4_work/dataset_unificado_v4, privado, fora do repo). Lista TODAS as
caixas full-frame encontradas (classes de problema + placa_danificada
aposentada), com split e geometria. Nada é apagado: o manifesto é o registro
para remoção/reanotação no próximo dataset versionado (v5), com aprovação.

Uso: python3 tools/m5_manifesto_full_frame_2026-12-27.py
Saída: docs/full_frame_manifesto_2026-12-27.csv
"""

from __future__ import annotations

import csv
import pathlib

ROOT = pathlib.Path.home() / "workspace/brazil-tech-mapeamentos"
DS = ROOT / "f1/v4_work/dataset_unificado_v4"
DESTINO = ROOT / "repo-esqueleto/docs/full_frame_manifesto_2026-12-27.csv"

# Índices do dataset bruto (14 classes) e do modelo F1.2 (13; placa 9
# removida, >9 renumerado -1). placa_danificada não tem índice no F1.2.
NOMES = {
    5: "arvore_caida",
    7: "poste_caido",
    8: "lixo_irregular",
    9: "placa_danificada",
    11: "entulho_construcao",
}
STATUS = {
    9: "aposentada_fora_do_modelo_f12",
}


def indice_f12(classe_bruta: int) -> str:
    if classe_bruta == 9:
        return ""
    return str(classe_bruta - 1 if classe_bruta > 9 else classe_bruta)


def main() -> None:
    linhas = []
    for split in ("train", "val"):
        for label in sorted((DS / "labels" / split).glob("*.txt")):
            rows = [
                ln.split()
                for ln in label.read_text(encoding="utf-8").splitlines()
                if len(ln.split()) >= 5
            ]
            for r in rows:
                classe = int(float(r[0]))
                cx, cy, w, h = (float(v) for v in r[1:5])
                if w < 0.999 or h < 0.999:
                    continue
                outras = sorted({int(float(x[0])) for x in rows} - {classe})
                linhas.append(
                    {
                        "classe": NOMES.get(classe, f"classe_{classe}"),
                        "indice_bruto_14": classe,
                        "indice_f12_13": indice_f12(classe),
                        "split": split,
                        "arquivo_imagem": label.stem + ".jpg",
                        "arquivo_label": label.name,
                        "cx": f"{cx:.6f}",
                        "cy": f"{cy:.6f}",
                        "w": f"{w:.6f}",
                        "h": f"{h:.6f}",
                        "caixas_no_arquivo": len(rows),
                        "outras_classes_no_arquivo": ";".join(str(c) for c in outras),
                        "status": STATUS.get(classe, "remover_ou_reanotar_no_v5_com_aprovacao"),
                    }
                )
    linhas.sort(key=lambda d: (d["classe"], d["split"], d["arquivo_imagem"]))
    with DESTINO.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(linhas[0]))
        writer.writeheader()
        writer.writerows(linhas)
    from collections import Counter

    print("linhas", len(linhas))
    print(Counter((d["classe"], d["split"]) for d in linhas))
    print("DONE", DESTINO)


if __name__ == "__main__":
    main()
