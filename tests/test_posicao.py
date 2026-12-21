from pathlib import Path

import pytest

from brazil_tech_mapeamentos.adequacao_especies import (
    BIODIVERSIDADE_HIPOTESE,
    PLANTIO_NATIVAS_FRUTO_PEQUENO,
    risco_por_posicao,
)
from brazil_tech_mapeamentos.modelo_indices import (
    INDICES_PROXIMO_MODELO,
    gerar_data_yaml,
    mapa_codigo_indice,
)
from brazil_tech_mapeamentos.schema_evento import (
    POSICOES,
    RegistroEvento,
    denominadores_posicao,
    export_csv,
)
from brazil_tech_mapeamentos.taxonomy import carregar

RAIZ = Path(__file__).resolve().parents[1]


def _reg(posicao=None, i="e"):
    return RegistroEvento(id_evento=i, classe_id="arvore_media",
                          lat=-22.29, lon=-48.55, posicao=posicao)


def test_mapa_310_13_no_data_yaml():
    tax = carregar(RAIZ / "taxonomy.yaml")
    assert mapa_codigo_indice(INDICES_PROXIMO_MODELO, tax)[13] == 310
    texto = gerar_data_yaml(INDICES_PROXIMO_MODELO, tax, 2)
    assert "13: placa_sinalizacao  # codigo 310" in texto
    assert "mapa_codigo_catalogo" in texto and "  13: 310" in texto
    assert "  310: placa_sinalizacao" in texto
    gravado = (RAIZ / "docs/f1/data_proximo_14classes.yaml").read_text()
    assert gravado == texto


def test_posicao_validacao_e_denominadores():
    assert POSICOES == {"calcada", "canteiro_central", "praca",
                        "outra_area_publica"}
    regs = [_reg("calcada", "1"), _reg("calcada", "2"),
            _reg("canteiro_central", "3"), _reg("praca", "4"),
            _reg("outra_area_publica", "5"), _reg(None, "6")]
    d = denominadores_posicao(regs)
    assert d["denominador_so_calcada_fatec"] == 2
    assert d["denominador_calcada_canteiro_central_ibge"] == 3
    assert d["fora_dos_dois"] == 2
    assert d["sem_posicao_pendente"] == 1
    with pytest.raises(ValueError):
        _reg("meio_da_rua").validar()
    assert "posicao" in export_csv(regs[:1]).splitlines()[0]


def test_risco_por_posicao_e_hipoteses():
    assert risco_por_posicao(
        "mangueira", "calcada")["classe_risco"].startswith("risco_pedestre")
    assert "derrapagem" in risco_por_posicao(
        "abacateiro", "canteiro_central")["classe_risco"]
    assert risco_por_posicao("mangueira", None)["classe_risco"] == "PENDENTE"
    assert BIODIVERSIDADE_HIPOTESE["status"] == "HIPOTESE"
    assert "120 vs 118" in BIODIVERSIDADE_HIPOTESE["ressalva_origem"]
    assert PLANTIO_NATIVAS_FRUTO_PEQUENO["nunca_calcada"] == (
        "mangueira", "abacateiro")
