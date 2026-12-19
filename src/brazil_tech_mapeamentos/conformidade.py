"""Conformidade por configuração municipal (ADENDO 7 item 10).

Limiares são parâmetro por cidade, nunca hardcoded na regra. Distinguir:
limiar legal local x parâmetro de referência da literatura x recomendação.
Medição ausente = PENDENTE, nunca conformidade presumida. Fuste/canteiro/
largura de calçada são medições F1.5/F8 com incerteza; até lá, PENDENTE.

Jaú (valores declarados no ADENDO 7, a conferir no compilado oficial
jau.sp.gov.br/uploads/downloads/compilado-atos-normativos-legislacoes-ambientais.pdf):
Lei 3.830/2003 fuste único >=1,80 m de ALTURA e canteiro >=1,0 m²;
Lei 5.249/2019 1 árvore por NOVA edificação (condição do Habite-se) —
déficit contra 1/imóvel é indicador ideal dos autores, não ilegalidade.
73 árvores/km, H'>4 e teto 15% por espécie são referência, não lei.
SVMA/SP canteiro 2,0 m² é recomendação, não limiar legal de Jaú.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class ConfigConformidade:
    municipio: str
    cod_municipio_ibge: str
    fuste_altura_min_m: float | None = None
    canteiro_min_m2: float | None = None
    arvores_por_nova_edificacao: float | None = None
    fonte_legal: str | None = None
    verificacao_fonte: str = "PENDENTE"  # VERIFICADO | PENDENTE
    # Referências (não lei): chave -> (valor, fonte)
    parametros_referencia: dict = field(default_factory=dict)
    recomendacoes: dict = field(default_factory=dict)

    def validar(self) -> None:
        if not (self.cod_municipio_ibge.isdigit()
                and len(self.cod_municipio_ibge) == 7):
            raise ValueError("cod_municipio_ibge deve ter 7 dígitos")
        for nome in ("fuste_altura_min_m", "canteiro_min_m2",
                     "arvores_por_nova_edificacao"):
            v = getattr(self, nome)
            if v is not None and v < 0:
                raise ValueError(f"{nome} não pode ser negativo")


CONFIG_JAU = ConfigConformidade(
    municipio="Jaú/SP", cod_municipio_ibge="3525300",
    fuste_altura_min_m=1.80, canteiro_min_m2=1.0,
    arvores_por_nova_edificacao=1,
    fonte_legal=("Lei 3.830/2003 (fuste/canteiro) e Lei 5.249/2019 "
                 "(1 árvore/nova edificação, Habite-se), conforme ADENDO 7; "
                 "conferir no compilado oficial de Jaú"),
    verificacao_fonte="PENDENTE",
    parametros_referencia={
        "densidade_arvores_km": (73, "referência dos autores/literatura, não lei"),
        "shannon_h_min": (4, "referência dos autores/literatura, não lei"),
        "teto_pct_por_especie": (15, "referência dos autores/literatura, não lei"),
    },
    recomendacoes={"canteiro_m2_svma_sp": (2.0, "recomendação SVMA/SP, não lei de Jaú")},
)

CONFIGS = {CONFIG_JAU.cod_municipio_ibge: CONFIG_JAU}


def avaliar_conformidade(config: ConfigConformidade, *,
                         fuste_altura_m: float | None = None,
                         canteiro_m2: float | None = None) -> dict:
    """Compara medição (com incerteza a montante) ao limiar legal da config.

    Sem medição ou sem limiar: PENDENTE. Não avalia 1 árvore/imóvel sobre
    edificação existente (lei vale para novas edificações).
    """
    config.validar()
    def _item(medido, limiar):
        if medido is None or limiar is None:
            return {"status": "PENDENTE", "medido": medido, "limiar_legal": limiar}
        return {"status": "conforme" if medido >= limiar else "abaixo_do_limiar",
                "medido": medido, "limiar_legal": limiar}
    return {
        "municipio": config.municipio,
        "verificacao_fonte": config.verificacao_fonte,
        "fuste_altura": _item(fuste_altura_m, config.fuste_altura_min_m),
        "canteiro": _item(canteiro_m2, config.canteiro_min_m2),
        "nota": ("parâmetros de referência e recomendações não são limiar "
                 "legal; déficit 1/imóvel não é contagem de ilegalidade"),
    }
