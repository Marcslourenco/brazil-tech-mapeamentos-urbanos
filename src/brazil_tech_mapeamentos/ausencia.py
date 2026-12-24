"""Schema de ausencia por trecho/face (ordem Marcos 24/12/2026, item E).

Dois estados que NUNCA se confundem:

- ``ausencia_confirmada``: >= 2 passadas com BOA visibilidade sobre o
  trecho/face e nenhuma deteccao da classe. E observacao de ausencia
  ("vi bem, duas vezes, nao havia").
- ``ausencia_nao_observada``: todo o resto sem deteccao — 0 ou 1 passada,
  visibilidade parcial/ruim/nao avaliada, trecho fora do campo de visao.
  E ausencia de observacao, no espirito do nulo de rotas_cam.py
  (null != zero) e do ``nao_observado`` de schema_evento.py.

Regra dura: ausencia_nao_observada NUNCA entra como falso negativo (FN)
em metrica de detector nem como arvore removida. FN exige verdade de
campo naquela arvore/trecho; sem passada boa, nao ha denominador.
``conta_como_fn`` e sempre False neste schema — quem calcula metrica
usa ground truth proprio, nao este estado.

Distincao de escopo: ausencia_confirmada e sobre trecho/face e classe
(>= 2 passadas boas). NAO e o evento longitudinal
``arvore_removida_sem_replantio`` de schema_evento.py (arvore individual
antes presente, N=3 passadas com cobertura): ausencia confirmada num
trecho nao afirma que uma arvore especifica foi removida.

Auditoria estratificada (registrada, nao executada aqui): taxa de
deteccao/ausencia deve ser auditada separada por estrato de contexto —
``aberto`` (arvore isolada, copa separada) x ``grupo_denso`` (copas
sobrepostas/agrupadas, espacamento < 1 m dentro do grupo). Premissa
24/12: espacamento e AGRUPADO; nunca usar espacamento medio como
parametro nem misturar os estratos numa taxa unica (o grupo denso
concentra FN por oclusao/fusao de copas e a media esconde isso).
Distribuicao empirica de espacamento por trecho: PENDENTE do
coletor/campo; nao estimada neste modulo.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

ESTADOS_AUSENCIA = frozenset(
    {"presente", "ausencia_confirmada", "ausencia_nao_observada"})
VISIBILIDADES = frozenset({"boa", "parcial", "ruim", "nao_avaliada"})
ESTRATOS_AUDITORIA = frozenset({"aberto", "grupo_denso", "pendente"})
MIN_PASSADAS_BOA_VISIBILIDADE = 2


def classificar_ausencia(
        *, deteccoes: int,
        passadas_boa_visibilidade_sem_deteccao: int,
        min_passadas: int = MIN_PASSADAS_BOA_VISIBILIDADE) -> str:
    """Deriva o estado; confirmada so com >= min_passadas boas e nada."""
    for nome, valor in (
            ("deteccoes", deteccoes),
            ("passadas_boa_visibilidade_sem_deteccao",
             passadas_boa_visibilidade_sem_deteccao),
            ("min_passadas", min_passadas)):
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError(f"{nome} deve ser inteiro")
    if deteccoes < 0 or passadas_boa_visibilidade_sem_deteccao < 0:
        raise ValueError("contagens nao podem ser negativas")
    if min_passadas < 2:
        raise ValueError(
            "ausencia_confirmada exige min_passadas >= 2 (uma passada "
            "boa sem deteccao e ausencia_nao_observada, nunca FN)")
    if deteccoes > 0:
        return "presente"
    if passadas_boa_visibilidade_sem_deteccao >= min_passadas:
        return "ausencia_confirmada"
    return "ausencia_nao_observada"


@dataclass
class ObservacaoAusencia:
    """Estado de ausencia de uma classe num trecho/face, com cobertura."""

    id_trecho: str  # id_face ou trecho declarado (lado x faixa de s etc.)
    classe_id: str
    deteccoes: int = 0
    # Passadas que cobriram o trecho com visibilidade BOA e nada viram.
    # Passada parcial/ruim/nao avaliada NAO soma aqui (vai em
    # passadas_total, para auditoria, sem confirmar ausencia).
    passadas_boa_visibilidade_sem_deteccao: int = 0
    passadas_total: int = 0
    visibilidade_ultima_passada: str = "nao_avaliada"  # VISIBILIDADES
    ultima_passada: str | None = None  # ISO 8601; None = nunca passou
    # Estrato p/ auditoria aberta x grupo denso; "pendente" = nao
    # classificado (nunca presumir "aberto").
    estrato_auditoria: str = "pendente"
    # Estado declarado por quem grava; validar() confere contra a regra.
    # None = derivar em estado().
    estado_declarado: str | None = None

    def estado(self) -> str:
        return classificar_ausencia(
            deteccoes=self.deteccoes,
            passadas_boa_visibilidade_sem_deteccao=(
                self.passadas_boa_visibilidade_sem_deteccao))

    @property
    def conta_como_fn(self) -> bool:
        """Sempre False: FN exige GT de campo, nao estado de ausencia."""
        return False

    def validar(self) -> None:
        if not self.id_trecho or not self.classe_id:
            raise ValueError("id_trecho e classe_id sao obrigatorios")
        if self.visibilidade_ultima_passada not in VISIBILIDADES:
            raise ValueError(
                f"visibilidade desconhecida: "
                f"{self.visibilidade_ultima_passada!r}")
        if self.estrato_auditoria not in ESTRATOS_AUDITORIA:
            raise ValueError(
                f"estrato_auditoria desconhecido: "
                f"{self.estrato_auditoria!r} (aberto|grupo_denso|pendente)")
        if (isinstance(self.passadas_total, bool)
                or not isinstance(self.passadas_total, int)
                or self.passadas_total < 0):
            raise ValueError("passadas_total deve ser inteiro >= 0")
        if (self.passadas_boa_visibilidade_sem_deteccao
                > self.passadas_total):
            raise ValueError(
                "passadas boas sem deteccao nao podem exceder "
                "passadas_total")
        derivado = self.estado()  # valida contagens inteiras/>= 0
        if self.estado_declarado is not None:
            if self.estado_declarado not in ESTADOS_AUSENCIA:
                raise ValueError(
                    f"estado desconhecido: {self.estado_declarado!r}")
            if self.estado_declarado != derivado:
                raise ValueError(
                    f"estado_declarado {self.estado_declarado!r} != "
                    f"derivado {derivado!r}: ausencia_confirmada exige "
                    f">={MIN_PASSADAS_BOA_VISIBILIDADE} passadas com boa "
                    "visibilidade e nenhuma deteccao; o resto e "
                    "ausencia_nao_observada (nunca FN)")
        if self.ultima_passada is not None and self.passadas_total == 0:
            raise ValueError(
                "ultima_passada sem nenhuma passada e contradicao")

    def propriedades(self) -> dict:
        self.validar()
        props = asdict(self)
        props["estado_ausencia"] = self.estado()
        props["conta_como_fn"] = self.conta_como_fn
        return props


def resumo_auditoria_estratificada(
        observacoes: list[ObservacaoAusencia]) -> dict:
    """Contagem por estrato x estado, sem taxa unica misturada.

    Nao calcula recall/FN (sem GT de campo aqui): so expoe onde a
    ausencia esta confirmada vs nao observada em cada estrato, para a
    auditoria de campo amostrar aberto e grupo_denso separadamente.
    """
    resumo = {e: {s: 0 for s in sorted(ESTADOS_AUSENCIA)}
              for e in sorted(ESTRATOS_AUDITORIA)}
    for obs in observacoes:
        obs.validar()
        resumo[obs.estrato_auditoria][obs.estado()] += 1
    return {
        "por_estrato": resumo,
        "regra": ("nunca misturar aberto x grupo_denso numa taxa unica; "
                  "ausencia_nao_observada nunca e FN; distribuicao de "
                  "espacamento PENDENTE do coletor"),
    }
