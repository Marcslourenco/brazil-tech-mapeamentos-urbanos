"""G (24/12/2026): diagnóstico ao vivo — tudo sintético e rotulado.

Nenhum teste aqui prova detecção real: provam transporte, regra de
decisão das 3 camadas de possível omissão, track perdido, fila de
revisão, portões de curadoria e o HUD/transporte do PWA (estático).
Validação real segue held-out Luiz Zanola (13/14/27) + rota com GPS.
"""

import base64
import io
import json
import threading
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import pytest

from brazil_tech_mapeamentos import comparacao_dias
from brazil_tech_mapeamentos.diagnostico_ao_vivo import (
    ROTULO_POSSIVEL_OMISSAO,
    ROTULO_TRACK_PERDIDO,
    Caixa,
    DetectorFakeSintetico,
    DetectorUltralytics,
    FilaRevisao,
    GanchoMobileSAM,
    MascaraProxy,
    MonitorTracks,
    ProcessadorDiagnostico,
    avaliar_admissao_treino,
    contadores_por_lado,
    mascara_verde_exg_hsv,
    sinais_proxy_segmentacao,
    sinais_segundo_modelo,
    sinais_verde,
)
from brazil_tech_mapeamentos.servidor_diagnostico import criar_servidor
from brazil_tech_mapeamentos.tracking import CaixaRastreada

APP = Path(__file__).resolve().parents[1] / "app-captura"


def frame_sintetico_com_massa_verde():
    """100x100 cinza (asfalto sintético) + retângulo verde x10-40, y20-70."""
    frame = np.full((100, 100, 3), 120, dtype=np.uint8)
    frame[20:70, 10:40] = (30, 160, 30)
    return frame


# --- Camada (i): verde ExG/HSV ----------------------------------------------

def test_mascara_verde_separa_verde_de_cinza_e_vermelho():
    frame = np.array([[(30, 160, 30), (120, 120, 120), (180, 40, 40)]],
                     dtype=np.uint8)
    assert mascara_verde_exg_hsv(frame).tolist() == [[True, False, False]]


def test_verde_sem_caixa_sinaliza_com_rotulo_exato_area_e_posicao():
    sinais = sinais_verde(frame_sintetico_com_massa_verde(), [], frame_id="f1")
    assert len(sinais) == 1
    s = sinais[0]
    assert s.rotulo == "possível omissão — massa vegetal sem marcação"
    assert s.rotulo == ROTULO_POSSIVEL_OMISSAO
    assert "árvore perdida" not in s.rotulo
    assert s.camada == "verde_exg_hsv" and s.destino == "fila_revisao"
    assert s.area_relativa == pytest.approx(0.15, abs=0.02)
    assert s.x_centro == pytest.approx(0.25, abs=0.03)
    assert s.y_centro == pytest.approx(0.45, abs=0.03)
    assert s.bip_passageiro is False  # flag opcional, padrão desligado


def test_verde_coberto_por_caixa_de_arvore_nao_sinaliza():
    caixa = Caixa("arvore", 0.9, 0.05, 0.15, 0.45, 0.75)
    assert sinais_verde(frame_sintetico_com_massa_verde(), [caixa]) == []


def test_verde_pequeno_abaixo_do_limiar_e_fora_da_faixa_nao_sinaliza():
    frame = np.full((100, 100, 3), 120, dtype=np.uint8)
    frame[10:15, 10:15] = (30, 160, 30)  # 0,25% do quadro
    assert sinais_verde(frame, []) == []
    # Massa grande, mas fora da faixa de calçada declarada (lado direito).
    assert sinais_verde(frame_sintetico_com_massa_verde(), [],
                        faixa=(0.6, 0.0, 1.0, 1.0)) == []


# --- Camada (ii): proxy MobileSAM --------------------------------------------

def test_proxy_grande_vertical_sem_caixa_sinaliza():
    mascara = MascaraProxy(0.1, 0.1, 0.35, 0.8, area_relativa=0.12)
    sinais = sinais_proxy_segmentacao([mascara], [])
    assert len(sinais) == 1
    assert sinais[0].camada == "mobilesam_proxy"
    assert sinais[0].rotulo == ROTULO_POSSIVEL_OMISSAO
    assert sinais[0].area_relativa == 0.12


def test_proxy_horizontal_pequeno_ou_sobreposto_nao_sinaliza():
    grama = MascaraProxy(0.0, 0.8, 1.0, 1.0, area_relativa=0.2)  # horizontal
    pequeno = MascaraProxy(0.1, 0.1, 0.2, 0.3, area_relativa=0.01)
    coberto = MascaraProxy(0.1, 0.1, 0.35, 0.8, area_relativa=0.12)
    caixa = Caixa("arvore", 0.9, 0.08, 0.08, 0.38, 0.82)
    assert sinais_proxy_segmentacao([grama, pequeno], []) == []
    assert sinais_proxy_segmentacao([coberto], [caixa]) == []


