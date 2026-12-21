"""Trilha GPS da rota: parse .gpx e .srt de dashcam + interpolação.

Formatos aceitos:
- GPX 1.1: <trkpt lat=".." lon=".."><time>ISO8601</time></trkpt>
- SRT de dashcam (ex.: Viofo/70mai): blocos com timestamp do vídeo e texto
  contendo coordenadas. Dois leiautes comuns são reconhecidos:
  a) "GPS: -22.2965, -48.5579" / "lat:-22.2965 lon:-48.5579"
  b) "22.2965S 48.5579W" (hemisfério)
  O instante absoluto vem de data/hora no texto do bloco quando presente;
  senão usa-se `inicio_video` + deslocamento do bloco SRT.

A interpolação é linear entre os dois pontos vizinhos; fora do intervalo da
trilha devolve None (nunca extrapola em silêncio).
"""

from __future__ import annotations

import bisect
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path


@dataclass(frozen=True)
class PontoGPS:
    timestamp: datetime  # sempre timezone-aware (UTC)
    latitude: float
    longitude: float
    velocidade_kmh: float | None = None


def _aware(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _parse_iso(texto: str) -> datetime:
    return _aware(datetime.fromisoformat(texto.strip().replace("Z", "+00:00")))


def ler_gpx(caminho: Path) -> list[PontoGPS]:
    """Lê trackpoints de um .gpx, ordenados por tempo."""
    raiz = ET.parse(caminho).getroot()
    ns = {"g": raiz.tag.split("}")[0].strip("{")} if "}" in raiz.tag else {}
    busca = ".//g:trkpt" if ns else ".//trkpt"
    pontos: list[PontoGPS] = []
    for pt in raiz.findall(busca, ns):
        tempo_el = pt.find("g:time", ns) if ns else pt.find("time")
        if tempo_el is None or not tempo_el.text:
            continue
        vel_el = pt.find("g:speed", ns) if ns else pt.find("speed")
        vel = float(vel_el.text) * 3.6 if vel_el is not None and vel_el.text else None
        pontos.append(PontoGPS(
            timestamp=_parse_iso(tempo_el.text),
            latitude=float(pt.get("lat")), longitude=float(pt.get("lon")),
            velocidade_kmh=vel,
        ))
    pontos.sort(key=lambda p: p.timestamp)
    if not pontos:
        raise ValueError(f"nenhum trackpoint com tempo em {caminho}")
    return pontos


_RE_SRT_TEMPO = re.compile(
    r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})"
)
_RE_COORD_DECIMAL = re.compile(
    r"(?:GPS[:\s]*)?(-?\d{1,3}\.\d{4,})\s*[, ]\s*(-?\d{1,3}\.\d{4,})"
)
_RE_COORD_HEMISFERIO = re.compile(
    r"(\d{1,3}\.\d{4,})\s*([NS])\s+(\d{1,3}\.\d{4,})\s*([EW])", re.IGNORECASE
)
_RE_DATAHORA = re.compile(
    r"(\d{4})[-/](\d{2})[-/](\d{2})[ T](\d{2}):(\d{2}):(\d{2})"
)
_RE_VELOCIDADE = re.compile(r"(\d+(?:[.,]\d+)?)\s*km/h", re.IGNORECASE)


def ler_srt_dashcam(caminho: Path, inicio_video: datetime | None = None) -> list[PontoGPS]:
    """Lê .srt de dashcam com coordenadas por bloco.

    Se o bloco traz data/hora absoluta, ela é usada; senão exige
    `inicio_video` e soma o deslocamento do bloco.
    """
    texto = caminho.read_text(encoding="utf-8", errors="replace")
    pontos: list[PontoGPS] = []
    for bloco in re.split(r"\n\s*\n", texto):
        m_tempo = _RE_SRT_TEMPO.search(bloco)
        if not m_tempo:
            continue
        lat = lon = None
        m_hem = _RE_COORD_HEMISFERIO.search(bloco)
        if m_hem:
            lat = float(m_hem.group(1)) * (-1 if m_hem.group(2).upper() == "S" else 1)
            lon = float(m_hem.group(3)) * (-1 if m_hem.group(4).upper() == "W" else 1)
        else:
            m_dec = _RE_COORD_DECIMAL.search(bloco)
            if m_dec:
                lat, lon = float(m_dec.group(1)), float(m_dec.group(2))
        if lat is None or lon is None or not (-90 <= lat <= 90 and -180 <= lon <= 180):
            continue
        m_dh = _RE_DATAHORA.search(bloco)
        if m_dh:
            ts = _aware(datetime(*(int(g) for g in m_dh.groups()), tzinfo=timezone.utc))
        elif inicio_video is not None:
            desloc = timedelta(
                hours=int(m_tempo.group(1)), minutes=int(m_tempo.group(2)),
                seconds=int(m_tempo.group(3)),
                milliseconds=int(m_tempo.group(4)),
            )
            ts = _aware(inicio_video) + desloc
        else:
            raise ValueError(
                "bloco SRT sem data/hora absoluta e inicio_video não informado"
            )
        m_vel = _RE_VELOCIDADE.search(bloco)
        vel = float(m_vel.group(1).replace(",", ".")) if m_vel else None
        pontos.append(PontoGPS(ts, lat, lon, vel))
    pontos.sort(key=lambda p: p.timestamp)
    if not pontos:
        raise ValueError(f"nenhuma coordenada reconhecida em {caminho}")
    return pontos


class TrilhaGPS:
    """Interpolação timestamp -> (lat, lon) sobre pontos ordenados."""

    def __init__(self, pontos: list[PontoGPS]) -> None:
        if not pontos:
            raise ValueError("trilha vazia")
        self.pontos = sorted(pontos, key=lambda p: p.timestamp)
        self._tempos = [p.timestamp for p in self.pontos]

    @classmethod
    def de_arquivo(cls, caminho: Path, inicio_video: datetime | None = None) -> TrilhaGPS:
        sufixo = caminho.suffix.lower()
        if sufixo == ".gpx":
            return cls(ler_gpx(caminho))
        if sufixo == ".srt":
            return cls(ler_srt_dashcam(caminho, inicio_video))
        raise ValueError(f"formato de trilha não suportado: {caminho.suffix}")

    def posicao_em(self, instante: datetime) -> tuple[float, float] | None:
        """(lat, lon) interpolados; None fora do intervalo da trilha."""
        instante = _aware(instante)
        if instante < self._tempos[0] or instante > self._tempos[-1]:
            return None
        i = bisect.bisect_left(self._tempos, instante)
        if i < len(self._tempos) and self._tempos[i] == instante:
            p = self.pontos[i]
            return p.latitude, p.longitude
        a, b = self.pontos[i - 1], self.pontos[i]
        total = (b.timestamp - a.timestamp).total_seconds()
        fracao = (instante - a.timestamp).total_seconds() / total if total else 0.0
        return (
            a.latitude + (b.latitude - a.latitude) * fracao,
            a.longitude + (b.longitude - a.longitude) * fracao,
        )
