from pathlib import Path

import pytest

from brazil_tech_mapeamentos.taxonomy import CATEGORIAS_ESPERADAS, carregar, validar

RAIZ = Path(__file__).resolve().parents[1]


def test_taxonomy_yaml_da_raiz_e_valida():
    tax = carregar(RAIZ / "taxonomy.yaml")
    assert tax.version >= 1
    total = sum(CATEGORIAS_ESPERADAS.values())
    assert len(tax.classes) == total == 41
    for categoria, esperado in CATEGORIAS_ESPERADAS.items():
        assert len(tax.por_categoria(categoria)) == esperado


def test_ids_unicos_e_consultaveis():
    tax = carregar(RAIZ / "taxonomy.yaml")
    assert len(tax.ids()) == len(tax.classes)
    assert tax.por_id("problema_buraco").segmentacao is True
    assert tax.por_id("problema_arvore_risco_queda").alerta_critico is True
    with pytest.raises(KeyError):
        tax.por_id("classe_que_nao_existe")


def test_id_duplicado_e_rejeitado():
    dados = {
        "version": 1,
        "classes": [
            {"id": "x", "categoria": "porte", "nome": "X"},
            {"id": "x", "categoria": "porte", "nome": "X de novo"},
        ],
    }
    with pytest.raises(ValueError, match="duplicado"):
        validar(dados)


def test_categoria_desconhecida_e_rejeitada():
    dados = {
        "version": 1,
        "classes": [{"id": "x", "categoria": "inventada", "nome": "X"}],
    }
    with pytest.raises(ValueError, match="categoria desconhecida"):
        validar(dados)


def test_contagem_errada_e_rejeitada():
    dados = {
        "version": 1,
        "classes": [{"id": "porte_muda", "categoria": "porte", "nome": "Muda"}],
    }
    with pytest.raises(ValueError, match="esperado"):
        validar(dados)