def test_gancho_mobilesam_declara_indisponibilidade_sem_fingir_saida():
    with pytest.raises(RuntimeError, match="MobileSAM"):
        GanchoMobileSAM().segmentar(frame_sintetico_com_massa_verde())


# --- Camada (iii): segundo modelo em desacordo -------------------------------

def test_segundo_modelo_conf_baixa_sem_primaria_sinaliza():
    secundaria = Caixa("arvore", 0.18, 0.6, 0.2, 0.8, 0.7)
    sinais = sinais_segundo_modelo([], [secundaria], origem="yoloe-sintetico")
    assert len(sinais) == 1
    assert sinais[0].camada == "segundo_modelo_desacordo"
    assert "conf baixa" in sinais[0].detalhe
    assert sinais[0].rotulo == ROTULO_POSSIVEL_OMISSAO


def test_segundo_modelo_concordante_ou_abaixo_do_minimo_nao_sinaliza():
    primaria = Caixa("arvore", 0.9, 0.6, 0.2, 0.8, 0.7)
    concordante = Caixa("arvore", 0.18, 0.61, 0.21, 0.79, 0.69)
    fraca = Caixa("arvore", 0.05, 0.1, 0.2, 0.3, 0.7)
    nao_arvore = Caixa("poste", 0.18, 0.1, 0.2, 0.3, 0.7)
    assert sinais_segundo_modelo([primaria], [concordante, fraca, nao_arvore]) == []


# --- G4: track perdido por oclusão -------------------------------------------

def _track(frame, x=0.5, y=0.5, track_id=7):
    return CaixaRastreada(track_id=track_id, classe_id="arvore", confianca=0.9,
                          x_centro=x, y_centro=y, largura=0.15, altura=0.4,
                          frame=frame)


def test_track_some_no_meio_do_quadro_vira_oclusao_uma_vez():
    monitor = MonitorTracks(frames_ausencia=5)
    eventos = []
    for frame in range(1, 4):
        eventos += monitor.atualizar(frame, [_track(frame)])
    for frame in range(4, 12):
        eventos += monitor.atualizar(frame, [])
    assert len(eventos) == 1
    assert eventos[0].rotulo == ROTULO_TRACK_PERDIDO == "track perdido por oclusão"
    assert eventos[0].track_id == 7 and eventos[0].ultimo_frame == 3


def test_track_que_sai_pela_borda_ou_reaparece_nao_vira_evento():
    monitor = MonitorTracks(frames_ausencia=3)
    monitor.atualizar(1, [_track(1, x=0.97)])  # encostando na borda direita
    assert all(not monitor.atualizar(f, []) for f in range(2, 8))

    monitor2 = MonitorTracks(frames_ausencia=3)
    monitor2.atualizar(1, [_track(1)])
    assert monitor2.atualizar(2, []) == []
    assert monitor2.atualizar(3, [_track(3)]) == []  # reapareceu: era oclusão curta
    assert monitor2.atualizar(4, []) == []


def test_comparacao_dias_registra_uso_so_da_segunda_passada():
    doc = comparacao_dias.__doc__
    assert "SEGUNDA passada" in doc
    assert "nao_observado" in doc
    assert "havia árvore nesta estação e hoje não há" in doc


# --- Fila de revisão + curadoria (G5) ----------------------------------------

