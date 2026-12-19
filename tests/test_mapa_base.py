import json

from brazil_tech_mapeamentos.mapa_base import (
    carregar_faces_ibge,
    construir_banco,
    denominador_cobertura,
    denominador_cobertura_oficial,
    face_ibge_mais_proxima,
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
    assert g["bairro_aproximacao_nao_oficial"]["nome"] == "Centro"
    assert g["bairro_aproximacao_nao_oficial"]["oficial"] is False
    assert "setor" in g["unidade_publicada"]


def test_faces_ibge_sintetico(tmp_path):
    faces = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"CD_SETOR": "352530005000001P",
         "CD_QUADRA": "001", "CD_FACE": "001", "NM_TIP_LOG": "RUA",
         "NM_TIT_LOG": None, "NM_LOG": "TESTE", "TOT_RES": "3", "TOT_GERAL": "5"},
         "geometry": {"type": "LineString", "coordinates":
                      [[-48.56, -22.30], [-48.559, -22.30]]}},
        {"type": "Feature", "properties": {"CD_SETOR": "352530005000001P"},
         "geometry": {"type": "LineString", "coordinates":
                      [[-48.56, -22.31], [-48.559, -22.31]]}}]}
    (tmp_path / "f.json").write_text(json.dumps(faces))
    db = str(tmp_path / "b.sqlite")
    s = carregar_faces_ibge(db, str(tmp_path / "f.json"))
    assert s["faces_ibge_M"] == 1 and s["segmentos_sem_face"] == 1
    d = denominador_cobertura_oficial(db)
    assert d["faces_total_M"] == 1 and d["faces_com_passada_N"] == 0
    assert "PENDENTE" in d["portao_entorno"]
    assert face_ibge_mais_proxima(db, -22.30, -48.5595)["logradouro"] == "RUA TESTE"
