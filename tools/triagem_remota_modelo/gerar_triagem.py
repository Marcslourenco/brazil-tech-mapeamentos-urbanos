#!/usr/bin/env python3
"""Gera HTML de triagem remota (casca Qwen) a partir de CSV + pasta de imagens.

Contrato de dados (CSV de retorno):
  aglomerado_id, classe, video, segundo_inicio, segundo_fim, rep_segundo,
  lado, conf, area_fracao, n_deteccoes, estacao_camera_m, lat_camera,
  lon_camera, veredito_sim_nao_duvida, O_QUE_E, obs
Imagens: <aglomerado_id>_(inicio|meio|fim|unico).png na pasta --png.
  n>=3 espera inicio/meio/fim; demais, unico. Caixa já marcada no recorte.
Modos: --modo relativo (PNG nativo em png/ ao lado do HTML) ou
       --modo embutido (WebP q82 máx. 1600 px em data URI, arquivo único;
       declarar recompressão; PNG nativo segue evidência no kit).
Nada é enviado pela página; progresso em localStorage; exportação CSV/JSON
local. Coordenada é da câmera. Triagem valida ocorrência, não conta indivíduo.
"""
import argparse
import base64
import csv
import io
import json
import os
import re
import sys

ORDER = {"inicio": 0, "meio": 1, "fim": 2, "unico": 0}
FIELDS = ["aglomerado_id", "classe", "video", "segundo_inicio", "segundo_fim",
          "rep_segundo", "lado", "conf", "area_fracao", "n_deteccoes",
          "estacao_camera_m", "lat_camera", "lon_camera"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--png", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--modo", choices=["relativo", "embutido"], default="embutido")
    ap.add_argument("--prio", default="", help="ids separados por vírgula, destaques primeiro")
    ap.add_argument("--subtitulo", default="triagem remota")
    a = ap.parse_args()

    rows = list(csv.DictReader(open(a.csv, encoding="utf-8-sig")))
    raw = []
    for r in rows:
        raw.append([r["aglomerado_id"], r["classe"], r["video"],
                    float(r["segundo_inicio"]), float(r["segundo_fim"]),
                    float(r["rep_segundo"]), r["lado"], float(r["conf"]),
                    float(r["area_fracao"]), int(r["n_deteccoes"]),
                    float(r["estacao_camera_m"]), float(r["lat_camera"]),
                    float(r["lon_camera"])])

    files = {}
    for p in sorted(os.listdir(a.png)):
        m = re.match(r"(.+)_(inicio|meio|fim|unico)\.png$", p)
        if m:
            files.setdefault(m.group(1), []).append((ORDER[m.group(2)], m.group(2), p))
    ids = {r[0] for r in raw}
    if set(files) != ids:
        sys.exit(f"divergência imagens×CSV: sem imagem={sorted(ids-set(files))} "
                 f"órfãs={sorted(set(files)-ids)}")
    total_img = sum(len(v) for v in files.values())

    from PIL import Image
    man = {}
    for id_, lst in files.items():
        arr = []
        for _, tag, p in sorted(lst):
            im = Image.open(os.path.join(a.png, p))
            w, h = im.size
            if a.modo == "relativo":
                url = "png/" + p
            else:
                im2 = im.convert("RGB")
                im2.thumbnail((1600, 1600))
                b = io.BytesIO()
                im2.save(b, "WEBP", quality=82)
                url = "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
                w, h = im2.size
            arr.append({"name": p, "tag": tag, "url": url, "w": w, "h": h})
        man[id_] = arr

    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "template_triagem.html"), encoding="utf-8").read()
    prio = [x for x in a.prio.split(",") if x]
    nota = ("PNG nativo da pasta png/ ao lado deste arquivo" if a.modo == "relativo"
            else "embutidas em WebP q82, máx. 1600 px; PNG nativo fica no kit")
    html = (tpl.replace("const RAW = []; /* __RAW__ */",
                        "const RAW = " + json.dumps(raw) + ";")
               .replace("const IMGS_ALL={}; /* __IMGS_ALL__ */",
                        "const IMGS_ALL=" + json.dumps(man) + ";")
               .replace("const PRIO=[]; /* __PRIO__ */",
                        "const PRIO=" + json.dumps(prio) + ";")
               .replace("__TOTAL__", str(len(raw)))
               .replace("__N_POSTE__", str(sum(1 for r in raw if r[1] == "poste_caido")))
               .replace("__SUBTITULO__", a.subtitulo)
               .replace("__NOTA_IMAGENS__", nota))
    open(a.saida, "w", encoding="utf-8").write(html)
    print(f"{a.saida}: {len(raw)} aglomerados, {total_img} imagens, "
          f"{os.path.getsize(a.saida)} bytes, modo {a.modo}")


if __name__ == "__main__":
    main()
