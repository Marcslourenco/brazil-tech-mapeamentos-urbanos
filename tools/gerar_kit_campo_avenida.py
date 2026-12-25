#!/usr/bin/env python3
"""Gera kit privado de verificacao de campo da Av. Dudu Ferraz.

Entradas privadas (video original, CSV de candidatos e GPX) nao sao
publicadas. Saidas: prancha PNG/PDF com recortes e desfoque automatico de
pessoas/veiculos, folha HTML preenchivel, mapa SVG/HTML offline, KML da
janela util e CSV de retorno. Coordenada de candidato = posicao da camera
no frame, nao do objeto; busca e janela a frente no sentido centro->bairro.
"""
from __future__ import annotations

import csv
import html
import json
import math
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

import cv2
from PIL import Image, ImageDraw, ImageFont

BASE = Path.home() / "workspace/brazil-tech-mapeamentos"
VIDEO = BASE / "avenida_2026-12-24/privado/original/VID_20261224_165010.mp4"
MODELO = BASE / "avenida_2026-12-24/privado/f12/best.pt"
COCO = BASE / "f1/yolo11n-seg.pt"
GPX = BASE / "avenida_2026-12-24/privado/log_avenida.gpx"
CSV_IN = Path.home() / "workspace/your_files/brazil-tech/verificacao_campo_avenida_2026-12-25.csv"
OUT = Path.home() / "workspace/your_files/brazil-tech/campo_avenida_2026-12-25"
CLASSES = {
    "poste_caido_candidato_classe_reprovada": "poste_caido",
    "galhos_fios_candidato_portao_semantica": "galhos_fios",
    "buraco_asfalto_maior_confianca": "buraco_asfalto",
}
PARADAS = [[1], [2, 3, 4, 5, 6, 7], [8], [9], [10, 11], [12], [13, 14, 15]]
INICIO_VIDEO_UTC = datetime(2026, 12, 24, 19, 50, 10, tzinfo=timezone.utc)
CORTE_S = 290.9


