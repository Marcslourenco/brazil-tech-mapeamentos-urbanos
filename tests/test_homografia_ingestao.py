"""Testes SINTÉTICOS rotulados — Frentes A (homografia) e E (ingestão)."""

import math
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import pytest

from brazil_tech_mapeamentos.homografia import HomografiaBEV, MarcoVia, offset_gps
from brazil_tech_mapeamentos.ingestao import ingerir


# Câmera sintética: solo (x,y) m -> pixel via projeção simples conhecida.
def projetar(x: float, y: float) -> tuple[float, float]:
    return (960 + 900 * x / y, 540 + 700 / y)


MARCOS_SOLO = [
    ("pedestre_canto_esq", -3.5, 8.0), ("pedestre_canto_dir", 3.5, 8.0),
    ("faixa_tracejada_inicio", -1.75, 12.0), ("faixa_tracejada_fim", -1.75, 15.0),
    ("base_poste", 5.0, 20.0), ("pedestre_fundo_esq", -3.5, 25.0),
]


def _bev() -> HomografiaBEV:
    return HomografiaBEV([MarcoVia(n, projetar(x, y), (x, y))
                          for n, x, y in MARCOS_SOLO])


def test_homografia_recupera_solo_sintetico():
    bev = _bev()
    for x, y in [(0.0, 10.0), (4.2, 18.0), (-5.0, 30.0)]:
        u, v = bev.pixel_para_solo(projetar(x, y))
        assert math.hypot(u - x, v - y) < 0.05  # erro sintético < 5 cm
    assert bev.erro_reprojecao_m()["rms"] < 0.05


def test_escala_local_cresce_com_distancia():
    bev = _bev()
    perto = bev.escala_local_m_por_px(projetar(0, 8))
    longe = bev.escala_local_m_por_px(projetar(0, 25))
    assert 0 < perto < longe


def test_offset_gps_frente_e_lateral():
    lat, lon = offset_gps(-22.2965, -48.5579, 0.0, (0.0, 111.32))
    assert lat == pytest.approx(-22.2955, abs=1e-6) and lon == pytest.approx(-48.5579)
    lat2, lon2 = offset_gps(-22.2965, -48.5579, 90.0, (0.0, 111.32))
    assert lon2 > -48.5579 and lat2 == pytest.approx(-22.2965, abs=1e-6)


def test_homografia_exige_quatro_marcos():
    with pytest.raises(ValueError):
        HomografiaBEV([MarcoVia("a", (0, 0), (0, 0))])


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg ausente")
def test_ingestao_video_gpx_sintetico(tmp_path: Path):
    video = tmp_path / "rota_sintetica.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "testsrc=duration=4:size=320x240:rate=30",
         "-pix_fmt", "yuv420p", str(video)], check=True)
    inicio = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
    gpx = tmp_path / "rota.gpx"
    pts = "".join(
        f'<trkpt lat="{-22.2965 + i * 0.0001:.7f}" lon="-48.5579">'
        f"<time>2026-12-19T12:00:0{i}Z</time></trkpt>" for i in range(5))
    gpx.write_text(f'<?xml version="1.0"?><gpx version="1.1">'
                   f"<trk><trkseg>{pts}</trkseg></trk></gpx>")
    man = ingerir(video, gpx, inicio, tmp_path / "frames", fps=2.0)
    assert man.rotulo == "sintetico"
    assert 7 <= len(man.frames) <= 9  # 4 s a 2 fps
    assert man.sem_gps == 0
    # Interpolação: frame em t=1,0 s entre os pontos 1 e 2 do GPX.
    f2 = man.frames[2]
    assert f2.instante_s == 1.0
    assert f2.latitude == pytest.approx(-22.2964, abs=1e-6)
    csv_path = man.gravar_csv(tmp_path / "manifesto.csv")
    assert "sintetico" in csv_path.read_text()
