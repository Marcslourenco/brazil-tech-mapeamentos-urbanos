#!/usr/bin/env python3
"""Fusao intra-passada da Av. Dudu Ferraz com estacao GPS em metros reais.

Passada unica (subida centro->bairro, original 1920x1080). Nao e fusao
entre passadas: singleton entre passadas e casamento por contexto ficam
para a descida. O CSV de deteccoes nao guarda recorte/bbox completo, logo
contexto do entorno NAO e aplicado aqui (declarado, nao simulado).

Estacao: distancia acumulada (haversine) ao longo do track GPS 1 Hz,
interpolada no instante do frame. Inicio do video 19:50:10Z (nome do
arquivo, incerteza ~2 s declarada no relatorio de 25/12). Nenhuma
coordenada sai no resumo JSON; coordenadas so no CSV privado de
verificacao de campo do coletor.
"""
from __future__ import annotations

import csv
import json
import math
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

BASE = Path("/home/hatch/workspace/brazil-tech-mapeamentos")
PRIV = BASE / "avenida_2026-12-24/privado"
DETS = PRIV / "deteccoes_comparacao_1080_vs_854.csv"
GPX = PRIV / "log_avenida.gpx"
OUT_CSV = Path(
    "/home/hatch/workspace/your_files/brazil-tech/"
    "verificacao_campo_avenida_2026-12-25.csv")
OUT_JSON = PRIV / "fusao_avenida_gps_resumo.json"
T0 = datetime(2026, 12, 24, 19, 50, 10, tzinfo=timezone.utc).timestamp()
CUT = 290.9
CONF_MIN = 0.25


def haversine_m(a, b):
    r = 6371008.8
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp = math.radians(b[0] - a[0])
    dl = math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def load_track():
    root = ET.parse(GPX).getroot()
    ns = {"g": root.tag.split("}")[0].strip("{")}
    pts = []
    for p in root.findall(".//g:trkpt", ns):
        t = datetime.fromisoformat(
            p.findtext("g:time", namespaces=ns).replace("Z", "+00:00")).timestamp()
        pts.append((t, float(p.get("lat")), float(p.get("lon"))))
    pts.sort()
    return pts


def interp(pts, t_abs):
    """Lat/lon interpolados e estacao acumulada desde T0 (metros)."""
    # estacao acumulada pre-computada a partir do ponto em T0
    return _interp_cache(pts, t_abs)


_CACHE = {}


def _interp_cache(pts, t_abs):
    if "cum" not in _CACHE:
        # ponto interpolado em T0 como origem da estacao
        def raw(t):
            if t <= pts[0][0]:
                return pts[0][1], pts[0][2]
            if t >= pts[-1][0]:
                return pts[-1][1], pts[-1][2]
            lo, hi = 0, len(pts) - 1
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if pts[mid][0] <= t:
                    lo = mid
                else:
                    hi = mid
            (ta, la, loa), (tb, lb, lob) = pts[lo], pts[hi]
            f = 0.0 if tb == ta else (t - ta) / (tb - ta)
            return la + f * (lb - la), loa + f * (lob - loa)
        _CACHE["raw"] = raw
        # serie de estacao nos pontos do log dentro da janela
        serie = [(T0, raw(T0))]
        serie += [(t, (la, lo)) for t, la, lo in pts if T0 < t <= T0 + CUT]
        cum = [0.0]
        for i in range(1, len(serie)):
            cum.append(cum[-1] + haversine_m(serie[i - 1][1], serie[i][1]))
        _CACHE["serie"] = serie
        _CACHE["cum"] = cum
    raw, serie, cum = _CACHE["raw"], _CACHE["serie"], _CACHE["cum"]
    lat, lon = raw(t_abs)
    if t_abs <= serie[0][0]:
        est = 0.0
    elif t_abs >= serie[-1][0]:
        est = cum[-1]
    else:
        lo, hi = 0, len(serie) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if serie[mid][0] <= t_abs:
                lo = mid
            else:
                hi = mid
        ta, tb = serie[lo][0], serie[hi][0]
        f = 0.0 if tb == ta else (t_abs - ta) / (tb - ta)
        est = cum[lo] + f * (cum[hi] - cum[lo])
    return lat, lon, est


