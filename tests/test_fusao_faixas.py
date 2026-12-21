"""ADENDO10 C3: fusão por faixas discretas do canteiro_central. Sintético."""

import pytest

from brazil_tech_mapeamentos.fusao_faixas import (
    DeteccaoFaixa,
    fundir_faixas,
    gerar_candidatos,
)


def det(id_, passada, faixa, s):
    return DeteccaoFaixa(id_, passada, faixa, s)


def test_beiradas_opostas_nunca_fundem():
    dets = [det("a", "ida", "beirada_a", 100.0),
            det("b", "volta", "beirada_b", 101.0)]
    assert gerar_candidatos(dets) == []
    c = fundir_faixas(dets)
    assert (c.piso, c.teto, c.estimativa_pontual) == (2, 2, 2)


def test_mesma_faixa_certa_fecha_intervalo():
    dets = [det("a", "ida", "centro", 100.0),
            det("b", "volta", "centro", 103.0)]
    c = fundir_faixas(dets, {("a", "b"): 0.95})
    assert (c.piso, c.teto, c.estimativa_pontual) == (1, 1, 1)
    assert c.largura == 0


def test_adjacente_incerto_abre_intervalo():
    # mesma árvore lida centro na ida e beirada_a na volta, prob. média:
    # piso funde, teto separa (só par certo mesma-faixa funde no teto)
    dets = [det("a", "ida", "centro", 100.0),
            det("b", "volta", "beirada_a", 102.0)]
    c = fundir_faixas(dets, {("a", "b"): 0.6})
    assert (c.piso, c.teto, c.estimativa_pontual) == (1, 2, 1)
    assert c.publicar()["fila_humana_contagem"] is False


def test_tolerancia_longitudinal_e_mesma_passada():
    dets = [det("a", "ida", "centro", 100.0),
            det("b", "volta", "centro", 130.0),   # longe demais
            det("c", "ida", "centro", 101.0)]     # mesma passada de a
    cands = gerar_candidatos(dets)
    assert {(c.id_a, c.id_b) for c in cands} == {("b", "c")} or \
        {(c.id_a, c.id_b) for c in cands} == set()
    # b-c: |130-101|=29 > 12, logo nenhum candidato
    assert cands == []


def test_emparelhamento_maximo_nao_guloso():
    # a1-b1, a1-b2, a2-b1: guloso pode travar em 1; máximo é 2
    dets = [det("a1", "ida", "centro", 100.0),
            det("a2", "ida", "centro", 104.0),
            det("b1", "volta", "centro", 102.0),
            det("b2", "volta", "beirada_a", 95.0)]
    probs = {("a1", "b1"): 0.9, ("a1", "b2"): 0.9, ("a2", "b1"): 0.9}
    c = fundir_faixas(dets, probs, tolerancia_m=12.0)
    assert c.piso == 2          # 4 detecções - 2 fusões
    assert c.teto == 3          # só pares certos mesma faixa: a1-b1 ou a2-b1
    assert c.piso <= c.estimativa_pontual <= c.teto


def test_validacao():
    with pytest.raises(ValueError):
        fundir_faixas([det("a", "ida", "meio", 0.0)])
    with pytest.raises(ValueError):
        fundir_faixas([det("a", "ida", "centro", 0.0),
                       det("a", "volta", "centro", 1.0)])
