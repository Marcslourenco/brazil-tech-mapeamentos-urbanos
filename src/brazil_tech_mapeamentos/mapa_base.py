"""Mapa base de Jaú: OSM (ODbL) + malha de setores IBGE 2022.

Geocodificação reversa offline lat/lon -> rua/bairro/setor/face e
denominador de cobertura. Denominador PRINCIPAL = faces oficiais IBGE
(Jaú 9.084, residencial 5.925; ver docs/base_oficial_ibge_jau.md);
proxy OSM (7.595) é camada separada, nunca somar. ADENDO 7 item 4:
unidade publicada = setor censitário e distrito/subdistrito oficial
IBGE; bairro só APROXIMAÇÃO NÃO OFICIAL (agregação de setores + rótulos
OSM), fora do caminho crítico — nada de pedir documento a prefeitura.
Dados brutos ficam fora do repo; este módulo só lê arquivos locais.
"""
import json
import math
import sqlite3
from collections import Counter

COD_MUN_JAU = "3525300"  # verificado API localidades IBGE 19/12/2026
# Contagens reais Jaú 19/12/2026 (docs/base_oficial_ibge_jau.md)
JAU_FACES_IBGE_M = 9084
JAU_FACES_RESIDENCIAIS_M = 5925
JAU_FACES_PROXY_OSM_M = 7595
CLASSES_FACE = {"residential", "unclassified", "tertiary", "secondary",
                "primary", "living_street", "pedestrian"}


def _dist_m(lat1, lon1, lat2, lon2):
    return math.hypot((lat2 - lat1) * 111320,
                      (lon2 - lon1) * 111320 * math.cos(math.radians(lat1)))


def _seg_dist_m(lat, lon, a, b):
    """Distância ponto-segmento em metros (aprox. local). a,b=(lat,lon)."""
    kx = 111320 * math.cos(math.radians(lat))
    px, py = lon * kx, lat * 111320
    ax, ay = a[1] * kx, a[0] * 111320
    bx, by = b[1] * kx, b[0] * 111320
    dx, dy = bx - ax, by - ay
    t = 0 if dx == dy == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _pip(lat, lon, ring):
    """Point-in-polygon; ring = [(lon,lat),...] GeoJSON."""
    dentro = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi) + xi:
            dentro = not dentro
        j = i
    return dentro


def extrair_faces(osm):
    """Trechos entre cruzamentos (grau!=2) das vias urbanas = faces proxy."""
    vias = [e for e in osm["elements"] if e.get("tags", {}).get("highway") in CLASSES_FACE
            and e.get("geometry") and e.get("nodes")]
    grau = Counter()
    for v in vias:
        for n in v["nodes"]:
            grau[n] += 1
    faces = []
    for v in vias:
        ini = 0
        for i in range(1, len(v["nodes"])):
            if grau[v["nodes"][i]] != 2 or i == len(v["nodes"]) - 1:
                pts = [(g["lat"], g["lon"]) for g in v["geometry"][ini:i + 1]]
                comp = sum(_dist_m(*pts[k], *pts[k + 1]) for k in range(len(pts) - 1))
                if comp >= 5:
                    faces.append({"face_id": f"osmway{v['id']}_{ini}_{i}",
                                  "rua": v["tags"].get("name"), "classe_via": v["tags"]["highway"],
                                  "comprimento_m": round(comp, 1), "pontos": pts})
                ini = i
    return faces


