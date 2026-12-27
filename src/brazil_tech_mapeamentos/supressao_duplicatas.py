"""Supressão de duplicatas de detecção na mesma imagem (implementação própria).

Motivo (M6, 27/12/2026): o detector de árvore v3 (diagnóstico) devolve, na
mesma foto, duas caixas para a mesma árvore — uma caixa grande da copa e uma
caixa menor quase toda dentro dela (ou de outra caixa da mesma árvore). O NMS
por IoU do detector não pega esse caso: caixa pequena dentro de caixa grande
tem IoU baixo. Aqui a decisão usa duas medidas, mesma classe apenas:

- **contenção** = interseção / área da menor caixa. Pega a caixa menor
  embutida na maior, qualquer que seja a razão de tamanhos.
- **IoU** = interseção / união. Pega duplicata de tamanho parecido deslocada.

Limiares padrão (declarados, parametrizáveis):

- ``limiar_contencao=0.80`` — calibrado nas detecções v3 salvas das fotos do
  held-out Luiz Zanola (``f1/arvore_colapsada_v3/resultados/eval_depois_v3.csv``,
  uso só como teste/validação, nunca treino): as duplicatas conhecidas têm
  contenção 0,930–1,000 (mamoeiro nº 45: 0,998 e 1,000; palmeira nº 23 na
  caixa de conf 0,105: 0,930), enquanto caixas de árvores vizinhas distintas
  em grupo têm contenção ≤ 0,632 (nº 75 foto 2) e ≤ 0,202 (nº 40). 0,80 fica
  no meio do vão observado; é ponto de partida, PENDENTE calibração em mais
  ruas — não é constante escondida.
- ``limiar_iou=0.50`` — duplicata de tamanho parecido com IoU ≥ 0,50 é a
  mesma árvore nas fotos conhecidas (o par do mamoeiro tem IoU 0,500 e
  contenção 0,998); vizinhas de grupo ficaram ≤ 0,362.

Limite declarado: duplicata **disjunta** (segunda caixa em outra região da
foto, ex.: palmeira nº 23 ≥ 0,25: caixas sem sobreposição) não é suprimida
por geometria — pode ser fundo ou outra árvore; separar isso é problema de
classificação/fusão, não deste módulo.

A detecção mantida de cada grupo é a de maior confiança (desempate
determinístico pela ordem de entrada). Nada é descartado em silêncio: toda
suprimida volta com a mantida que a suprimiu, o motivo e as duas medidas.
Este módulo não altera pipeline de contagem/fusão existente; quem chama
decide onde aplicar.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

LIMIAR_CONTENCAO_PADRAO = 0.80
LIMIAR_IOU_PADRAO = 0.50


@dataclass(frozen=True)
class DeteccaoCaixa:
    """Uma detecção com caixa em coordenadas normalizadas (x_min..y_max)."""

    classe_id: int | str
    confianca: float
    x_min: float
    y_min: float
    x_max: float
    y_max: float

    def __post_init__(self) -> None:
        if not 0.0 <= self.confianca <= 1.0:
            raise ValueError(f"confianca fora de [0, 1]: {self.confianca}")
        if self.x_max <= self.x_min or self.y_max <= self.y_min:
            raise ValueError(
                "caixa degenerada: "
                f"({self.x_min}, {self.y_min}, {self.x_max}, {self.y_max})"
            )

    @classmethod
    def de_xywhn(
        cls, classe_id: int | str, confianca: float, xywhn: Iterable[float]
    ) -> DeteccaoCaixa:
        """Constrói a partir de (cx, cy, w, h) normalizado, formato YOLO."""
        cx, cy, w, h = (float(v) for v in xywhn)
        return cls(
            classe_id=classe_id,
            confianca=confianca,
            x_min=cx - w / 2,
            y_min=cy - h / 2,
            x_max=cx + w / 2,
            y_max=cy + h / 2,
        )

    @property
    def area(self) -> float:
        return (self.x_max - self.x_min) * (self.y_max - self.y_min)


@dataclass(frozen=True)
class Suprimida:
    """Detecção suprimida, com a mantida responsável e as medidas do par."""

    deteccao: DeteccaoCaixa
    indice_entrada: int
    mantida: DeteccaoCaixa
    indice_mantida: int
    motivo: str  # "contencao" | "iou" | "contencao+iou"
    contencao: float
    iou: float


@dataclass(frozen=True)
class ResultadoSupressao:
    """Mantidas (na ordem de entrada) e suprimidas, sem perda silenciosa."""

    mantidas: tuple[DeteccaoCaixa, ...] = ()
    suprimidas: tuple[Suprimida, ...] = ()


def _intersecao(a: DeteccaoCaixa, b: DeteccaoCaixa) -> float:
    largura = min(a.x_max, b.x_max) - max(a.x_min, b.x_min)
    altura = min(a.y_max, b.y_max) - max(a.y_min, b.y_min)
    if largura <= 0 or altura <= 0:
        return 0.0
    return largura * altura


def iou(a: DeteccaoCaixa, b: DeteccaoCaixa) -> float:
    """Interseção sobre união das duas caixas, em [0, 1]."""
    inter = _intersecao(a, b)
    uniao = a.area + b.area - inter
    return inter / uniao if uniao > 0 else 0.0


def contencao(a: DeteccaoCaixa, b: DeteccaoCaixa) -> float:
    """Interseção sobre a área da menor caixa, em [0, 1].

    1,0 = a menor caixa está inteira dentro da maior, mesmo que os tamanhos
    sejam muito diferentes (caso em que o IoU fica baixo).
    """
    menor = min(a.area, b.area)
    return _intersecao(a, b) / menor if menor > 0 else 0.0


def suprimir_duplicatas(
    deteccoes: Iterable[DeteccaoCaixa],
    limiar_contencao: float = LIMIAR_CONTENCAO_PADRAO,
    limiar_iou: float = LIMIAR_IOU_PADRAO,
) -> ResultadoSupressao:
    """Suprime duplicatas da mesma classe por contenção e/ou IoU.

    Processa em ordem decrescente de confiança (desempate pela ordem de
    entrada): uma detecção só é suprimida por outra já mantida, de mesma
    classe e confiança maior ou igual, com contenção >= ``limiar_contencao``
    ou IoU >= ``limiar_iou``. Classes diferentes nunca se suprimem.
    """
    for nome, limiar in (("limiar_contencao", limiar_contencao), ("limiar_iou", limiar_iou)):
        if not 0.0 < limiar <= 1.0:
            raise ValueError(f"{nome} fora de (0, 1]: {limiar}")

    lista = list(deteccoes)
    ordem = sorted(range(len(lista)), key=lambda i: (-lista[i].confianca, i))
    mantidas_idx: list[int] = []
    suprimidas: list[Suprimida] = []
    for i in ordem:
        candidata = lista[i]
        registro: Suprimida | None = None
        for j in mantidas_idx:
            mantida = lista[j]
            if mantida.classe_id != candidata.classe_id:
                continue
            cont = contencao(candidata, mantida)
            valor_iou = iou(candidata, mantida)
            por_contencao = cont >= limiar_contencao
            por_iou = valor_iou >= limiar_iou
            if por_contencao or por_iou:
                motivo = (
                    "contencao+iou" if por_contencao and por_iou
                    else "contencao" if por_contencao
                    else "iou"
                )
                registro = Suprimida(
                    deteccao=candidata,
                    indice_entrada=i,
                    mantida=mantida,
                    indice_mantida=j,
                    motivo=motivo,
                    contencao=cont,
                    iou=valor_iou,
                )
                break
        if registro is None:
            mantidas_idx.append(i)
        else:
            suprimidas.append(registro)

    mantidas = tuple(lista[i] for i in sorted(mantidas_idx))
    suprimidas_ordenadas = tuple(sorted(suprimidas, key=lambda s: s.indice_entrada))
    return ResultadoSupressao(mantidas=mantidas, suprimidas=suprimidas_ordenadas)
