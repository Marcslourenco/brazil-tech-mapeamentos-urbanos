import json
from datetime import date

import pytest

from brazil_tech_mapeamentos.drenagem import MIN_PASSADAS_DEFAULT
from brazil_tech_mapeamentos.schema_evento import (
    MIN_PASSADAS_CONFIRMAR_REMOCAO,
    RegistroEvento,
    banda_ibge,
    classificar_ausencia_arvore,
    classificar_freshness,
    export_csv,
    export_geojson,
)

REF = date(2026, 12, 16)


def _registro(**kw):
    base = {
        "id_evento": "evt-1", "classe_id": "arvore_media",
        "lat": -22.29, "lon": -48.55, "tipo_evento": "novo",
        "cod_municipio_ibge": "3525300",
        "setor_censitario": "352530005000001", "face_quadra": "F-123",
        "ultima_passada": "2026-12-10", "gps_precisao_m": 3.5,
        "contagem_face": 4,
    }
    base.update(kw)
    return RegistroEvento(**base)


def test_banda_ibge():
    assert [banda_ibge(n) for n in (0, 1, 2, 3, 4, 5, 9)] == [
        "0", "1-2", "1-2", "3-4", "3-4", ">=5", ">=5"]
    with pytest.raises(ValueError):
        banda_ibge(-1)


def test_registro_valido_e_derivados():
    r = _registro()
    r.validar()
    assert r.banda == "3-4"
    assert r.idade_dado_dias(REF) == 6
    assert r.dap_cm is None and r.volume_copa_m3 is None  # nulos até LiDAR


def test_validacao_rejeita():
    with pytest.raises(ValueError):
        _registro(tipo_evento="sumiu").validar()
    with pytest.raises(ValueError):
        _registro(cod_municipio_ibge="35253").validar()
    with pytest.raises(ValueError):
        _registro(lat=91).validar()
    with pytest.raises(ValueError):
        _registro(gps_precisao_m=-1).validar()


def test_export_geojson_e_csv_com_codigos_ibge():
    geo = json.loads(export_geojson([_registro()], REF))
    feat = geo["features"][0]
    assert feat["geometry"]["coordinates"] == [-48.55, -22.29]
    props = feat["properties"]
    assert props["cod_municipio_ibge"] == "3525300"
    assert props["banda_ibge"] == "3-4"
    assert props["idade_dado_dias"] == 6
    assert props["dap_cm"] is None

    linhas = export_csv([_registro()], REF).strip().splitlines()
    assert "cod_municipio_ibge" in linhas[0] and "banda_ibge" in linhas[0]
    assert "3525300" in linhas[1] and "3-4" in linhas[1]


def test_freshness_nunca_ausencia():
    faces = [
        {"face_quadra": "A", "ultima_passada": "2026-12-01"},
        {"face_quadra": "B", "ultima_passada": "2026-01-01"},
        {"face_quadra": "C", "ultima_passada": None},
    ]
    out = classificar_freshness(faces, limiar_dias=90, referencia=REF)
    assert [f["freshness"] for f in out] == ["atual", "envelhecido", "envelhecido"]
    assert out[2]["idade_dado_dias"] is None
    assert all("ausencia" not in f["freshness"] for f in out)


def test_p4_cova_vazia_estado_e_remocao_evento_n3():
    # Mesmo default N=3 ja usado na drenagem; nao inventar outro limiar.
    assert MIN_PASSADAS_CONFIRMAR_REMOCAO == MIN_PASSADAS_DEFAULT == 3
    # Estado: cova sem arvore, oportunidade de plantio, numa passada.
    _registro(classe_id="canteiro_calcada_vazio", posicao="calcada",
              tipo_evento="persistente").validar()
    with pytest.raises(ValueError, match="posicao='calcada'"):
        _registro(classe_id="canteiro_calcada_vazio",
                  posicao="canteiro_central").validar()
    with pytest.raises(ValueError, match="posicao='calcada'"):
        _registro(classe_id="canteiro_calcada_vazio").validar()
    # Evento: exige N passadas; antes e nao_observado (oclusao != remocao).
    assert [classificar_ausencia_arvore(n) for n in (0, 1, 2)] == [
        "nao_observado"] * 3
    assert classificar_ausencia_arvore(3) == "arvore_removida_sem_replantio"
    assert classificar_ausencia_arvore(
        5, replantio_observado=True) == "novo"
    _registro(tipo_evento="nao_observado",
              passadas_confirmacao_remocao=1).validar()
    with pytest.raises(ValueError, match="nao_observado"):
        _registro(tipo_evento="arvore_removida_sem_replantio",
                  passadas_confirmacao_remocao=2).validar()
    _registro(tipo_evento="arvore_removida_sem_replantio",
              passadas_confirmacao_remocao=3).validar()
    # Naturezas nao se trocam: evento nao e classe_id, estado nao e evento,
    # rotulo fundido aposentado e rejeitado com migracao.
    with pytest.raises(ValueError, match="evento, nao classe_id"):
        _registro(classe_id="arvore_removida_sem_replantio").validar()
    with pytest.raises(ValueError):
        _registro(tipo_evento="canteiro_calcada_vazio").validar()
    with pytest.raises(ValueError, match="aposentada"):
        _registro(classe_id="cortada_sem_replantio").validar()
    with pytest.raises(ValueError):
        _registro(passadas_confirmacao_remocao=-1).validar()
    csv_ = export_csv([_registro(
        tipo_evento="arvore_removida_sem_replantio",
        passadas_confirmacao_remocao=3)], REF)
    assert "passadas_confirmacao_remocao" in csv_.splitlines()[0]
