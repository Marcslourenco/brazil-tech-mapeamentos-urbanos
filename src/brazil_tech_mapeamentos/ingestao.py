"""Ingestão vídeo + GPX (Frente E): frames 2 fps georreferenciados.

Une captura_video (extração 2 fps) e trilha_gps (interpolação
timestamp -> lat/lon) num manifesto auditável por frame. Frame sem GPS
é marcado, nunca extrapolado em silêncio. Teste atual SINTÉTICO
rotulado; ingestão real espera a rota (held-out intacto).
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .captura_video import FPS_PADRAO, extrair_frames
from .trilha_gps import TrilhaGPS


@dataclass(frozen=True)
class FrameGeorreferenciado:
    indice: int
    caminho: Path
    instante_s: float
    timestamp: datetime
    latitude: float | None
    longitude: float | None


@dataclass(frozen=True)
class ManifestoIngestao:
    frames: tuple[FrameGeorreferenciado, ...]
    fps: float
    rotulo: str = "sintetico"  # "real" só com vídeo da rota

    @property
    def sem_gps(self) -> int:
        return sum(1 for f in self.frames if f.latitude is None)

    def gravar_csv(self, destino: Path) -> Path:
        destino.parent.mkdir(parents=True, exist_ok=True)
        with destino.open("w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["indice", "arquivo", "instante_s", "timestamp_utc",
                        "latitude", "longitude", "rotulo"])
            for f in self.frames:
                w.writerow([f.indice, f.caminho.name, f"{f.instante_s:.3f}",
                            f.timestamp.isoformat(),
                            "" if f.latitude is None else f"{f.latitude:.7f}",
                            "" if f.longitude is None else f"{f.longitude:.7f}",
                            self.rotulo])
        return destino


def ingerir(video: Path, trilha_arquivo: Path, inicio_video: datetime,
            destino_frames: Path, fps: float = FPS_PADRAO,
            rotulo: str = "sintetico") -> ManifestoIngestao:
    """Extrai frames a `fps` e cruza cada instante com a trilha GPX/SRT."""
    if inicio_video.tzinfo is None:
        inicio_video = inicio_video.replace(tzinfo=timezone.utc)
    trilha = TrilhaGPS.de_arquivo(trilha_arquivo, inicio_video)
    frames = []
    for fr in extrair_frames(video, destino_frames, fps=fps):
        ts = inicio_video + timedelta(seconds=fr.instante_s)
        pos = trilha.posicao_em(ts)
        frames.append(FrameGeorreferenciado(
            indice=fr.indice, caminho=fr.caminho, instante_s=fr.instante_s,
            timestamp=ts,
            latitude=pos[0] if pos else None,
            longitude=pos[1] if pos else None,
        ))
    return ManifestoIngestao(tuple(frames), fps=fps, rotulo=rotulo)
