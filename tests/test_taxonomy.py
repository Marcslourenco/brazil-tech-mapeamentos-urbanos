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
    # 31 baseline -1 placa aposentada +2 E1/E2 extra + 4 saúde + 5 drenagem (v4).
    assert len(tax.classes) == sum(GRUPOS_ESPERADOS.values()) == 43
    assert len(tax.reservados) == RESERVADOS_ESPERADOS == 6
    for grupo, esperado in GRUPOS_ESPERADOS.items():
        assert len(tax.por_grupo(grupo)) == esperado
        assert len(tax.por_categoria(grupo)) == esperado


def test_ids_canonicos_unicos_e_consultaveis():
    tax = carregar(RAIZ / "taxonomy.yaml")
    assert len(tax.ids()) == len(tax.classes) + len(tax.reservados) == 49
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


def test_faixas_altura_dos_portes_adendo3():
    tax = carregar(RAIZ / "taxonomy.yaml")
    faixas = {c.id: (c.altura_faixa_min_m, c.altura_faixa_max_m)
              for c in tax.por_grupo("arvores_urbanas")}
    assert faixas == {
        "arbusto": (0.0, 1.0),
        "arvore_pequena": (1.1, 2.0),
        "arvore_media": (2.1, 4.0),
        "arvore_grande": (4.1, 8.0),
        "arvore_muito_grande": (8.0, None),
    }
    # IDs/códigos estáveis, inalterados pelo ADENDO 3.
    assert [c.codigo for c in tax.por_grupo("arvores_urbanas")] == [101, 102, 103, 104, 105]
    dados = _dados()
    del dados["grupos"]["arvores_urbanas"]["classes"][0]["altura_faixa_m"]
    with pytest.raises(ValueError, match="altura_faixa_m"):
        validar(dados)


def test_placa_dois_estagios_e_305_aposentado():
    tax = carregar(RAIZ / "taxonomy.yaml")
    assert tax.por_codigo(310).id == "placa_sinalizacao"
    assert tax.por_id("placa_sinalizacao").tarefa == "deteccao"
    assert tax.por_id("placa_dano").tarefa == "classificacao_recorte"
    assert tax.por_id("placa_integra").codigo == 312
    with pytest.raises(KeyError):
        tax.por_id("placa_danificada")
    dados = _dados()
    dados["grupos"]["problemas_urbanos"]["classes"][0]["codigo"] = 305
    with pytest.raises(ValueError, match="aposentado"):
        validar(dados)


def test_frutiferas_alvo_mvp_7_e_oportunistas_11():
    tax = carregar(RAIZ / "taxonomy.yaml")
    frut = tax.por_grupo("frutiferas")
    alvo = {c.id: c.codigo for c in frut if c.escopo_mvp == "alvo"}
    assert alvo == {"amoreira": 202, "goiabeira": 207, "mamoeiro": 211,
                    "mangueira": 212, "pitangueira": 215, "roma": 216, "abacateiro": 218}
    assert sum(c.escopo_mvp == "oportunista" for c in frut) == 11
    ab = tax.por_id("abacateiro")
    assert (ab.nome_cientifico, ab.familia) == ("Persea americana", "Lauraceae")
    assert all(c.nome_cientifico and c.familia and c.origem for c in frut if c.escopo_mvp == "alvo")
    assert "Rubus" in tax.por_id("amoreira").observacao
