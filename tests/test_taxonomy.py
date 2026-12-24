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
    # 31 baseline -1 placa aposentada +2 E1/E2 + saúde 401-403/405/406
    # (404 aposentado P4) + 5 drenagem.
    assert len(tax.classes) == sum(GRUPOS_ESPERADOS.values()) == 45
    assert len(tax.reservados) == RESERVADOS_ESPERADOS == 6
    for grupo, esperado in GRUPOS_ESPERADOS.items():
        assert len(tax.por_grupo(grupo)) == esperado
        assert len(tax.por_categoria(grupo)) == esperado


def test_ids_canonicos_unicos_e_consultaveis():
    tax = carregar(RAIZ / "taxonomy.yaml")
    assert len(tax.ids()) == len(tax.classes) + len(tax.reservados) == 51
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
              for c in tax.por_grupo("arvores_urbanas") if c.id != "arvore"}
    assert faixas == {
        "arbusto": (0.0, 1.0),
        "arvore_pequena": (1.1, 2.0),
        "arvore_media": (2.1, 4.0),
        "arvore_grande": (4.1, 8.0),
        "arvore_muito_grande": (8.0, None),
    }
    # IDs/códigos estáveis, inalterados pelo ADENDO 3.
    assert [c.codigo for c in tax.por_grupo("arvores_urbanas")] == [106, 101, 102, 103, 104, 105]
    # Porte = atributo de recorte; detector unico = arvore 106.
    assert tax.por_id("arvore").tarefa == "deteccao"
    assert all(tax.por_id(i).tarefa == "classificacao_recorte" for i in
               ("arbusto", "arvore_pequena", "arvore_media", "arvore_grande",
                "arvore_muito_grande"))
    dados = _dados()
    del dados["grupos"]["arvores_urbanas"]["classes"][1]["altura_faixa_m"]  # arbusto (0=arvore 106)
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


def test_p4_estado_cova_separado_de_evento_remocao():
    tax = carregar(RAIZ / "taxonomy.yaml")
    estado = tax.por_id("canteiro_calcada_vazio")
    evento = tax.por_id("arvore_removida_sem_replantio")
    assert (estado.codigo, estado.tarefa, estado.natureza) == (
        405, "classificacao_recorte", "estado_observavel")
    assert (evento.codigo, evento.tarefa, evento.natureza) == (
        406, "evento_derivado", "evento")
    assert "oportunidade de plantio" in estado.observacao
    assert "N=3" in evento.observacao and "nao_observado" in evento.observacao
    # Rotulo fundido e codigo 404 aposentados, nunca reutilizados.
    with pytest.raises(KeyError):
        tax.por_id("cortada_sem_replantio")
    with pytest.raises(KeyError):
        tax.por_codigo(404)
    dados = _dados()
    dados["grupos"]["saude_arvore"]["classes"][0]["codigo"] = 404
    with pytest.raises(ValueError, match="aposentado"):
        validar(dados)
    # Evento nao pode ser rebaixado a recorte (nem estado promovido a evento).
    dados = _dados()
    for classe in dados["grupos"]["saude_arvore"]["classes"]:
        if classe["id"] == "arvore_removida_sem_replantio":
            classe["tarefa"] = "classificacao_recorte"
    with pytest.raises(ValueError, match="evento_derivado"):
        validar(dados)