def trecho(t):
    if t < 45:
        return "0-45s"
    if t < 185:
        return "45-185s"
    return "185-290.9s"


def load_dets():
    rows = []
    with open(DETS, newline="") as f:
        for r in csv.DictReader(f):
            if r["fonte"] != "original_1080p" or float(r["conf"]) < CONF_MIN:
                continue
            t = float(r["t_s"])
            lat, lon, est = interp(load_track_cached(), T0 + t)
            rows.append({**r, "t": t, "conf_f": float(r["conf"]),
                         "cx": float(r["cx_rel"]), "area": float(r["area_rel"]),
                         "lat": lat, "lon": lon, "estacao_m": est,
                         "trecho2": trecho(t)})
    return rows


_TRACK = None


def load_track_cached():
    global _TRACK
    if _TRACK is None:
        _TRACK = load_track()
    return _TRACK


def lado_resolvido(track):
    lat = [d for d in track if d["lado"] != "centro"]
    if not lat:
        return "indeterminado"
    peso = Counter()
    for d in lat:
        peso[d["lado"]] += d["conf_f"]
    return peso.most_common(1)[0][0]


def rastrear(dets, gate_m):
    """Associacao sequencial intra-passada.

    Porta de estacao relativa a escala local: avanco permitido =
    max(gate_m, 2.5 x passo mediano recente do track) limitado a 25 m.
    Centro = lado indeterminado: pode juntar a qualquer track compativel;
    lateral nao junta a track de lado oposto resolvido. Associacao com
    segundo candidato quase empatado e marcada ambigua (entra no teto).
    """
    tracks, ambiguas = [], 0
    for d in sorted(dets, key=lambda x: (x["t"], -x["conf_f"])):
        cand = []
        for i, tr in enumerate(tracks):
            last = tr[-1]
            dt = d["t"] - last["t"]
            if dt <= 0 or dt > 2.0:
                continue
            avanco = d["estacao_m"] - last["estacao_m"]
            passos = [tr[k]["estacao_m"] - tr[k - 1]["estacao_m"]
                      for k in range(1, len(tr))]
            passo_med = sorted(passos)[len(passos) // 2] if passos else gate_m
            porta = min(25.0, max(gate_m, 2.5 * passo_med))
            if avanco < -2.0 or avanco > porta:
                continue
            lr = lado_resolvido(tr)
            if d["lado"] != "centro" and lr not in ("indeterminado", d["lado"]):
                continue
            dcx = abs(d["cx"] - last["cx"])
            if dcx > 0.30:
                continue
            # custo: deslocamento no quadro + avanco normalizado pela porta
            cand.append((dcx + 0.5 * max(avanco, 0.0) / porta, i))
        if not cand:
            tracks.append([d])
            continue
        cand.sort()
        if len(cand) > 1 and cand[1][0] - cand[0][0] < 0.03:
            ambiguas += 1
        tracks[cand[0][1]].append(d)
    return tracks, ambiguas


def resumir(tracks, ambiguas):
    def chave(tr):
        maior = max(tr, key=lambda d: d["conf_f"])
        return maior["trecho2"], lado_resolvido(tr)
    grupos = defaultdict(lambda: {"piso": 0, "pontual": 0, "teto": 0})
    for tr in tracks:
        g = grupos[chave(tr)]
        g["teto"] += 1
        if len(tr) >= 2:
            g["pontual"] += 1
        if len(tr) >= 3 and lado_resolvido(tr) != "indeterminado":
            g["piso"] += 1
    total = {"piso": sum(g["piso"] for g in grupos.values()),
             "pontual": sum(g["pontual"] for g in grupos.values()),
             "teto": sum(g["teto"] for g in grupos.values()) + ambiguas}
    total["largura"] = total["teto"] - total["piso"]
    por = {f"{tr}|{lado}": {**g, "largura": g["teto"] - g["piso"]}
           for (tr, lado), g in sorted(grupos.items())}
    return {"total": total, "por_trecho_lado": por,
            "tracks": len(tracks), "associacoes_ambiguas": ambiguas,
            "singletons": sum(1 for tr in tracks if len(tr) == 1),
            "tracks_2mais": sum(1 for tr in tracks if len(tr) >= 2),
            "tracks_3mais_lado_resolvido": total["piso"]}


def clusters(rows, raio_m=15.0):
    """Agrupa deteccoes da mesma classe por proximidade de estacao."""
    out = []
    for r in sorted(rows, key=lambda x: x["estacao_m"]):
        if out and r["estacao_m"] - out[-1][-1]["estacao_m"] <= raio_m:
            out[-1].append(r)
        else:
            out.append([r])
    return out


def main():
    dets = load_dets()
    arvores = [d for d in dets if d["modelo"] == "v3" and d["classe"] == "arvore"]
    resumo = {"metodo": "estacao GPS metros reais, passada unica, conf>=0.25, "
                        "original 1920x1080; piso=tracks>=3 dets lado resolvido, "
                        "pontual=tracks>=2, teto=todos tracks+ambiguas; "
                        "estimativa NAO validada, posicao nao resolvida",
              "deteccoes_arvore": len(arvores), "sensibilidade_gate_m": {}}
    for gate in (8.0, 12.0, 18.0):
        tracks, amb = rastrear(arvores, gate)
        resumo["sensibilidade_gate_m"][str(gate)] = resumir(tracks, amb)
    resumo["principal_gate_12m"] = resumo["sensibilidade_gate_m"]["12.0"]

    # --- candidatos para verificacao de campo (CSV privado) ---
    poste = [d for d in dets if d["classe"] == "poste_caido"]
    galhos = [d for d in dets if d["classe"] == "galhos_fios"]
    buraco = sorted((d for d in dets if d["classe"] == "buraco_asfalto"),
                    key=lambda d: -d["conf_f"])[:5]
    sel = ([("poste_caido_candidato_classe_reprovada", d) for d in poste]
           + [("galhos_fios_candidato_portao_semantica", d) for d in galhos]
           + [("buraco_asfalto_maior_confianca", d) for d in buraco])
    sel.sort(key=lambda x: x[1]["t"])
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_CSV, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "tipo_candidato", "segundo_video", "estacao_m",
                    "latitude_gps_interpolada", "longitude_gps_interpolada",
                    "confianca", "area_relativa_caixa", "lado_quadro",
                    "trecho", "resolucao_origem", "verificacao_campo",
                    "observacao"])
        for i, (tipo, d) in enumerate(sel, 1):
            w.writerow([i, tipo, d["t"], round(d["estacao_m"], 1),
                        round(d["lat"], 6), round(d["lon"], 6), d["conf_f"],
                        d["area"], d["lado"], d["trecho2"], "1920x1080",
                        "", "candidato, nao ocorrencia confirmada"
                        + ("; carro parado no inicio, ponto=origem da rota"
                           if d["estacao_m"] < 1 else "")])
    # agrupamento espacial (sem coordenadas no resumo)
    agr = {}
    for nome, rows in (("poste_caido", poste), ("galhos_fios", galhos)):
        cl = clusters(rows)
        agr[nome] = {"deteccoes": len(rows), "aglomerados_15m": len(cl),
                     "tamanhos": [len(c) for c in cl],
                     "trechos": dict(Counter(d["trecho2"] for d in rows)),
                     "lados": dict(Counter(d["lado"] for d in rows)),
                     "estacoes_m": [round(c[0]["estacao_m"], 1) for c in cl]}
    if poste and galhos:
        agr["distancia_min_poste_galhos_m"] = round(min(
            abs(p["estacao_m"] - g["estacao_m"]) for p in poste for g in galhos), 1)
    resumo["candidatos"] = agr
    resumo["csv_verificacao"] = {"linhas": len(sel), "arquivo": OUT_CSV.name}
    OUT_JSON.write_text(json.dumps(resumo, indent=1, ensure_ascii=False))
    print(json.dumps(resumo, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
