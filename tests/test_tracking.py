"""Testes D1/D4 — SINTÉTICOS ROTULADOS, sem vídeo real (held-out PENDENTE)."""

import math

from brazil_tech_mapeamentos.tracking import (
    CaixaRastreada,
    RastreadorAlphaBeta,
    TrackerYOLO,
    contar_uma_vez,
    metricas_tracking,
    verificar_versao_ultralytics,
)


def test_versao_minima():
    assert verificar_versao_ultralytics("8.4.244")
    assert verificar_versao_ultralytics("8.4.250")
    assert not verificar_versao_ultralytics("8.3.0")


class _CaixaFake:
    def __init__(self, tid, cls, conf, xywhn):
        self.id = [tid]
        self.cls = [cls]
        self.conf = [conf]
        self.xywhn = [xywhn]


class _ModeloFake:
    """Stub ROTULADO da interface model.track (não é modelo real)."""

    def track(self, fonte, persist, tracker, conf, verbose):
        assert persist is True
        resultado = type("R", (), {})()
        resultado.names = {0: "arvore_media"}
        resultado.boxes = [_CaixaFake(7, 0, 0.9, [0.5, 0.5, 0.2, 0.3])]
        return [resultado]


def test_tracker_yolo_parse_e_contagem_unica():
    tracker = TrackerYOLO(modelo=_ModeloFake())
    caixas = tracker.rastrear_frame("frame.jpg", indice=0) + \
        tracker.rastrear_frame("frame.jpg", indice=1)
    assert caixas[0].track_id == 7
    assert len(contar_uma_vez(caixas)) == 1  # uma vez por passada


def _cenario_sintetico():
    """2 árvores cruzando; árvore 1 ocluída nos frames 6-9. GT rotulado."""
    gt, dets = [], []
    for f in range(16):
        x1, x2 = 0.2 + 0.04 * f, 0.8 - 0.04 * f
        gt.append(CaixaRastreada(1, "arvore", 1.0, x1, 0.5, 0.1, 0.1, f))
        gt.append(CaixaRastreada(2, "arvore", 1.0, x2, 0.5, 0.1, 0.1, f))
        frame_dets = [("arvore", 0.9, x2, 0.5)]
        if not 6 <= f <= 9:  # oclusão da árvore 1
            frame_dets.append(("arvore", 0.9, x1, 0.5))
        dets.append(frame_dets)
    return gt, dets


def _ingenuo(dets, quadros_sem_ver=2):
    """Abordagem anterior: vizinho mais próximo, sem velocidade, fecha cedo."""
    tracks, proximo, saida = [], 1, []
    for f, frame_dets in enumerate(dets):
        usadas = set()
        for classe, conf, x, y in frame_dets:
            melhor, melhor_d = None, 0.25
            for j, t in enumerate(tracks):
                if j in usadas:
                    continue
                d = math.hypot(x - t[1], y - t[2])
                if d <= melhor_d:
                    melhor, melhor_d = j, d
            if melhor is None:
                tracks.append([proximo, x, y, f])
                proximo += 1
                usadas.add(len(tracks) - 1)
                tid = tracks[-1][0]
            else:
                tracks[melhor][1], tracks[melhor][2], tracks[melhor][3] = x, y, f
                usadas.add(melhor)
                tid = tracks[melhor][0]
            saida.append(CaixaRastreada(tid, classe, conf, x, y, 0.1, 0.1, f))
        tracks = [t for t in tracks if f - t[3] <= quadros_sem_ver]
    return saida


def test_alpha_beta_oclusao_vs_anterior():
    gt, dets = _cenario_sintetico()
    rastreador = RastreadorAlphaBeta()
    pred_ab = []
    for f, frame_dets in enumerate(dets):
        pred_ab += rastreador.atualizar(frame_dets, f)
    m_ab = metricas_tracking(gt, pred_ab)
    m_old = metricas_tracking(gt, _ingenuo(dets))
    # Contagem uma vez: alpha-beta mantém 2 objetos; o ingênuo reconta.
    assert len(contar_uma_vez(pred_ab)) == 2
    assert len(contar_uma_vez(_ingenuo(dets))) > 2
    assert m_ab.id_switches <= m_old.id_switches
    assert m_ab.idf1 > m_old.idf1
    assert m_ab.hota > m_old.hota


def test_metricas_perfeitas():
    gt, _ = _cenario_sintetico()
    m = metricas_tracking(gt, list(gt))
    assert m.id_switches == 0 and m.idf1 == 1.0 and m.hota == 1.0
