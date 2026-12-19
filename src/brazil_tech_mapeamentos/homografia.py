"""Homografia/BEV limpa (Frente A) — escala métrica e offset GPS.

Reimplementação própria (sem copiar código de terceiros): DLT com
normalização de Hartley em Python puro; OpenCV é extra opcional apenas
para warping de imagem, nunca dependência do cálculo.

Marcos de via usados como pontos de controle no plano da pista:
cantos de faixa de pedestre, extremidades de faixas tracejadas e base
de poste. Cada marco tem posição métrica conhecida (X lateral, Y
longitudinal, em metros, origem na câmera projetada no solo) e pixel
observado no frame. Com >= 4 marcos estima-se H: pixel -> metros (BEV).

Saídas: posição métrica do objeto, escala local (m/px) e offset GPS
(lat/lon do objeto a partir do GPS da câmera + rumo), com erro de
reprojeção dos marcos documentado. Validação atual: SINTÉTICA rotulada;
erro real exige trena/campo pós-rota (held-out intacto).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

Ponto = tuple[float, float]


@dataclass(frozen=True)
class MarcoVia:
    """Ponto de controle: pixel observado e posição métrica no solo."""

    nome: str  # ex.: "pedestre_canto_esq", "faixa_tracejada_fim", "base_poste"
    pixel: Ponto
    solo_m: Ponto  # (x lateral m, y longitudinal m)


def _normalizar(pontos: list[Ponto]) -> tuple[list[Ponto], list[list[float]]]:
    n = len(pontos)
    cx = sum(p[0] for p in pontos) / n
    cy = sum(p[1] for p in pontos) / n
    dist = sum(math.hypot(p[0] - cx, p[1] - cy) for p in pontos) / n
    s = math.sqrt(2.0) / dist if dist else 1.0
    norm = [(s * (x - cx), s * (y - cy)) for x, y in pontos]
    t = [[s, 0.0, -s * cx], [0.0, s, -s * cy], [0.0, 0.0, 1.0]]
    return norm, t


def _resolver(a: list[list[float]], b: list[float]) -> list[float]:
    """Eliminação gaussiana com pivotamento parcial (sistema pequeno)."""
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[piv][col]) < 1e-12:
            raise ValueError("marcos degenerados (colineares?)")
        m[col], m[piv] = m[piv], m[col]
        for r in range(n):
            if r != col:
                f = m[r][col] / m[col][col]
                m[r] = [v - f * w for v, w in zip(m[r], m[col], strict=True)]
    return [m[i][n] / m[i][i] for i in range(n)]


def _mult(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)]
            for i in range(3)]


def _inversa3(m: list[list[float]]) -> list[list[float]]:
    cols = []
    for j in range(3):
        e = [1.0 if i == j else 0.0 for i in range(3)]
        cols.append(_resolver([row[:] for row in m], e))
    return [[cols[j][i] for j in range(3)] for i in range(3)]


class HomografiaBEV:
    """H pixel->solo (metros) estimada por DLT normalizado (>=4 marcos)."""

    def __init__(self, marcos: list[MarcoVia]) -> None:
        if len(marcos) < 4:
            raise ValueError("homografia exige >= 4 marcos de via")
        self.marcos = marcos
        px, t_px = _normalizar([m.pixel for m in marcos])
        so, t_so = _normalizar([m.solo_m for m in marcos])
        # Mínimos quadrados via equações normais (h33 = 1).
        ata = [[0.0] * 8 for _ in range(8)]
        atb = [0.0] * 8
        for (x, y), (u, v) in zip(px, so, strict=True):
            for row, rhs in (
                ([-x, -y, -1, 0, 0, 0, u * x, u * y], -u),
                ([0, 0, 0, -x, -y, -1, v * x, v * y], -v),
            ):
                for i in range(8):
                    atb[i] += row[i] * rhs
                    for j in range(8):
                        ata[i][j] += row[i] * row[j]
        h = _resolver(ata, atb)
        hn = [[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1.0]]
        self._h = _mult(_inversa3(t_so), _mult(hn, t_px))

    def pixel_para_solo(self, pixel: Ponto) -> Ponto:
        x, y = pixel
        h = self._h
        w = h[2][0] * x + h[2][1] * y + h[2][2]
        if abs(w) < 1e-12:
            raise ValueError("ponto no horizonte (fora do plano da pista)")
        return ((h[0][0] * x + h[0][1] * y + h[0][2]) / w,
                (h[1][0] * x + h[1][1] * y + h[1][2]) / w)

    def erro_reprojecao_m(self) -> dict[str, float]:
        """Erro por marco (m) e RMS — documentar sempre junto do uso."""
        erros = {}
        for m in self.marcos:
            u, v = self.pixel_para_solo(m.pixel)
            erros[m.nome] = math.hypot(u - m.solo_m[0], v - m.solo_m[1])
        erros["rms"] = math.sqrt(
            sum(e * e for e in erros.values()) / len(self.marcos))
        return erros

    def escala_local_m_por_px(self, pixel: Ponto, delta_px: float = 10.0) -> float:
        """Escala local média (m/px) ao redor do pixel, via jacobiano numérico."""
        x, y = pixel
        u0, v0 = self.pixel_para_solo(pixel)
        ux, vx = self.pixel_para_solo((x + delta_px, y))
        uy, vy = self.pixel_para_solo((x, y + delta_px))
        sx = math.hypot(ux - u0, vx - v0) / delta_px
        sy = math.hypot(uy - u0, vy - v0) / delta_px
        return (sx + sy) / 2.0


def offset_gps(lat: float, lon: float, rumo_graus: float,
               solo_m: Ponto) -> tuple[float, float]:
    """Lat/lon do objeto: GPS da câmera + offset métrico rotacionado pelo rumo.

    solo_m = (x lateral direita, y longitudinal à frente), metros.
    Aproximação esférica local (erro < 1 cm em offsets de dezenas de m).
    """
    x, y = solo_m
    rumo = math.radians(rumo_graus)
    norte = y * math.cos(rumo) - x * math.sin(rumo)
    leste = y * math.sin(rumo) + x * math.cos(rumo)
    dlat = norte / 111_320.0
    dlon = leste / (111_320.0 * math.cos(math.radians(lat)))
    return lat + dlat, lon + dlon