def test_fila_revisao_jsonl_persiste_e_curadoria_anexa_versao(tmp_path):
    fila = FilaRevisao(tmp_path / "fila.jsonl")
    sinal = sinais_verde(frame_sintetico_com_massa_verde(), [], frame_id="f9")[0]
    item = fila.registrar_sinal(sinal, gps={"lat": -22.29, "lon": -48.55})
    assert item["estado_curadoria"] == "pendente"
    assert item["gps"]["lat"] == -22.29
    fila.atualizar_estado(item["id"], "corrigido", nota="era arbusto")
    itens = FilaRevisao(tmp_path / "fila.jsonl").itens()  # relê do disco
    assert len(itens) == 1 and itens[0]["estado_curadoria"] == "corrigido"
    linhas = (tmp_path / "fila.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(linhas) == 2  # histórico append-only preservado
    with pytest.raises(ValueError):
        fila.atualizar_estado(item["id"], "aprovado-direto-treino")


def _labels_ok():
    return {14: [(0.2 + 0.01 * i, 0.4, 0.2, 0.5) for i in range(25)]}


def test_curadoria_nada_entra_em_treino_sem_aprovacao_e_portoes():
    base = dict(estado_curadoria="corrigido", aprovado_por_humano=True,
                origem_held_out=False, labels_por_classe=_labels_ok(),
                data_yaml_texto="train: images/train\nval: images/val\n")
    assert avaliar_admissao_treino(**base)["admitido"] is True
    assert not avaliar_admissao_treino(
        **{**base, "aprovado_por_humano": False})["admitido"]
    assert not avaliar_admissao_treino(
        **{**base, "origem_held_out": True})["admitido"]  # held-out nunca
    assert not avaliar_admissao_treino(
        **{**base, "estado_curadoria": "pendente"})["admitido"]
    # Portão bbox: full-frame reprova mesmo com aprovação.
    assert not avaliar_admissao_treino(
        **{**base, "labels_por_classe": {14: [(0.5, 0.5, 1.0, 1.0)]}})["admitido"]
    # Portão anti-vazamento: val = train reprova.
    assert not avaliar_admissao_treino(
        **{**base, "data_yaml_texto": "train: images/train\nval: images/train\n"}
    )["admitido"]
    # Sem evidência dos portões, ausência não aprova.
    assert not avaliar_admissao_treino(
        estado_curadoria="confirmado", aprovado_por_humano=True,
        origem_held_out=False)["admitido"]


# --- Processador + detector plugável (G1) ------------------------------------

def test_processador_fake_rotulado_contadores_sinais_e_fila(tmp_path):
    fila = FilaRevisao(tmp_path / "fila.jsonl")
    fake = DetectorFakeSintetico(caixas=[
        Caixa("arvore", 0.9, 0.6, 0.2, 0.8, 0.7),   # direita
        Caixa("arvore", 0.8, 0.55, 0.2, 0.65, 0.6),  # direita
        Caixa("poste", 0.7, 0.1, 0.2, 0.15, 0.6),    # não conta no HUD
    ])
    proc = ProcessadorDiagnostico(detector=fake, fila=fila)
    resultado = proc.processar(frame_sintetico_com_massa_verde(), frame_id="f1",
                               gps={"lat": -22.29, "lon": -48.55})
    assert "fake-sintetico" in resultado["detector"]
    assert resultado["modo"] == "diagnostico_tethered"
    assert resultado["contadores"] == {"esquerda": 0, "direita": 2, "total": 2}
    # Camadas (ii)/(iii) sem plug-in: declaradas ausentes, não simuladas.
    assert resultado["camadas_ativas"] == ["verde_exg_hsv"]
    assert len(resultado["sinais_omissao"]) == 1  # massa verde sem caixa
    itens = fila.itens()
    assert len(itens) == 1 and itens[0]["tipo"] == "possivel_omissao"
    assert itens[0]["rotulo"] == ROTULO_POSSIVEL_OMISSAO


def test_processador_com_segundo_detector_e_segmentador_sinteticos():
    class SegmentadorSintetico:
        rotulo = "segmentador-sintetico (teste)"

        def segmentar(self, frame_rgb):
            return [MascaraProxy(0.6, 0.1, 0.85, 0.85, area_relativa=0.15,
                                 origem="sintetico")]

    proc = ProcessadorDiagnostico(
        detector=DetectorFakeSintetico(caixas=[]),
        segmentador=SegmentadorSintetico(),
        segundo_detector=DetectorFakeSintetico(
            caixas=[Caixa("arvore", 0.15, 0.05, 0.1, 0.2, 0.6)]),
    )
    frame = np.full((100, 100, 3), 120, dtype=np.uint8)  # sem verde: camada i cala
    resultado = proc.processar(frame, frame_id="f2")
    assert resultado["camadas_ativas"] == [
        "verde_exg_hsv", "mobilesam_proxy", "segundo_modelo_desacordo"]
    camadas = {s["camada"] for s in resultado["sinais_omissao"]}
    assert camadas == {"mobilesam_proxy", "segundo_modelo_desacordo"}


def test_contadores_por_lado_so_arvore():
    caixas = [Caixa("arvore", 0.9, 0.1, 0.2, 0.3, 0.7),
              Caixa("106", 0.9, 0.6, 0.2, 0.8, 0.7),
              Caixa("buraco_asfalto", 0.9, 0.1, 0.8, 0.3, 0.95)]
    assert contadores_por_lado(caixas) == {"esquerda": 1, "direita": 1, "total": 2}


def test_detector_ultralytics_com_modelo_stub_rotulado():
    class CaixaStub:
        xyxyn = [[0.1, 0.2, 0.3, 0.7]]
        cls = [0]
        conf = [0.87]

    class ResultadoStub:
        names = {0: "arvore"}
        boxes = [CaixaStub()]

    class ModeloStub:
        def predict(self, bgr, conf, verbose):
            assert bgr.shape == (10, 10, 3)
            return [ResultadoStub()]

    detector = DetectorUltralytics(modelo=ModeloStub())
    caixas = detector.detectar(np.zeros((10, 10, 3), dtype=np.uint8))
    assert caixas == [Caixa("arvore", 0.87, 0.1, 0.2, 0.3, 0.7)]


def test_detector_ultralytics_sem_pesos_e_erro_declarado():
    with pytest.raises(RuntimeError, match="pesos"):
        DetectorUltralytics(Path("/nao/existe/best.pt"))


# --- Servidor HTTP local (transporte real, porta efêmera) --------------------

@pytest.fixture()
def servidor_local(tmp_path):
    proc = ProcessadorDiagnostico(
        detector=DetectorFakeSintetico(
            caixas=[Caixa("arvore", 0.9, 0.6, 0.2, 0.8, 0.7)]),
        fila=FilaRevisao(tmp_path / "fila.jsonl"))
    servidor = criar_servidor(proc, host="127.0.0.1", porta=0)
    fio = threading.Thread(target=servidor.serve_forever, daemon=True)
    fio.start()
    yield f"http://127.0.0.1:{servidor.server_address[1]}"
    servidor.shutdown()
    servidor.server_close()


def _post(url, payload):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=5) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def test_servidor_saude_e_frame_rgb_sintetico(servidor_local):
    with urllib.request.urlopen(servidor_local + "/saude", timeout=5) as resp:
        saude = json.loads(resp.read().decode("utf-8"))
    assert saude["ok"] and "fake-sintetico" in saude["detector"]

    frame = frame_sintetico_com_massa_verde()
    status, resultado = _post(servidor_local + "/frame", {
        "frame_id": "sintetico-1",
        "rgb_base64": base64.b64encode(frame.tobytes()).decode("ascii"),
        "largura": 100, "altura": 100,
        "gps": {"lat": -22.29, "lon": -48.55},
    })
    assert status == 200
    assert resultado["caixas"][0]["classe"] == "arvore"
    assert resultado["contadores"]["direita"] == 1
    assert resultado["sinais_omissao"][0]["rotulo"] == ROTULO_POSSIVEL_OMISSAO


