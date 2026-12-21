from brazil_tech_mapeamentos.adequacao_especies import (
    CLASSIFICACAO_7,
    CONFIG_JAU_ADEQUACAO,
    indicador_risco_composto,
    lista_substituicao_utility,
)


def test_sete_classificadas_mamoeiro_pendente():
    assert len(CLASSIFICACAO_7) == 7
    assert CLASSIFICACAO_7["mamoeiro"][0] == "pendente"
    assert CLASSIFICACAO_7["mangueira"][0] == "manejo_risco"
    assert CLASSIFICACAO_7["abacateiro"][0] == "manejo_risco"
    assert CLASSIFICACAO_7["pitangueira"][0] == "plantio"


def test_jau_lei_local_art19_verificado_parcial():
    assert CONFIG_JAU_ADEQUACAO.verificacao_lei_local == \
        "VERIFICADO_2026-12-21_parcial_art19"
    assert CONFIG_JAU_ADEQUACAO.finalidade("leucena")[0] == "proibida"
    assert CONFIG_JAU_ADEQUACAO.finalidade("tulipa_africana")[0] == "proibida"
    assert CONFIG_JAU_ADEQUACAO.finalidade("acerola")[0] == "pendente"


def test_risco_composto_parcial_pendente():
    r = indicador_risco_composto(fruto_grande=True, sob_fiacao=True,
                                 inclinacao=None, poda_drastica=False)
    assert r["pontos"] == 2 and r["status"] == "PENDENTE_parcial"


def test_utility_preventiva_so_manejo_sob_rede():
    regs = [{"especie": "mangueira", "sob_fiacao": True, "trecho_id": "t1"},
            {"especie": "pitangueira", "sob_fiacao": True, "trecho_id": "t2"},
            {"especie": "mamoeiro", "sob_fiacao": True, "trecho_id": "t3"}]
    out = lista_substituicao_utility(regs)
    assert [o["especie"] for o in out] == ["mangueira"]
