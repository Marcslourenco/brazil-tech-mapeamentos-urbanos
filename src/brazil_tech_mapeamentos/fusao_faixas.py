"""ADENDO10 C3 — fusão entre passadas com faixas discretas do canteiro_central.

Problema: em avenida com canteiro_central, a mesma árvore pode ser vista na
ida (câmera à direita, canteiro_central à esquerda, longe) e na volta (canteiro_central à
direita, perto), e a posição transversal estimada por homografia/GPS tem erro
da ordem da largura do canteiro_central (medido 21/12/2026: ~3–5 m na Av. Dudu
Ferraz; ver docs/adendo10_c1_c7_canteiro_rota_udp01.md). Coordenada contínua
funde/separa errado. A faixa discreta troca precisão falsa por incerteza
declarada:

- faixa ∈ {beirada_a, centro, beirada_b}: terço transversal do canteiro_central,
  com beirada_a/beirada_b nomeadas pela pista adjacente (sentido da via, não
  pelo lado da câmera — a mesma beirada muda de lado entre ida e volta);
- candidato a mesmo objeto entre passadas: mesma faixa (compatível) ou faixas
  adjacentes (beirada↔centro, incerto); beirada_a↔beirada_b NUNCA é candidato
  (exigiria erro transversal maior que a largura do canteiro_central);
- saída é intervalo piso/teto no espírito B5 (fusao_contagem.py), sem fila
  humana: PISO = fundir o máximo de candidatos (emparelhamento máximo);
  TETO = fundir só pares certos (mesma faixa e prob ≥ limiar_certo);
  pontual = emparelhamento máximo entre candidatos com prob ≥ limiar_pontual
  (regra declarada antes de medir: b5-faixas-v1, limiares 0,5/0,9).
  Conjuntos de candidatos aninhados ⇒ piso ≤ pontual ≤ teto por construção.
- distância longitudinal (ao longo da via) entra como portão: candidato só se
  |Δs| ≤ tolerancia_m (default 12 m; calibrar pelo ERRO DE POSIÇÃO na rota
  real — PENDENTE até held-out). SUPERADO 24/12/2026: a justificativa antiga
  "≈ espaçamento típico" está proibida — espaçamento é AGRUPADO (<1 m em
  grupos, trechos vazios) e espaçamento médio/típico NUNCA é parâmetro de
  casamento (ver ausencia.py e tools/tracking_fusao_v3_de.py).

Limites declarados: dentro de uma passada, dedup/tracking já resolvido antes
(este módulo funde ENTRE passadas); falso positivo dentro da passada não é
corrigido aqui e infla o teto; prob_mesmo_objeto vem de discriminador
automático (porte, espécie provável, imagem), nunca de revisor em produção.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

VERSAO_REGRA = "b5-faixas-v1"
LIMIAR_PONTUAL = 0.5
LIMIAR_CERTO = 0.9
TOLERANCIA_LONGITUDINAL_M = 12.0
FAIXAS = ("beirada_a", "centro", "beirada_b")
_ADJACENTES = {frozenset(("beirada_a", "centro")),
               frozenset(("centro", "beirada_b"))}


@dataclass(frozen=True)
class DeteccaoFaixa:
    id: str
    passada: str            # ex.: "ida" / "volta"
    faixa: str              # beirada_a | centro | beirada_b
    s_m: float              # posição longitudinal ao longo da via (m)
    prob: float = 1.0       # confiança da detecção (não entra na fusão v1)

    def validar(self) -> None:
        if not self.id or not self.passada:
            raise ValueError("detecção exige id e passada")
        if self.faixa not in FAIXAS:
            raise ValueError(f"faixa inválida: {self.faixa!r} (use {FAIXAS})")


@dataclass(frozen=True)
class CandidatoFaixa:
    id_a: str
    id_b: str
    prob_mesmo_objeto: float
    mesma_faixa: bool


def gerar_candidatos(
    deteccoes: Sequence[DeteccaoFaixa],
    probabilidades: dict[tuple[str, str], float] | None = None,
    tolerancia_m: float = TOLERANCIA_LONGITUDINAL_M,
) -> list[CandidatoFaixa]:
    """Candidatos entre passadas distintas, faixa compatível/adjacente, |Δs| ok.

    `probabilidades` mapeia (id_a, id_b) -> prob. de mesmo objeto do
    discriminador automático; par sem prob. declarada recebe 0,5 (incerto
    por definição — entra no piso, não no pontual/certo além do limiar).
    """
    probabilidades = probabilidades or {}
    for det in deteccoes:
        det.validar()
    ids = [d.id for d in deteccoes]
    if len(set(ids)) != len(ids):
        raise ValueError("ids de detecção duplicados")
    candidatos: list[CandidatoFaixa] = []
    for i, a in enumerate(deteccoes):
        for b in deteccoes[i + 1:]:
            if a.passada == b.passada:
                continue
            if abs(a.s_m - b.s_m) > tolerancia_m:
                continue
            mesma = a.faixa == b.faixa
            if not mesma and frozenset((a.faixa, b.faixa)) not in _ADJACENTES:
                continue  # beirada_a x beirada_b: nunca mesmo objeto
            prob = probabilidades.get((a.id, b.id),
                                      probabilidades.get((b.id, a.id), 0.5))
            if not 0.0 <= prob <= 1.0:
                raise ValueError("prob_mesmo_objeto fora de [0, 1]")
            candidatos.append(CandidatoFaixa(a.id, b.id, prob, mesma))
    return candidatos


def _emparelhamento_maximo(candidatos: Sequence[CandidatoFaixa]) -> int:
    """Cardinalidade do emparelhamento máximo (grafo geral pequeno, busca exata).

    N de candidatos por trecho é pequeno (dezenas); busca com poda é exata e
    auditável. Se um trecho real passar de ~60 candidatos, trocar por
    Blossom — registrar a troca, o resultado não pode mudar.
    """
    arestas = [(c.id_a, c.id_b) for c in candidatos]
    melhor = 0

    def busca(idx: int, usados: frozenset, n: int) -> None:
        nonlocal melhor
        if n + (len(arestas) - idx) <= melhor:
            return
        if idx == len(arestas):
            melhor = max(melhor, n)
            return
        a, b = arestas[idx]
        if a not in usados and b not in usados:
            busca(idx + 1, usados | {a, b}, n + 1)
        busca(idx + 1, usados, n)

    busca(0, frozenset(), 0)
    return melhor


@dataclass(frozen=True)
class ContagemFaixas:
    piso: int
    teto: int
    estimativa_pontual: int
    n_deteccoes: int
    n_candidatos: int
    regra: str = VERSAO_REGRA

    @property
    def largura(self) -> int:
        return self.teto - self.piso

    def publicar(self) -> dict:
        return {
            "contagem_piso": self.piso,
            "contagem_teto": self.teto,
            "contagem_estimativa_pontual": self.estimativa_pontual,
            "intervalo_largura_kpi": self.largura,
            "n_deteccoes": self.n_deteccoes,
            "n_candidatos_faixa": self.n_candidatos,
            "regra_fusao": self.regra,
            "fila_humana_contagem": False,
        }


def fundir_faixas(
    deteccoes: Sequence[DeteccaoFaixa],
    probabilidades: dict[tuple[str, str], float] | None = None,
    tolerancia_m: float = TOLERANCIA_LONGITUDINAL_M,
    limiar_pontual: float = LIMIAR_PONTUAL,
    limiar_certo: float = LIMIAR_CERTO,
) -> ContagemFaixas:
    """Intervalo piso/teto/pontual da contagem no canteiro_central (B5)."""
    if not 0.0 <= limiar_pontual <= limiar_certo <= 1.0:
        raise ValueError("exige 0 <= limiar_pontual <= limiar_certo <= 1")
    candidatos = gerar_candidatos(deteccoes, probabilidades, tolerancia_m)
    total = len(deteccoes)
    piso = total - _emparelhamento_maximo(candidatos)
    pontual = total - _emparelhamento_maximo(
        [c for c in candidatos if c.prob_mesmo_objeto >= limiar_pontual])
    teto = total - _emparelhamento_maximo(
        [c for c in candidatos
         if c.mesma_faixa and c.prob_mesmo_objeto >= limiar_certo])
    assert piso <= pontual <= teto  # conjuntos aninhados
    return ContagemFaixas(piso, teto, pontual, total, len(candidatos))
