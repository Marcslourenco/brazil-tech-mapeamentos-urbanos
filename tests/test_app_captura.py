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


def test_logica_pura_portao_canal_e_integridade():
    """Portão, canal vídeo x registros e apagar só com tamanho+hash."""
    import shutil
    import subprocess

    node = shutil.which("node")
    assert node, "node necessário para testar logica.js"
    script = """
const L = require(process.argv[1]);
const assert = require("assert");
// GPS: 5 fixes bons cobrindo 10 s passa; precisão ruim ou janela curta não.
const bons = [0, 2500, 5000, 7500, 10000].map((t) => ({ t, acc: 5 }));
assert.strictEqual(L.avaliarGps(bons, 10000).ok, true);
assert.strictEqual(L.avaliarGps(bons.slice(0, 4), 7500).ok, false);
const ruim = bons.concat([{ t: 11000, acc: 20 }]);
assert.strictEqual(L.avaliarGps(ruim, 11000).ok, false);
assert.strictEqual(L.avaliarGps(bons, 30000).ok, false); // fix velho
// Portão completo e recusas por item desconhecido.
const base = { fixes: bons, agora: 10000, largura: 1920, altura: 1080,
  espacoLivreBytes: 3e9, bateriaNivel: 0.8, bateriaCarregando: false,
  gpsAtivo: true };
assert.strictEqual(L.avaliarPortao(base).ok, true);
assert.strictEqual(L.avaliarPortao({ ...base, largura: 854, altura: 480 }).ok, false);
assert.strictEqual(L.avaliarPortao({ ...base, espacoLivreBytes: null }).ok, false);
assert.strictEqual(L.avaliarPortao({ ...base, bateriaNivel: null }).ok, false);
assert.strictEqual(L.avaliarPortao({ ...base, bateriaNivel: 0.1 }).ok, false);
assert.strictEqual(
  L.avaliarPortao({ ...base, bateriaNivel: 0.1, bateriaCarregando: true }).ok, true);
assert.strictEqual(L.avaliarPortao({ ...base, gpsAtivo: false }).ok, false);
// Canal: vídeo só Wi-Fi (celular nunca; desconhecido exige confirmação).
assert.strictEqual(L.canalPermitido("video", "wifi", false).ok, true);
assert.strictEqual(L.canalPermitido("video", "cellular", true).ok, false);
assert.strictEqual(L.canalPermitido("video", undefined, false).ok, false);
assert.strictEqual(L.canalPermitido("video", undefined, true).ok, true);
assert.strictEqual(L.canalPermitido("registros", "cellular", false).ok, true);
// Apagar só com tamanho+hash conferidos dos dois lados.
const esp = { tamanho: 10, sha256: "abc" };
assert.strictEqual(L.podeApagar(esp, { tamanho: 10, sha256: "ABC" }), true);
assert.strictEqual(L.podeApagar(esp, { tamanho: 9, sha256: "abc" }), false);
assert.strictEqual(L.podeApagar(esp, { tamanho: 10, sha256: "def" }), false);
assert.strictEqual(L.podeApagar(esp, null), false);
assert.strictEqual(L.podeApagar({ tamanho: 10, sha256: null }, esp), false);
// Offset GPS x vídeo e tamanho estimado a 16 Mbps.
assert.strictEqual(L.calcularOffsetMs(1000, 11500), 10500);
assert.strictEqual(L.calcularOffsetMs(null, 1), null);
assert.strictEqual(L.tamanhoVideoBytes(1), 120000000);
assert.strictEqual(L.LIMIARES.videoBitsPerSecond, 16000000);
console.log("logica-ok");
"""
    r = subprocess.run([node, "-e", script, str(APP / "logica.js")],
                       capture_output=True, text=True, timeout=30)
    assert r.returncode == 0, r.stderr
    assert "logica-ok" in r.stdout


def test_consertos_2026_12_25_no_app():
    js = (APP / "app.js").read_text(encoding="utf-8")
    html = (APP / "index.html").read_text(encoding="utf-8")
    assert (APP / "logica.js").is_file()
    # a) download não apaga: estado aguardando conferência
    assert "baixado_aguardando_conferencia" in js
    assert "enviado_sem_ack_integridade" in js
    assert "podeApagar" in js and "sha256Hex" in js
    # b) WakeLock + visibilidade marcada
    assert "wakeLock.request" in js and "visibilitychange" in js
    assert "eventosVisibilidade" in js
    # c) portão de pré-partida com itens na tela
    assert "avaliarPortao" in js and 'id="portao"' in html
    assert "satélites/SNR" in html
    assert "exact: L.LIMIARES.larguraExigida" in js
    # d) bitrate explícito; e) offset gravado no manifesto
    assert "videoBitsPerSecond: L.LIMIARES.videoBitsPerSecond" in js
    assert "offsetGpsVideoMs" in js and "gpsIniciadoEm" in js
    # filas separadas vídeo Wi-Fi x registros móvel
    assert '"fila-video"' in js and '"fila-registros"' in js
    assert 'id="queue-video"' in html and 'id="queue-registros"' in html
    assert "btn-sync-video" in html and "btn-sync-registros" in html
