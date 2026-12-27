"""Histórico de ocorrências x estado atual (requisito Marcos, 27/12/2026).

Duas visões que NÃO se confundem:

- ESTADO ATUAL (``estado_atual``): o que existe agora — ocorrências
  ainda não resolvidas, cada uma com a idade do dado (tempo desde a
  observação). Resolvida sai daqui.
- HISTÓRICO DE OCORRÊNCIAS (``historico_agregado``,
  ``detectar_hotspots``): quantas vezes, onde, por dia/semana/mês/ano.
  Evento resolvido NUNCA é apagado: resolver muda o estado da
  ocorrência no histórico, não a remove. "Hoje não há" nunca descarta
  o que houve — é o histórico que sustenta recorrência/hotspot.

Contagem de focos é contagem de INSTÂNCIAS, não presença: uma
ocorrência carrega ``instancias`` (>= 1) e toda agregação soma
instâncias separadamente do número de ocorrências (2 focos = 2).

Confirmação por tipo de classe:

- TRANSITÓRIAS (``CLASSES_TRANSITORIAS``): fenômeno que some sozinho
  (fogo/fumaça). Confirmam com 1 observação + revisão humana; exigir
  N passadas apagaria o evento antes da confirmação. No catálogo
  vigente (taxonomy.yaml v8, 24/12/2026) a única classe ativa
  transitória é ``fumaca_incendio`` (309). Reservadas de natureza
  possivelmente transitória (``alagamento`` 901, ``animal_em_via``
  903) NÃO entram na lista enquanto reservadas: se/quando forem
  ativadas, a classificação é decisão de Marcos — até lá valem como
  persistentes pelo padrão declarado abaixo.
- PERSISTENTES: todas as demais (árvore, poste, buraco, lixo...).
  Classe fora da lista de transitórias = persistente por padrão,
  declarado. Confirmam com N passadas/observações (default N=3,
  mesmo default já usado no projeto para ausência/remoção —
  ``MIN_PASSADAS_CONFIRMAR_REMOCAO``/drenagem; aqui é CONFIG/HIPÓTESE
  operacional, parametrizável, não norma).

Resolução (``resolved_by``): quem/o que encerrou a ocorrência —
``extincao_natural`` (fogo que apaga sozinho NÃO é "corrigido pela
prefeitura"), ``intervencao`` ou ``desconhecido``. Campo obrigatório
ao resolver, com default ``desconhecido`` declarado: sem evidência de
intervenção, nunca atribuir a resolução a ninguém.

Severidade: o catálogo NÃO tem escala geral de severidade (tem
``alerta`` critico/normal/nenhum, que é outra coisa, e a escala
específica copa-fio de ``copa_fio.py``, válida só para clearance).
Adota-se aqui a estrutura ordinal declarada
``baixa < media < alta < critica`` (CONFIG/HIPÓTESE), com
``severidade=None`` = PENDENTE/não avaliada — nunca presumir "baixa".
Os limiares quantitativos que mapeiam uma medição (área, altura,
contagem...) para cada grau são PENDENTES de decisão de Marcos
(``LIMIARES_SEVERIDADE = None``): a estrutura está pronta, nenhum
limiar é inventado como fato.

Hotspot: mesmo local (classe x unidade espacial) com N ocorrências
em janela de T dias. Defaults N=3, T=30 dias são HIPÓTESE/config
declarada (``ConfigHotspot``), não norma; calibrar com a operação
real é decisão de Marcos. Ocorrências resolvidas contam para
recorrência — hotspot é sobre o histórico, não sobre hoje.

Unidade espacial: face (``id_face``), trecho (``id_trecho``) e/ou
setor (``id_setor``); ao menos uma é obrigatória. Agregar por uma
unidade que a ocorrência não tem NÃO a descarta: ela cai no balde
``PENDENTE`` daquela unidade. Para hotspot é o contrário: sem a
unidade escolhida não há "mesmo local" demonstrável, então a
ocorrência fica fora daquele cálculo (nunca agrupar desconhecidos
como se fossem o mesmo lugar).

Instantes exigem fuso horário explícito (datetime com tzinfo ou ISO
8601 com offset): datetime sem fuso vira UTC em silêncio e desloca o
registro em 3 h — aqui é rejeitado, não corrigido por presunção.

Funções puras sobre tuplas imutáveis: registrar/resolver devolvem um
novo histórico; o anterior não é mutado e nenhuma função remove
ocorrência. Dedup de detecção continua sendo camada anterior
(``dedup.py``/``backend.py``); aqui, ``id_ocorrencia`` duplicado é
erro, não fusão silenciosa.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta

# --- Classes transitórias x persistentes -------------------------------
# taxonomy.yaml v8 (24/12/2026): fumaca_incendio (309) e a unica classe
# ativa cujo fenomeno desaparece sozinho. Ver docstring p/ reservadas.
CLASSES_TRANSITORIAS = frozenset({"fumaca_incendio"})
TIPO_TRANSITORIA = "transitoria"
TIPO_PERSISTENTE = "persistente"

# --- Resolução ----------------------------------------------------------
RESOLVED_BY_VALIDOS = frozenset(
    {"extincao_natural", "intervencao", "desconhecido"})
RESOLVED_BY_DEFAULT = "desconhecido"  # declarado: sem evidencia, nao atribuir

# --- Severidade ordinal (estrutura pronta, limiares PENDENTES) ----------
ESCALA_SEVERIDADE = ("baixa", "media", "alta", "critica")
_ORDEM_SEVERIDADE = {s: i for i, s in enumerate(ESCALA_SEVERIDADE)}
# PENDENTE de decisao de Marcos: nenhum limiar quantitativo adotado.
LIMIARES_SEVERIDADE = None
LIMIARES_SEVERIDADE_STATUS = (
    "PENDENTE — escala ordinal baixa/media/alta/critica e CONFIG/"
    "HIPOTESE; limiares quantitativos por classe aguardam decisao "
    "de Marcos, nenhum valor inventado")

GRANULARIDADES = frozenset({"dia", "semana", "mes", "ano"})
UNIDADES_ESPACIAIS = ("face", "trecho", "setor")
_CAMPO_UNIDADE = {"face": "id_face", "trecho": "id_trecho",
                  "setor": "id_setor"}
UNIDADE_PENDENTE = "PENDENTE"


@dataclass(frozen=True)
class ConfigConfirmacao:
    """Regra de confirmação por tipo de classe (CONFIG/HIPÓTESE).

    Transitória: 1 observação + revisão humana (requisito 27/12).
    Persistente: N passadas (default 3, mesmo default do projeto para
    ausência/remoção; parametrizável, não norma). Revisão humana para
    persistente não é exigida por padrão — ligar é config.
    """

    min_observacoes_transitoria: int = 1
    exige_revisao_humana_transitoria: bool = True
    min_passadas_persistente: int = 3
    exige_revisao_humana_persistente: bool = False
    classes_transitorias: frozenset = CLASSES_TRANSITORIAS

    def validar(self) -> None:
        for nome in ("min_observacoes_transitoria",
                     "min_passadas_persistente"):
            valor = getattr(self, nome)
            if isinstance(valor, bool) or not isinstance(valor, int) \
                    or valor < 1:
                raise ValueError(f"{nome} deve ser inteiro >= 1")


@dataclass(frozen=True)
class ConfigHotspot:
    """Recorrência: N ocorrências em T dias no mesmo local.

    Defaults N=3 / T=30 dias são HIPÓTESE operacional declarada, não
    norma nem decisão de Marcos — PENDENTE de calibração/decisão.
    """

    n_minimo: int = 3
    janela_dias: int = 30

    def validar(self) -> None:
        for nome in ("n_minimo", "janela_dias"):
            valor = getattr(self, nome)
            if isinstance(valor, bool) or not isinstance(valor, int) \
                    or valor < 1:
                raise ValueError(f"{nome} deve ser inteiro >= 1")


# Defaults compartilhados (dataclasses frozen, imutaveis).
CONFIG_CONFIRMACAO_DEFAULT = ConfigConfirmacao()
CONFIG_HOTSPOT_DEFAULT = ConfigHotspot()


def tipo_classe(classe_id: str,
                classes_transitorias: frozenset = CLASSES_TRANSITORIAS
                ) -> str:
    """'transitoria' se na lista declarada; senão 'persistente'.

    Padrão declarado: classe fora da lista (inclusive desconhecida ou
    reservada ainda não classificada) é persistente.
    """
    return (TIPO_TRANSITORIA if classe_id in classes_transitorias
            else TIPO_PERSISTENTE)


@dataclass(frozen=True)
class ResultadoConfirmacao:
    confirmada: bool
    tipo_classe: str
    motivo: str
    faltam_observacoes: int
    exige_revisao_humana: bool


def avaliar_confirmacao(
        classe_id: str, *, observacoes: int,
        revisao_humana: bool = False,
        config: ConfigConfirmacao = CONFIG_CONFIRMACAO_DEFAULT
        ) -> ResultadoConfirmacao:
    """Aplica a regra por tipo de classe a uma contagem de observações."""
    config.validar()
    if isinstance(observacoes, bool) or not isinstance(observacoes, int) \
            or observacoes < 0:
        raise ValueError("observacoes deve ser inteiro >= 0")
    tipo = tipo_classe(classe_id, config.classes_transitorias)
    if tipo == TIPO_TRANSITORIA:
        minimo = config.min_observacoes_transitoria
        exige_revisao = config.exige_revisao_humana_transitoria
    else:
        minimo = config.min_passadas_persistente
        exige_revisao = config.exige_revisao_humana_persistente
    faltam = max(0, minimo - observacoes)
    if faltam:
        return ResultadoConfirmacao(
            False, tipo,
            f"{tipo}: {observacoes}/{minimo} observacoes/passadas",
            faltam, exige_revisao)
    if exige_revisao and not revisao_humana:
        return ResultadoConfirmacao(
            False, tipo,
            f"{tipo}: observacoes suficientes, falta revisao humana",
            0, exige_revisao)
    return ResultadoConfirmacao(
        True, tipo,
        f"{tipo}: confirmada com {observacoes} observacao(oes)"
        + (" + revisao humana" if revisao_humana else ""),
        0, exige_revisao)


def _instante_com_fuso(valor, campo: str) -> datetime:
    """Normaliza datetime/ISO 8601 exigindo fuso explícito."""
    if isinstance(valor, str):
        try:
            valor = datetime.fromisoformat(valor)
        except ValueError:
            raise ValueError(
                f"{campo} nao e ISO 8601 valido: {valor!r}") from None
    if not isinstance(valor, datetime):
        raise ValueError(f"{campo} deve ser datetime ou ISO 8601")
    if valor.tzinfo is None or valor.utcoffset() is None:
        raise ValueError(
            f"{campo} sem fuso horario: declarar offset (ex.: -03:00); "
            "sem fuso o instante desloca em silencio")
    return valor


@dataclass(frozen=True)
class Ocorrencia:
    """Uma ocorrência no histórico (imutável; resolver gera nova versão).

    ``instancias`` é a contagem de focos/instâncias desta ocorrência
    (2 focos de incêndio = 2, nunca presença=1). ``severidade=None``
    é PENDENTE/não avaliada. ``resolved_by`` só existe resolvida; ao
    resolver sem informar, vale o default declarado ``desconhecido``.
    """

    id_ocorrencia: str
    classe_id: str
    instante: datetime  # observacao; com fuso (ISO 8601 aceito)
    id_face: str | None = None
    id_trecho: str | None = None
    id_setor: str | None = None
    instancias: int = 1
    severidade: str | None = None  # ESCALA_SEVERIDADE; None = PENDENTE
    observacoes: int = 1  # passadas/observacoes que sustentam
    revisao_humana: bool = False
    revisor: str | None = None
    lat: float | None = None
    lon: float | None = None
    resolvida_em: datetime | None = None
    resolved_by: str | None = None  # RESOLVED_BY_VALIDOS se resolvida

    def __post_init__(self) -> None:
        if not self.id_ocorrencia or not self.classe_id:
            raise ValueError("id_ocorrencia e classe_id sao obrigatorios")
        object.__setattr__(
            self, "instante", _instante_com_fuso(self.instante, "instante"))
        if not (self.id_face or self.id_trecho or self.id_setor):
            raise ValueError(
                "unidade espacial obrigatoria: ao menos uma de "
                "id_face/id_trecho/id_setor")
        if isinstance(self.instancias, bool) \
                or not isinstance(self.instancias, int) \
                or self.instancias < 1:
            raise ValueError(
                "instancias deve ser inteiro >= 1 (contagem de focos, "
                "nao presenca)")
        if isinstance(self.observacoes, bool) \
                or not isinstance(self.observacoes, int) \
                or self.observacoes < 1:
            raise ValueError("observacoes deve ser inteiro >= 1")
        if self.severidade is not None \
                and self.severidade not in ESCALA_SEVERIDADE:
            raise ValueError(
                f"severidade desconhecida: {self.severidade!r}; escala "
                f"ordinal {ESCALA_SEVERIDADE} ou None (PENDENTE)")
        if self.revisao_humana and not self.revisor:
            raise ValueError("revisao_humana exige revisor nomeado")
        if (self.lat is None) != (self.lon is None):
            raise ValueError("lat/lon: informar os dois ou nenhum")
        if self.lat is not None and not (
                -90 <= self.lat <= 90 and -180 <= self.lon <= 180):
            raise ValueError(f"coordenadas invalidas: {self.lat}, {self.lon}")
        if self.resolved_by is not None \
                and self.resolved_by not in RESOLVED_BY_VALIDOS:
            raise ValueError(
                f"resolved_by invalido: {self.resolved_by!r}; validos: "
                f"{sorted(RESOLVED_BY_VALIDOS)}")
        if self.resolvida_em is None:
            if self.resolved_by is not None:
                raise ValueError(
                    "resolved_by sem resolvida_em: ocorrencia ativa nao "
                    "tem resolved_by")
        else:
            resolvida_em = _instante_com_fuso(
                self.resolvida_em, "resolvida_em")
            object.__setattr__(self, "resolvida_em", resolvida_em)
            if resolvida_em < self.instante:
                raise ValueError("resolvida_em anterior ao instante")
            if self.resolved_by is None:
                # Obrigatorio ao resolver; default declarado.
                object.__setattr__(
                    self, "resolved_by", RESOLVED_BY_DEFAULT)

    @property
    def resolvida(self) -> bool:
        return self.resolvida_em is not None

    @property
    def ativa(self) -> bool:
        return not self.resolvida

    @property
    def tipo(self) -> str:
        return tipo_classe(self.classe_id)

    def unidade(self, unidade: str) -> str | None:
        if unidade not in _CAMPO_UNIDADE:
            raise ValueError(
                f"unidade desconhecida: {unidade!r}; "
                f"use {UNIDADES_ESPACIAIS}")
        return getattr(self, _CAMPO_UNIDADE[unidade])

    def confirmacao(
            self, config: ConfigConfirmacao = CONFIG_CONFIRMACAO_DEFAULT
            ) -> ResultadoConfirmacao:
        return avaliar_confirmacao(
            self.classe_id, observacoes=self.observacoes,
            revisao_humana=self.revisao_humana, config=config)

    def confirmada(
            self, config: ConfigConfirmacao = CONFIG_CONFIRMACAO_DEFAULT) -> bool:
        return self.confirmacao(config).confirmada


# --- Registrar / resolver (nunca apagar) --------------------------------

def registrar_ocorrencia(
        historico: Sequence[Ocorrencia], nova: Ocorrencia
        ) -> tuple[Ocorrencia, ...]:
    """Acrescenta ao histórico; devolve novo histórico (puro).

    ``id_ocorrencia`` duplicado é erro (dedup é camada anterior), nunca
    fusão/substituição silenciosa de um registro já histórico.
    """
    if any(o.id_ocorrencia == nova.id_ocorrencia for o in historico):
        raise ValueError(
            f"id_ocorrencia duplicado no historico: "
            f"{nova.id_ocorrencia!r}")
    return (*historico, nova)


def _substituir(historico: Sequence[Ocorrencia], nova_versao: Ocorrencia
                ) -> tuple[Ocorrencia, ...]:
    return tuple(
        nova_versao if o.id_ocorrencia == nova_versao.id_ocorrencia else o
        for o in historico)


def _buscar(historico: Sequence[Ocorrencia], id_ocorrencia: str
            ) -> Ocorrencia:
    for ocorrencia in historico:
        if ocorrencia.id_ocorrencia == id_ocorrencia:
            return ocorrencia
    raise KeyError(f"ocorrencia nao encontrada: {id_ocorrencia!r}")


def resolver_ocorrencia(
        historico: Sequence[Ocorrencia], id_ocorrencia: str, *,
        resolvida_em, resolved_by: str = RESOLVED_BY_DEFAULT
        ) -> tuple[Ocorrencia, ...]:
    """Marca resolvida SEM apagar: mesmo tamanho, mesma posição, mesmo id.

    ``resolved_by`` inválido é rejeitado; omitido vale o default
    declarado ``desconhecido`` (nunca presumir intervenção). Resolver
    de novo uma já resolvida é erro — o registro histórico da primeira
    resolução não é reescrito.
    """
    atual = _buscar(historico, id_ocorrencia)
    if atual.resolvida:
        raise ValueError(
            f"ocorrencia ja resolvida em "
            f"{atual.resolvida_em.isoformat()} "
            f"(resolved_by={atual.resolved_by}); historico nao se reescreve")
    resolvida = replace(
        atual, resolvida_em=resolvida_em, resolved_by=resolved_by)
    return _substituir(historico, resolvida)


def registrar_observacao(
        historico: Sequence[Ocorrencia], id_ocorrencia: str, *,
        revisao_humana: bool = False, revisor: str | None = None
        ) -> tuple[Ocorrencia, ...]:
    """Soma uma passada/observação de confirmação (puro, sem apagar)."""
    atual = _buscar(historico, id_ocorrencia)
    if atual.resolvida:
        raise ValueError(
            "ocorrencia resolvida nao recebe observacao de confirmacao; "
            "reincidencia e ocorrencia nova no historico")
    nova = replace(
        atual, observacoes=atual.observacoes + 1,
        revisao_humana=atual.revisao_humana or revisao_humana,
        revisor=revisor or atual.revisor)
    return _substituir(historico, nova)


# --- Visão 1: estado atual com idade do dado ----------------------------

def estado_atual(
        historico: Sequence[Ocorrencia], referencia,
        config: ConfigConfirmacao = CONFIG_CONFIRMACAO_DEFAULT
        ) -> list[dict]:
    """O que existe agora: só ativas, com idade do dado.

    Resolvida sai desta visão (e permanece no histórico). Candidata
    ainda não confirmada aparece com ``confirmada=False`` — não é
    escondida nem promovida. ``referencia`` com fuso, >= instante.
    """
    referencia = _instante_com_fuso(referencia, "referencia")
    linhas = []
    for ocorrencia in historico:
        if ocorrencia.resolvida:
            continue
        idade = referencia - ocorrencia.instante
        if idade < timedelta(0):
            raise ValueError(
                f"referencia anterior ao instante de "
                f"{ocorrencia.id_ocorrencia!r} (dado futuro)")
        resultado = ocorrencia.confirmacao(config)
        linhas.append({
            "id_ocorrencia": ocorrencia.id_ocorrencia,
            "classe_id": ocorrencia.classe_id,
            "tipo_classe": resultado.tipo_classe,
            "instante": ocorrencia.instante.isoformat(),
            "idade_horas": idade.total_seconds() / 3600,
            "idade_dias": idade.total_seconds() / 86400,
            "id_face": ocorrencia.id_face,
            "id_trecho": ocorrencia.id_trecho,
            "id_setor": ocorrencia.id_setor,
            "instancias": ocorrencia.instancias,
            "severidade": ocorrencia.severidade or UNIDADE_PENDENTE,
            "confirmada": resultado.confirmada,
            "motivo_confirmacao": resultado.motivo,
        })
    linhas.sort(key=lambda linha: linha["instante"])
    return linhas


# --- Visão 2: histórico agregado classe x período x unidade -------------

def _periodo(instante: datetime, granularidade: str) -> tuple[str, date]:
    dia = instante.date()
    if granularidade == "dia":
        return dia.isoformat(), dia
    if granularidade == "semana":
        iso = dia.isocalendar()  # semana ISO, segunda a domingo
        segunda = dia - timedelta(days=dia.weekday())
        return f"{iso.year}-W{iso.week:02d}", segunda
    if granularidade == "mes":
        return f"{dia.year:04d}-{dia.month:02d}", dia.replace(day=1)
    return f"{dia.year:04d}", date(dia.year, 1, 1)  # ano


def severidade_maxima(ocorrencias: Sequence[Ocorrencia]) -> str | None:
    """Maior grau ordinal presente; None se nenhuma foi avaliada."""
    graus = [_ORDEM_SEVERIDADE[o.severidade] for o in ocorrencias
             if o.severidade is not None]
    return ESCALA_SEVERIDADE[max(graus)] if graus else None


def historico_agregado(
        historico: Sequence[Ocorrencia], *,
        granularidade: str = "dia", unidade: str = "face",
        classe_id: str | None = None) -> list[dict]:
    """Agrega TODO o histórico (ativas + resolvidas) por classe,
    período (dia/semana ISO/mês/ano) e unidade espacial.

    ``ocorrencias`` conta eventos; ``instancias`` soma focos — são
    números diferentes e os dois são reportados. Sem a unidade
    escolhida, a ocorrência cai em ``PENDENTE``, nunca some.
    """
    if granularidade not in GRANULARIDADES:
        raise ValueError(
            f"granularidade desconhecida: {granularidade!r}; "
            f"use {sorted(GRANULARIDADES)}")
    if unidade not in _CAMPO_UNIDADE:
        raise ValueError(
            f"unidade desconhecida: {unidade!r}; use {UNIDADES_ESPACIAIS}")
    grupos: dict[tuple, list[Ocorrencia]] = defaultdict(list)
    inicios: dict[tuple, date] = {}
    for ocorrencia in historico:
        if classe_id is not None and ocorrencia.classe_id != classe_id:
            continue
        periodo, inicio = _periodo(ocorrencia.instante, granularidade)
        chave = (ocorrencia.classe_id, periodo,
                 ocorrencia.unidade(unidade) or UNIDADE_PENDENTE)
        grupos[chave].append(ocorrencia)
        inicios[chave] = inicio
    linhas = []
    for (classe, periodo, unidade_id), ocorrencias in grupos.items():
        resolvidas = [o for o in ocorrencias if o.resolvida]
        linhas.append({
            "classe_id": classe,
            "granularidade": granularidade,
            "periodo": periodo,
            "inicio_periodo": inicios[(classe, periodo, unidade_id)]
            .isoformat(),
            "unidade_tipo": unidade,
            "unidade_id": unidade_id,
            "ocorrencias": len(ocorrencias),
            "instancias": sum(o.instancias for o in ocorrencias),
            "ativas": len(ocorrencias) - len(resolvidas),
            "resolvidas": len(resolvidas),
            "por_resolved_by": dict(sorted(Counter(
                o.resolved_by for o in resolvidas).items())),
            "severidade_maxima": severidade_maxima(ocorrencias)
            or UNIDADE_PENDENTE,
            "ocorrencias_sem_severidade": sum(
                1 for o in ocorrencias if o.severidade is None),
        })
    linhas.sort(key=lambda linha: (linha["inicio_periodo"],
                                   linha["classe_id"],
                                   linha["unidade_id"]))
    return linhas


# --- Recorrência / hotspot ----------------------------------------------

def detectar_hotspots(
        historico: Sequence[Ocorrencia], *,
        unidade: str = "face",
        config: ConfigHotspot = CONFIG_HOTSPOT_DEFAULT,
        classe_id: str | None = None) -> list[dict]:
    """Mesmo local com >= N ocorrências em alguma janela de T dias.

    Janela deslizante inclusiva (diferença <= T dias entre primeira e
    última da janela). Resolvidas contam: recorrência é do histórico,
    "hoje não há" não apaga hotspot. Sem a unidade escolhida a
    ocorrência fica fora (desconhecidos não são o mesmo local).
    Defaults N/T: HIPÓTESE/config declarada em ``ConfigHotspot``.
    """
    config.validar()
    if unidade not in _CAMPO_UNIDADE:
        raise ValueError(
            f"unidade desconhecida: {unidade!r}; use {UNIDADES_ESPACIAIS}")
    janela = timedelta(days=config.janela_dias)
    grupos: dict[tuple, list[Ocorrencia]] = defaultdict(list)
    for ocorrencia in historico:
        if classe_id is not None and ocorrencia.classe_id != classe_id:
            continue
        unidade_id = ocorrencia.unidade(unidade)
        if unidade_id is None:
            continue
        grupos[(ocorrencia.classe_id, unidade_id)].append(ocorrencia)
    hotspots = []
    for (classe, unidade_id), ocorrencias in grupos.items():
        ordenadas = sorted(ocorrencias, key=lambda o: o.instante)
        melhor: list[Ocorrencia] = []
        for i, primeira in enumerate(ordenadas):
            na_janela = [o for o in ordenadas[i:]
                         if o.instante - primeira.instante <= janela]
            if len(na_janela) > len(melhor):
                melhor = na_janela
        if len(melhor) < config.n_minimo:
            continue
        hotspots.append({
            "classe_id": classe,
            "tipo_classe": tipo_classe(classe),
            "unidade_tipo": unidade,
            "unidade_id": unidade_id,
            "hotspot": True,
            "n_minimo": config.n_minimo,
            "janela_dias": config.janela_dias,
            "ocorrencias_na_janela": len(melhor),
            "instancias_na_janela": sum(o.instancias for o in melhor),
            "janela_inicio": melhor[0].instante.isoformat(),
            "janela_fim": melhor[-1].instante.isoformat(),
            "total_historico": len(ordenadas),
            "instancias_historico": sum(o.instancias for o in ordenadas),
            "resolvidas_historico": sum(
                1 for o in ordenadas if o.resolvida),
            "ultima_ocorrencia": ordenadas[-1].instante.isoformat(),
            "regra": ("N em T e HIPOTESE/config declarada, nao norma; "
                      "resolvidas contam para recorrencia"),
        })
    hotspots.sort(key=lambda h: (-h["ocorrencias_na_janela"],
                                 h["classe_id"], h["unidade_id"]))
    return hotspots


# --- Ponte com o schema existente (sem alterá-lo) ------------------------

def ocorrencia_de_registro(registro, *, instante, instancias: int = 1,
                           severidade: str | None = None,
                           id_trecho: str | None = None,
                           observacoes: int = 1,
                           revisao_humana: bool = False,
                           revisor: str | None = None) -> Ocorrencia:
    """Converte ``RegistroEvento`` (schema_evento) em ``Ocorrencia``.

    ``instante`` é explícito e obrigatório: ``ultima_passada`` do
    registro é cobertura/freshness, não o instante da ocorrência, e
    os dois não se confundem. ``face_quadra`` -> ``id_face``,
    ``setor_censitario`` -> ``id_setor``; trecho não existe no
    registro e entra como parâmetro declarado (ou fica PENDENTE).
    """
    return Ocorrencia(
        id_ocorrencia=registro.id_evento,
        classe_id=registro.classe_id,
        instante=instante,
        id_face=registro.face_quadra,
        id_trecho=id_trecho,
        id_setor=registro.setor_censitario,
        instancias=instancias,
        severidade=severidade,
        observacoes=observacoes,
        revisao_humana=revisao_humana,
        revisor=revisor,
        lat=registro.lat,
        lon=registro.lon,
    )
