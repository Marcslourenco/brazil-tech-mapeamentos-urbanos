from datetime import date

import pytest

from brazil_tech_mapeamentos.backend import IndiceOffline, Inventario, freshness, transicao_valida
from brazil_tech_mapeamentos.schema_evento import RegistroEvento


def reg(id_="e1", classe="mangueira"):
    return RegistroEvento(id_evento=id_, classe_id=classe, lat=-22.296, lon=-48.557,
                          cod_municipio_ibge="3525300", contagem_face=6,
                          ultima_passada="2026-12-01")

def test_dedup_e_export():
    inv = Inventario()
    assert inv.ingerir(reg(), date(2026, 12, 2)) == "novo"
    assert inv.ingerir(reg("e2"), date(2026, 12, 3)) == "duplicado"
    geo, csv_ = inv.exportar(date(2026, 12, 19))
    assert ">=5" in geo and "mangueira" in csv_

def test_ciclo_vida():
    assert transicao_valida("novo", "caido") and not transicao_valida("removido", "novo")
    inv = Inventario()
    inv.ingerir(reg(), date(2026, 12, 2))
    chave = next(iter(inv.registros))
    inv.aplicar_transicao(chave, "podado")
    with pytest.raises(ValueError):
        inv.aplicar_transicao(chave, "resolvido")

def test_freshness_e_geocod_stub():
    assert "envelhecido" in freshness(None, date(2026, 12, 19))
    assert freshness("2026-12-18", date(2026, 12, 19)) == "atual"
    idx = IndiceOffline(areas=[("Rua Sintética", "Centro", "3525300", "S1",
                                (-22.30, -22.29, -48.56, -48.55))])
    assert idx.reversa(-22.296, -48.557)["bairro"] == "Centro"
    assert idx.reversa(0, 0) is None


def test_p4_ausencia_nao_observado_antes_de_remocao_confirmada():
    assert transicao_valida("persistente", "nao_observado")
    assert transicao_valida("nao_observado", "persistente")  # era oclusao
    assert transicao_valida("nao_observado", "arvore_removida_sem_replantio")
    assert not transicao_valida("arvore_removida_sem_replantio", "novo")
    inv = Inventario()
    inv.ingerir(reg(), date(2026, 12, 2))
    chave = next(iter(inv.registros))
    inv.aplicar_transicao(chave, "persistente")
    inv.aplicar_transicao(chave, "nao_observado")
    # Sem N=3 passadas de confirmacao, a transicao e recusada e revertida.
    with pytest.raises(ValueError, match="nao_observado"):
        inv.aplicar_transicao(chave, "arvore_removida_sem_replantio",
                              passadas_confirmacao_remocao=2)
    assert inv.registros[chave].tipo_evento == "nao_observado"
    inv.aplicar_transicao(chave, "arvore_removida_sem_replantio",
                          passadas_confirmacao_remocao=3)
    assert inv.registros[chave].tipo_evento == "arvore_removida_sem_replantio"
