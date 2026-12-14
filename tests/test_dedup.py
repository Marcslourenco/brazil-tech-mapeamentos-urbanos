from datetime import date, timedelta

import pytest

from brazil_tech_mapeamentos.dedup import (
    chave_dedup,
    dias_na_janela,
    geohash_encode,
    janela_temporal,
    mesma_janela_ou_adjacente,
)

# Jaú-SP, referência aproximada do centro.
JAU_LAT, JAU_LON = -22.2964, -48.5579


def test_geohash_valor_conhecido():
    # Exemplo clássico da literatura de geohash.
    assert geohash_encode(57.64911, 10.40744, precisao=11) == "u4pruydqqvj"
    assert geohash_encode(42.6, -5.6, precisao=5) == "ezs42"


def test_geohash_pontos_proximos_mesma_celula():
    a = geohash_encode(JAU_LAT, JAU_LON, precisao=7)
    b = geohash_encode(JAU_LAT + 0.0002, JAU_LON + 0.0002, precisao=7)  # ~30 m
    assert a == b
    longe = geohash_encode(JAU_LAT + 0.05, JAU_LON, precisao=7)  # ~5,5 km
    assert longe != a


def test_geohash_entrada_invalida():
    with pytest.raises(ValueError):
        geohash_encode(91.0, 0.0)
    with pytest.raises(ValueError):
        geohash_encode(0.0, -181.0)


def test_chave_dedup_mesmo_evento_entre_dias():
    segunda = date(2026, 12, 14)
    terca = segunda + timedelta(days=1)
    chave_a = chave_dedup(JAU_LAT, JAU_LON, "problema_buraco", segunda)
    chave_b = chave_dedup(JAU_LAT + 0.0001, JAU_LON, "problema_buraco", terca)
    # Mesma célula e classe; janela pode ser a mesma ou adjacente na borda.
    assert chave_a.split(":")[:2] == chave_b.split(":")[:2]
    assert mesma_janela_ou_adjacente(segunda, terca)


def test_chave_dedup_classe_diferente_nao_funde():
    dia = date(2026, 12, 14)
    buraco = chave_dedup(JAU_LAT, JAU_LON, "problema_buraco", dia)
    mato = chave_dedup(JAU_LAT, JAU_LON, "problema_mato_alto", dia)
    assert buraco != mato


def test_janela_temporal_e_dias():
    dia = date(2026, 12, 14)
    janela = janela_temporal(dia, janela_dias=7)
    inicio, fim = dias_na_janela(janela, janela_dias=7)
    assert inicio <= dia <= fim
    assert (fim - inicio).days == 6
    assert not mesma_janela_ou_adjacente(dia, dia + timedelta(days=30))
