"""Testes SINTÉTICOS rotulados — linha B2B copa-fio (galhos_fios).

Positivos reais brasileiros: PENDENTE da rota (adiada por chuva).
Nenhum teste aqui prova contato físico; o portão semântico é o objeto.
"""

import csv
import io
import json

import pytest

from brazil_tech_mapeamentos.copa_fio import (
    CONTATO_APARENTE,
    CONTATO_CONFIRMADO_HUMANO,
    INDETERMINADO,
    PROXIMIDADE,
    SEM_CONTATO_APARENTE,
    ObservacaoCopaFio,
    agregar_por_trecho,
    autorizar_claim_utility,
    distancia_minima_px,
    export_trechos_csv,
    export_trechos_geojson,
    medir,
)
from brazil_tech_mapeamentos.homografia import HomografiaBEV, MarcoVia


def _obs(id_="o1", trecho="T1", copa=None, fio=None, **kw):
    base = {"confianca": 0.9, "rua": "Rua Sintética", "bairro": "Centro"}
    base.update(kw)
    return ObservacaoCopaFio(
        id_observacao=id_, trecho_id=trecho, lat=-22.2965, lon=-48.5579,
        copa_poligono_px=copa or [(0, 0), (100, 0), (100, 100), (0, 100)],
        fio_polilinha_px=fio or [(150, 50), (300, 50)], **base)


def test_distancia_e_sobreposicao_sinteticas():
    dist, sobre, _ = distancia_minima_px(
        [(0, 0), (100, 0), (100, 100), (0, 100)], [(150, 50), (300, 50)])
    assert dist == 50 and not sobre
    dist, sobre, _ = distancia_minima_px(
        [(0, 0), (100, 0), (100, 100), (0, 100)], [(-10, 50), (200, 50)])
    assert dist == 0 and sobre  # fato 2D, não contato físico


def test_clearance_com_escala_e_severidade():
    m = medir(_obs(), escala_m_por_px=0.01)  # 50 px -> 0,50 m aparente
    assert m.clearance_aparente_m == pytest.approx(0.50)
    assert m.incerteza_m > 0
    assert m.estado_semantico == PROXIMIDADE and m.severidade == "alta"
    longe = medir(_obs(fio=[(400, 50), (500, 50)]), escala_m_por_px=0.01)
    assert longe.estado_semantico == SEM_CONTATO_APARENTE
    assert longe.severidade == "baixa"


def test_sobreposicao_nunca_e_tocando_sem_revisao():
    m = medir(_obs(fio=[(-10, 50), (200, 50)], rotulo_dado="real"),
              escala_m_por_px=0.01)
    assert m.estado_semantico == CONTATO_APARENTE
    assert m.severidade == "critica_aparente"
    assert not m.claim_utility_autorizado
    assert "revisão humana" in m.motivo_portao


def test_claim_so_com_revisao_humana_e_dado_real():
    obs = _obs(fio=[(-10, 50), (200, 50)], rotulo_dado="real",
               revisao_humana_confirmada=True, revisor="revisor-teste")
    m = medir(obs, escala_m_por_px=0.01)
    assert m.estado_semantico == CONTATO_CONFIRMADO_HUMANO
    assert m.claim_utility_autorizado
    # Mesmo com revisão, sintético nunca gera claim.
    obs_sint = _obs(fio=[(-10, 50), (200, 50)],
                    revisao_humana_confirmada=True, revisor="revisor-teste")
    ok, motivo = autorizar_claim_utility(obs_sint, CONTATO_CONFIRMADO_HUMANO)
    assert not ok and "sintético" in motivo
    with pytest.raises(ValueError):
        _obs(revisao_humana_confirmada=True).validar()  # revisor obrigatório


def test_sem_escala_ou_baixa_confianca_indeterminado():
    m = medir(_obs(rotulo_dado="real"))  # sem escala nem homografia
    assert m.estado_semantico == INDETERMINADO
    assert m.clearance_aparente_m is None  # PENDENTE, sem estimativa silenciosa
    assert not m.claim_utility_autorizado
    m2 = medir(_obs(confianca=0.3), escala_m_por_px=0.01)
    assert m2.estado_semantico == INDETERMINADO


def test_escala_via_homografia_existente():
    def projetar(x, y):
        return (960 + 900 * x / y, 540 + 700 / y)

    marcos = [MarcoVia(n, projetar(x, y), (x, y)) for n, x, y in [
        ("a", -3.5, 8.0), ("b", 3.5, 8.0), ("c", -1.75, 12.0),
        ("d", -1.75, 15.0), ("e", 5.0, 20.0), ("f", -3.5, 25.0)]]
    bev = HomografiaBEV(marcos)
    m = medir(_obs(), bev=bev)
    assert m.escala_m_por_px and m.escala_m_por_px > 0
    assert m.clearance_aparente_m is not None and m.incerteza_m > 0


def test_export_por_trecho_csv_geojson_rotulado():
    obs = [
        _obs("o1", "T1"),
        _obs("o2", "T1", fio=[(-10, 50), (200, 50)]),
        _obs("o3", "T2", fio=[(400, 50), (500, 50)]),
    ]
    medidas = [medir(o, escala_m_por_px=0.01) for o in obs]
    trechos = agregar_por_trecho(obs, medidas)
    assert [t["trecho_id"] for t in trechos] == ["T1", "T2"]
    t1 = trechos[0]
    assert t1["n_observacoes"] == 2 and t1["n_contato_aparente"] == 1
    assert t1["menor_clearance_aparente_m"] == 0
    assert t1["pior_severidade"] == "critica_aparente"
    assert t1["rotulo_dado"] == "sintetico" and t1["n_claim_autorizado"] == 0

    linhas = list(csv.DictReader(io.StringIO(export_trechos_csv(trechos))))
    assert linhas[0]["trecho_id"] == "T1"
    assert "revisão humana" in linhas[0]["semantica"]

    geo = json.loads(export_trechos_geojson(
        trechos, {"T1": [(-48.558, -22.297), (-48.557, -22.296)]}))
    assert geo["features"][0]["geometry"]["type"] == "LineString"
    assert geo["features"][1]["geometry"]["type"] == "Point"
    assert geo["features"][0]["properties"]["rotulo_dado"] == "sintetico"
