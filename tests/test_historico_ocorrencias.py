"""Histórico x estado atual (requisito Marcos, 27/12/2026).

Resolvido nunca é apagado; estado atual e histórico não se confundem;
transitória confirma com 1 observação + revisão, persistente com N
passadas; focos contam instâncias, não presença.
"""
from datetime import datetime, timedelta, timezone

import pytest

from brazil_tech_mapeamentos.historico_ocorrencias import (
    CLASSES_TRANSITORIAS,
    ESCALA_SEVERIDADE,
    LIMIARES_SEVERIDADE,
    ConfigConfirmacao,
    ConfigHotspot,
    Ocorrencia,
    avaliar_confirmacao,
    detectar_hotspots,
    estado_atual,
    historico_agregado,
    ocorrencia_de_registro,
    registrar_ocorrencia,
    registrar_observacao,
    resolver_ocorrencia,
    tipo_classe,
)
from brazil_tech_mapeamentos.schema_evento import RegistroEvento

FUSO = timezone(timedelta(hours=-3))


def _instante(dia, hora=10):
    return datetime(2026, 12, dia, hora, tzinfo=FUSO)


def _fogo(id_, dia, **kw):
    base = {"id_ocorrencia": id_, "classe_id": "fumaca_incendio",
            "instante": _instante(dia), "id_face": "F1",
            "id_trecho": "T1", "id_setor": "S1",
            "revisao_humana": True, "revisor": "Marcos"}
    base.update(kw)
    return Ocorrencia(**base)


def _historico_base():
    historico = ()
    for ocorrencia in (
            _fogo("f1", 7, instancias=2, severidade="alta"),
            _fogo("f2", 7, instante=_instante(7, 15)),
            _fogo("f3", 9, instancias=3, severidade="critica"),
            _fogo("f4", 20, id_face="F2", id_trecho="T2"),
            Ocorrencia(id_ocorrencia="p1", classe_id="poste_caido",
                       instante=datetime(2026, 11, 30, 10, tzinfo=FUSO),
                       id_face="F1", id_setor="S1")):
        historico = registrar_ocorrencia(historico, ocorrencia)
    return historico


def test_resolvido_sai_do_estado_atual_e_permanece_no_historico():
    historico = _historico_base()
    resolvido = resolver_ocorrencia(
        historico, "f1", resolvida_em=_instante(7, 18),
        resolved_by="extincao_natural")
    # Nunca apagado: mesmo tamanho; historico original intacto (puro).
    assert len(resolvido) == len(historico) == 5
    assert all(o.ativa for o in historico)
    atual = estado_atual(resolvido, _instante(21))
    assert [linha["id_ocorrencia"] for linha in atual] == [
        "p1", "f2", "f3", "f4"]  # f1 fora do estado atual
    agregado = historico_agregado(resolvido, granularidade="dia")
    dia7 = [linha for linha in agregado
            if linha["periodo"] == "2026-12-07"]
    assert len(dia7) == 1
    assert dia7[0]["ocorrencias"] == 2 and dia7[0]["resolvidas"] == 1
    assert dia7[0]["por_resolved_by"] == {"extincao_natural": 1}
    # Resolver de novo nao reescreve o registro historico.
    with pytest.raises(ValueError, match="ja resolvida"):
        resolver_ocorrencia(resolvido, "f1", resolvida_em=_instante(8))
    with pytest.raises(KeyError):
        resolver_ocorrencia(resolvido, "inexistente",
                            resolvida_em=_instante(8))


def test_estado_atual_traz_idade_do_dado_e_confirmacao():
    historico = registrar_ocorrencia((), _fogo("f1", 7, instancias=2))
    atual = estado_atual(historico, _instante(9))
    assert atual[0]["idade_horas"] == 48
    assert atual[0]["idade_dias"] == 2
    assert atual[0]["instancias"] == 2  # 2 focos = 2, nao presenca
    assert atual[0]["confirmada"] is True
    assert atual[0]["severidade"] == "PENDENTE"  # nao avaliada != baixa
    with pytest.raises(ValueError, match="dado futuro"):
        estado_atual(historico, _instante(6))


