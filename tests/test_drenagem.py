"""Blocos 3+4 — sintético rotulado; nada aqui é dado real de Jaú."""

from pathlib import Path

import pytest

from brazil_tech_mapeamentos.drenagem import (
    CadastroRedeSubterranea,
    ContextoRisco,
    Dispositivo,
    acumulado_janela,
    deficit_microdrenagem,
    espacamento,
    ler_serie_cemaden_csv,
    relatorio_defesa_civil,
    risco_obstrucao_drenagem,
)
from brazil_tech_mapeamentos.schema_evento import RegistroEvento
from brazil_tech_mapeamentos.taxonomy import carregar

RAIZ = Path(__file__).resolve().parents[1]


def _disp(**kw):
    base = {"id_dispositivo": "d1", "classe_id": "boca_lobo",
            "lat": -22.29, "lon": -48.55, "estado": "obstruida",
            "trecho_id": "T1", "rua": "Rua Sintética", "face_quadra": "F1",
            "data_deteccao": "2026-12-19T10:00:00", "foto_ref": "foto-sintetica.jpg"}
    base.update(kw)
    return Dispositivo(**base)


def test_classes_drenagem_fora_baseline_e_reservados():
    tax = carregar(RAIZ / "taxonomy.yaml")
    assert tax.por_id("boca_lobo").codigo == 501
    assert tax.por_id("bueiro_tampa").codigo == 502
    assert tax.por_id("boca_lobo").alerta == "normal"
    assert tax.por_id("alagamento").codigo == 901  # reservado, não treinar
    assert all(c.codigo not in range(901, 907)
               for c in tax.por_grupo("drenagem_infraestrutura"))


def test_estado_e_derivado_nao_classe():
    _disp().validar()
    with pytest.raises(ValueError):
        _disp(classe_id="alagamento").validar()
    with pytest.raises(ValueError):
        _disp(estado="transbordando").validar()


def test_espacamento_e_deficit_so_com_passada():
    d2 = _disp(id_dispositivo="d2", lon=-48.549)  # ~103 m a leste (sintético)
    esp = espacamento([_disp(), d2])
    assert 90 < esp[0]["distancia_m"] < 120
    trechos = [{"trecho_id": "T1", "n_passadas": 3},
               {"trecho_id": "T2", "n_passadas": 3},
               {"trecho_id": "T3", "ultima_passada": None}]
    out = deficit_microdrenagem(trechos, [_disp()])
    assert [t["status_microdrenagem"] for t in out] == [
        "com_dispositivo", "ausencia_observada", "cobertura_insuficiente"]
    assert out[1]["deficit"] == "PENDENTE"  # sem referência declarada


def test_risco_nulo_sem_fonte_e_derivado_com_fonte():
    with pytest.raises(ValueError):
        ContextoRisco(area_risco_inundacao=True).validar()
    sem = risco_obstrucao_drenagem(_disp(), [])
    assert sem["area_risco_inundacao"] is None  # desconhecido, não "não"
    ctx = ContextoRisco(face_quadra="F1", area_risco_inundacao=True,
                        fonte_do_dado="mapa_oficial", data_fonte="2026-12-01")
    perto = [{"classe_id": "lixo_irregular", "lat": -22.29, "lon": -48.55}]
    com = risco_obstrucao_drenagem(_disp(), perto, ctx)
    assert com["risco_obstrucao_drenagem"] == "alto"
    assert "detecção automática não confirmada" in com["rotulo"]


def test_schema_risco_nulo_e_validacao():
    r = RegistroEvento(id_evento="e1", classe_id="boca_lobo",
                       lat=-22.29, lon=-48.55)
    r.validar()
    assert r.area_risco_inundacao is None and r.fonte_do_dado is None
    with pytest.raises(ValueError):
        RegistroEvento(id_evento="e2", classe_id="boca_lobo", lat=0, lon=0,
                       area_risco_inundacao=False).validar()


def test_relatorio_defesa_civil_tres_secoes_e_cadastro_ausente():
    txt = relatorio_defesa_civil(
        [_disp()], [{"trecho_id": "T2", "rua": "Rua B", "n_passadas": 3}],
        data_relatorio="2026-12-19")
    assert "## 1. Obstrução" in txt and "## 2. Ausência observada" in txt
    assert "## 3. Área de risco oficial" in txt
    assert "não é prova de descumprimento" in txt
    assert "cadastro ausente" in txt
    assert CadastroRedeSubterranea(fonte="prefeitura").status == "cadastro_oficial"


def test_cemaden_csv_e_acumulado_sintetico():
    serie = ler_serie_cemaden_csv(
        "estacao,datahora,precipitacao_mm\n"
        "Jardim Novo Horizonte,2026-12-18T22:00:00+00:00,77.0\n"
        "Jardim Novo Horizonte,2026-12-18T23:00:00+00:00,10.0\n")
    assert acumulado_janela(serie, "2026-12-18T22:00:00+00:00",
                            "2026-12-18T22:59:59+00:00") == 77.0
    with pytest.raises(ValueError):
        ler_serie_cemaden_csv("a,b\n1,2\n")
