import pytest

from brazil_tech_mapeamentos.ausencia import (
    ObservacaoAusencia,
    classificar_ausencia,
    resumo_auditoria_estratificada,
)


def test_confirmada_exige_duas_passadas_boas():
    assert classificar_ausencia(
        deteccoes=0, passadas_boa_visibilidade_sem_deteccao=2
    ) == "ausencia_confirmada"
    assert classificar_ausencia(
        deteccoes=0, passadas_boa_visibilidade_sem_deteccao=1
    ) == "ausencia_nao_observada"
    assert classificar_ausencia(
        deteccoes=0, passadas_boa_visibilidade_sem_deteccao=0
    ) == "ausencia_nao_observada"
    assert classificar_ausencia(
        deteccoes=1, passadas_boa_visibilidade_sem_deteccao=5
    ) == "presente"


def test_min_passadas_menor_que_dois_rejeitado():
    with pytest.raises(ValueError):
        classificar_ausencia(
            deteccoes=0, passadas_boa_visibilidade_sem_deteccao=1,
            min_passadas=1)


def test_estado_declarado_contraditorio_rejeitado():
    obs = ObservacaoAusencia(
        id_trecho="par-terco2", classe_id="arvore",
        passadas_boa_visibilidade_sem_deteccao=1, passadas_total=2,
        estado_declarado="ausencia_confirmada")
    with pytest.raises(ValueError):
        obs.validar()


def test_nao_observada_nunca_fn():
    obs = ObservacaoAusencia(id_trecho="impar-terco1", classe_id="arvore")
    props = obs.propriedades()
    assert props["estado_ausencia"] == "ausencia_nao_observada"
    assert props["conta_como_fn"] is False


def test_passadas_boas_nao_excedem_total():
    obs = ObservacaoAusencia(
        id_trecho="x", classe_id="arvore",
        passadas_boa_visibilidade_sem_deteccao=3, passadas_total=2)
    with pytest.raises(ValueError):
        obs.validar()


def test_auditoria_estratificada_nao_mistura_estratos():
    obs = [
        ObservacaoAusencia(
            id_trecho="a", classe_id="arvore", estrato_auditoria="aberto",
            passadas_boa_visibilidade_sem_deteccao=2, passadas_total=2),
        ObservacaoAusencia(
            id_trecho="b", classe_id="arvore",
            estrato_auditoria="grupo_denso", deteccoes=3, passadas_total=2),
        ObservacaoAusencia(id_trecho="c", classe_id="arvore"),
    ]
    resumo = resumo_auditoria_estratificada(obs)
    assert resumo["por_estrato"]["aberto"]["ausencia_confirmada"] == 1
    assert resumo["por_estrato"]["grupo_denso"]["presente"] == 1
    assert resumo["por_estrato"]["pendente"]["ausencia_nao_observada"] == 1
