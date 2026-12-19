"""Tracking ADENDO 4 D1/D4: model.track() + alternativa alpha-beta + métricas.

D1: `TrackerYOLO` usa `model.track(persist=True)` do Ultralytics
(>=8.4.244; ByteTrack/BoT-SORT com recuperação de caixas suprimidas por
NMS e detecções fracas atualizando tracks) em vez do rastreador artesanal
de vizinho-mais-próximo de `pipeline_rota`. Cada track conta UMA vez por
passada, mesmo sob oclusão temporária (critério A3).

D4: `RastreadorAlphaBeta` é a alternativa leve ao Kalman (filtro
alpha-beta de posição/velocidade + associação gulosa por IoU/distância),
sem dependência pesada, para comparar e para hardware fraco.

Métricas implementadas (sem biblioteca externa): ID-switches, IDF1 e
HOTA (DetA x AssA, média sobre limiares de associação), calculadas sobre
sequências rotuladas (ground truth) — no vídeo real da rota quando ele
existir; até lá, só sintético ROTULADO. Held-out real de Jaú PENDENTE.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

VERSAO_MINIMA_ULTRALYTICS = (8, 4, 244)


@dataclass(frozen=True)
class CaixaRastreada:
    """Detecção com identidade de track num frame (coords normalizadas)."""

    track_id: int
    classe_id: str
    confianca: float
    x_centro: float
    y_centro: float
    largura: float
    altura: float
    frame: int = 0


def _versao_tuple(v: str) -> tuple[int, ...]:
    partes = []
    for p in v.split("."):
        digitos = "".join(c for c in p if c.isdigit())
        partes.append(int(digitos) if digitos else 0)
    return tuple(partes)


def verificar_versao_ultralytics(versao: str | None = None) -> bool:
    """True se ultralytics instalado >= 8.4.244 (ou `versao` informada)."""
    if versao is None:
        try:
            import ultralytics
        except ImportError:
            return False
        versao = ultralytics.__version__
    return _versao_tuple(versao) >= VERSAO_MINIMA_ULTRALYTICS


class TrackerYOLO:
    """Tracking real via model.track() — import tardio, pesos locais.

    `modelo` injetável para teste (stub rotulado); em produção é
    ultralytics.YOLO(pesos). persist=True mantém tracks entre frames.
    """

    def __init__(
        self,
        pesos: Path | None = None,
        *,
        modelo=None,
        tracker: str = "bytetrack.yaml",
        limiar_confianca: float = 0.25,
    ) -> None:
        self.rotulo = f"track:{tracker}"
        self._tracker = tracker
        self._limiar = limiar_confianca
        if modelo is not None:
            self._modelo = modelo
        else:
            if not verificar_versao_ultralytics():
                raise RuntimeError(
                    "ultralytics >=8.4.244 requerido para D1 (model.track); "
                    "instale a extra [tracking] ou registre a ausência"
                )
            from ultralytics import YOLO

            self._modelo = YOLO(str(pesos))

    def rastrear_frame(self, frame: Path, indice: int = 0) -> list[CaixaRastreada]:
        resultado = self._modelo.track(
            str(frame),
            persist=True,
            tracker=self._tracker,
            conf=self._limiar,
            verbose=False,
        )[0]
        nomes = resultado.names
        saida: list[CaixaRastreada] = []
        for caixa in resultado.boxes:
            if caixa.id is None:  # sem track associado neste frame
                continue
            valores = caixa.xywhn[0]
            if hasattr(valores, "tolist"):
                valores = valores.tolist()
            x, y, larg, alt = (float(v) for v in valores)
            saida.append(CaixaRastreada(
                track_id=int(caixa.id[0]),
                classe_id=str(nomes[int(caixa.cls[0])]),
                confianca=float(caixa.conf[0]),
                x_centro=x, y_centro=y, largura=larg, altura=alt,
                frame=indice,
            ))
        return saida


def contar_uma_vez(caixas: list[CaixaRastreada]) -> dict[tuple[str, int], CaixaRastreada]:
    """Uma contagem por (classe, track): melhor confiança da passada."""
    melhores: dict[tuple[str, int], CaixaRastreada] = {}
    for c in caixas:
        chave = (c.classe_id, c.track_id)
        if chave not in melhores or c.confianca > melhores[chave].confianca:
            melhores[chave] = c
    return melhores


@dataclass
class _EstadoAlphaBeta:
    track_id: int
    classe_id: str
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0
    ultimo_frame: int = 0
    falhas: int = 0


@dataclass
class RastreadorAlphaBeta:
    """Filtro alpha-beta (D4): predição linear + correção, sem Kalman.

    Mantém track sob oclusão por até `max_falhas` frames usando a
    velocidade estimada — é o que evita recontar a árvore ao reaparecer.
    """

    alpha: float = 0.7
    beta: float = 0.3
    max_falhas: int = 6
    distancia_max: float = 0.25
    _tracks: list[_EstadoAlphaBeta] = field(default_factory=list)
    _proximo_id: int = 1

    def atualizar(
        self, deteccoes: list[tuple[str, float, float, float]], frame: int
    ) -> list[CaixaRastreada]:
        """deteccoes: (classe, confianca, x, y) normalizados."""
        # Predição
        for t in self._tracks:
            dt = max(1, frame - t.ultimo_frame) if t.falhas == 0 else 1
            t.x += t.vx * dt
            t.y += t.vy * dt
        usadas: set[int] = set()
        saida: list[CaixaRastreada] = []
        for classe, conf, x, y in deteccoes:
            melhor, melhor_d = None, self.distancia_max
            for j, t in enumerate(self._tracks):
                if j in usadas or t.classe_id != classe:
                    continue
                d = math.hypot(x - t.x, y - t.y)
                if d <= melhor_d:
                    melhor, melhor_d = j, d
            if melhor is None:
                t = _EstadoAlphaBeta(self._proximo_id, classe, x, y,
                                     ultimo_frame=frame)
                self._proximo_id += 1
                self._tracks.append(t)
                usadas.add(len(self._tracks) - 1)
            else:
                t = self._tracks[melhor]
                usadas.add(melhor)
                rx, ry = x - t.x, y - t.y
                t.x += self.alpha * rx
                t.y += self.alpha * ry
                t.vx += self.beta * rx
                t.vy += self.beta * ry
                t.ultimo_frame = frame
                t.falhas = 0
            saida.append(CaixaRastreada(t.track_id, classe, conf, x, y,
                                        0.1, 0.1, frame))
        # Oclusão: envelhece não associados, remove após max_falhas.
        restantes = []
        for j, t in enumerate(self._tracks):
            if j not in usadas:
                t.falhas += 1
            if t.falhas <= self.max_falhas:
                restantes.append(t)
        self._tracks = restantes
        return saida


# --- Métricas de tracking (ground truth rotulado) ---------------------------

@dataclass(frozen=True)
class MetricasTracking:
    id_switches: int
    idf1: float
    hota: float
    deta: float
    assa: float


def metricas_tracking(
    gt: list[CaixaRastreada], pred: list[CaixaRastreada],
    limiar_distancia: float = 0.15,
) -> MetricasTracking:
    """ID-switch, IDF1 e HOTA simplificado sobre associação por distância.

    Associação frame a frame (gulosa, mesma classe, centro próximo).
    IDF1: melhor mapeamento global gt->pred por contagem de matches.
    HOTA = sqrt(DetA * AssA) neste limiar único (documentado; a média
    sobre limiares de IoU fica para quando houver caixas reais rotuladas).
    """
    matches: list[tuple[int, int]] = []  # (gt_id, pred_id)
    gt_por_frame: dict[int, list[CaixaRastreada]] = {}
    pred_por_frame: dict[int, list[CaixaRastreada]] = {}
    for c in gt:
        gt_por_frame.setdefault(c.frame, []).append(c)
    for c in pred:
        pred_por_frame.setdefault(c.frame, []).append(c)
    ultimo_pred: dict[int, int] = {}
    switches = 0
    for frame in sorted(gt_por_frame):
        usadas: set[int] = set()
        for g in gt_por_frame[frame]:
            melhor, melhor_d = None, limiar_distancia
            for j, p in enumerate(pred_por_frame.get(frame, [])):
                if j in usadas or p.classe_id != g.classe_id:
                    continue
                d = math.hypot(g.x_centro - p.x_centro, g.y_centro - p.y_centro)
                if d <= melhor_d:
                    melhor, melhor_d = j, d
            if melhor is not None:
                usadas.add(melhor)
                pid = pred_por_frame[frame][melhor].track_id
                matches.append((g.track_id, pid))
                if g.track_id in ultimo_pred and ultimo_pred[g.track_id] != pid:
                    switches += 1
                ultimo_pred[g.track_id] = pid
    tp = len(matches)
    deta = tp / max(1, len(gt) + len(pred) - tp)
    # IDF1: IDTP = maior soma de matches por mapeamento 1-1 guloso.
    contagem: dict[tuple[int, int], int] = {}
    for par in matches:
        contagem[par] = contagem.get(par, 0) + 1
    idtp, gt_usados, pred_usados = 0, set(), set()
    for (g, p), n in sorted(contagem.items(), key=lambda kv: -kv[1]):
        if g not in gt_usados and p not in pred_usados:
            idtp += n
            gt_usados.add(g)
            pred_usados.add(p)
    idfn, idfp = len(gt) - idtp, len(pred) - idtp
    idf1 = 2 * idtp / max(1, 2 * idtp + idfp + idfn)
    # AssA: média, por match, de TPA/(TPA+FNA+FPA) do par (gt,pred).
    gt_total: dict[int, int] = {}
    pred_total: dict[int, int] = {}
    for c in gt:
        gt_total[c.track_id] = gt_total.get(c.track_id, 0) + 1
    for c in pred:
        pred_total[c.track_id] = pred_total.get(c.track_id, 0) + 1
    if matches:
        assa = sum(
            contagem[par] / (gt_total[par[0]] + pred_total[par[1]] - contagem[par])
            for par in matches
        ) / len(matches)
    else:
        assa = 0.0
    return MetricasTracking(switches, idf1, math.sqrt(deta * assa), deta, assa)
