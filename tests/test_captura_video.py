import shutil
import subprocess
from pathlib import Path

import pytest

from brazil_tech_mapeamentos.captura_video import duracao_video_s, extrair_frames

pytestmark = pytest.mark.skipif(
    shutil.which("ffmpeg") is None, reason="ffmpeg ausente"
)


def test_extrair_frames_2fps(tmp_path: Path) -> None:
    video = tmp_path / "sintetico.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "testsrc=duration=3:size=320x240:rate=30",
         "-pix_fmt", "yuv420p", str(video)],
        check=True,
    )
    assert duracao_video_s(video) == pytest.approx(3.0, abs=0.2)
    frames = extrair_frames(video, tmp_path / "frames", fps=2.0)
    assert len(frames) == 6
    assert frames[0].instante_s == 0.0
    assert frames[1].instante_s == 0.5
    assert all(f.caminho.is_file() for f in frames)