def test_agregacao_dia_semana_mes_ano_e_unidades():
    historico = _historico_base()
    historico = resolver_ocorrencia(
        historico, "f1", resolvida_em=_instante(7, 18),
        resolved_by="extincao_natural")
    historico = resolver_ocorrencia(
        historico, "f2", resolvida_em=_instante(8))  # default declarado

    def linha(granularidade, classe, periodo, unidade="face",
              unidade_id="F1"):
        linhas = historico_agregado(
            historico, granularidade=granularidade, unidade=unidade)
        encontradas = [item for item in linhas
                       if item["classe_id"] == classe
                       and item["periodo"] == periodo
                       and item["unidade_id"] == unidade_id]
        assert len(encontradas) == 1, linhas
        return encontradas[0]

    dia = linha("dia", "fumaca_incendio", "2026-12-07")
    assert (dia["ocorrencias"], dia["instancias"]) == (2, 3)
    assert dia["resolvidas"] == 2 and dia["ativas"] == 0
    assert dia["por_resolved_by"] == {
        "desconhecido": 1, "extincao_natural": 1}
    assert dia["severidade_maxima"] == "alta"
    assert dia["ocorrencias_sem_severidade"] == 1

    # 07/12/2026 e segunda: f1, f2 (07) e f3 (09) na mesma semana ISO.
    semana = linha("semana", "fumaca_incendio", "2026-W50")
    assert semana["inicio_periodo"] == "2026-12-07"
    assert (semana["ocorrencias"], semana["instancias"]) == (3, 6)
    assert semana["severidade_maxima"] == "critica"

    mes = linha("mes", "fumaca_incendio", "2026-12")
    assert (mes["ocorrencias"], mes["instancias"]) == (3, 6)
    assert linha("mes", "poste_caido", "2026-11")["ocorrencias"] == 1
    ano = linha("ano", "fumaca_incendio", "2026")
    assert (ano["ocorrencias"], ano["instancias"]) == (3, 6)
    assert linha("ano", "fumaca_incendio", "2026",
                 unidade_id="F2")["ocorrencias"] == 1

    # Mesma agregacao por trecho e por setor.
    assert linha("mes", "fumaca_incendio", "2026-12", unidade="trecho",
                 unidade_id="T1")["ocorrencias"] == 3
    assert linha("mes", "fumaca_incendio", "2026-12", unidade="setor",
                 unidade_id="S1")["ocorrencias"] == 4
    with pytest.raises(ValueError):
        historico_agregado(historico, granularidade="trimestre")
    with pytest.raises(ValueError):
        historico_agregado(historico, unidade="bairro")


def test_agregacao_sem_unidade_cai_em_pendente_nunca_some():
    historico = registrar_ocorrencia(
        (), Ocorrencia(id_ocorrencia="x1", classe_id="buraco_asfalto",
                       instante=_instante(7), id_face="F9"))
    linhas = historico_agregado(historico, unidade="setor")
    assert len(linhas) == 1
    assert linhas[0]["unidade_id"] == "PENDENTE"
    assert linhas[0]["ocorrencias"] == 1
    # Para hotspot, desconhecido nao e "mesmo local": fica fora.
    assert detectar_hotspots(historico, unidade="setor") == []


def test_hotspot_n_em_t_conta_resolvidas_e_e_parametrizavel():
    historico = _historico_base()
    for id_ in ("f1", "f2", "f3"):  # hoje nao ha fogo em F1...
        historico = resolver_ocorrencia(
            historico, id_, resolvida_em=_instante(21),
            resolved_by="extincao_natural")
    hotspots = detectar_hotspots(historico)  # default N=3, T=30 (HIPOTESE)
    assert len(hotspots) == 1
    hotspot = hotspots[0]
    assert (hotspot["classe_id"], hotspot["unidade_id"]) == (
        "fumaca_incendio", "F1")
    assert hotspot["ocorrencias_na_janela"] == 3
    assert hotspot["instancias_na_janela"] == 6  # instancias, nao presenca
    assert hotspot["resolvidas_historico"] == 3  # resolvida conta
    assert "HIPOTESE" in hotspot["regra"]
    # Parametrizavel: N maior ou janela curta desfaz o hotspot.
    assert detectar_hotspots(
        historico, config=ConfigHotspot(n_minimo=4)) == []
    assert detectar_hotspots(
        historico, config=ConfigHotspot(janela_dias=1)) == []
    # Fronteira inclusiva: N=2 com exatamente T dias entre eventos.
    par = ()
    for id_, dia in (("a", 1), ("b", 31)):
        par = registrar_ocorrencia(par, _fogo(
            id_, dia, instante=datetime(2026, 12, dia, 10, tzinfo=FUSO)))
    assert len(detectar_hotspots(
        par, config=ConfigHotspot(n_minimo=2, janela_dias=30))) == 1
    assert detectar_hotspots(
        par, config=ConfigHotspot(n_minimo=2, janela_dias=29)) == []


