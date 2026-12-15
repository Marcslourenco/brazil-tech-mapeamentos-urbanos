from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from brazil_tech_mapeamentos.trilha_gps import TrilhaGPS, ler_gpx, ler_srt_dashcam

GPX = """<?xml version="1.0"?>
<gpx version="1.1" xmlns="http://www.topografix.com/GPX/1/1"><trk><trkseg>
<trkpt lat="-22.296500" lon="-48.557900"><time>2026-12-15T12:00:00Z</time></trkpt>
<trkpt lat="-22.295500" lon="-48.556900"><time>2026-12-15T12:00:10Z</time></trkpt>
</trkseg></trk></gpx>"""

SRT = """1
00:00:00,000 --> 00:00:01,000
2026-12-15 12:00:00 GPS: -22.296500, -48.557900 30 km/h

2
00:00:05,000 --> 00:00:06,000
22.296000S 48.557400W 32 km/h
"""


def test_gpx_e_interpolacao(tmp_path: Path) -> None:
    arq = tmp_path / "rota.gpx"
    arq.write_text(GPX)
    trilha = TrilhaGPS(ler_gpx(arq))
    meio = datetime(2026, 12, 15, 12, 0, 5, tzinfo=timezone.utc)
    lat, lon = trilha.posicao_em(meio)
    assert lat == pytest.approx(-22.2960)
    assert lon == pytest.approx(-48.5574)
    fora = meio + timedelta(minutes=5)
    assert trilha.posicao_em(fora) is None


def test_srt_dashcam(tmp_path: Path) -> None:
    arq = tmp_path / "rota.srt"
    arq.write_text(SRT)
    inicio = datetime(2026, 12, 15, 12, 0, 0, tzinfo=timezone.utc)
    pontos = ler_srt_dashcam(arq, inicio_video=inicio)
    assert len(pontos) == 2
    assert pontos[0].latitude == pytest.approx(-22.2965)
    assert pontos[1].latitude == pytest.approx(-22.2960)
    assert pontos[1].timestamp == inicio + timedelta(seconds=5)
    assert pontos[0].velocidade_kmh == 30.0
