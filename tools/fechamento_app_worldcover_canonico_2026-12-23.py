#!/usr/bin/env python3
"""Fechamentos 1-3 (Marcos, 2026-12-23) — Brazil Tech Jaú, conjunto canônico ZIP 21/12.

1) Causa geométrica do resíduo APP: área da geometria do ZIP vs 238,8 ha declarados;
   dentro (APP∩fragmentos) + fora (APP−fragmentos) com precisão cheia; hipóteses
   testadas e quantificadas (sobreposição, recorte perímetro, CRS, arredondamento,
   reconstrução do buffer).
2) Triagem ESA WorldCover 2021 v200 (10 m, CC BY 4.0) sobre os 412 fragmentos
   canônicos (2.145,3 ha) e sobre APP∩fragmentos, por interseção exata
   pixel×polígono em UTM 22S/WGS84 (EPSG:32722) — sem amostragem de centroide.
   Triagem, não verdade; tree cover inclui silvicultura. Nenhum número aqui é
   "mata ciliar"/"APP com mata".
3) Rótulo dos hectares de APP fora dos fragmentos (ver relatório .md ao lado).

Fontes: ~/workspace/your_files/brazil-tech/dados_jau_painel_2026-12-21.zip
(09_fragmentos, 06_app, 04_perimetro, 05_hidrografia, 07_nascentes; LEIAME no ZIP)
e tile público ESA WorldCover S24W051 (leitura por janela /vsicurl; recorte salvo
ao lado deste script para reexecução offline).

Dependências: shapely, pyproj, rasterio, numpy (pip install shapely pyproj rasterio).
Uso: python3 fechamento_app_worldcover_canonico_2026-12-23.py
Saída: imprime JSON e grava fechamento_app_worldcover_canonico_2026-12-23.json ao lado.
Sem contato externo além da leitura pública do tile; custo zero; não commitar.
"""
import json
import os
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import rasterio
from pyproj import Geod, Transformer
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from shapely import make_valid
from shapely.geometry import Polygon, shape
from shapely.ops import transform as shp_transform
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.validation import explain_validity

HERE = Path(__file__).resolve().parent
ZIP_PATH = Path.home() / "workspace/your_files/brazil-tech/dados_jau_painel_2026-12-21.zip"
WC_URL = ("https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/"
          "ESA_WorldCover_10m_2021_v200_S24W051_Map.tif")
WC_CROP = HERE / "worldcover_2021_v200_recorte_jau.tif"
OUT_JSON = HERE / "fechamento_app_worldcover_canonico_2026-12-23.json"

WC_CLASSES = {0: "nodata/sem classe", 10: "tree cover (cobertura arbórea, inclui silvicultura)",
              20: "shrubland (arbustiva)", 30: "grassland (campo/pasto)",
              40: "cropland (lavoura)", 50: "built-up (construída)",
              60: "bare/sparse vegetation (solo exposto/esparso)", 70: "snow and ice",
              80: "permanent water bodies (água)", 90: "herbaceous wetland",
              95: "mangroves", 100: "moss and lichen"}

TR_UTM = Transformer.from_crs(4326, 32722, always_xy=True)    # UTM 22S WGS84
TR_SIRGAS = Transformer.from_crs(4326, 31982, always_xy=True)  # UTM 22S SIRGAS2000
TR_MERC = Transformer.from_crs(4326, 3857, always_xy=True)
TR_UTM23 = Transformer.from_crs(4326, 32723, always_xy=True)


def proj(geom, tr=TR_UTM):
    return shp_transform(lambda x, y, z=None: tr.transform(x, y), geom)


def load_zip_geojson(zf, name):
    return json.loads(zf.read(name))["features"]


def ha(m2):
    return m2 / 1e4


def worldcover_crop(bounds_lonlat):
    """Recorte local do tile S24W051; baixa por janela /vsicurl se ausente."""
    if WC_CROP.exists():
        return rasterio.open(WC_CROP)
    minx, miny, maxx, maxy = bounds_lonlat
    pad = 0.01
    # CA do sistema (proxy local); sem isto o GDAL pode recusar o certificado.
    env = rasterio.Env(GDAL_CURL_CA_BUNDLE="/etc/ssl/certs/ca-certificates.crt")
    with env, rasterio.open("/vsicurl/" + WC_URL) as ds:
        win = from_bounds(minx - pad, miny - pad, maxx + pad, maxy + pad, ds.transform)
        win = win.round_offsets().round_lengths()
        arr = ds.read(1, window=win)
        profile = ds.profile.copy()
        profile.update(width=arr.shape[1], height=arr.shape[0],
                       transform=ds.window_transform(win), compress="deflate")
        with rasterio.open(WC_CROP, "w", **profile) as dst:
            dst.write(arr, 1)
    return rasterio.open(WC_CROP)


