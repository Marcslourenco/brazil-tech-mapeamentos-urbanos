"""Filtro de duplicidade de detecções/eventos (reescrito na F1).

Origem: desenho do ``duplicate_filter.py`` antigo do Drive (proximidade
geográfica + janela temporal, separação únicos/duplicados com relatório),
arquivo corrompido por truncamento — nada dele foi importado ou executado.
Esta versão é limpa, sem dependências externas (sem pandas/geopy) e integra
com :mod:`brazil_tech_mapeamentos.dedup` em vez de duplicar a lógica dele:

- o geohash de ``dedup.geohash_encode`` serve de índice espacial (balde por
  célula + classe) para não comparar todos contra todos;
- a decisão final usa distância real (haversine) e janela temporal, porque
  célula de geohash sozinha funde vizinhos distintos e separa pontos a
  poucos metros em lados opostos da borda da célula;
- ``chave_evento`` expõe a chave canônica de ``dedup.chave_dedup``
  (geohash + classe + janela de dias) para persistência/relatórios.

Critérios de duplicidade (nesta ordem):

1. **Hash de conteúdo**: mesmo ``hash_conteudo`` não vazio e mesma classe =
   mesma detecção reprocessada (ex.: mesma imagem enviada duas vezes),
   independente de distância/tempo. O hash deve identificar a detecção
   (imagem + recorte/caixa), não só a imagem: uma foto pode conter várias
   detecções legítimas de classes distintas — por isso a classe também
   precisa coincidir.
2. **Proximidade espacial/temporal**: mesma classe, distância
   ``<= distancia_max_m`` e ``|Δtempo| <= janela_horas``.

O representante de cada grupo é a detecção mais antiga (ordenação
determinística por timestamp e id). Nada é descartado em silêncio: toda
duplicada volta em ``ResultadoFiltro.duplicados`` com o id do original, o
motivo, a distância e o Δtempo.

Parâmetros padrão: o config antigo usava 5 m / 24 h. Aqui o padrão é
10 m / 168 h (7 dias, alinhado à janela de ``dedup.janela_temporal``),
porque o dedup do MVP é **entre dias** de rota — o mesmo buraco visto
segunda 8h e terça 9h já estouraria 24 h — e 5 m é menor que o erro típico
de GPS de celular em veículo. São valores de partida, PENDENTE calibração
em rota real; ambos são parâmetros explícitos, não constantes escondidas.
"""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime, timezone

from brazil_tech_mapeamentos.dedup import chave_dedup, geohash_encode

# Precisão do balde espacial: geohash 6 ≈ célula de ~1,2 km × 0,6 km.
# Dentro do balde a comparação é exata (haversine), então a célula só
# precisa ser bem maior que distancia_max_m para nenhum par válido cair
# em baldes vizinhos. Acima do limite abaixo, cai para comparação total.
_PRECISAO_BALDE = 6
_DISTANCIA_MAX_PARA_BALDE_M = 500.0
_RAIO_TERRA_M = 6_371_008.8


@dataclass(frozen=True)
class Deteccao:
    """Uma detecção/evento georreferenciado candidato a deduplicação."""

    id: str
    classe_id: str
    latitude: float
    longitude: float
    timestamp: datetime
    confianca: float | None = None
    hash_conteudo: str | None = None

    def __post_init__(self) -> None:
        if not self.id:
            raise ValueError("id vazio")
        if not self.classe_id:
            raise ValueError("classe_id vazio")
        # Reaproveita a validação de intervalo do dedup (levanta ValueError).
        geohash_encode(self.latitude, self.longitude, precisao=1)
        if self.confianca is not None and not 0.0 <= self.confianca <= 1.0:
            raise ValueError(f"confianca fora de [0, 1]: {self.confianca}")
        if not isinstance(self.timestamp, datetime):
            raise TypeError(f"timestamp deve ser datetime: {self.timestamp!r}")
        # Normaliza para UTC consciente: naive é tratado como UTC, para
        # nunca misturar naive/aware na comparação temporal.
        if self.timestamp.tzinfo is None:
            object.__setattr__(
                self, "timestamp", self.timestamp.replace(tzinfo=timezone.utc)
            )
        else:
            object.__setattr__(
                self, "timestamp", self.timestamp.astimezone(timezone.utc)
            )


@dataclass(frozen=True)
class Duplicado:
    """Detecção marcada como duplicada, com o motivo e as medidas."""

    deteccao: Deteccao
    duplicado_de: str  # id da detecção original (representante do grupo)
    motivo: str  # "hash_conteudo" | "proximidade"
    distancia_m: float
    delta_tempo_s: float


@dataclass(frozen=True)
class ResultadoFiltro:
    """Únicos (representantes) e duplicados, sem perda silenciosa."""

    unicos: tuple[Deteccao, ...] = ()
    duplicados: tuple[Duplicado, ...] = ()

    @property
    def total(self) -> int:
        return len(self.unicos) + len(self.duplicados)

    def resumo(self) -> dict[str, int | float]:
        """Contagens para relatório (equivalente ao summary do código antigo)."""
        total = self.total
        return {
            "total": total,
            "unicos": len(self.unicos),
            "duplicados": len(self.duplicados),
            "percentual_duplicados": (
                round(100.0 * len(self.duplicados) / total, 2) if total else 0.0
            ),
        }


