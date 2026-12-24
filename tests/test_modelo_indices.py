from pathlib import Path

import pytest

from brazil_tech_mapeamentos.modelo_indices import (
    INDICES_DETECTOR_V3,
    INDICES_E2_RECORTE,
    INDICES_LEGADO_SEM_TREINO,
    INDICES_MODELO_ATUAL,
    INDICES_PROXIMO_MODELO,
    ManifestoModelo,
    sha256_bytes,
    validar_evolucao,
    validar_indices,
)
from brazil_tech_mapeamentos.taxonomy import carregar

RAIZ = Path(__file__).resolve().parents[1]


def test_atual_e_proximo():
    tax = carregar(RAIZ / "taxonomy.yaml")
    # Historico F1.2: slots 0-4 porte, hoje atributo; legado declarado.
    validar_indices(INDICES_MODELO_ATUAL, tax, INDICES_LEGADO_SEM_TREINO)
    validar_indices(INDICES_PROXIMO_MODELO, tax, INDICES_LEGADO_SEM_TREINO)
    validar_indices(INDICES_DETECTOR_V3, tax, INDICES_LEGADO_SEM_TREINO)
    validar_evolucao(INDICES_PROXIMO_MODELO, INDICES_DETECTOR_V3)
    assert INDICES_DETECTOR_V3[13] == "placa_sinalizacao"
    assert INDICES_DETECTOR_V3[14] == "arvore"
    assert tax.por_id("arvore").codigo == 106
    # Porte fora dos slots legados congelados 0-4 e rejeitado.
    with pytest.raises(ValueError, match="classificacao_recorte"):
        validar_indices(("arvore", "arbusto"), tax)
    validar_evolucao(INDICES_MODELO_ATUAL, INDICES_PROXIMO_MODELO)
    assert len(INDICES_MODELO_ATUAL) == 13
    assert INDICES_PROXIMO_MODELO[13] == "placa_sinalizacao"
    assert tax.por_id("placa_sinalizacao").codigo == 310
    assert tax.por_id("placa_sinalizacao").tarefa == "deteccao"


def test_e2_nunca_detector():
    tax = carregar(RAIZ / "taxonomy.yaml")
    for classe_id in INDICES_E2_RECORTE + ("saude_boa",):
        assert tax.por_id(classe_id).tarefa == "classificacao_recorte"
        with pytest.raises(ValueError, match="classificacao_recorte"):
            validar_indices(INDICES_MODELO_ATUAL + (classe_id,), tax)
    assert tax.por_id("placa_dano").codigo == 311
    assert tax.por_id("placa_integra").codigo == 312


def test_aposentada_e_remapeamento_proibidos():
    tax = carregar(RAIZ / "taxonomy.yaml")
    with pytest.raises(ValueError):
        validar_indices(INDICES_MODELO_ATUAL + ("placa_danificada",), tax)
    with pytest.raises(ValueError, match="remapeamento"):
        validar_evolucao(INDICES_MODELO_ATUAL, ("placa_sinalizacao",) + INDICES_MODELO_ATUAL)


def test_manifesto_pareado_hash():
    m = ManifestoModelo(1, INDICES_MODELO_ATUAL, sha256_bytes(b"data.yaml"),
                        {"best.pt": "7ec9adfb"}, {"placa_e2": INDICES_E2_RECORTE})
    assert '"placa_e2"' in m.para_json()


def test_p4_estado_e_evento_nunca_detector():
    tax = carregar(RAIZ / "taxonomy.yaml")
    with pytest.raises(ValueError, match="classificacao_recorte"):
        validar_indices(INDICES_MODELO_ATUAL + ("canteiro_calcada_vazio",), tax)
    with pytest.raises(ValueError, match="evento_derivado"):
        validar_indices(
            INDICES_MODELO_ATUAL + ("arvore_removida_sem_replantio",), tax)
