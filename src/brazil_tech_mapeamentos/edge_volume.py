"""Estimativa de volume edge-first (ADR 20/12/2026).

Premissas declaradas, não medição: registro JSON ~0,5-2 KB, foto de evento
comprimida ~100-300 KB. Serve para orçar dados móveis da fase 2; o número
real vem da primeira rota. Custo residual de dados NÃO é zero.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EstimativaVolume:
    registros: int
    fotos_evento: int
    bytes_registros: int
    bytes_fotos: int

    @property
    def bytes_total(self) -> int:
        return self.bytes_registros + self.bytes_fotos

    @property
    def mb_total(self) -> float:
        return self.bytes_total / 1_000_000


def estimar_volume(
    registros: int,
    fotos_evento: int,
    *,
    bytes_por_registro: int = 1_000,
    bytes_por_foto: int = 200_000,
) -> EstimativaVolume:
    if registros < 0 or fotos_evento < 0:
        raise ValueError("contagens não podem ser negativas")
    if bytes_por_registro <= 0 or bytes_por_foto <= 0:
        raise ValueError("tamanhos devem ser positivos")
    return EstimativaVolume(
        registros=registros,
        fotos_evento=fotos_evento,
        bytes_registros=registros * bytes_por_registro,
        bytes_fotos=fotos_evento * bytes_por_foto,
    )