def fonte(tamanho: int, negrito: bool = False) -> ImageFont.ImageFont:
    candidatos = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if negrito
        else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for caminho in candidatos:
        if Path(caminho).exists():
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def ler_candidatos() -> list[dict]:
    with CSV_IN.open(newline="", encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    for r in linhas:
        r["id"] = int(r["id"])
        r["segundo_video"] = float(r["segundo_video"])
        r["estacao_m"] = float(r["estacao_m"])
        r["latitude"] = float(r["latitude_gps_interpolada"])
        r["longitude"] = float(r["longitude_gps_interpolada"])
        r["confianca"] = float(r["confianca"])
        r["area_relativa_caixa"] = float(r["area_relativa_caixa"])
        r["classe_modelo"] = CLASSES[r["tipo_candidato"]]
    return linhas


def caixa_candidata(modelo, frame, cand: dict) -> tuple[tuple[int, int, int, int], dict]:
    """Reexecuta F1.2 no frame e casa classe/conf/area com o CSV entregue."""
    resultado = modelo.predict(frame, conf=0.05, iou=0.45, imgsz=640, verbose=False)[0]
    h, w = frame.shape[:2]
    opcoes = []
    for caixa in resultado.boxes:
        classe = resultado.names[int(caixa.cls[0])]
        if classe != cand["classe_modelo"]:
            continue
        x1, y1, x2, y2 = [float(v) for v in caixa.xyxy[0].tolist()]
        conf = float(caixa.conf[0])
        area = max(0.0, x2 - x1) * max(0.0, y2 - y1) / (w * h)
        cx = (x1 + x2) / 2 / w
        # CSV nao guardou cy/w/h; conf+area sao a chave de casamento.
        erro = abs(conf - cand["confianca"]) * 3 + abs(area - cand["area_relativa_caixa"]) * 8
        opcoes.append((erro, (round(x1), round(y1), round(x2), round(y2)), conf, area, cx))
    if not opcoes:
        raise RuntimeError(f"candidato {cand['id']}: classe nao reencontrada no frame")
    erro, caixa, conf, area, cx = min(opcoes)
    return caixa, {"erro_casamento": erro, "conf_reexecucao": conf,
                   "area_reexecucao": area, "cx_reexecucao": cx}


def desfocar(frame, modelo_coco):
    """Desfoca pessoas/veiculos inteiros (placas e rostos dentro deles)."""
    saida = frame.copy()
    resultado = modelo_coco.predict(frame, conf=0.08, imgsz=1280, verbose=False)[0]
    sensiveis = {"person", "bicycle", "car", "motorcycle", "bus", "truck"}
    n = 0
    for caixa in resultado.boxes:
        if resultado.names[int(caixa.cls[0])] not in sensiveis:
            continue
        x1, y1, x2, y2 = [int(v) for v in caixa.xyxy[0].tolist()]
        margem_x, margem_y = int((x2 - x1) * 0.08) + 4, int((y2 - y1) * 0.08) + 4
        x1, y1 = max(0, x1 - margem_x), max(0, y1 - margem_y)
        x2, y2 = min(frame.shape[1], x2 + margem_x), min(frame.shape[0], y2 + margem_y)
        trecho = saida[y1:y2, x1:x2]
        if trecho.size:
            k = max(31, (min(trecho.shape[:2]) // 8) | 1)
            saida[y1:y2, x1:x2] = cv2.GaussianBlur(trecho, (k, k), 0)
            n += 1
    # Segunda camada para rostos nao cobertos pela caixa de pessoa, se a
    # instalacao do OpenCV ainda expuser Haar (removido em versoes novas).
    if hasattr(cv2, "CascadeClassifier"):
        cascata = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        cinza = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        for x, y, w, h in cascata.detectMultiScale(cinza, 1.1, 5, minSize=(24, 24)):
            trecho = saida[y:y + h, x:x + w]
            saida[y:y + h, x:x + w] = cv2.GaussianBlur(trecho, (51, 51), 0)
            n += 1
    return saida, n


def recorte(frame, caixa) -> Image.Image:
    h, w = frame.shape[:2]
    x1, y1, x2, y2 = caixa
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    largura = min(w, max(980, (x2 - x1) * 3.2))
    altura = min(h, max(620, (y2 - y1) * 1.65, largura * 0.68))
    rx1 = int(min(max(0, cx - largura / 2), w - largura))
    ry1 = int(min(max(0, cy - altura / 2), h - altura))
    rx2, ry2 = int(rx1 + largura), int(ry1 + altura)
    img = Image.fromarray(cv2.cvtColor(frame[ry1:ry2, rx1:rx2], cv2.COLOR_BGR2RGB))
    desenho = ImageDraw.Draw(img)
    desenho.rectangle([x1 - rx1, y1 - ry1, x2 - rx1, y2 - ry1],
                      outline=(255, 45, 45), width=max(4, img.width // 180))
    return img


def prancha(candidatos, imagens, caminho_png, caminho_pdf):
    folhas = []
    for inicio in (0, 8):
        grupo = list(zip(candidatos, imagens))[inicio:inicio + 8]
        folha = Image.new("RGB", (2480, 3508), "white")
        d = ImageDraw.Draw(folha)
        d.text((70, 45), "VERIFICACAO DE CAMPO - Av. Dudu Ferraz - PRIVADO",
               fill=(20, 20, 20), font=fonte(54, True))
        d.text((70, 115),
               "Candidatos, nao ocorrencias. Coordenada = camera; varrer janela a frente "
               "centro->bairro. Desfoque automatico: conferir antes de compartilhar.",
               fill=(70, 70, 70), font=fonte(31))
        for i, (cand, img) in enumerate(grupo):
            col, lin = i % 2, i // 2
            x, y = 70 + col * 1200, 190 + lin * 815
            titulo = (f"ID {cand['id']} | {cand['classe_modelo']} | {cand['segundo_video']:.2f} s | "
                      f"{cand['lado_quadro']} | conf {cand['confianca']:.3f} | "
                      f"area {cand['area_relativa_caixa'] * 100:.2f}%")
            d.text((x, y), titulo, fill=(160, 0, 0), font=fonte(29, True))
            mini = img.copy()
            mini.thumbnail((1130, 735))
            folha.paste(mini, (x, y + 55))
        folhas.append(folha)
    folhas[0].save(caminho_png)
    folhas[1].save(OUT / "prancha_recortes_2.png")
    folhas[0].save(caminho_pdf, "PDF", resolution=200, save_all=True,
                   append_images=[folhas[1]])


def paradas(candidatos):
    por_id = {c["id"]: c for c in candidatos}
    saida = []
    for numero, ids in enumerate(PARADAS, 1):
        itens = [por_id[i] for i in ids]
        pequena = any(c["area_relativa_caixa"] < 0.01 for c in itens)
        janela = 80 if pequena else 50
        saida.append({
            "numero": numero, "ids": ids, "itens": itens,
            "latitude": itens[0]["latitude"], "longitude": itens[0]["longitude"],
            "estacao_inicial_m": min(c["estacao_m"] for c in itens),
            "estacao_final_m": max(c["estacao_m"] for c in itens),
            "janela_apos_ultimo_m": janela,
            "varrer_ate_estacao_m": max(c["estacao_m"] for c in itens) + janela,
            "acesso": "a pe" if numero <= 3 else "carro, parar fora da pista",
        })
    return saida


def folha_html(lista_paradas):
    blocos = []
    for p in lista_paradas:
        coord = f"{p['latitude']:.6f},{p['longitude']:.6f}"
        ids = ", ".join(str(i) for i in p["ids"])
        detalhes = "; ".join(
            f"ID {c['id']} {c['classe_modelo']} lado {c['lado_quadro']} "
            f"estacao {c['estacao_m']:.0f} m" for c in p["itens"])
        blocos.append(f"""
<section><h2>Parada {p['numero']} - IDs {ids}</h2>
<p><b>Coordenada da camera:</b> <code>{coord}</code>
<button type="button" onclick="navigator.clipboard.writeText('{coord}')">copiar</button>
<a href="https://www.google.com/maps/search/?api=1&query={coord}">abrir mapa</a></p>
<p>Estacoes {p['estacao_inicial_m']:.0f}-{p['estacao_final_m']:.0f} m. Varrer a frente
centro-&gt;bairro ate estacao {p['varrer_ate_estacao_m']:.0f} m
({p['janela_apos_ultimo_m']} m apos o ultimo candidato). Acesso: {p['acesso']}.</p>
<p>{html.escape(detalhes)}</p>
<label>Resultado <select name="resultado_{p['numero']}">
<option value="">selecione</option><option>ha</option>
<option>nao localizado</option><option>nao ha (janela varrida)</option></select></label>
<label>Metros efetivamente varridos <input name="metros_{p['numero']}" type="number" min="0" step="1"></label>
<label>O que existe no ponto <textarea name="existe_{p['numero']}" rows="3"></textarea></label>
<label>Foto (nome/numero) <input name="foto_{p['numero']}"></label>
<label>Hora <input name="hora_{p['numero']}" type="time"></label></section>""")
    return f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Verificacao de campo - Dudu Ferraz</title>
<style>body{{font-family:system-ui;margin:16px;line-height:1.45;max-width:760px}}
section{{border:1px solid #999;border-radius:12px;padding:14px;margin:16px 0}}
label{{display:block;margin:12px 0}}input,select,textarea{{width:100%;font-size:17px;padding:9px}}
button{{font-size:16px;padding:8px 12px}}.aviso{{background:#fff3cd;padding:12px;border-radius:10px}}
</style><h1>Verificacao de campo - Av. Dudu Ferraz</h1>
<p class="aviso"><b>Privado.</b> Candidatos, nao ocorrencias. Coordenada e da camera,
nao do objeto. Nao ver no ponto = <b>nao localizado</b> ate varrer a janela.
Lado do quadro e relativo a subida; descendo inverte. Fotografar buraco da
calcada/canteiro; nao entrar na pista nem parar na via.</p>
<h2>Escala (da calcada, sem entrar na pista)</h2>
<label>Faixa de pedestre: largura total medida (m) <input name="faixa_total_m" type="number" step="0.01"></label>
<label>Espacamento de 2-3 listras na borda (m cada) <input name="faixa_listras_m"></label>
<label>Largura faixa gramada/canteiro_central (m) <input name="largura_canteiro_central_m" type="number" step="0.01"></label>
<label>Largura calcada lado A / lado B (m) <input name="largura_calcadas_m"></label>
<label>Referencia, instrumento e incerteza <textarea name="escala_nota" rows="3"></textarea></label>
{''.join(blocos)}
<button type="button" onclick="exportar()">Exportar respostas JSON</button>
<script>
const campos=[...document.querySelectorAll('input,select,textarea')];
campos.forEach(c=>{{c.value=localStorage.getItem('campo-'+c.name)||'';
c.addEventListener('input',()=>localStorage.setItem('campo-'+c.name,c.value));}});
function exportar(){{const dados={{}};campos.forEach(c=>dados[c.name]=c.value);
const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(
[JSON.stringify(dados,null,2)],{{type:'application/json'}}));
a.download='retorno_campo_avenida_2026-12-25.json';a.click();}}
</script></html>"""


def ler_track():
    raiz = ET.parse(GPX).getroot()
    ns_uri = raiz.tag.split("}")[0].strip("{")
    ns = {"g": ns_uri}
    pontos = []
    for p in raiz.findall(".//g:trkpt", ns):
        tempo = datetime.fromisoformat(p.findtext("g:time", namespaces=ns).replace("Z", "+00:00"))
        if INICIO_VIDEO_UTC <= tempo <= INICIO_VIDEO_UTC + timedelta(seconds=CORTE_S):
            pontos.append((float(p.attrib["lat"]), float(p.attrib["lon"]), tempo))
    return pontos


def mapa_html(candidatos, track):
    todos = [(lat, lon) for lat, lon, _ in track] + [
        (c["latitude"], c["longitude"]) for c in candidatos]
    lat0 = sum(p[0] for p in todos) / len(todos)
    xs = [(lon - todos[0][1]) * 111320 * math.cos(math.radians(lat0)) for _, lon in todos]
    ys = [(lat - todos[0][0]) * 110540 for lat, _ in todos]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    escala = min(900 / max(1, maxx - minx), 1250 / max(1, maxy - miny))

    def xy(lat, lon):
        x = 70 + ((lon - todos[0][1]) * 111320 * math.cos(math.radians(lat0)) - minx) * escala
        y = 1320 - ((lat - todos[0][0]) * 110540 - miny) * escala
        return x, y

    linha = " ".join(f"{xy(lat, lon)[0]:.1f},{xy(lat, lon)[1]:.1f}" for lat, lon, _ in track)
    pinos = []
    for c in candidatos:
        x, y = xy(c["latitude"], c["longitude"])
        pinos.append(f'<g><circle cx="{x:.1f}" cy="{y:.1f}" r="17" fill="#c00" '
                     f'stroke="white" stroke-width="3"/><text x="{x:.1f}" y="{y + 6:.1f}" '
                     f'text-anchor="middle" fill="white" font-size="18" '
                     f'font-weight="bold">{c["id"]}</text></g>')
    barra = 200 * escala
    return f"""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mapa privado - candidatos Dudu Ferraz</title>
<style>body{{font-family:system-ui;margin:12px}}svg{{width:100%;height:auto;background:#f4f6f2}}</style>
<h1>Candidatos Av. Dudu Ferraz - privado</h1>
<p>Track GPS da janela util do video (0-290,9 s) e 15 pinos por ID. Pino = posicao
da camera no frame, nao do objeto. Sem mapa-base externo; norte para cima.</p>
<svg viewBox="0 0 1040 1400" role="img" aria-label="Track e pinos">
<polyline points="{linha}" fill="none" stroke="#1769aa" stroke-width="6"/>
{''.join(pinos)}
<g font-size="24"><text x="960" y="55">N</text><path d="M970 120 L970 65 M955 85 L970 60 L985 85"
stroke="#111" fill="none" stroke-width="4"/>
<line x1="70" y1="1360" x2="{70 + barra:.1f}" y2="1360" stroke="#111" stroke-width="6"/>
<text x="70" y="1335">200 m aprox.</text></g></svg></html>"""


def kml(candidatos, track):
    coords = " ".join(f"{lon:.7f},{lat:.7f},0" for lat, lon, _ in track)
    pinos = "".join(f"""<Placemark><name>ID {c['id']} {c['classe_modelo']}</name>
<description>Camera no frame {c['segundo_video']:.2f}s; candidato nao confirmado;
varrer janela a frente centro-bairro; lado {c['lado_quadro']}.</description>
<Point><coordinates>{c['longitude']:.7f},{c['latitude']:.7f},0</coordinates></Point>
</Placemark>""" for c in candidatos)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2"><Document>
<name>Candidatos Dudu Ferraz - privado</name>
<Placemark><name>Track janela util 0-290,9s</name><LineString>
<coordinates>{coords}</coordinates></LineString></Placemark>{pinos}
</Document></kml>"""


def csv_retorno(candidatos, lista_paradas):
    parada_por_id = {i: p["numero"] for p in lista_paradas for i in p["ids"]}
    caminho = OUT / "retorno_campo_avenida_2026-12-25.csv"
    campos = ["id", "parada", "tipo_candidato", "segundo_video", "estacao_m",
              "latitude_camera", "longitude_camera", "lado_quadro",
              "classificacao_campo", "metros_varridos", "o_que_existe",
              "foto", "hora", "proposta_exemplo_negativo"]
    with caminho.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos)
        w.writeheader()
        for c in candidatos:
            w.writerow({"id": c["id"], "parada": parada_por_id[c["id"]],
                        "tipo_candidato": c["tipo_candidato"],
                        "segundo_video": c["segundo_video"], "estacao_m": c["estacao_m"],
                        "latitude_camera": c["latitude"], "longitude_camera": c["longitude"],
                        "lado_quadro": c["lado_quadro"]})


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--so-mapa", action="store_true",
                        help="regenera mapa/KML/folha sem reextrair frames")
    args = parser.parse_args()
    from ultralytics import YOLO

    OUT.mkdir(parents=True, exist_ok=True)
    candidatos = ler_candidatos()
    if args.so_mapa:
        lista = paradas(candidatos)
        track = ler_track()
        (OUT / "folha_campo_preenchivel.html").write_text(folha_html(lista), encoding="utf-8")
        (OUT / "mapa_candidatos_track.html").write_text(
            mapa_html(candidatos, track), encoding="utf-8")
        (OUT / "candidatos_track_janela_util.kml").write_text(
            kml(candidatos, track), encoding="utf-8")
        csv_retorno(candidatos, lista)
        auditoria_path = OUT / "auditoria_recortes.json"
        auditoria = json.loads(auditoria_path.read_text(encoding="utf-8")) \
            if auditoria_path.exists() else {}
        auditoria["pontos_track_janela_util"] = len(track)
        auditoria_path.write_text(json.dumps(auditoria, ensure_ascii=False, indent=2),
                                  encoding="utf-8")
        print(json.dumps({"saida": str(OUT), "track": len(track)}, ensure_ascii=False))
        return
    modelo, coco = YOLO(str(MODELO)), YOLO(str(COCO))
    cap = cv2.VideoCapture(str(VIDEO))
    if not cap.isOpened():
        raise RuntimeError(f"nao abriu {VIDEO}")
    fps = cap.get(cv2.CAP_PROP_FPS)
    cap.release()
    # A rodada que gerou o CSV amostrou 1 a cada 12 frames e rotulou
    # t=indice/fps. Extrair esses indices exatos em PNG: seek do OpenCV em
    # HEVC cai no frame vizinho e JPEG muda a confianca da caixa.
    indices = [round(c["segundo_video"] * fps / 12) * 12 for c in candidatos]
    imagens, auditoria = [], []
    with tempfile.TemporaryDirectory() as tmp:
        seletor = "+".join(f"eq(n\\,{i})" for i in indices)
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(VIDEO),
             "-vf", f"select='{seletor}'", "-fps_mode", "vfr",
             str(Path(tmp) / "frame_%03d.png")],
            check=True)
        arquivos = sorted(Path(tmp).glob("frame_*.png"))
        if len(arquivos) != len(candidatos):
            raise RuntimeError(f"ffmpeg extraiu {len(arquivos)} de {len(candidatos)} frames")
        for cand, arquivo in zip(candidatos, arquivos):
            frame = cv2.imread(str(arquivo))
            if frame is None:
                raise RuntimeError(f"frame ID {cand['id']} nao decodificou")
            caixa, casamento = caixa_candidata(modelo, frame, cand)
            limpo, n_desfoque = desfocar(frame, coco)
            imagens.append(recorte(limpo, caixa))
            auditoria.append({"id": cand["id"], "caixa_xyxy": caixa,
                              "desfoques_aplicados": n_desfoque, **casamento})
    prancha(candidatos, imagens, OUT / "prancha_recortes_1.png",
            OUT / "prancha_recortes_candidatos.pdf")
    lista = paradas(candidatos)
    (OUT / "folha_campo_preenchivel.html").write_text(folha_html(lista), encoding="utf-8")
    track = ler_track()
    (OUT / "mapa_candidatos_track.html").write_text(mapa_html(candidatos, track), encoding="utf-8")
    (OUT / "candidatos_track_janela_util.kml").write_text(kml(candidatos, track), encoding="utf-8")
    csv_retorno(candidatos, lista)
    (OUT / "auditoria_recortes.json").write_text(json.dumps({
        "resolucao_origem": "1920x1080", "candidatos": len(candidatos),
        "pontos_track_janela_util": len(track), "paradas": [
            {k: v for k, v in p.items() if k != "itens"} for p in lista],
        "casamentos": auditoria,
        "lgpd": "desfoque automatico pessoas/veiculos; entrega privada; conferir antes de compartilhar",
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"saida": str(OUT), "candidatos": len(candidatos),
                      "track": len(track), "paradas": len(lista)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