def test_servidor_frame_jpeg_do_pwa_e_erros_declarados(servidor_local):
    from PIL import Image

    buffer = io.BytesIO()
    Image.fromarray(frame_sintetico_com_massa_verde()).save(buffer, format="JPEG")
    status, resultado = _post(servidor_local + "/frame", {
        "frame_id": "jpeg-1",
        "imagem_jpeg_base64": base64.b64encode(buffer.getvalue()).decode("ascii"),
    })
    assert status == 200 and resultado["largura"] == 100

    with pytest.raises(urllib.error.HTTPError) as erro:
        _post(servidor_local + "/frame", {"frame_id": "sem-imagem"})
    assert erro.value.code == 400
    with pytest.raises(urllib.error.HTTPError) as erro:
        _post(servidor_local + "/rota-errada", {})
    assert erro.value.code == 404


# --- PWA: HUD + degradação declarada (estático) -------------------------------

def test_pwa_hud_resolucao_gps_contadores_e_transporte():
    html = (APP / "index.html").read_text(encoding="utf-8")
    js = (APP / "app.js").read_text(encoding="utf-8")
    for elemento in ("hud", "hud-resolucao", "hud-gps", "contador-esquerda",
                     "contador-direita", "diag-url", "diag-ligado", "diag-bip",
                     "diag-estado", "btn-diag-fila"):
        assert f'id="{elemento}"' in html, elemento
    # Resolução REAL da trilha com aviso <1920x1080.
    assert "Resolução real da trilha" in js and "ABAIXO de 1920x1080" in js
    # Estado do GPS sempre visível: gravando / parado / sem fix.
    for estado in ('"gravando"', '"parado"', '"sem fix"'):
        assert estado in js
    # Caixas+classe+confiança e rótulo exato de possível omissão no HUD.
    assert "c.classe" in js and "c.confianca" in js
    assert ROTULO_POSSIVEL_OMISSAO in js
    # Degradação declarada: rede caiu -> fila local + processar ao parar.
    assert "REDE CAIU" in js and "fila-frames" in js
    assert "gravando local" in js and "processar ao parar" in js
    assert "imagem_jpeg_base64" in js and "DIAG_INTERVALO_MS = 2000" in js
    # Guardrails antigos intactos.
    assert "audio: false" in js and "watchPosition" in js and "MediaRecorder" in js
