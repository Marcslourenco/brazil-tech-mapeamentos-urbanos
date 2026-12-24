"""Guardas 24/12/2026 (held-out Luiz Zanola F/J/L/M/O)."""
import pytest

from brazil_tech_mapeamentos.guardas import (
    DESTINACAO_OCORRENCIA_JAU,
    ROTULO_GALHOS_FIOS,
    avaliar_risco_faixa_servidao,
    classificar_conflito_arvore,
    severidade_copa_fio,
)
from brazil_tech_mapeamentos.schema_evento import RegistroEvento


def test_tipo_rede_nunca_rebaixa_severidade():
    for rede in ("telecom", "iluminacao_publica", "distribuicao",
                 "indeterminada"):
        assert severidade_copa_fio("alta", rede) == "alta"
    with pytest.raises(ValueError):
        severidade_copa_fio("alta", "fibra_do_vizinho")


def test_rotulo_galhos_fios_exato():
    assert ROTULO_GALHOS_FIOS == (
        "contato aparente copa–fiação aérea compartilhada — risco "
        "elétrico potencial, NÃO confirmado em campo")


def test_leucena_base_legal_x_saudavel_sob_fiacao():
    assert classificar_conflito_arvore("leucena", sob_fiacao=True) == \
        "especie_proibida_art19_substituicao_legalmente_devida"
    assert classificar_conflito_arvore("ipe", sob_fiacao=True) == \
        "conflito_de_manejo_sob_fiacao_nao_e_justificativa_de_corte"
    assert classificar_conflito_arvore("flamboyant") == \
        "especie_proibida_em_vias_art19"


def test_faixa_servidao_sem_largura_e_indeterminado():
    assert "PENDENTE" in avaliar_risco_faixa_servidao("mato_alto")
    assert "PENDENTE" in avaliar_risco_faixa_servidao(
        "fumaca_incendio", dentro_da_faixa=True)
    assert avaliar_risco_faixa_servidao(
        "mato_alto", dentro_da_faixa=True, largura_faixa_m=30.0
    ).startswith("risco_vegetacao_em_faixa")
    assert avaliar_risco_faixa_servidao("buraco_asfalto") == \
        "classe_fora_do_cruzamento_faixa_servidao"


def test_schema_rejeita_laudo_corte_supressao():
    base = dict(id_evento="e1", classe_id="galhos_fios",
                lat=-22.29, lon=-48.55)
    RegistroEvento(**base).validar()
    for chave in ("emite_laudo", "autoriza_corte", "recomenda_supressao"):
        with pytest.raises(ValueError, match="guardas"):
            RegistroEvento(**base, extras={chave: True}).validar()


def test_destinacao_jau_e_config_sem_contato():
    d = DESTINACAO_OCORRENCIA_JAU["galhos_fios"]
    assert d["destino_config"] == "SEMEIA"
    assert d["contato_automatico"] is False