def construir_banco(db_path, osm_path, setores_geojson_path):
    with open(osm_path, encoding="utf-8") as fh:
        osm = json.load(fh)
    with open(setores_geojson_path, encoding="utf-8") as fh:
        setores = json.load(fh)["features"]
    faces = extrair_faces(osm)
    # Denominador urbano: só faces cujo ponto médio cai em setor IBGE Urbano
    # (exclui estradas rurais unclassified do município inteiro).
    urbanos = []
    for s in setores:
        if s["properties"]["SITUACAO"] == "Urbana":
            g = s["geometry"]
            urbanos += g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    def _urbana(f):
        lat, lon = f["pontos"][len(f["pontos"]) // 2]
        return any(_pip(lat, lon, p[0]) for p in urbanos)
    faces = [f for f in faces if _urbana(f)]
    bairros = [{"nome": e["tags"]["name"], "tipo": e["tags"]["place"],
                "lat": e["lat"], "lon": e["lon"]}
               for e in osm["elements"] if e.get("tags", {}).get("place")
               in ("suburb", "neighbourhood", "quarter")]
    con = sqlite3.connect(db_path)
    con.executescript("""DROP TABLE IF EXISTS faces; DROP TABLE IF EXISTS setores;
      DROP TABLE IF EXISTS bairros; DROP TABLE IF EXISTS cobertura;
      CREATE TABLE faces(face_id TEXT PRIMARY KEY, rua TEXT, classe_via TEXT,
        comprimento_m REAL, pontos TEXT, ultima_passada TEXT);
      CREATE TABLE setores(cd_setor TEXT PRIMARY KEY, situacao TEXT, nm_dist TEXT,
        nm_bairro_ibge TEXT, geometria TEXT);
      CREATE TABLE bairros(nome TEXT, tipo TEXT, lat REAL, lon REAL);""")
    con.executemany("INSERT INTO faces VALUES (?,?,?,?,?,NULL)",
                    [(f["face_id"], f["rua"], f["classe_via"], f["comprimento_m"],
                      json.dumps(f["pontos"])) for f in faces])
    con.executemany("INSERT INTO setores VALUES (?,?,?,?,?)",
                    [(s["properties"]["CD_SETOR"], s["properties"]["SITUACAO"],
                      s["properties"]["NM_DIST"], s["properties"]["NM_BAIRRO"] or None,
                      json.dumps(s["geometry"])) for s in setores])
    con.executemany("INSERT INTO bairros VALUES (?,?,?,?)",
                    [(b["nome"], b["tipo"], b["lat"], b["lon"]) for b in bairros])
    con.commit()
    stats = {"faces_total_M": len(faces),
             "faces_nomeadas": sum(1 for f in faces if f["rua"]),
             "km_faces": round(sum(f["comprimento_m"] for f in faces) / 1000, 1),
             "setores": len(setores), "bairros_nos_osm": len(bairros),
             "osm_timestamp": osm.get("osm3s", {}).get("timestamp_osm_base")}
    con.close()
    return stats


def denominador_cobertura(db_path):
    con = sqlite3.connect(db_path)
    m, n = con.execute("SELECT COUNT(*), COUNT(ultima_passada) FROM faces").fetchone()
    con.close()
    return {"base": "face_quadra_proxy OSM (camada separada, não principal)",
            "faces_com_passada_N": n, "faces_total_M": m,
            "cobertura_pct": round(100 * n / m, 2) if m else None,
            "nota": "proxy não é unidade do Censo; principal é face_ibge_oficial "
                    "(Jaú M=9.084, residencial 5.925); nunca somar as bases"}


def geocodificar_reverso(db_path, lat, lon):
    con = sqlite3.connect(db_path)
    setor = None
    for cd, sit, dist, bairro_ibge, geom in con.execute(
            "SELECT cd_setor,situacao,nm_dist,nm_bairro_ibge,geometria FROM setores"):
        g = json.loads(geom)
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        if any(_pip(lat, lon, poly[0]) for poly in polys):
            setor = {"cd_setor": cd, "situacao": sit, "distrito": dist,
                     "bairro_ibge": bairro_ibge}
            break
    melhor = None
    for fid, rua, classe, comp, pontos in con.execute(
            "SELECT face_id,rua,classe_via,comprimento_m,pontos FROM faces"):
        pts = [tuple(p) for p in json.loads(pontos)]
        d = min(_seg_dist_m(lat, lon, pts[k], pts[k + 1]) for k in range(len(pts) - 1))
        if melhor is None or d < melhor["distancia_m"]:
            melhor = {"face_id": fid, "rua": rua, "classe_via": classe,
                      "comprimento_m": comp, "distancia_m": round(d, 1)}
    bairro = None
    for nome, tipo, blat, blon in con.execute("SELECT nome,tipo,lat,lon FROM bairros"):
        d = _dist_m(lat, lon, blat, blon)
        if bairro is None or d < bairro["distancia_m"]:
            bairro = {"nome": nome, "tipo": tipo, "distancia_m": round(d),
                      "oficial": False,
                      "rotulo": "bairro_aproximacao_nao_oficial",
                      "metodo": "nó place OSM mais próximo (aproximado; sem polígono)"}
    con.close()
    return {"lat": lat, "lon": lon, "cod_municipio_ibge": COD_MUN_JAU,
            "unidade_publicada": "setor_censitario/distrito oficial IBGE",
            "setor_censitario": setor, "face_quadra_proxy": melhor,
            "bairro_aproximacao_nao_oficial": bairro, "bairro": bairro}


def carregar_faces_ibge(db_path, faces_json_path):
    """Base de Faces de Logradouros IBGE 2022 (oficial) em tabela própria.

    Rótulo distinto do proxy OSM: face_ibge_oficial = CD_SETOR(P)+CD_QUADRA+
    CD_FACE, mesma identificação da face da Pesquisa Urbanística do Entorno
    (lado da quadra). Segmentos sem CD_FACE (4.466 em Jaú) NÃO são faces:
    ficam fora do denominador, contados à parte. CD_SETOR traz sufixo P
    (malha preliminar); nem todo setor casa com a malha final de setores.
    """
    with open(faces_json_path, encoding="utf-8") as fh:
        feats = json.load(fh)["features"]
    com = [f for f in feats if f["properties"].get("CD_FACE")]
    con = sqlite3.connect(db_path)
    con.executescript("""DROP TABLE IF EXISTS faces_ibge;
      CREATE TABLE faces_ibge(face_id TEXT PRIMARY KEY, cd_setor TEXT,
        cd_quadra TEXT, cd_face TEXT, logradouro TEXT, tot_res INTEGER,
        tot_geral INTEGER, comprimento_m REAL, pontos TEXT,
        ultima_passada TEXT);""")
    linhas = []
    for f in com:
        p = f["properties"]
        pts = [(c[1], c[0]) for c in f["geometry"]["coordinates"]]
        comp = sum(_dist_m(*pts[k], *pts[k + 1]) for k in range(len(pts) - 1))
        logr = " ".join(x for x in (p.get("NM_TIP_LOG"), p.get("NM_TIT_LOG"),
                                    p.get("NM_LOG")) if x)
        linhas.append((f"{p['CD_SETOR']}-{p['CD_QUADRA']}-{p['CD_FACE']}",
                       p["CD_SETOR"], p["CD_QUADRA"], p["CD_FACE"], logr,
                       int(p.get("TOT_RES") or 0), int(p.get("TOT_GERAL") or 0),
                       round(comp, 1), json.dumps(pts)))
    con.executemany("INSERT INTO faces_ibge VALUES (?,?,?,?,?,?,?,?,?,NULL)", linhas)
    con.commit()
    stats = {"segmentos_total": len(feats), "faces_ibge_M": len(com),
             "segmentos_sem_face": len(feats) - len(com),
             "faces_tot_res_maior_0": sum(1 for r in linhas if r[5] > 0),
             "km_faces_ibge": round(sum(r[7] for r in linhas) / 1000, 1)}
    con.close()
    return stats


def denominador_cobertura_oficial(db_path):
    """N de M na base oficial, ao lado do proxy OSM (nunca somar os dois)."""
    con = sqlite3.connect(db_path)
    m, n, mres = con.execute(
        "SELECT COUNT(*), COUNT(ultima_passada),"
        " SUM(tot_res>0) FROM faces_ibge").fetchone()
    con.close()
    return {"base": "face_ibge_oficial (Base de Faces IBGE 2022)",
            "faces_com_passada_N": n, "faces_total_M": m,
            "faces_residenciais_M": mres,
            "cobertura_pct": round(100 * n / m, 2) if m else None,
            "portao_entorno": ("PENDENTE: comparar com Entorno/SIDRA 6591 exige "
                               "casar o universo de setores SELECIONADOS da "
                               "pesquisa; residencial (5.925 em Jaú) não basta"),
            "nota": "sem passada = dado envelhecido, nunca ausência de árvore"}


def face_ibge_mais_proxima(db_path, lat, lon):
    con = sqlite3.connect(db_path)
    if not con.execute("SELECT 1 FROM sqlite_master WHERE name='faces_ibge'").fetchone():
        con.close()
        return None
    melhor = None
    for fid, setor, logr, comp, pontos in con.execute(
            "SELECT face_id,cd_setor,logradouro,comprimento_m,pontos FROM faces_ibge"):
        pts = [tuple(p) for p in json.loads(pontos)]
        d = min(_seg_dist_m(lat, lon, pts[k], pts[k + 1]) for k in range(len(pts) - 1))
        if melhor is None or d < melhor["distancia_m"]:
            melhor = {"face_id": fid, "cd_setor": setor, "logradouro": logr,
                      "comprimento_m": comp, "distancia_m": round(d, 1),
                      "base": "face_ibge_oficial"}
    con.close()
    return melhor
