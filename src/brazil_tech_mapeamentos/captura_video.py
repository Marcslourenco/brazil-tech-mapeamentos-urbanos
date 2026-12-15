"""Extração de frames de vídeo de rota (dashcam 1080p30, loop).

Decisão formal do contratante (2026-12-15): captura por vídeo contínuo +
trilha GPS substitui fotos. Este módulo extrai frames a 2 fps com ffmpeg
(binário do sistema, sem dependência Python nova) e devolve o instante de
cada frame relativo ao início do vídeo, para cruzamento com a trilha GPS.

LGPD: frames são dados privados da rota; rostos/placas devem ser desfocados
antes de qualquer publicação (etapa posterior, fora deste módulo).
"""

from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

FPS_PADRAO = 2.0


@dataclass(frozen=True)
class FrameExtraido:
    """Um frame extraído: arquivo, índice e instante no vídeo (segundos)."""

    caminho: Path
    indice: int
    instante_s: float


def _ffmpeg() -> str:
    exe = shutil.which("ffmpeg")
    if exe is None:
        raise RuntimeError(
            "ffmpeg não encontrado no PATH; instale o ffmpeg do sistema "
            "(custo zero) ou forneça frames já extraídos"
        )
    return exe


def duracao_video_s(video: Path) -> float:
    """Duração do vídeo em segundos via ffprobe (ou ffmpeg como reserva)."""
    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        saida = subprocess.run(
            [ffprobe, "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(video)],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        return float(saida)
    proc = subprocess.run([_ffmpeg(), "-i", str(video)],
                          check=False, capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", proc.stderr)
    if not m:
        raise RuntimeError(f"não foi possível ler a duração de {video}")
    h, mi, s = int(m.group(1)), int(m.group(2)), float(m.group(3))
    return h * 3600 + mi * 60 + s


def extrair_frames(
    video: Path,
    destino: Path,
    fps: float = FPS_PADRAO,
    qualidade_jpeg: int = 3,
) -> list[FrameExtraido]:
    """Extrai frames a `fps` (padrão 2 fps) para `destino` como JPEG.

    O instante do frame i é i / fps segundos desde o início do vídeo
    (primeiro frame em t=0). Arquivos: frame_000000.jpg, frame_000001.jpg...
    """
    if fps <= 0:
        raise ValueError(f"fps deve ser > 0: {fps}")
    if not video.is_file():
        raise FileNotFoundError(f"vídeo não encontrado: {video}")
    destino.mkdir(parents=True, exist_ok=True)
    padrao = destino / "frame_%06d.jpg"
    subprocess.run(
        [_ffmpeg(), "-y", "-v", "error", "-i", str(video),
         "-vf", f"fps={fps}", "-q:v", str(qualidade_jpeg), str(padrao)],
        check=True, capture_output=True, text=True,
    )
    arquivos = sorted(destino.glob("frame_*.jpg"))
    return [
        FrameExtraido(caminho=p, indice=i, instante_s=i / fps)
        for i, p in enumerate(arquivos)
    ]
