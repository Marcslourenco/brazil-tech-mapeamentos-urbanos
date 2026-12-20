"""B5/B9: intervalo piso/teto sem fila humana + QA amostral. Sintético."""

import pytest

from brazil_tech_mapeamentos.fusao_contagem import (
    ParIncerto,
    TrechoQA,
    fundir_contagem,
    qa_amostral,
)


def test_piso_teto_pontual_e_kpi():
    pares = [ParIncerto("a", "b", 0.9), ParIncerto("c", "d", 0.2),
             ParIncerto("e", "f", 0.5)]
    c = fundir_contagem(100, pares)
    assert (c.piso, c.teto, c.estimativa_pontual) == (97, 100, 98)
    assert c.largura == 3
    assert c.publicar()["fila_humana_contagem"] is False


def test_limite_por_finalidade():
    c = fundir_contagem(10, [ParIncerto("a", "b", 0.9)])
    assert c.valor_para("deficit") == c.piso == 9
    assert c.valor_para("plantio") == 9
    assert c.valor_para("risco") == c.teto == 10
    with pytest.raises(ValueError):
        c.valor_para("certificacao")


def test_par_sobreposto_e_entrada_invalida():
    with pytest.raises(ValueError):
        fundir_contagem(10, [ParIncerto("a", "b", 0.9), ParIncerto("b", "c", 0.9)])
    with pytest.raises(ValueError):
        fundir_contagem(1, [ParIncerto("a", "b", 0.9)])
    with pytest.raises(ValueError):
        ParIncerto("a", "a", 0.5).validar()


def test_sem_incertos_intervalo_zero():
    c = fundir_contagem(42, [])
    assert c.piso == c.teto == c.estimativa_pontual == 42
    assert c.largura_relativa == 0.0


def test_qa_amostral_erro_vies_fator():
    trechos = [TrechoQA("t1", 110, 100), TrechoQA("t2", 55, 50),
               TrechoQA("t3", 90, 100)]
    qa = qa_amostral(trechos)
    assert qa.n_trechos == 3
    assert qa.fator_correcao == pytest.approx(250 / 255)
    assert qa.vies_relativo == pytest.approx(255 / 250 - 1)
    lo, hi = qa.intervalo_fator
    assert lo <= qa.fator_correcao <= hi
    assert qa.publicar()["qa_tipo"] == "amostral_uma_vez_por_cidade"


def test_qa_vazio_e_pendente_nao_zero():
    with pytest.raises(ValueError):
        qa_amostral([])
    with pytest.raises(ValueError):
        qa_amostral([TrechoQA("t1", 0, 5)])
