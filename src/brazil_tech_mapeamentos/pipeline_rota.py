"""Pipeline da rota: frames + GPS -> detecções -> dedup -> eventos.

Fluxo (decisão formal 2026-12-15, captura por vídeo):
1. frames extraídos a 2 fps (captura_video) com instante relativo;
2. cruzamento instante -> (lat, lon) pela trilha GPS (trilha_gps);
3. detector plugável roda em cada frame georreferenciado;
4. contagem por rastreamento simples (ObjectCounter): detecções da mesma
   classe em frames consecutivos e posições próximas contam UMA vez por
   passada — o objeto visto em 10 frames seguidos é 1 evento, não 10;
5. dedup entre dias via duplicate_filter (geohash/classe/janela + haversine).

O detector é interface: `DetectorYOLO` usa ultralytics com import tardio
(só quando instanciado); testes usam stub determinístico ROTULADO, nunca
apresentado como modelo real.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Protocol

from .captura_video import FrameExtraido
from .duplicate_filter import ConfigFiltro, Deteccao, ResultadoFiltro, filtrar_duplicados
from .trilha_gps import TrilhaGPS


@dataclass(frozen=True)
class CaixaDeteccao:
    """Saída bruta do detector num frame (coordenadas normalizadas 0-1)."""

    classe_id: str
    confianca: float
    x_centro: float
    y_centro: float
    largura: float
    altura: float


class Detector(Protocol):
    """Interface do detector plugável (YOLO real ou stub de teste rotulado)."""

    rotulo: str

    def detectar(self, frame: Path) -> list[CaixaDeteccao]:
        ...


class DetectorYOLO:
    """Detector real via ultralytics (AGPL) — import tardio, pesos locais.

    O app não depende de conexão com a Ultralytics: o modelo exportado/
    treinado é arquivo local (best.pt/.onnx/.tflite).
    """

    def __init__(self, pesos: Path, limiar_confianca: float = 0.35) -> None:
        self.rotulo = f"yolo:{pesos.name}"
        self._limiar = limiar_confianca
        from ultralytics import YOLO  # import tardio: dependência opcional

        self._modelo = YOLO(str(pesos))

    def detectar(self, frame: Path) -> list[CaixaDeteccao]:
        resultado = self._modelo.predict(
            str(frame), conf=self._limiar, verbose=False
        )[0]
        nomes = resultado.names
        caixas: list[CaixaDeteccao] = []
        for caixa in resultado.boxes:
            x, y, larg, alt = (float(v) for v in caixa.xywhn[0].tolist())
            caixas.append(CaixaDeteccao(
                classe_id=str(nomes[int(caixa.cls[0])]),
                confianca=float(caixa.conf[0]),
                x_centro=x, y_centro=y, largura=larg, altura=alt,
            ))
        return caixas


@dataclass
class _TrilhaObjeto:
    """Objeto rastreado entre frames consecutivos (contagem uma vez)."""

    classe_id: str
    ultimo_frame: int
    x_centro: float
    y_centro: float
    melhor: Deteccao
    quadros_vistos: int = 1


@dataclass(frozen=True)
class ResultadoRota:
    eventos: tuple[Deteccao, ...]          # únicos após dedup entre dias
    duplicados_entre_dias: int
    frames_total: int
    frames_sem_gps: int
    deteccoes_brutas: int
    objetos_contados: int                   # após contagem por rastreamento
    rotulo_detector: str
    # (id do evento, frames em que a trilha foi vista) — suporte temporal p/
    # descartar falso positivo de frame único (achado do dry-run C5)
    suporte_frames: tuple[tuple[str, int], ...] = ()


def _distancia_caixas(a: CaixaDeteccao, b: _TrilhaObjeto) -> float:
    return math.hypot(a.x_centro - b.x_centro, a.y_centro - b.y_centro)


def processar_rota(
    frames: Sequence[FrameExtraido],
    trilha: TrilhaGPS,
    inicio_video: datetime,
    detector: Detector,
    *,
    tolerancia_rastreamento: float = 0.25,
    quadros_sem_ver: int = 4,
    config_dedup: ConfigFiltro | None = None,
    historico: Sequence[Deteccao] = (),
) -> ResultadoRota:
    """Roda o pipeline numa passada de rota.

    `historico` = eventos de dias anteriores já registrados; o dedup entre
    dias marca como duplicado o que já existia (mesma classe, <= distância
    e janela configuradas), devolvendo só os eventos novos em `eventos`.
    """
    if inicio_video.tzinfo is None:
        inicio_video = inicio_video.replace(tzinfo=timezone.utc)
    ativas: list[_TrilhaObjeto] = []
    concluidas: list[_TrilhaObjeto] = []
    brutas = 0
    sem_gps = 0
    sequencial = 0  # id único por detecção criada (dry-run C5 achou colisão
    # quando duas trilhas da mesma classe atualizam o "melhor" no mesmo frame)

    for frame in frames:
        instante = inicio_video + timedelta(seconds=frame.instante_s)
        posicao = trilha.posicao_em(instante)
        if posicao is None:
            sem_gps += 1
            continue
        lat, lon = posicao
        caixas = detector.detectar(frame.caminho)
        brutas += len(caixas)
        usadas: set[int] = set()
        for caixa in caixas:
            candidata = None
            melhor_dist = tolerancia_rastreamento
            for j, trilha_obj in enumerate(ativas):
                if j in usadas or trilha_obj.classe_id != caixa.classe_id:
                    continue
                dist = _distancia_caixas(caixa, trilha_obj)
                if dist <= melhor_dist:
                    candidata, melhor_dist = j, dist
            sequencial += 1
            deteccao = Deteccao(
                id=f"{caixa.classe_id}-{frame.indice}-{sequencial}",
                classe_id=caixa.classe_id, latitude=lat, longitude=lon,
                timestamp=instante, confianca=caixa.confianca,
            )
            if candidata is None:
                ativas.append(_TrilhaObjeto(
                    caixa.classe_id, frame.indice,
                    caixa.x_centro, caixa.y_centro, deteccao,
                ))
                usadas.add(len(ativas) - 1)
            else:
                obj = ativas[candidata]
                usadas.add(candidata)
                obj.ultimo_frame = frame.indice
                obj.x_centro, obj.y_centro = caixa.x_centro, caixa.y_centro
                obj.quadros_vistos += 1
                if caixa.confianca > (obj.melhor.confianca or 0.0):
                    obj.melhor = deteccao
        # Encerra trilhas não vistas há mais de `quadros_sem_ver` frames.
        restantes = []
        for obj in ativas:
            if frame.indice - obj.ultimo_frame > quadros_sem_ver:
                concluidas.append(obj)
            else:
                restantes.append(obj)
        ativas = restantes
    concluidas.extend(ativas)

    objetos = [obj.melhor for obj in concluidas]
    if historico:
        resultado: ResultadoFiltro = filtrar_duplicados(
            list(historico) + objetos, config_dedup
        )
        ids_historico = {d.id for d in historico}
        novos = tuple(d for d in resultado.unicos if d.id not in ids_historico)
        dup = len(objetos) - len(novos)
    else:
        resultado = filtrar_duplicados(objetos, config_dedup)
        novos, dup = resultado.unicos, len(resultado.duplicados)

    return ResultadoRota(
        eventos=novos,
        duplicados_entre_dias=dup,
        frames_total=len(frames),
        frames_sem_gps=sem_gps,
        deteccoes_brutas=brutas,
        objetos_contados=len(objetos),
        rotulo_detector=detector.rotulo,
        suporte_frames=tuple(
            (obj.melhor.id, obj.quadros_vistos) for obj in concluidas),
    )
