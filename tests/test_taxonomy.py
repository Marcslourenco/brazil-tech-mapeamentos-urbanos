from pathlib import Path

import pytest
import yaml

from brazil_tech_mapeamentos.taxonomy import (
    GRUPOS_ESPERADOS,
    RESERVADOS_ESPERADOS,
    carregar,
    validar,
)

RAIZ = Path(__file__).resolve().parents[1]


def _dados() -> dict:
    return yaml.safe_load((RAIZ / "taxonomy.yaml").read_text(encoding="utf-8"))


def test_taxonomy_yaml_da_raiz_e_valida():
    tax = carregar(RAIZ / "taxonomy.yaml")
    assert tax.versao >= 1
    # 31 treináveis (5+17+9) + 4 saúde 2º estágio; reservados fora do treino.
    assert len(tax.classes) == sum(GRUPOS_ESPERADOS.values()) == 35
    assert len(tax.reservados) == RESERVADOS_ESPERADOS == 6
    for grupo, esperado in GRUPOS_ESPERADOS.items():
        assert len(tax.por_grupo(grupo)) == esperado
        assert len(tax.por_categoria(grupo)) == esperado


def test_ids_canonicos_unicos_e_consultaveis():
    tax = carregar(RAIZ / "taxonomy.yaml")
    assert len(tax.ids()) == len(tax.classes) + len(tax.reservados) == 41
    assert tax.por_id("arbusto").codigo == 101
    assert tax.por_id("mangueira").grupo == "frutiferas"
    assert tax.por_id("buraco_asfalto").segmentacao is True
    assert tax.por_id("fumaca_incendio").alerta_critico is True
    assert tax.por_id("saude_boa").tarefa == "classificacao_recorte"
    assert tax.por_codigo(303).id == "poste_caido"
    assert tax.por_id("alagamento").grupo == "reservados"
    with pytest.raises(KeyError):
        tax.por_id("porte_muda")  # ID antigo do esqueleto, aposentado


def test_id_duplicado_e_rejeitado():
    dados = _dados()
    dados["grupos"]["frutiferas"]["classes"][0]["id"] = "arbusto"
    with pytest.raises(ValueError, match="id duplicado"):
        validar(dados)


def test_codigo_duplicado_e_rejeitado():
    dados = _dados()
    dados["grupos"]["frutiferas"]["classes"][0]["codigo"] = 101
    with pytest.raises(ValueError, match="código duplicado"):
        validar(dados)


def test_grupo_desconhecido_e_rejeitado():
    dados = _dados()
    dados["grupos"]["inventado"] = {"classes": []}
    with pytest.raises(ValueError, match="grupo desconhecido"):
        validar(dados)


def test_contagem_errada_e_rejeitada():
    dados = _dados()
    dados["grupos"]["arvores_urbanas"]["classes"].pop()
    with pytest.raises(ValueError, match="esperado"):
        validar(dados)
