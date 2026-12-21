"""ADENDO 7 itens 2,3,4,10,11 — sintético rotulado."""
from pathlib import Path

import pytest
import yaml

from brazil_tech_mapeamentos.conformidade import CONFIG_JAU, avaliar_conformidade
from brazil_tech_mapeamentos.drenagem import Dispositivo, deficit_microdrenagem, espacamento
from brazil_tech_mapeamentos.mapa_base import JAU_FACES_IBGE_M, JAU_FACES_RESIDENCIAIS_M
from brazil_tech_mapeamentos.schema_silva_filho import MAPEAMENTO
from brazil_tech_mapeamentos.taxonomy import carregar, validar

RAIZ = Path(__file__).resolve().parents[1]


def test_ids_501_505_e_907_911_anulados():
    tax = carregar(RAIZ / "taxonomy.yaml")
    cod = {c.id: c.codigo for c in tax.por_grupo("drenagem_infraestrutura")}
    assert cod == {"boca_lobo": 501, "bueiro_tampa": 502, "sarjeta_canaleta": 503,
                   "agua_parada": 504, "erosao_solo": 505}
    assert tax.por_id("alagamento").codigo == 901
    dados = yaml.safe_load((RAIZ / "taxonomy.yaml").read_text(encoding="utf-8"))
    dados["grupos"]["drenagem_infraestrutura"]["classes"][0]["codigo"] = 907
    with pytest.raises(ValueError, match="anulado"):
        validar(dados)


def test_drenagem_3_passadas_oclusao_e_deficit_pendente():
    d = Dispositivo("d1", "boca_lobo", -22.29, -48.55, confianca=0.8, ocluido=True,
                    trecho_id="T1")
    assert d.confianca_ajustada == 0.4
    d2 = Dispositivo("d2", "boca_lobo", -22.29, -48.549, trecho_id="T1")
    esp = espacamento([d, d2])
    assert esp[0]["rotulo"] == "espacamento_observado" and esp[0]["deficit"] == "PENDENTE"
    trechos = [{"trecho_id": "T2", "n_passadas": 2},
               {"trecho_id": "T3", "n_passadas": 3},
               {"trecho_id": "T1", "n_passadas": 3}]
    out = deficit_microdrenagem(trechos, [d])
    assert [t["status_microdrenagem"] for t in out] == [
        "cobertura_insuficiente", "ausencia_observada", "com_dispositivo"]
    assert out[1]["deficit"] == "PENDENTE"
    ref = {"fonte": "manual sintético", "espacamento_max_m": 50}
    out2 = deficit_microdrenagem(trechos, [d], referencia=ref)
    assert out2[1]["status_microdrenagem"] == "deficit_dispositivo"


def test_denominador_oficial_e_conformidade_config():
    assert (JAU_FACES_IBGE_M, JAU_FACES_RESIDENCIAIS_M) == (9084, 5925)
    r = avaliar_conformidade(CONFIG_JAU)
    assert r["tronco_unico_altura"]["status"] == "PENDENTE"
    assert r["verificacao_fonte"] == "VERIFICADO_2026-12-21"
    # ADENDO 10: 0,5 m2 >= 0,25 legal; tronco 1,9 < 2,00 preferencial
    r2 = avaliar_conformidade(CONFIG_JAU, tronco_unico_altura_m=1.9,
                              canteiro_calcada_m2=0.5)
    assert r2["tronco_unico_altura"]["status"] == "abaixo_do_preferencial"
    assert r2["canteiro_calcada"]["status"] == "conforme"
    assert "iir_valoracao" in MAPEAMENTO
