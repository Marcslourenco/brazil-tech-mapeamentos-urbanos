"""F2: esqueleto PWA de captura — estrutura e guardrails (sem simular captura)."""

import json
from pathlib import Path

APP = Path(__file__).resolve().parents[1] / "app-captura"


def test_arquivos_do_pwa_existem():
    for nome in ("index.html", "app.js", "styles.css", "manifest.webmanifest",
                 "sw.js", "icon.svg", "README.md"):
        assert (APP / nome).is_file(), nome


def test_manifest_instalavel():
    m = json.loads((APP / "manifest.webmanifest").read_text(encoding="utf-8"))
    assert m["display"] == "standalone"
    assert m["start_url"] and m["icons"] and m["name"]


def test_sem_audio_e_com_gps_e_fila_offline():
    js = (APP / "app.js").read_text(encoding="utf-8")
    assert "audio: false" in js  # LGPD: sem áudio
    assert "watchPosition" in js and "toGpx" in js
    assert "indexedDB" in js  # fila offline
    assert "MediaRecorder" in js


def test_service_worker_nao_cacheia_video():
    sw = (APP / "sw.js").read_text(encoding="utf-8")
    assert "bt-captura" in sw
    shell = sw.split("SHELL =")[1].split(";")[0]
    assert '.webm"' not in shell and '.gpx"' not in shell


def test_plano_b_documentado():
    readme = (APP / "README.md").read_text(encoding="utf-8")
    for termo in ("Open Camera", "GPS Logger", "Syncthing", "Instalar"):
        assert termo in readme
