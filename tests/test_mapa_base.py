import json

from brazil_tech_mapeamentos.mapa_base import (
    construir_banco,
    denominador_cobertura,
    geocodificar_reverso,
)

OSM = {"osm3s": {"timestamp_osm_base": "2026-12-19T00:00:00Z"}, "elements": [
    {"type": "way", "id": 1, "nodes": [10, 11, 12],
     "tags": {"highway": "residential", "name": "Rua Teste"},
     "geometry": [{"lat": -22.30, "lon": -48.56}, {"lat": -22.30, "lon": -48.559},
                  {"lat": -22.30, "lon": -48.558}]},
    {"type": "node", "id": 20, "lat": -22.30, "lon": -48.559,
     "tags": {"place": "suburb", "name": "Centro"}}]}
SETORES = {"type": "FeatureCollection", "features": [
    {"type": "Feature", "properties": {"CD_SETOR": "352530005000001",
     "SITUACAO": "Urbana", "NM_DIST": "Jaú", "NM_BAIRRO": ""},
     "geometry": {"type": "Polygon", "coordinates": [[
         [-48.57, -22.31], [-48.55, -22.31], [-48.55, -22.29],
         [-48.57, -22.29], [-48.57, -22.31]]]}}]}


def test_mapa_base_sintetico(tmp_path):
    (tmp_path / "osm.json").write_text(json.dumps(OSM))
    (tmp_path / "set.json").write_text(json.dumps(SETORES))
    db = str(tmp_path / "b.sqlite")
    stats = construir_banco(db, str(tmp_path / "osm.json"), str(tmp_path / "set.json"))
    assert stats["faces_total_M"] == 2 and stats["setores"] == 1
    assert denominador_cobertura(db)["faces_com_passada_N"] == 0
    g = geocodificar_reverso(db, -22.30, -48.559)
    assert g["setor_censitario"]["cd_setor"] == "352530005000001"
    assert g["face_quadra_proxy"]["rua"] == "Rua Teste"
    assert g["bairro"]["nome"] == "Centro"
