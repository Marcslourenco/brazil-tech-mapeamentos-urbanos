"""B5/B9 — contagem com intervalo e QA por amostra (sem fila humana).

Decisão do contratante (20/12/2026): revisão humana por árvore em produção é
inviável e nenhuma prefeitura paga isso. A fusão entre passadas NÃO usa fila
humana de contagem:

- par incerto (mesma árvore ou duas?) não vai para revisor; entra no cálculo
  de PISO (fundir todos os incertos) e TETO (separar todos), com estimativa
  pontual por regra automática declarada ANTES de medir;
- a contagem é publicada como intervalo [piso, teto]; a largura do intervalo
  é KPI de qualidade, reduzida por engenharia (protocolo ida-e-volta, câmera
  para frente, GPS, discriminador visual), nunca por contratação de revisor;
- uso do limite por finalidade: déficit/plantio usa o PISO (não superestimar
  o que existe); risco usa o TETO (não subestimar exposição).

B9: QA por AMOSTRA, não censo de revisão. Auditoria amostral de N trechos uma
vez por cidade produz erro, viés, fator de correção e intervalo publicados;
re-amostrar só em mudança material (modelo, cidade, estação).

E: "revisão humana nomeada" em alerta crítico é confirmação em campo pela
equipe da concessionária/prefeitura no fluxo que ela já executa — não é
revisor nosso nem etapa nova. O produto prioriza, não certifica.

F: as filas de placas/frutíferas/plant-Tree são curadoria de treino nossa e
única (custo de construção), não operação do cliente. Confirmação cidadã (A6)
eleva confiança; nunca é pré-requisito da contagem — por isso nenhum campo
deste módulo exige confirmação para contar.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

# Regra automática declarada antes de medir (B5): par incerto funde na
# estimativa pontual se a probabilidade automática de ser o mesmo objeto
# for >= limiar. Mudar o limiar exige registrar nova versão da regra.
LIMIAR_FUSAO_PONTUAL = 0.5
VERSAO_REGRA = "b5-v1"


@dataclass(frozen=True)
class ParIncerto:
    """Par de detecções entre passadas que pode ser 1 ou 2 objetos.

    ``prob_mesmo_objeto`` vem do discriminador automático (distância GPS,
    porte, espécie provável, imagem) — nunca de revisor humano em produção.
    Pares devem ser disjuntos (uma detecção em no máximo um par incerto);
    sobreposição é erro de entrada, não incerteza a esconder.
    """

    id_a: str
    id_b: str
    prob_mesmo_objeto: float

    def validar(self) -> None:
        if not self.id_a or not self.id_b or self.id_a == self.id_b:
            raise ValueError("par incerto exige dois ids distintos")
        if not 0.0 <= self.prob_mesmo_objeto <= 1.0:
            raise ValueError("prob_mesmo_objeto fora de [0, 1]")


@dataclass(frozen=True)
class ContagemIntervalo:
    piso: int
    teto: int
    estimativa_pontual: int
    n_pares_incertos: int
    regra: str = VERSAO_REGRA

    @property
    def largura(self) -> int:
        """KPI de qualidade: largura absoluta do intervalo."""
        return self.teto - self.piso

    @property
    def largura_relativa(self) -> float:
        """KPI de qualidade: largura / estimativa pontual (0 se pontual=0)."""
        if self.estimativa_pontual == 0:
            return 0.0
        return self.largura / self.estimativa_pontual

    def valor_para(self, finalidade: str) -> int:
        """Limite por finalidade: déficit/plantio=PISO; risco=TETO."""
        if finalidade in ("deficit", "plantio"):
            return self.piso
        if finalidade == "risco":
            return self.teto
        if finalidade == "relato":
            return self.estimativa_pontual
        raise ValueError(f"finalidade desconhecida: {finalidade!r}")

    def publicar(self) -> dict:
        return {
            "contagem_piso": self.piso,
            "contagem_teto": self.teto,
            "contagem_estimativa_pontual": self.estimativa_pontual,
            "intervalo_largura_kpi": self.largura,
            "intervalo_largura_relativa_kpi": round(self.largura_relativa, 4),
            "n_pares_incertos": self.n_pares_incertos,
            "regra_fusao": self.regra,
            "fila_humana_contagem": False,
        }


def fundir_contagem(
    total_deteccoes: int,
    pares_incertos: Sequence[ParIncerto],
    limiar: float = LIMIAR_FUSAO_PONTUAL,
) -> ContagemIntervalo:
    """Piso/teto/pontual a partir do total e dos pares incertos disjuntos.

    PISO funde todos os incertos (cada par vira 1 objeto); TETO separa todos
    (cada par vira 2); pontual funde só os com prob >= limiar declarado.
    """
    if total_deteccoes < 0:
        raise ValueError("total_deteccoes negativo")
    if not 0.0 <= limiar <= 1.0:
        raise ValueError("limiar fora de [0, 1]")
    vistos: set[str] = set()
    fundidos_pontual = 0
    for par in pares_incertos:
        par.validar()
        for ident in (par.id_a, par.id_b):
            if ident in vistos:
                raise ValueError(f"detecção em dois pares incertos: {ident}")
            vistos.add(ident)
        if par.prob_mesmo_objeto >= limiar:
            fundidos_pontual += 1
    n = len(pares_incertos)
    if 2 * n > total_deteccoes:
        raise ValueError("pares incertos excedem o total de detecções")
    return ContagemIntervalo(
        piso=total_deteccoes - n,
        teto=total_deteccoes,
        estimativa_pontual=total_deteccoes - fundidos_pontual,
        n_pares_incertos=n,
    )


@dataclass(frozen=True)
class TrechoQA:
    """Trecho da auditoria amostral: contagem automática × campo (B9)."""

    trecho_id: str
    contagem_automatica: int
    contagem_campo: int

    def validar(self) -> None:
        if not self.trecho_id:
            raise ValueError("trecho_id vazio")
        if self.contagem_automatica < 0 or self.contagem_campo < 0:
            raise ValueError("contagem negativa em trecho de QA")


@dataclass(frozen=True)
class ResultadoQA:
    n_trechos: int
    erro_medio: float          # média (automática - campo), com sinal
    vies_relativo: float       # soma(auto)/soma(campo) - 1
    mae: float                 # erro absoluto médio por trecho
    fator_correcao: float      # soma(campo)/soma(auto): multiplica a contagem
    intervalo_fator: tuple[float, float]  # IC95% aproximado do fator

    def publicar(self) -> dict:
        return {
            "qa_n_trechos": self.n_trechos,
            "qa_erro_medio": round(self.erro_medio, 4),
            "qa_vies_relativo": round(self.vies_relativo, 4),
            "qa_mae": round(self.mae, 4),
            "qa_fator_correcao": round(self.fator_correcao, 4),
            "qa_intervalo_fator_ic95": [round(v, 4) for v in self.intervalo_fator],
            "qa_tipo": "amostral_uma_vez_por_cidade",
            "reamostrar_em": ["mudanca_modelo", "mudanca_cidade", "mudanca_estacao"],
        }


def qa_amostral(trechos: Sequence[TrechoQA]) -> ResultadoQA:
    """Erro, viés, fator de correção e intervalo a partir da amostra (B9).

    Intervalo: aproximação normal sobre as razões campo/auto por trecho
    (trechos com auto=0 entram no erro/viés, fora da razão). Amostra vazia
    ou sem nenhuma contagem automática é PENDENTE, não zero: levanta erro.
    """
    if not trechos:
        raise ValueError("QA amostral sem trechos: PENDENTE, não zero")
    for trecho in trechos:
        trecho.validar()
    soma_auto = sum(t.contagem_automatica for t in trechos)
    soma_campo = sum(t.contagem_campo for t in trechos)
    if soma_auto == 0:
        raise ValueError("QA sem contagem automática: fator PENDENTE")
    n = len(trechos)
    erro_medio = sum(t.contagem_automatica - t.contagem_campo for t in trechos) / n
    mae = sum(abs(t.contagem_automatica - t.contagem_campo) for t in trechos) / n
    fator = soma_campo / soma_auto
    razoes = [t.contagem_campo / t.contagem_automatica
              for t in trechos if t.contagem_automatica > 0]
    if len(razoes) >= 2:
        media = sum(razoes) / len(razoes)
        var = sum((r - media) ** 2 for r in razoes) / (len(razoes) - 1)
        margem = 1.96 * math.sqrt(var / len(razoes))
        intervalo = (max(0.0, fator - margem), fator + margem)
    else:
        intervalo = (fator, fator)
    return ResultadoQA(
        n_trechos=n,
        erro_medio=erro_medio,
        vies_relativo=(soma_auto / soma_campo - 1.0) if soma_campo else float("inf"),
        mae=mae,
        fator_correcao=fator,
        intervalo_fator=intervalo,
    )