def test_transitoria_confirma_com_1_e_revisao_persistente_exige_n():
    assert CLASSES_TRANSITORIAS == frozenset({"fumaca_incendio"})
    assert tipo_classe("fumaca_incendio") == "transitoria"
    # Fora da lista = persistente por padrao declarado, inclusive
    # reservada ainda nao classificada e classe desconhecida.
    for classe in ("arvore", "poste_caido", "alagamento", "desconhecida"):
        assert tipo_classe(classe) == "persistente"

    fogo = avaliar_confirmacao(
        "fumaca_incendio", observacoes=1, revisao_humana=True)
    assert fogo.confirmada and fogo.tipo_classe == "transitoria"
    sem_revisao = avaliar_confirmacao("fumaca_incendio", observacoes=1)
    assert not sem_revisao.confirmada
    assert "revisao humana" in sem_revisao.motivo

    poste = avaliar_confirmacao(
        "poste_caido", observacoes=1, revisao_humana=True)
    assert not poste.confirmada and poste.faltam_observacoes == 2
    assert avaliar_confirmacao(
        "poste_caido", observacoes=3).confirmada
    # N e config: com N=2, duas passadas confirmam a persistente.
    assert avaliar_confirmacao(
        "poste_caido", observacoes=2,
        config=ConfigConfirmacao(min_passadas_persistente=2)).confirmada

    # Fluxo no historico: passadas somam ate confirmar, sem apagar.
    historico = registrar_ocorrencia((), Ocorrencia(
        id_ocorrencia="p1", classe_id="poste_caido",
        instante=_instante(7), id_face="F1"))
    assert not historico[0].confirmada()
    historico = registrar_observacao(historico, "p1")
    historico = registrar_observacao(historico, "p1")
    assert historico[0].observacoes == 3 and historico[0].confirmada()


def test_resolved_by_invalido_rejeitado_e_default_desconhecido():
    historico = registrar_ocorrencia((), _fogo("f1", 7))
    with pytest.raises(ValueError, match="resolved_by invalido"):
        resolver_ocorrencia(historico, "f1", resolvida_em=_instante(8),
                            resolved_by="prefeitura")
    with pytest.raises(ValueError, match="resolved_by invalido"):
        _fogo("f2", 7, resolvida_em=_instante(8), resolved_by="chuva")
    # Ativa nao tem resolved_by; resolvida sem informar = desconhecido
    # (fogo que apaga sozinho nao vira "corrigido pela prefeitura").
    with pytest.raises(ValueError, match="sem resolvida_em"):
        _fogo("f3", 7, resolved_by="intervencao")
    resolvido = resolver_ocorrencia(
        historico, "f1", resolvida_em=_instante(8))
    assert resolvido[0].resolved_by == "desconhecido"
    intervencao = resolver_ocorrencia(
        historico, "f1", resolvida_em=_instante(8),
        resolved_by="intervencao")
    assert intervencao[0].resolved_by == "intervencao"
    with pytest.raises(ValueError, match="anterior"):
        resolver_ocorrencia(historico, "f1", resolvida_em=_instante(6))


def test_instancias_e_severidade_validacao_e_escala_declarada():
    assert ESCALA_SEVERIDADE == ("baixa", "media", "alta", "critica")
    assert LIMIARES_SEVERIDADE is None  # PENDENTE, nao inventado
    with pytest.raises(ValueError, match="instancias"):
        _fogo("f1", 7, instancias=0)
    with pytest.raises(ValueError, match="severidade desconhecida"):
        _fogo("f1", 7, severidade="gravissima")
    historico = registrar_ocorrencia((), _fogo("f1", 7, instancias=2))
    linhas = historico_agregado(historico)
    assert linhas[0]["ocorrencias"] == 1
    assert linhas[0]["instancias"] == 2  # 2 focos = 2


def test_validacoes_estrutura_e_ponte_com_registro_evento():
    with pytest.raises(ValueError, match="fuso"):
        _fogo("f1", 7, instante=datetime(2026, 12, 7, 10))  # noqa: DTZ001 - sem fuso, de proposito
    with pytest.raises(ValueError, match="unidade espacial"):
        Ocorrencia(id_ocorrencia="x", classe_id="arvore",
                   instante=_instante(7))
    historico = registrar_ocorrencia((), _fogo("f1", 7))
    with pytest.raises(ValueError, match="duplicado"):
        registrar_ocorrencia(historico, _fogo("f1", 8))
    # ISO 8601 com offset e aceito e normalizado.
    iso = _fogo("f9", 7, instante="2026-12-07T10:00:00-03:00")
    assert iso.instante == _instante(7)

    registro = RegistroEvento(
        id_evento="evt-1", classe_id="poste_caido", lat=-22.29,
        lon=-48.55, face_quadra="F-123",
        setor_censitario="352530005000001",
        ultima_passada="2026-12-10")
    ocorrencia = ocorrencia_de_registro(
        registro, instante=_instante(7), id_trecho="T-9")
    assert ocorrencia.id_face == "F-123"
    assert ocorrencia.id_setor == "352530005000001"
    assert ocorrencia.id_trecho == "T-9"
    assert ocorrencia.tipo == "persistente" and ocorrencia.ativa