@dataclass(frozen=True)
class ConfigFiltro:
    """Parâmetros do filtro. Padrões documentados no topo do módulo."""

    distancia_max_m: float = 10.0
    janela_horas: float = 168.0  # 7 dias, alinhado a dedup.janela_temporal
    usar_hash_conteudo: bool = True

    def __post_init__(self) -> None:
        if self.distancia_max_m < 0:
            raise ValueError(f"distancia_max_m negativa: {self.distancia_max_m}")
        if self.janela_horas < 0:
            raise ValueError(f"janela_horas negativa: {self.janela_horas}")


def distancia_m(a: Deteccao, b: Deteccao) -> float:
    """Distância haversine entre duas detecções, em metros."""
    lat1, lon1 = math.radians(a.latitude), math.radians(a.longitude)
    lat2, lon2 = math.radians(b.latitude), math.radians(b.longitude)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * _RAIO_TERRA_M * math.asin(min(1.0, math.sqrt(h)))


def chave_evento(deteccao: Deteccao, precisao: int = 7, janela_dias: int = 7) -> str:
    """Chave canônica de dedup (geohash + classe + janela) via ``dedup``."""
    return chave_dedup(
        deteccao.latitude,
        deteccao.longitude,
        deteccao.classe_id,
        deteccao.timestamp.date(),
        precisao=precisao,
        janela_dias=janela_dias,
    )


@dataclass
class _Indice:
    """Índice de representantes: por hash e por balde espacial + classe."""

    config: ConfigFiltro
    por_hash: dict[tuple[str, str], Deteccao] = field(default_factory=dict)
    baldes: dict[tuple[str, str], list[Deteccao]] = field(default_factory=dict)
    todos: list[Deteccao] = field(default_factory=list)

    def _chave_balde(self, deteccao: Deteccao) -> tuple[str, str]:
        if self.config.distancia_max_m > _DISTANCIA_MAX_PARA_BALDE_M:
            # Limiar grande demais para o balde ser seguro: balde único
            # (comparação total, correta, mais lenta).
            return ("", deteccao.classe_id)
        celula = geohash_encode(
            deteccao.latitude, deteccao.longitude, precisao=_PRECISAO_BALDE
        )
        return (celula, deteccao.classe_id)

    def registrar(self, deteccao: Deteccao) -> None:
        self.todos.append(deteccao)
        self.baldes.setdefault(self._chave_balde(deteccao), []).append(deteccao)
        if self.config.usar_hash_conteudo and deteccao.hash_conteudo:
            self.por_hash.setdefault(
                (deteccao.hash_conteudo, deteccao.classe_id), deteccao
            )

    def buscar_duplicado(self, deteccao: Deteccao) -> Duplicado | None:
        """Devolve o Duplicado se `deteccao` repetir um representante."""
        if self.config.usar_hash_conteudo and deteccao.hash_conteudo:
            original = self.por_hash.get((deteccao.hash_conteudo, deteccao.classe_id))
            if original is not None:
                return Duplicado(
                    deteccao=deteccao,
                    duplicado_de=original.id,
                    motivo="hash_conteudo",
                    distancia_m=distancia_m(deteccao, original),
                    delta_tempo_s=abs(
                        (deteccao.timestamp - original.timestamp).total_seconds()
                    ),
                )

        janela_s = self.config.janela_horas * 3600.0
        melhor: Duplicado | None = None
        for original in self.baldes.get(self._chave_balde(deteccao), ()):
            delta_s = abs((deteccao.timestamp - original.timestamp).total_seconds())
            if delta_s > janela_s:
                continue
            dist = distancia_m(deteccao, original)
            if dist > self.config.distancia_max_m:
                continue
            if melhor is None or dist < melhor.distancia_m:
                melhor = Duplicado(
                    deteccao=deteccao,
                    duplicado_de=original.id,
                    motivo="proximidade",
                    distancia_m=dist,
                    delta_tempo_s=delta_s,
                )
        return melhor


def filtrar_duplicados(
    deteccoes: Iterable[Deteccao],
    config: ConfigFiltro | None = None,
) -> ResultadoFiltro:
    """Separa detecções únicas de duplicadas, de forma determinística.

    Ordena por (timestamp, id): o representante de cada grupo é a detecção
    mais antiga. Ids repetidos na entrada são erro (ValueError), porque o
    relatório de duplicados referencia ids.
    """
    cfg = config or ConfigFiltro()
    ordenadas = sorted(deteccoes, key=lambda d: (d.timestamp, d.id))

    ids_vistos: set[str] = set()
    for deteccao in ordenadas:
        if deteccao.id in ids_vistos:
            raise ValueError(f"id repetido na entrada: {deteccao.id!r}")
        ids_vistos.add(deteccao.id)

    indice = _Indice(config=cfg)
    unicos: list[Deteccao] = []
    duplicados: list[Duplicado] = []
    for deteccao in ordenadas:
        duplicado = indice.buscar_duplicado(deteccao)
        if duplicado is None:
            unicos.append(deteccao)
            indice.registrar(deteccao)
        else:
            duplicados.append(duplicado)
    return ResultadoFiltro(unicos=tuple(unicos), duplicados=tuple(duplicados))
