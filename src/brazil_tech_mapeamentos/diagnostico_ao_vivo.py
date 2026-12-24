"""Modo diagnóstico ao vivo (item G, ordem de Marcos 24/12/2026).

Diagnóstico *tethered*: o PWA de captura envia frames a um backend LOCAL
(notebook no hotspot do celular ou USB tethering) e recebe caixas de volta
para o HUD. Latência alvo 1-3 s — NÃO é tempo real estrito e NÃO é a
produção edge: inferência no aparelho depende do benchmark do Redmi
Note 15 (PENDENTE) e nada aqui promete esse desempenho.

Regras que este módulo impõe por construção:

- Detector é plugável (protocolo `Detector`). O detector fake é sintético
  e rotulado como tal em toda saída; nada simulado é apresentado como
  detecção real.
- Sinalizador de possível omissão em 3 camadas (verde ExG/HSV, proxy de
  segmentação tipo MobileSAM, segundo modelo em desacordo). Rótulo exato
  obrigatório: "possível omissão — massa vegetal sem marcação", com área
  e posição. É proibido afirmar "árvore perdida": massa vegetal sem caixa
  pode ser arbusto, grama, mata de fundo ou árvore — quem decide é a
  revisão humana. O sinal vai para a FILA DE REVISÃO (JSONL local), nunca
  como instrução ao motorista; bip é opcional, do passageiro, via flag.
- Track que some sem sair do quadro vira evento separado
  "track perdido por oclusão" — não é omissão nem remoção.
- Curadoria acelerada: corrigir na hora é permitido, mas nada entra em
  treino sem aprovação humana + portões de `auditoria_bbox` (distribuição
  de bbox e anti-vazamento). Material held-out nunca entra, com ou sem
  aprovação.
- LGPD: frame é processado em memória; a fila de revisão guarda só
  metadados (área, posição, camada), nunca a imagem.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol

import numpy as np

from .auditoria_bbox import auditar_labels, auditar_vazamento_split
from .tracking import CaixaRastreada

ROTULO_POSSIVEL_OMISSAO = "possível omissão — massa vegetal sem marcação"
ROTULO_TRACK_PERDIDO = "track perdido por oclusão"
MODO_DIAGNOSTICO = "diagnostico_tethered"
LATENCIA_ALVO_S = (1.0, 3.0)  # alvo declarado; não é tempo real estrito
CLASSES_ARVORE = frozenset({"arvore", "106"})


def _eh_arvore(classe: str) -> bool:
    return classe in CLASSES_ARVORE or classe.startswith("arvore")


@dataclass(frozen=True)
class Caixa:
    """Caixa de detecção em coordenadas normalizadas 0-1 (x_min..y_max)."""

    classe: str
    confianca: float
    x_min: float
    y_min: float
    x_max: float
    y_max: float
    track_id: int | None = None

    @property
    def x_centro(self) -> float:
        return (self.x_min + self.x_max) / 2

    @property
    def y_centro(self) -> float:
        return (self.y_min + self.y_max) / 2

    @property
    def area_relativa(self) -> float:
        return max(0.0, self.x_max - self.x_min) * max(0.0, self.y_max - self.y_min)

    @property
    def lado(self) -> str:
        return "esquerda" if self.x_centro < 0.5 else "direita"

    def contem_ponto(self, x: float, y: float) -> bool:
        return self.x_min <= x <= self.x_max and self.y_min <= y <= self.y_max

    def iou(self, outra: Caixa) -> float:
        ix = max(0.0, min(self.x_max, outra.x_max) - max(self.x_min, outra.x_min))
        iy = max(0.0, min(self.y_max, outra.y_max) - max(self.y_min, outra.y_min))
        inter = ix * iy
        uniao = self.area_relativa + outra.area_relativa - inter
        return inter / uniao if uniao > 0 else 0.0


def contadores_por_lado(caixas: list[Caixa]) -> dict[str, int]:
    """Contador do HUD por lado do quadro (só árvores contam no HUD)."""
    arvores = [c for c in caixas if _eh_arvore(c.classe)]
    return {
        "esquerda": sum(1 for c in arvores if c.lado == "esquerda"),
        "direita": sum(1 for c in arvores if c.lado == "direita"),
        "total": len(arvores),
    }


# --- Detector plugável -------------------------------------------------------

class Detector(Protocol):
    """Interface do detector do backend local. `rotulo` vai em toda saída."""

    rotulo: str

    def detectar(self, frame_rgb: np.ndarray) -> list[Caixa]:
        """frame_rgb: uint8 HxWx3 em RGB. Devolve caixas normalizadas."""
        ...


@dataclass
class DetectorFakeSintetico:
    """Detector FAKE para teste do transporte/HUD. Não detecta nada.

    Devolve sempre as caixas configuradas, com rótulo explícito de
    sintético — serve para provar PWA -> backend -> HUD sem modelo, e
    jamais pode ser lido como detecção real.
    """

    caixas: list[Caixa] = field(default_factory=list)
    rotulo: str = "fake-sintetico (NAO e deteccao real)"

    def detectar(self, frame_rgb: np.ndarray) -> list[Caixa]:
        return list(self.caixas)


class DetectorUltralytics:
    """Adaptador do detector real (import tardio; pesos locais privados).

    `modelo` injetável para teste com stub rotulado. Sem modelo injetado,
    exige ultralytics instalado e caminho de pesos — ausência é erro
    declarado, nunca fallback silencioso para fake. Ultralytics espera
    array em BGR; a conversão RGB->BGR é feita aqui e declarada.
    """

    def __init__(self, pesos: Path | None = None, *, modelo=None,
                 limiar_confianca: float = 0.25) -> None:
        self.rotulo = f"ultralytics:{Path(pesos).name if pesos else 'modelo-injetado'}"
        self._limiar = limiar_confianca
        if modelo is not None:
            self._modelo = modelo
        else:
            if pesos is None or not Path(pesos).is_file():
                raise RuntimeError(
                    "pesos do detector não encontrados; informe --pesos com "
                    "arquivo local ou use --detector-fake-sintetico (rotulado)"
                )
            try:
                from ultralytics import YOLO
            except ImportError as exc:
                raise RuntimeError(
                    "ultralytics/torch ausentes neste ambiente; detector real "
                    "indisponível aqui (não substituído por fake)"
                ) from exc
            self._modelo = YOLO(str(pesos))

    def detectar(self, frame_rgb: np.ndarray) -> list[Caixa]:
        bgr = np.ascontiguousarray(frame_rgb[:, :, ::-1])
        resultado = self._modelo.predict(bgr, conf=self._limiar, verbose=False)[0]
        nomes = resultado.names
        saida: list[Caixa] = []
        for caixa in resultado.boxes:
            valores = caixa.xyxyn[0]
            if hasattr(valores, "tolist"):
                valores = valores.tolist()
            x0, y0, x1, y1 = (float(v) for v in valores)
            saida.append(Caixa(
                classe=str(nomes[int(caixa.cls[0])]),
                confianca=float(caixa.conf[0]),
                x_min=x0, y_min=y0, x_max=x1, y_max=y1,
            ))
        return saida


# --- Sinal de possível omissão + fila de revisão -----------------------------

@dataclass(frozen=True)
class SinalOmissao:
    """Um sinal de possível omissão. Destino: fila de revisão, não motorista."""

    camada: str  # verde_exg_hsv | mobilesam_proxy | segundo_modelo_desacordo
    area_relativa: float  # fração do quadro
    x_centro: float
    y_centro: float
    x_min: float
    y_min: float
    x_max: float
    y_max: float
    frame_id: str = ""
    detalhe: str = ""
    rotulo: str = ROTULO_POSSIVEL_OMISSAO
    destino: str = "fila_revisao"
    bip_passageiro: bool = False  # flag opcional; padrão desligado

    def para_dict(self) -> dict:
        return asdict(self)


class FilaRevisao:
    """Fila de revisão persistível local em JSONL (só metadados, sem imagem).

    Cada linha é um item com estado de curadoria. Append-only: correção é
    uma linha nova com o mesmo `id` e estado atualizado; a leitura vale a
    última linha de cada id (histórico preservado no arquivo).
    """

    def __init__(self, caminho: Path) -> None:
        self.caminho = Path(caminho)

    def registrar(self, item: dict) -> dict:
        item = dict(item)
        item.setdefault("registrado_em", datetime.now(timezone.utc).isoformat())
        item.setdefault("estado_curadoria", "pendente")
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        with self.caminho.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")
        return item

    def registrar_sinal(self, sinal: SinalOmissao,
                        gps: dict | None = None) -> dict:
        item = sinal.para_dict()
        if gps:
            item["gps"] = gps
        item["id"] = f"{sinal.frame_id or 'sem-frame'}:{sinal.camada}:" \
                     f"{sinal.x_centro:.3f},{sinal.y_centro:.3f}"
        item["tipo"] = "possivel_omissao"
        return self.registrar(item)

    def itens(self) -> list[dict]:
        """Última versão de cada id, na ordem da primeira aparição."""
        if not self.caminho.is_file():
            return []
        ordem: list[str] = []
        ultimos: dict[str, dict] = {}
        for linha in self.caminho.read_text(encoding="utf-8").splitlines():
            if not linha.strip():
                continue
            item = json.loads(linha)
            chave = str(item.get("id", len(ordem)))
            if chave not in ultimos:
                ordem.append(chave)
            ultimos[chave] = item
        return [ultimos[c] for c in ordem]

    def atualizar_estado(self, item_id: str, estado: str, **extra) -> dict:
        """Curadoria: anexa nova versão do item com estado corrigido."""
        if estado not in ("pendente", "confirmado", "corrigido", "descartado"):
            raise ValueError(f"estado de curadoria inválido: {estado}")
        atuais = {str(i.get("id")): i for i in self.itens()}
        if item_id not in atuais:
            raise KeyError(f"item não está na fila de revisão: {item_id}")
        novo = dict(atuais[item_id])
        novo.update(extra)
        novo["estado_curadoria"] = estado
        return self.registrar(novo)


# --- Camada (i): massa verde ExG/HSV na faixa de calçada ---------------------

def mascara_verde_exg_hsv(frame_rgb: np.ndarray, *, limiar_exg: float = 0.08,
                          saturacao_min: float = 0.15,
                          matiz_graus: tuple[float, float] = (60.0, 170.0)
                          ) -> np.ndarray:
    """Máscara booleana de vegetação verde: ExG alto + matiz verde + saturação.

    ExG = 2G - R - B (canais normalizados 0-1). Matiz/saturação calculados
    de RGB sem OpenCV. Verde de semáforo/placa também pode passar — é por
    isso que o resultado é "possível omissão", não fato.
    """
    rgb = frame_rgb.astype(np.float64) / 255.0
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    exg = 2.0 * g - r - b
    maximo = rgb.max(axis=2)
    minimo = rgb.min(axis=2)
    delta = maximo - minimo
    saturacao = np.where(maximo > 0, delta / np.maximum(maximo, 1e-9), 0.0)
    # Matiz: só interessa onde G é o canal máximo (setor verde/amarelo/ciano).
    with np.errstate(divide="ignore", invalid="ignore"):
        matiz = np.where(
            delta > 0,
            60.0 * (2.0 + (b - r) / np.maximum(delta, 1e-9)),
            -1.0,
        )
    return (
        (exg > limiar_exg)
        & (g > r) & (g > b)
        & (saturacao >= saturacao_min)
        & (matiz >= matiz_graus[0]) & (matiz <= matiz_graus[1])
    )


def _componentes(mascara: np.ndarray) -> list[list[tuple[int, int]]]:
    """Componentes conexos 4-vizinhos (BFS sobre pixels verdadeiros)."""
    altura, largura = mascara.shape
    visitado = np.zeros_like(mascara)
    componentes: list[list[tuple[int, int]]] = []
    ys, xs = np.nonzero(mascara)
    for y0, x0 in zip(ys.tolist(), xs.tolist()):
        if visitado[y0, x0]:
            continue
        pilha = [(y0, x0)]
        visitado[y0, x0] = True
        pontos: list[tuple[int, int]] = []
        while pilha:
            y, x = pilha.pop()
            pontos.append((y, x))
            for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= ny < altura and 0 <= nx < largura \
                        and mascara[ny, nx] and not visitado[ny, nx]:
                    visitado[ny, nx] = True
                    pilha.append((ny, nx))
        componentes.append(pontos)
    return componentes


def sinais_verde(frame_rgb: np.ndarray, caixas: list[Caixa], *,
                 faixa: tuple[float, float, float, float] = (0.0, 0.05, 1.0, 0.95),
                 limiar_area_relativa: float = 0.02,
                 cobertura_maxima: float = 0.5,
                 passo_amostragem: int = 2,
                 frame_id: str = "",
                 bip_passageiro: bool = False) -> list[SinalOmissao]:
    """Camada (i): massa verde contínua na faixa sem caixa de árvore sobreposta.

    `faixa` = (x_min, y_min, x_max, y_max) normalizada da faixa de calçada
    para a montagem da câmera em uso — quem chama declara; o padrão cobre
    quase todo o quadro e deve ser estreitado na calibração da rota.
    Área é estimada por amostragem com passo (declarado); cobertura é a
    fração dos pixels verdes do componente dentro de alguma caixa de
    árvore. Sinaliza se área >= limiar E cobertura <= cobertura_maxima.
    """
    altura, largura = frame_rgb.shape[:2]
    mascara = mascara_verde_exg_hsv(frame_rgb)
    fx0, fy0, fx1, fy1 = faixa
    fora = np.ones_like(mascara)
    fora[int(fy0 * altura):int(fy1 * altura),
         int(fx0 * largura):int(fx1 * largura)] = False
    mascara = mascara & ~fora
    passo = max(1, passo_amostragem)
    amostrada = mascara[::passo, ::passo]
    caixas_arvore = [c for c in caixas if _eh_arvore(c.classe)]
    sinais: list[SinalOmissao] = []
    for pontos in _componentes(amostrada):
        area_rel = len(pontos) / amostrada.size
        if area_rel < limiar_area_relativa:
            continue
        cobertos = 0
        xs = [x * passo / largura for _, x in pontos]
        ys = [y * passo / altura for y, _ in pontos]
        for x, y in zip(xs, ys):
            if any(c.contem_ponto(x, y) for c in caixas_arvore):
                cobertos += 1
        cobertura = cobertos / len(pontos)
        if cobertura > cobertura_maxima:
            continue
        sinais.append(SinalOmissao(
            camada="verde_exg_hsv",
            area_relativa=round(area_rel, 4),
            x_centro=round(sum(xs) / len(xs), 4),
            y_centro=round(sum(ys) / len(ys), 4),
            x_min=round(min(xs), 4), y_min=round(min(ys), 4),
            x_max=round(max(xs), 4), y_max=round(max(ys), 4),
            frame_id=frame_id,
            detalhe=f"cobertura por caixa de arvore {cobertura:.0%}; "
                    f"amostragem passo {passo}",
            bip_passageiro=bip_passageiro,
        ))
    return sinais


# --- Camada (ii): proxy de segmentação grande/vertical (gancho MobileSAM) ----

@dataclass(frozen=True)
class MascaraProxy:
    """Máscara de um proxy de segmentação, resumida em bbox + área.

    Em produção viria do MobileSAM (`f1/mobile_sam.pt`, fora do repo);
    neste ambiente não há torch, então o modelo real NÃO roda aqui —
    a regra de decisão é testada com máscaras sintéticas rotuladas.
    """

    x_min: float
    y_min: float
    x_max: float
    y_max: float
    area_relativa: float
    origem: str = "mobilesam"

    @property
    def altura_relativa(self) -> float:
        return self.y_max - self.y_min

    @property
    def largura_relativa(self) -> float:
        return self.x_max - self.x_min


class SegmentadorProxy(Protocol):
    """Gancho do segmentador: frame -> máscaras candidatas."""

    rotulo: str

    def segmentar(self, frame_rgb: np.ndarray) -> list[MascaraProxy]:
        ...


class GanchoMobileSAM:
    """MobileSAM real: declarado indisponível sem torch — nunca finge saída."""

    rotulo = "mobilesam (indisponivel sem torch neste ambiente)"

    def __init__(self, pesos: Path | None = None) -> None:
        self.pesos = pesos

    def segmentar(self, frame_rgb: np.ndarray) -> list[MascaraProxy]:
        try:
            import torch  # noqa: F401
        except ImportError as exc:
            raise RuntimeError(
                "MobileSAM indisponível: torch ausente neste ambiente; "
                "pesos f1/mobile_sam.pt existem fora do repo, mas a camada "
                "(ii) só roda onde houver torch — regra testada com "
                "máscaras sintéticas rotuladas"
            ) from exc
        raise RuntimeError(
            "MobileSAM com torch presente mas integração não implementada "
            "nesta entrega; declarar antes de usar (não é saída real)"
        )


def sinais_proxy_segmentacao(mascaras: list[MascaraProxy], caixas: list[Caixa], *,
                             area_minima: float = 0.03,
                             altura_minima: float = 0.25,
                             razao_maxima_largura_altura: float = 1.2,
                             iou_maximo_com_caixa: float = 0.3,
                             frame_id: str = "",
                             bip_passageiro: bool = False) -> list[SinalOmissao]:
    """Camada (ii): proxy grande e vertical sem caixa de árvore sobreposta.

    Vertical = altura relevante e largura não muito maior que a altura
    (copa/tronco, não gramado horizontal). Sobreposição medida por IoU
    da bbox da máscara com caixas de árvore.
    """
    caixas_arvore = [c for c in caixas if _eh_arvore(c.classe)]
    sinais: list[SinalOmissao] = []
    for m in mascaras:
        if m.area_relativa < area_minima or m.altura_relativa < altura_minima:
            continue
        if m.largura_relativa > razao_maxima_largura_altura * m.altura_relativa:
            continue
        proxy = Caixa("proxy", 0.0, m.x_min, m.y_min, m.x_max, m.y_max)
        if any(proxy.iou(c) > iou_maximo_com_caixa for c in caixas_arvore):
            continue
        sinais.append(SinalOmissao(
            camada="mobilesam_proxy",
            area_relativa=round(m.area_relativa, 4),
            x_centro=round((m.x_min + m.x_max) / 2, 4),
            y_centro=round((m.y_min + m.y_max) / 2, 4),
            x_min=m.x_min, y_min=m.y_min, x_max=m.x_max, y_max=m.y_max,
            frame_id=frame_id,
            detalhe=f"proxy {m.origem} grande/vertical sem caixa sobreposta",
            bip_passageiro=bip_passageiro,
        ))
    return sinais


# --- Camada (iii): segundo modelo conf baixa / YOLOE em desacordo ------------

def sinais_segundo_modelo(caixas_primarias: list[Caixa],
                          caixas_secundarias: list[Caixa], *,
                          conf_minima: float = 0.10,
                          conf_aceite: float = 0.25,
                          iou_maximo_com_primaria: float = 0.3,
                          origem: str = "segundo_modelo",
                          frame_id: str = "",
                          bip_passageiro: bool = False) -> list[SinalOmissao]:
    """Camada (iii): secundário vê árvore (conf baixa) onde o primário não vê.

    Desacordo = caixa secundária de árvore com confiança em
    [conf_minima, conf_aceite) e sem caixa primária de árvore sobreposta
    (IoU). Confiança >= conf_aceite do secundário também é desacordo se o
    primário não tem caixa — entra com detalhe próprio, não some.
    """
    primarias = [c for c in caixas_primarias if _eh_arvore(c.classe)]
    sinais: list[SinalOmissao] = []
    for c in caixas_secundarias:
        if not _eh_arvore(c.classe) or c.confianca < conf_minima:
            continue
        if any(c.iou(p) > iou_maximo_com_primaria for p in primarias):
            continue
        faixa_conf = "conf baixa" if c.confianca < conf_aceite else "conf de aceite"
        sinais.append(SinalOmissao(
            camada="segundo_modelo_desacordo",
            area_relativa=round(c.area_relativa, 4),
            x_centro=round(c.x_centro, 4), y_centro=round(c.y_centro, 4),
            x_min=c.x_min, y_min=c.y_min, x_max=c.x_max, y_max=c.y_max,
            frame_id=frame_id,
            detalhe=f"{origem} {faixa_conf} {c.confianca:.2f} sem caixa primaria",
            bip_passageiro=bip_passageiro,
        ))
    return sinais


# --- G4: track perdido por oclusão (separado de omissão) ---------------------

@dataclass(frozen=True)
class EventoTrackPerdido:
    """Track sumiu sem sair do quadro. Não é omissão, não é remoção."""

    track_id: int
    classe: str
    ultimo_frame: int
    frame_evento: int
    x_centro: float
    y_centro: float
    rotulo: str = ROTULO_TRACK_PERDIDO
    destino: str = "fila_revisao"

    def para_dict(self) -> dict:
        return asdict(self)


@dataclass
class MonitorTracks:
    """Emite 'track perdido por oclusão' uma vez por track desaparecido.

    Regra: track ausente por >= `frames_ausencia` frames consecutivos e a
    última caixa estava inteira dentro do quadro (margem de borda) =>
    sumiu no meio do quadro (oclusão provável: caminhão, poste, copa).
    Última caixa encostando na borda = saiu do quadro, sem evento.
    Reaparecer antes do limiar cancela; depois do evento, o mesmo
    track_id não emite de novo.
    """

    frames_ausencia: int = 5
    margem_borda: float = 0.03
    _ultima: dict[int, CaixaRastreada] = field(default_factory=dict)
    _ausente_desde: dict[int, int] = field(default_factory=dict)
    _emitidos: set[int] = field(default_factory=set)

    def _inteira_no_quadro(self, c: CaixaRastreada) -> bool:
        m = self.margem_borda
        return (
            c.x_centro - c.largura / 2 > m
            and c.x_centro + c.largura / 2 < 1 - m
            and c.y_centro - c.altura / 2 > m
            and c.y_centro + c.altura / 2 < 1 - m
        )

    def atualizar(self, frame: int,
                  caixas: list[CaixaRastreada]) -> list[EventoTrackPerdido]:
        presentes = set()
        for c in caixas:
            presentes.add(c.track_id)
            self._ultima[c.track_id] = c
            self._ausente_desde.pop(c.track_id, None)
        eventos: list[EventoTrackPerdido] = []
        for track_id, ultima in list(self._ultima.items()):
            if track_id in presentes or track_id in self._emitidos:
                continue
            desde = self._ausente_desde.setdefault(track_id, frame)
            if frame - desde + 1 < self.frames_ausencia:
                continue
            self._emitidos.add(track_id)
            if self._inteira_no_quadro(ultima):
                eventos.append(EventoTrackPerdido(
                    track_id=track_id, classe=ultima.classe_id,
                    ultimo_frame=ultima.frame, frame_evento=frame,
                    x_centro=round(ultima.x_centro, 4),
                    y_centro=round(ultima.y_centro, 4),
                ))
        return eventos


# --- G5: curadoria acelerada com portões --------------------------------------

def avaliar_admissao_treino(*, estado_curadoria: str,
                            aprovado_por_humano: bool,
                            origem_held_out: bool,
                            labels_por_classe: dict[int, list[tuple]] | None = None,
                            data_yaml_texto: str | None = None,
                            hashes_train: set[str] | None = None,
                            hashes_val: set[str] | None = None) -> dict:
    """Nada entra em treino sem aprovação humana + portões de auditoria_bbox.

    Fluxo: ver a caixa no HUD/fila -> corrigir na hora (confirmado /
    corrigido / descartado) -> só então admissão, que exige TODOS:
    estado confirmado|corrigido, aprovação humana explícita, origem fora
    de held-out, auditoria de distribuição de bbox sem reprova e portão
    anti-vazamento sem motivos. Sem labels/data_yaml fornecidos, a
    admissão é recusada por falta de evidência — ausência não aprova.
    """
    motivos: list[str] = []
    if origem_held_out:
        motivos.append("origem held-out: nunca entra em treino")
    if estado_curadoria not in ("confirmado", "corrigido"):
        motivos.append(f"estado de curadoria nao admite treino: {estado_curadoria}")
    if not aprovado_por_humano:
        motivos.append("sem aprovacao humana explicita")
    if labels_por_classe is None:
        motivos.append("auditoria de bbox nao executada (labels ausentes)")
    else:
        for auditoria in auditar_labels(labels_por_classe):
            if auditoria.reprovada:
                motivos.append(
                    f"bbox classe {auditoria.classe} reprovada: "
                    + "; ".join(auditoria.motivos))
    if data_yaml_texto is None:
        motivos.append("portao anti-vazamento nao executado (data.yaml ausente)")
    else:
        motivos.extend(auditar_vazamento_split(
            data_yaml_texto, hashes_train=hashes_train, hashes_val=hashes_val))
    return {"admitido": not motivos, "motivos": motivos}


# --- Processador de frame (backend local) -------------------------------------

@dataclass
class ProcessadorDiagnostico:
    """Frame -> caixas + contadores + sinais das 3 camadas + tracks perdidos.

    Camadas (ii)/(iii) só rodam se houver segmentador/segundo detector
    plugados; ausência é declarada em `camadas_ativas`, nunca simulada.
    Sinais e eventos vão para a fila de revisão se ela for fornecida.
    """

    detector: Detector
    fila: FilaRevisao | None = None
    segmentador: SegmentadorProxy | None = None
    segundo_detector: Detector | None = None
    bip_passageiro: bool = False
    faixa_calcada: tuple[float, float, float, float] = (0.0, 0.05, 1.0, 0.95)
    monitor_tracks: MonitorTracks = field(default_factory=MonitorTracks)
    _frame_seq: int = 0

    def processar(self, frame_rgb: np.ndarray, *, frame_id: str = "",
                  gps: dict | None = None) -> dict:
        inicio = time.perf_counter()
        self._frame_seq += 1
        frame_id = frame_id or f"frame-{self._frame_seq}"
        caixas = self.detector.detectar(frame_rgb)
        sinais = sinais_verde(
            frame_rgb, caixas, faixa=self.faixa_calcada, frame_id=frame_id,
            bip_passageiro=self.bip_passageiro)
        camadas = ["verde_exg_hsv"]
        if self.segmentador is not None:
            camadas.append("mobilesam_proxy")
            sinais += sinais_proxy_segmentacao(
                self.segmentador.segmentar(frame_rgb), caixas,
                frame_id=frame_id, bip_passageiro=self.bip_passageiro)
        if self.segundo_detector is not None:
            camadas.append("segundo_modelo_desacordo")
            sinais += sinais_segundo_modelo(
                caixas, self.segundo_detector.detectar(frame_rgb),
                origem=self.segundo_detector.rotulo, frame_id=frame_id,
                bip_passageiro=self.bip_passageiro)
        rastreadas = [
            CaixaRastreada(
                track_id=c.track_id, classe_id=c.classe, confianca=c.confianca,
                x_centro=c.x_centro, y_centro=c.y_centro,
                largura=c.x_max - c.x_min, altura=c.y_max - c.y_min,
                frame=self._frame_seq)
            for c in caixas if c.track_id is not None
        ]
        eventos = self.monitor_tracks.atualizar(self._frame_seq, rastreadas)
        if self.fila is not None:
            for sinal in sinais:
                self.fila.registrar_sinal(sinal, gps=gps)
            for evento in eventos:
                self.fila.registrar({
                    **evento.para_dict(), "tipo": "track_perdido_oclusao",
                    "id": f"{frame_id}:track:{evento.track_id}",
                    **({"gps": gps} if gps else {}),
                })
        return {
            "modo": MODO_DIAGNOSTICO,
            "frame_id": frame_id,
            "detector": self.detector.rotulo,
            "camadas_ativas": camadas,
            "largura": int(frame_rgb.shape[1]),
            "altura": int(frame_rgb.shape[0]),
            "caixas": [asdict(c) | {"lado": c.lado} for c in caixas],
            "contadores": contadores_por_lado(caixas),
            "sinais_omissao": [s.para_dict() for s in sinais],
            "eventos_track_perdido": [e.para_dict() for e in eventos],
            "latencia_backend_ms": round((time.perf_counter() - inicio) * 1000, 1),
            "aviso": "diagnostico tethered, latencia alvo 1-3 s; nao e "
                     "producao edge nem contagem validada",
        }