def zonal_exact(geom_utm_parts, ds):
    """Área exata (ha, UTM 22S) por classe WorldCover dentro da união das partes.

    Para cada pixel candidato (rasterize all_touched), projeta os 4 cantos do
    pixel a UTM e intersecta o quadrilátero com as partes que o tocam
    (STRtree). Soma por classe fecha com a área do polígono, salvo resíduo
    numérico/de cobertura, reportado à parte.
    """
    arr = ds.read(1)
    transform = ds.transform
    # geometria em lon/lat só para selecionar pixels candidatos
    tr_inv = Transformer.from_crs(32722, 4326, always_xy=True)
    union_utm = unary_union(geom_utm_parts)
    union_ll = shp_transform(lambda x, y, z=None: tr_inv.transform(x, y), union_utm)
    mask = rasterize([union_ll], out_shape=arr.shape, transform=transform,
                     fill=0, default_value=1, all_touched=True, dtype="uint8")
    rows, cols = np.nonzero(mask)
    # cantos lon/lat de todos os pixels candidatos, projetados em lote
    xs0 = transform.c + cols * transform.a
    ys0 = transform.f + rows * transform.e
    dx, dy = transform.a, transform.e
    corner_lon = np.stack([xs0, xs0 + dx, xs0 + dx, xs0, xs0], axis=1)
    corner_lat = np.stack([ys0, ys0, ys0 + dy, ys0 + dy, ys0], axis=1)
    cx, cy = TR_UTM.transform(corner_lon, corner_lat)
    import shapely
    quads = shapely.polygons(np.stack([cx, cy], axis=2))
    # pares (pixel, parte) que se tocam; partes são disjuntas entre si
    # (fragmentos: sobreposição medida = 0; partes da APP idem), logo a soma
    # das interseções por par é a área coberta do pixel, sem dupla contagem.
    tree = STRtree(geom_utm_parts)
    pix_idx, part_idx = tree.query(quads, predicate="intersects")
    parts_arr = np.array(geom_utm_parts, dtype=object)
    inter = shapely.intersection(quads[pix_idx], parts_arr[part_idx])
    areas = shapely.area(inter)
    classes = arr[rows, cols][pix_idx].astype(int)
    by_class = defaultdict(float)
    for cls, area in zip(classes, areas):
        if area > 0:
            by_class[int(cls)] += float(area)
    return {k: ha(v) for k, v in sorted(by_class.items())}, ha(union_utm.area)


