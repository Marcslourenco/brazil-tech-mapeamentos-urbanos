#!/usr/bin/env python3
"""Itens D+E (ordem Marcos 24/12/2026) sobre tracking_fusao_v3.py.

D1 varredura de tolerancia |delta s| (estacao-proxy = tempo, sem GPS);
D2 confirmacao singleton x singleton entre passadas;
D3 faixa central incluida no rastreio (lado resolvido pelo frame lateral);
D4 discriminador por contexto (histograma do recorte dilatado 2x);
E  intervalo piso/pontual/teto por trecho (lado x terco da estacao-proxy).

PREMISSA CORRIGIDA (24/12): o espacamento entre arvores e AGRUPADO
(grupos com <1 m entre vizinhas e trechos vazios). NUNCA usar
espacamento medio/tipico como parametro de casamento, tolerancia ou
densidade esperada: media sobre distribuicao agrupada casa arvores
distintas dentro do grupo e inventa arvore no trecho vazio. Tolerancia
aqui e sobre o erro da estacao-proxy, nao sobre espacamento. A
distribuicao empirica de espacamento (por trecho/face) e PENDENTE do
coletor/campo; nao estimada neste script. (Nota: o comentario antigo em
fusao_faixas.py "12 m ~ espacamento tipico" fica SUPERADO por esta
premissa; tolerancia longitudinal la deve ser calibrada pelo erro de
posicao, nao por espacamento.)

IDF1/ID-switch NAO computaveis: sem identidade ground-truth por arvore.
Frames privados: so histogramas numericos saem; nenhum frame publicado.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tracking_fusao_v3 as base  # noqa: E402

TOLERANCIAS = (0.02, 0.03, 0.05, 0.12)
LADOS = ("impar", "par")


def intervalo(desc: list[dict], sub: list[dict],
              pares: list[tuple[int, int, float]]) -> dict:
    """Piso=max(desc,sub), teto=soma, pontual=uniao apos casamento (B5).

    Piso/teto nao dependem da tolerancia; so pontual (e casados) muda.
    Largura = teto-piso, portanto invariante na varredura D1.
    """
    por_lado, tot = {}, {"piso": 0, "pontual": 0, "teto": 0, "casados": 0}
    for lado in LADOS:
        d = sum(1 for t in desc if t["lado"] == lado)
        s = sum(1 for t in sub if t["lado"] == lado)
        m = sum(1 for i, _j, _dl in pares if desc[i]["lado"] == lado)
        por_lado[lado] = {"descida": d, "subida": s, "casados": m,
                          "piso": max(d, s), "pontual": d + s - m,
                          "teto": d + s, "largura": d + s - max(d, s)}
        for k in ("piso", "pontual", "teto"):
            tot[k] += por_lado[lado][k]
        tot["casados"] += m
    tot["largura"] = tot["teto"] - tot["piso"]
    return {"por_lado": por_lado, "total": tot}


def casar(desc: list[dict], sub: list[dict], aceita) -> list[tuple]:
    """Guloso pelo menor |delta s| entre pares aceitos por `aceita(a,b,delta)`."""
    cand = []
    for i, a in enumerate(desc):
        for j, b in enumerate(sub):
            if a["lado"] != b["lado"]:
                continue
            delta = round(abs(a["s_maior_area"] - b["s_maior_area"]), 10)  # sem artefato float (0.75-0.72)
            if aceita(a, b, delta):
                cand.append((delta, i, j))
    cand.sort()
    ua, ub, pares = set(), set(), []
    for delta, i, j in cand:
        if i in ua or j in ub:
            continue
        ua.add(i)
        ub.add(j)
        pares.append((i, j, round(delta, 4)))
    return pares


# ---------------------------------------------------------------- D1
def d1(desc, sub) -> dict:
    out = {}
    for tol in TOLERANCIAS:
        pares = casar(desc, sub, lambda a, b, d, t=tol: d <= t)
        out[f"tol_{tol:.2f}"] = {**intervalo(desc, sub, pares),
                                 "deltas_casados": sorted(p[2] for p in pares)}
    # Tolerancia relativa a escala local: span de estacao-proxy em que o
    # track ficou visivel (proxy de tempo de travessia da copa, NAO tamanho
    # fisico nem espacamento). Formula declarada, com piso de 0,02:
    #   |delta s| <= max(0.02, k * max(span_desc, span_sub)), k em {0.5, 1.0}
    for k in (0.5, 1.0):
        pares = casar(desc, sub, lambda a, b, d, k=k: d <= max(
            0.02, k * max(a["s_span"], b["s_span"])))
        out[f"rel_span_k{k}"] = {
            **intervalo(desc, sub, pares),
            "formula": "|ds| <= max(0.02, k*max(span_desc,span_sub))",
            "deltas_casados": sorted(p[2] for p in pares)}
    return out


# ---------------------------------------------------------------- D2
def d2(dets, desc, sub) -> dict:
    """Singleton x singleton entre passadas = arvore confirmada por 2 obs.

    Regra anti-dupla-contagem (declarada): (1) casamento confirmado x
    confirmado roda primeiro e nao e refeito; (2) singleton so e elegivel
    se NAO estiver dentro da tolerancia de nenhum track CONFIRMADO da
    passada oposta no mesmo lado (senao e provavel fragmento/duplicata do
    confirmado, nao arvore nova); (3) cada singleton entra em no maximo
    um par, guloso pelo menor delta. Par confirmado entra nos tres
    limites (piso/pontual/teto += n_pares): e arvore fora dos conjuntos
    confirmados, vista 2x. Singleton nao pareado continua fora (so
    sensibilidade de teto, reportada a parte).
    """
    sings = {}
    for passada in ("descida", "subida"):
        tracks = base.rastrear(dets, passada)
        sings[passada] = [base.resumir_track(t, None)
                          for t in tracks if len(t) == 1]
    out = {"singletons": {p: dict(collections.Counter(
        t["lado"] for t in sings[p])) for p in sings}}
    for tol in TOLERANCIAS:
        def elegivel(sing, confirmados_opostos):
            return all(c["lado"] != sing["lado"] or
                       abs(c["s_maior_area"] - sing["s_maior_area"]) > tol
                       for c in confirmados_opostos)
        sd = [t for t in sings["descida"] if elegivel(t, sub)]
        ss = [t for t in sings["subida"] if elegivel(t, desc)]
        pares = casar(sd, ss, lambda a, b, d, t=tol: d <= t)
        base_iv = intervalo(desc, sub, casar(
            desc, sub, lambda a, b, d, t=tol: d <= t))
        novo = json.loads(json.dumps(base_iv))
        for lado in LADOS:
            p = sum(1 for i, _j, _d in pares if sd[i]["lado"] == lado)
            novo["por_lado"][lado]["pares_singleton"] = p
            for k in ("piso", "pontual", "teto"):
                novo["por_lado"][lado][k] += p
        novo["total"]["pares_singleton"] = len(pares)
        for k in ("piso", "pontual", "teto"):
            novo["total"][k] += len(pares)
        out[f"tol_{tol:.2f}"] = {
            "elegiveis_descida": len(sd), "elegiveis_subida": len(ss),
            "excluidos_perto_de_confirmado": (
                len(sings["descida"]) - len(sd)
                + len(sings["subida"]) - len(ss)),
            "pares": [{"lado": sd[i]["lado"], "delta_s": dl,
                       "s_descida": sd[i]["s_maior_area"],
                       "s_subida": ss[j]["s_maior_area"]}
                      for i, j, dl in pares],
            "intervalo_com_pares": novo,
            "sensibilidade_teto_todos_singletons": (
                base_iv["total"]["teto"] + len(sings["descida"])
                + len(sings["subida"]) - len(pares)),
        }
    return out


# ---------------------------------------------------------------- D3
def rastrear_com_centrais(dets, passada):
    """Inclui deteccoes centrais; lado provisorio indeterminado.

    Associacao igual a base (gap<=2, IoU>=0,20 ou dist<=0,15), mas a
    restricao de lado so vale entre deteccoes laterais: central pode
    juntar a qualquer track compativel; lateral so junta a track sem
    lateral ou do mesmo lado. Lado do track = lado das deteccoes
    laterais (maioria; empate -> a de maior conf). Track inteiramente
    central e descartado da contagem. Confirmado: >=2 dets e >=1 lateral.
    """
    ds = [d for d in dets if d["passada"] == passada]
    tracks: list[list[dict]] = []

    def lado_track(tr):
        lat = [d for d in tr if not d["central"]]
        if not lat:
            return None
        cont = collections.Counter(d["lado"] for d in lat)
        if len(cont) == 1:
            return lat[0]["lado"]
        return max(lat, key=lambda d: d["conf"])["lado"]

    for d in sorted(ds, key=lambda x: (x["frame"], -x["conf"])):
        best, best_score = None, -1e9
        for i, tr in enumerate(tracks):
            last = tr[-1]
            gap = d["frame"] - last["frame"]
            if gap <= 0 or gap > base.MAX_GAP:
                continue
            lt = lado_track(tr)
            if not d["central"] and lt is not None and lt != d["lado"]:
                continue
            dist = math.hypot(d["cx"] - last["cx"], d["cy"] - last["cy"])
            ov = base.iou(d, last)
            if ov >= base.MIN_IOU or dist <= base.MAX_DIST:
                score = ov - 0.5 * dist
                if score > best_score:
                    best, best_score = i, score
        if best is None:
            tracks.append([d])
        else:
            tracks[best].append(d)
    confirmados, so_central, sing_lat = [], [], 0
    for tr in tracks:
        lado = lado_track(tr)
        if lado is None:
            so_central.append(tr)
        elif len(tr) >= 2:
            resumo = base.resumir_track(tr, None)
            resumo["lado"] = lado
            resumo["n_centrais"] = sum(d["central"] for d in tr)
            # s representativo: maior area entre LATERAL (central perto do
            # ponto de fuga distorce a estacao); se maior geral for central,
            # mantem a lateral de maior area.
            lat = [d for d in tr if not d["central"]]
            maior_lat = max(lat, key=lambda d: d["w"] * d["h"])
            resumo["s_maior_area"] = round(maior_lat["s"], 4)
            confirmados.append(resumo)
        else:
            sing_lat += 1
    return confirmados, so_central, sing_lat


def d3(dets, desc_base, sub_base) -> dict:
    out, conf = {}, {}
    for passada in ("descida", "subida"):
        confirmados, so_central, sing_lat = rastrear_com_centrais(dets, passada)
        conf[passada] = confirmados
        base_por_lado = collections.Counter(
            t["lado"] for t in (desc_base if passada == "descida" else sub_base))
        por_lado = collections.Counter(t["lado"] for t in confirmados)
        out[passada] = {
            "confirmados": len(confirmados),
            "por_lado": dict(por_lado),
            "delta_vs_base_por_lado": {
                lado: por_lado.get(lado, 0) - base_por_lado.get(lado, 0)
                for lado in LADOS},
            "confirmados_com_deteccao_central": sum(
                1 for t in confirmados if t["n_centrais"] > 0),
            "deteccoes_centrais_absorvidas_em_confirmados": sum(
                t["n_centrais"] for t in confirmados),
            "tracks_inteiramente_centrais_descartados": len(so_central),
            "dets_em_tracks_so_centrais": sum(len(t) for t in so_central),
            "tracks_so_centrais_com_2mais_dets": sum(
                1 for t in so_central if len(t) >= 2),
            "singletons_laterais_restantes": sing_lat,
        }
    out["intervalo"] = {}
    for tol in (0.02, 0.05, 0.12):
        pares = casar(conf["descida"], conf["subida"],
                      lambda a, b, d, t=tol: d <= t)
        out["intervalo"][f"tol_{tol:.2f}"] = intervalo(
            conf["descida"], conf["subida"], pares)
    return out


# ---------------------------------------------------------------- D4
def histograma(frames_dir, det, dilatacao=1.0):
    from PIL import Image
    path = os.path.join(frames_dir, det["arquivo"])
    if not os.path.isfile(path):
        return None
    with Image.open(path) as img:
        W, H = img.size
        hw, hh = det["w"] * dilatacao / 2, det["h"] * dilatacao / 2
        x1 = max(0, int((det["cx"] - hw) * W))
        x2 = min(W, int((det["cx"] + hw) * W))
        y1 = max(0, int((det["cy"] - hh) * H))
        y2 = min(H, int((det["cy"] + hh) * H))
        if x2 <= x1 or y2 <= y1:
            return None
        crop = img.crop((x1, y1, x2, y2)).resize((32, 32)).convert("RGB")
    hist = [0.0] * 64
    for r, g, b in crop.getdata():
        hist[(r // 64) * 16 + (g // 64) * 4 + (b // 64)] += 1
    total = sum(hist) or 1.0
    return [v / total for v in hist]


def _sim(a, b):
    return None if not a or not b else round(
        sum(min(x, y) for x, y in zip(a, b)), 4)


def _distribuicao(valores):
    v = sorted(x for x in valores if x is not None)
    if not v:
        return {"n": 0}
    return {"n": len(v), "min": v[0], "mediana": round(statistics.median(v), 4),
            "max": v[-1], "valores": v}


def d4(dets, desc, sub, frames_dir) -> dict:
    """Contexto = recorte dilatado 2,0x (largura e altura) ao redor da caixa
    de maior area; sim = intersecao de histograma RGB 4x4x4, igual a caixa.
    Sem limiar magico: distribui sim dos 9 casados (tol 0,12) vs pares nao
    casados proximos (mesmo lado, |ds|<=0,12, fora do emparelhamento
    guloso) e vs faixa 0,12<|ds|<=0,25. Criterio exploratorio declarado
    (NAO veto de producao): sobrevive se sim_contexto >= p75 (nearest-rank)
    dos nao casados proximos.
    """
    if not frames_dir:
        return {"status": "PENDENTE: --frames-dir nao informado"}
    # maior deteccao por track confirmado, na mesma ordem de desc/sub
    maiores = {}
    for passada, resumo in (("descida", desc), ("subida", sub)):
        tracks = [t for t in base.rastrear(dets, passada) if len(t) >= 2]
        assert len(tracks) == len(resumo)
        maiores[passada] = [max(t, key=lambda d: d["w"] * d["h"]) for t in tracks]
    hists = {}
    for passada in maiores:
        hists[passada] = [(histograma(frames_dir, d, 1.0),
                           histograma(frames_dir, d, 2.0))
                          for d in maiores[passada]]
    pares = casar(desc, sub, lambda a, b, d: d <= 0.12)
    casados_set = {(i, j) for i, j, _ in pares}
    casados, nao_proximos, nao_faixa = [], [], []
    for i, a in enumerate(desc):
        for j, b in enumerate(sub):
            if a["lado"] != b["lado"]:
                continue
            delta = round(abs(a["s_maior_area"] - b["s_maior_area"]), 10)  # sem artefato float (0.75-0.72)
            if delta > 0.25:
                continue
            item = {"lado": a["lado"], "delta_s": round(delta, 4),
                    "s_descida": a["s_maior_area"], "s_subida": b["s_maior_area"],
                    "sim_caixa": _sim(hists["descida"][i][0], hists["subida"][j][0]),
                    "sim_contexto_2x": _sim(hists["descida"][i][1],
                                            hists["subida"][j][1])}
            if (i, j) in casados_set:
                casados.append(item)
            elif delta <= 0.12:
                nao_proximos.append(item)
            else:
                nao_faixa.append(item)
    sims_np = sorted(x["sim_contexto_2x"] for x in nao_proximos
                     if x["sim_contexto_2x"] is not None)
    p75 = sims_np[math.ceil(0.75 * len(sims_np)) - 1] if sims_np else None
    for c in casados:
        c["sobrevive_criterio_exploratorio"] = (
            None if p75 is None or c["sim_contexto_2x"] is None
            else c["sim_contexto_2x"] >= p75)
    casados.sort(key=lambda c: -(c["sim_contexto_2x"] or 0))
    return {
        "dilatacao": 2.0,
        "criterio_exploratorio": (
            "sim_contexto_2x >= p75 (nearest-rank) dos nao casados "
            "proximos (|ds|<=0,12, mesmo lado); exploratorio, nao veto"),
        "p75_nao_casados_proximos_contexto": p75,
        "casados_9_ranking_contexto": casados,
        "sobrevivem": sum(1 for c in casados
                          if c["sobrevive_criterio_exploratorio"]),
        "desfazem": sum(1 for c in casados
                        if c["sobrevive_criterio_exploratorio"] is False),
        "dist_sim_caixa_casados": _distribuicao(c["sim_caixa"] for c in casados),
        "dist_sim_contexto_casados": _distribuicao(
            c["sim_contexto_2x"] for c in casados),
        "dist_sim_caixa_nao_casados_proximos": _distribuicao(
            c["sim_caixa"] for c in nao_proximos),
        "dist_sim_contexto_nao_casados_proximos": _distribuicao(
            c["sim_contexto_2x"] for c in nao_proximos),
        "dist_sim_contexto_nao_casados_faixa_012_025": _distribuicao(
            c["sim_contexto_2x"] for c in nao_faixa),
        "nao_casados_proximos": sorted(nao_proximos, key=lambda x: x["delta_s"]),
    }


# ---------------------------------------------------------------- E
def e_trechos(desc, sub, tol=0.12) -> dict:
    """Intervalo por lado x terco da estacao-proxy s em [0,1).

    Terco de tempo-proxy NAO e terco fisico da rua (velocidade nao
    constante, sem GPS): trecho e unidade de triagem/vistoria, nao face.
    Entidade pontual: par casado conta 1 no trecho da media de s;
    track nao casado conta 1 no seu trecho. Piso_trecho=max(desc,sub),
    teto_trecho=desc+sub no trecho (tracks por s_maior_area). Na fronteira
    de terco, pontual pode sair de [piso,teto] do trecho; se ocorrer,
    fica declarado no campo fora_do_intervalo_do_trecho.
    Confianca pela largura relativa = largura/max(pontual,1):
    alta <=0,34; media <=0,67; baixa >0,67; pontual=0 -> sem_deteccao
    (NUNCA ausencia: ver ausencia.py).
    """
    pares = casar(desc, sub, lambda a, b, d: d <= tol)
    casados_d = {i for i, _j, _d in pares}
    casados_s = {j for _i, j, _d in pares}

    def terco(s):
        return min(2, max(0, int(s * 3)))

    entidades = []  # (lado, terco)
    for i, j, _d in pares:
        entidades.append((desc[i]["lado"],
                          terco((desc[i]["s_maior_area"]
                                 + sub[j]["s_maior_area"]) / 2)))
    for i, t in enumerate(desc):
        if i not in casados_d:
            entidades.append((t["lado"], terco(t["s_maior_area"])))
    for j, t in enumerate(sub):
        if j not in casados_s:
            entidades.append((t["lado"], terco(t["s_maior_area"])))
    trechos = []
    for lado in LADOS:
        for t in range(3):
            d = sum(1 for x in desc if x["lado"] == lado
                    and terco(x["s_maior_area"]) == t)
            s_ = sum(1 for x in sub if x["lado"] == lado
                     and terco(x["s_maior_area"]) == t)
            pontual = sum(1 for (ld, tt) in entidades if ld == lado and tt == t)
            piso, teto = max(d, s_), d + s_
            largura = teto - piso
            rel = round(largura / max(pontual, 1), 4)
            # Largura 0 com uma passada zerada e artefato da formula
            # (piso=teto=outra passada), nao confianca: rebaixa e vai
            # para a fila (ausencia_nao_observada naquela passada).
            rotulo = ("sem_deteccao" if pontual == 0 else
                      "baixa_uma_passada_sem_deteccao" if min(d, s_) == 0 else
                      "alta" if rel <= 0.34 else
                      "media" if rel <= 0.67 else "baixa")
            trechos.append({
                "lado": lado, "terco": t + 1,
                "s_faixa": [round(t / 3, 4), round((t + 1) / 3, 4)],
                "descida": d, "subida": s_, "piso": piso,
                "pontual": pontual, "teto": teto, "largura": largura,
                "largura_relativa": rel, "confianca": rotulo,
                "fora_do_intervalo_do_trecho": not (piso <= pontual <= teto),
            })
    fila = [t for t in trechos if t["confianca"].startswith(("baixa", "sem_deteccao"))]
    fila.sort(key=lambda t: (-t["largura"], t["lado"], t["terco"]))
    return {"tolerancia": tol, "trechos": trechos,
            "soma_pontual_trechos": sum(t["pontual"] for t in trechos),
            "fila_vistoria_curta": [
                {"lado": t["lado"], "terco": t["terco"],
                 "largura": t["largura"], "confianca": t["confianca"],
                 "motivo": ("sem deteccao confirmada no trecho; nao e "
                            "ausencia confirmada" if t["pontual"] == 0 else
                            "uma passada sem deteccao no trecho; largura "
                            "0 e artefato, nao confianca"
                            if min(t["descida"], t["subida"]) == 0 else
                            "largura relativa alta")}
                for t in fila]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv_deteccoes")
    ap.add_argument("--frames-dir", default=None)
    ap.add_argument("--saida", default=None, help="grava JSON neste caminho")
    args = ap.parse_args()
    dets = base.carregar_deteccoes(args.csv_deteccoes)
    conf = {}
    for passada in ("descida", "subida"):
        tracks = base.rastrear(dets, passada)
        conf[passada] = [base.resumir_track(t, None)
                         for t in tracks if len(t) >= 2]
    desc, sub = conf["descida"], conf["subida"]
    resultado = {
        "material": "deteccoes v3 Luiz Zanola 24/12/2026, conf>=0.25",
        "premissa_espacamento": (
            "AGRUPADO (<1m em grupos, trechos vazios); espacamento medio "
            "NUNCA como parametro; distribuicao empirica PENDENTE do coletor"),
        "verdade_campo": {"impar": 13, "par": 14, "total": 27},
        "base_tol_012": intervalo(desc, sub, casar(
            desc, sub, lambda a, b, d: d <= 0.12)),
        "D1_varredura_tolerancia": d1(desc, sub),
        "D2_singleton_singleton": d2(dets, desc, sub),
        "D3_faixa_central": d3(dets, desc, sub),
        "D4_contexto": d4(dets, desc, sub, args.frames_dir),
        "E_trechos_tol_012": e_trechos(desc, sub, 0.12),
        "E_trechos_tol_005": e_trechos(desc, sub, 0.05),
        "idf1_id_switch": ("NAO COMPUTAVEL: sem identidade ground-truth "
                           "por arvore no video"),
    }
    texto = json.dumps(resultado, indent=1, ensure_ascii=False)
    if args.saida:
        with open(args.saida, "w") as fh:
            fh.write(texto + "\n")
    print(texto)


if __name__ == "__main__":
    main()
