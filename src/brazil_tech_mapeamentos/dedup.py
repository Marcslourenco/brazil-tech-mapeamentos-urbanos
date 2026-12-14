"""Chave de deduplicação entre passadas: geohash + classe + janela temporal.

Duas detecções da mesma classe, na mesma célula de geohash e dentro da mesma
janela de dias, são tratadas como o mesmo evento (ex.: o mesmo buraco visto
na rota de segunda e na de terça não vira dois registros).

Geohash implementado aqui (base32 padrão, sem dependência externa).
Precisão padrão 7 ≈ célula de ~153 m × 153 m — adequada para agrupar
detecções do mesmo objeto entre dias sem fundir objetos vizinhos distintos
em ruas diferentes. A precisão é parâmetro, não constante escondida.
"""

from __future__ import annotations

from datetime import date, timedelta

_BASE32 = "0123456789bcdefghjkmnpqrstuvwxyz"


def geohash_encode(lat: float, lon: float, precisao: int = 7) -> str:
    """Codifica (lat, lon) em geohash base32 com a precisão pedida."""
    if not -90.0 <= lat <= 90.0:
        raise ValueError(f"latitude fora do intervalo: {lat}")
    if not -180.0 <= lon <= 180.0:
        raise ValueError(f"longitude fora do intervalo: {lon}")
    if precisao < 1:
        raise ValueError(f"precisão deve ser >= 1: {precisao}")

    lat_min, lat_max = -90.0, 90.0
    lon_min, lon_max = -180.0, 180.0
    bits: list[int] = []
    par = True  # bits pares = longitude, ímpares = latitude
    while len(bits) < precisao * 5:
        if par:
            meio = (lon_min + lon_max) / 2
            if lon >= meio:
                bits.append(1)
                lon_min = meio
            else:
                bits.append(0)
                lon_max = meio
        else:
            meio = (lat_min + lat_max) / 2
            if lat >= meio:
                bits.append(1)
                lat_min = meio
            else:
                bits.append(0)
                lat_max = meio
        par = not par

    chars: list[str] = []
    for i in range(0, len(bits), 5):
        valor = 0
        for bit in bits[i : i + 5]:
            valor = (valor << 1) | bit
        chars.append(_BASE32[valor])
    return "".join(chars)


def janela_temporal(dia: date, janela_dias: int = 7) -> int:
    """Índice da janela temporal que contém `dia` (janelas fixas desde a época).

    Janelas fixas (não deslizantes) tornam a chave determinística e testável:
    o mesmo dia sempre cai na mesma janela, em qualquer máquina.
    """
    if janela_dias < 1:
        raise ValueError(f"janela_dias deve ser >= 1: {janela_dias}")
    return dia.toordinal() // janela_dias


def chave_dedup(
    lat: float,
    lon: float,
    classe_id: str,
    dia: date,
    precisao: int = 7,
    janela_dias: int = 7,
) -> str:
    """Chave de dedup: ``<geohash>:<classe_id>:<janela>``."""
    if not classe_id:
        raise ValueError("classe_id vazio")
    geo = geohash_encode(lat, lon, precisao=precisao)
    janela = janela_temporal(dia, janela_dias=janela_dias)
    return f"{geo}:{classe_id}:{janela}"


def mesma_janela_ou_adjacente(dia_a: date, dia_b: date, janela_dias: int = 7) -> bool:
    """True se os dias estão na mesma janela ou em janelas vizinhas.

    Usado na resolução entre passadas: um evento visto no fim de uma janela e
    revisto no início da seguinte não deve duplicar. A comparação de chaves
    sozinha não cobre a borda; esta função cobre.
    """
    return abs(janela_temporal(dia_a, janela_dias) - janela_temporal(dia_b, janela_dias)) <= 1


def dias_na_janela(janela: int, janela_dias: int = 7) -> tuple[date, date]:
    """Primeiro e último dia (inclusive) de uma janela, para relatórios."""
    inicio = date.fromordinal(janela * janela_dias)
    return inicio, inicio + timedelta(days=janela_dias - 1)
