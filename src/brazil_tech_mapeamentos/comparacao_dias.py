"""Comparação entre dias: novo / resolvido / persistente.

Chave de identidade do evento entre passadas: geohash (precisão 7 ≈ 153 m)
+ classe, SEM a janela temporal — o mesmo buraco na segunda e na terça é o
mesmo evento persistente; sumiu na terça = resolvido (candidato, sujeito à
regra de N dias da missão); apareceu só na terça = novo.

Limite declarado: dois objetos distintos da mesma classe dentro da mesma
célula de ~153 m colidem na chave; o dedup fino por distância
(duplicate_filter) é a camada complementar.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .dedup import geohash_encode
from .duplicate_filter import Deteccao


def chave_identidade(deteccao: Deteccao, precisao: int = 7) -> str:
    return f"{geohash_encode(deteccao.latitude, deteccao.longitude, precisao)}:{deteccao.classe_id}"


@dataclass(frozen=True)
class ComparacaoDias:
    novos: tuple[Deteccao, ...]
    persistentes: tuple[Deteccao, ...]   # versão do dia atual
    resolvidos: tuple[Deteccao, ...]     # versão do dia anterior

    def resumo(self) -> dict[str, int]:
        return {
            "novos": len(self.novos),
            "persistentes": len(self.persistentes),
            "resolvidos": len(self.resolvidos),
        }


def _por_chave(eventos: Sequence[Deteccao], precisao: int) -> dict[str, Deteccao]:
    mapa: dict[str, Deteccao] = {}
    for evento in eventos:
        chave = chave_identidade(evento, precisao)
        atual = mapa.get(chave)
        if atual is None or (evento.confianca or 0) > (atual.confianca or 0):
            mapa[chave] = evento
    return mapa


def comparar_dias(
    dia_anterior: Sequence[Deteccao],
    dia_atual: Sequence[Deteccao],
    precisao: int = 7,
) -> ComparacaoDias:
    antes = _por_chave(dia_anterior, precisao)
    agora = _por_chave(dia_atual, precisao)
    return ComparacaoDias(
        novos=tuple(agora[k] for k in sorted(agora.keys() - antes.keys())),
        persistentes=tuple(agora[k] for k in sorted(agora.keys() & antes.keys())),
        resolvidos=tuple(antes[k] for k in sorted(antes.keys() - agora.keys())),
    )