def main():
    zf = zipfile.ZipFile(ZIP_PATH)
    frag_feats = load_zip_geojson(zf, "09_fragmentos_cobertura_verde.geojson")
    app_feat = load_zip_geojson(zf, "06_app_candidata.geojson")[0]
    per_feat = load_zip_geojson(zf, "04_perimetro_urbano_lc389.geojson")[0]
    hydro_feats = load_zip_geojson(zf, "05_hidrografia_ana_bho.geojson")
    spring_feats = load_zip_geojson(zf, "07_nascentes_2008.geojson")

    frags_ll = [shape(f["geometry"]) for f in frag_feats]
    app_ll = shape(app_feat["geometry"])
    per_ll = shape(per_feat["geometry"])

    frags = [make_valid(proj(g)) for g in frags_ll]  # 138 inválidos; área inalterada (medido)
    frag_union = unary_union(frags)
    app = proj(app_ll)
    per = proj(per_ll)
    dentro = app.intersection(frag_union)
    fora = app.difference(frag_union)

    geod = Geod(ellps="WGS84")
    app_geodesic = sum(abs(geod.geometry_area_perimeter(p)[0])
                       for p in getattr(app_ll, "geoms", [app_ll]))

    # reconstrução do buffer a partir das fontes do próprio ZIP (hipótese de origem)
    hydro = [proj(shape(f["geometry"])) for f in hydro_feats]
    springs = [proj(shape(f["geometry"])) for f in spring_feats]
    recon_clip = unary_union([h.buffer(30) for h in hydro]
                             + [s.buffer(50) for s in springs]).intersection(per)
    clipped_lines = [c for c in (h.intersection(per) for h in hydro) if not c.is_empty]
    recon_lines_first = unary_union([c.buffer(30) for c in clipped_lines]
                                    + [s.buffer(50) for s in springs])
    soma_sem_uniao = (sum(h.buffer(30).intersection(per).area for h in hydro)
                      + sum(s.buffer(50).intersection(per).area for s in springs))

    app_parts = list(app.geoms)
    import hashlib
    r = {
        "fontes": {"zip": str(ZIP_PATH),
                   "zip_sha256": hashlib.sha256(ZIP_PATH.read_bytes()).hexdigest(),
                   "worldcover_tile": WC_URL,
                   "worldcover_epoca": "2021 v200, 10 m, CC BY 4.0 (ESA)",
                   "crs_area": "EPSG:32722 (UTM 22S/WGS84)"},
        "fragmentos": {
            "n": len(frags),
            "invalidos_na_origem": int(sum(not g.is_valid for g in frags_ll)),
            "soma_area_ha": ha(sum(g.area for g in frags)),
            "uniao_area_ha": ha(frag_union.area),
            "sobreposicao_entre_fragmentos_ha": ha(sum(g.area for g in frags) - frag_union.area),
            "soma_area_ha_propriedade_zip": sum(f["properties"]["area_ha"] for f in frag_feats),
            "dentro_perimetro_ha": ha(frag_union.intersection(per).area),
            "fora_perimetro_ha": ha(frag_union.difference(per).area),
        },
        "app": {
            "declarado_ha": app_feat["properties"]["area_ha"],
            "geometria_zip_utm22s_ha": ha(app.area),
            "partes": len(app_parts),
            "vertices_por_parte": sorted((len(p.exterior.coords) for p in app_parts),
                                         reverse=True),
            "menor_parte_ha": ha(min(p.area for p in app_parts)),
            "maior_parte_ha": ha(max(p.area for p in app_parts)),
            "soma_partes_ha": ha(sum(p.area for p in app_parts)),
            "sobreposicao_entre_partes_ha": ha(sum(p.area for p in app_parts) - app.area),
            "valida": bool(app_ll.is_valid), "validade": explain_validity(app_ll),
            "sirgas2000_utm22s_ha": ha(proj(app_ll, TR_SIRGAS).area),
            "geodesica_wgs84_ha": ha(app_geodesic),
            "utm23s_errado_ha": ha(proj(app_ll, TR_UTM23).area),
            "web_mercator_3857_ha": ha(proj(app_ll, TR_MERC).area),
            "dentro_fragmentos_ha": ha(dentro.area),
            "fora_fragmentos_ha": ha(fora.area),
            "dentro_mais_fora_ha": ha(dentro.area + fora.area),
            "residuo_interno_ha": ha(app.area - dentro.area - fora.area),
            "delta_declarado_menos_geometria_ha": app_feat["properties"]["area_ha"] - ha(app.area),
            "dentro_perimetro_ha": ha(app.intersection(per).area),
            "fora_perimetro_ha": ha(app.difference(per).area),
            "dentro_fragmentos_e_perimetro_ha": ha(dentro.intersection(per).area),
            "fora_fragmentos_dentro_perimetro_ha": ha(fora.intersection(per).area),
            "fora_fragmentos_fora_perimetro_ha": ha(fora.difference(per).area),
        },
        "app_reconstrucao_buffer_fontes_zip": {
            "buffer30_50_depois_clip_perimetro_ha": ha(recon_clip.area),
            "linhas_clipadas_depois_buffer_sem_clip_final_ha": ha(recon_lines_first.area),
            "linhas_clipadas_depois_buffer_com_clip_final_ha": ha(recon_lines_first.intersection(per).area),
            "soma_buffers_individuais_sem_uniao_clipados_ha": ha(soma_sem_uniao),
            "diferenca_simetrica_recon_clip_vs_geometria_zip_ha": ha(recon_clip.symmetric_difference(app).area),
        },
        "perimetro_km2": per.area / 1e6,
    }

    bounds = unary_union([frag_union, app]).bounds
    tr_inv = Transformer.from_crs(32722, 4326, always_xy=True)
    lonlat_bounds = (*tr_inv.transform(bounds[0], bounds[1]),
                     *tr_inv.transform(bounds[2], bounds[3]))
    ds = worldcover_crop((lonlat_bounds[0], lonlat_bounds[1],
                          lonlat_bounds[2], lonlat_bounds[3]))
    r["worldcover_recorte"] = {"arquivo": str(WC_CROP), "bounds": list(ds.bounds),
                               "resolucao_graus": [ds.transform.a, ds.transform.e],
                               "nodata": ds.nodata}
    for label, parts in [("fragmentos_412", frags),
                         ("app_dentro_fragmentos", list(getattr(dentro, "geoms", [dentro]))),
                         ("app_fora_fragmentos", list(getattr(fora, "geoms", [fora])))]:
        by_class, total = zonal_exact(parts, ds)
        soma = sum(by_class.values())
        r[f"worldcover_{label}"] = {
            "total_poligono_ha": total,
            "por_classe_ha": {f"{k} {WC_CLASSES.get(k, 'classe desconhecida')}": v
                              for k, v in by_class.items()},
            "por_classe_pct": {f"{k} {WC_CLASSES.get(k, 'classe desconhecida')}":
                               100 * v / total for k, v in by_class.items()},
            "soma_classes_ha": soma,
            "residuo_sem_classe_ha": total - soma,
        }
    ds.close()
    OUT_JSON.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
