"""Conformidade por configuração municipal (ADENDO 7 item 10; ADENDO 10 A).

Vocabulário obrigatório (ADENDO 10): o termo isolado, sem sufixo, é
PROIBIDO em código/docs principais.
- canteiro_calcada: área/cova de plantio na calçada, em m² (atributo
  da árvore em posicao=calcada; objeto do limiar legal de área).
- canteiro_central: faixa entre pistas (valor de posicao; entra no
  ledger calçada+canteiro_central, nunca no limiar de área acima).

Limiares são parâmetro por cidade, nunca hardcoded na regra. Distinguir:
limiar legal local x parâmetro de referência da literatura x recomendação.
Medição ausente = PENDENTE, nunca conformidade presumida.

Jaú — Lei 3.830/2003 consolidada, LIDA em 21/12/2026 na Câmara:
https://leis.camarajau.sp.gov.br/arquivos/consolidadas/3830-2003ordinaria-cons.html
- art. 6º, f: canteiro_calcada mínimo de 0,25 m² (limiar legal).
- art. 12 (redação da Lei 5.159/2017): tronco único preferencial de
  2,00 m — PREFERENCIAL, não limiar mínimo: abaixo dele não é, por si,
  ilegalidade; reportar como abaixo_do_preferencial.
- art. 7º, parágrafo único, a: inventário quali-quantitativo
  atualizado é DEVER da Prefeitura (o produto serve a esse dever;
  não o transfere nem o cumpre sozinho).
- art. 19, V–IX: proibições de plantio em vias; tulipa-africana e
  leucena vedadas também em área particular urbana. Leitura do
  trecho "vias" quanto a canteiro_central = PENDENTE: não afirmar
  que a proibição alcança (ou não alcança) canteiro_central.
Valores antigos 1,80 m / 1,0 m² estão SUPERADOS (eram do ADENDO 7,
sem leitura do texto). 1,0 m² segue só como corte de medição dos
autores do censo Fatec (11% acima dele), não limiar legal.
Lei 5.249/2019: 1 árvore por NOVA edificação (Habite-se) — déficit
contra 1/imóvel é indicador ideal dos autores, não ilegalidade.
73 árvores/km, H'>4 e teto 15% por espécie são referência, não lei.
SVMA/SP canteiro_calcada 2,0 m² é recomendação, não limiar de Jaú.

Histórico do Plano Diretor de Jaú (não confundir vigência):
LC 277/2006 (Plano Diretor) e LC 389/2010 (alterações, UDP 01–09)
constam na página oficial; os PDFs analisados não comprovam
vigência atual nem trazem inventário arbóreo/meta quantitativa.
LC 578/2020 consta declarada INCONSTITUCIONAL (ADI
2036117-24.2021.8.26.0000): não usar como norma vigente.
"""

from __future__ import annotations

from dataclasses import dataclass, field

FONTE_LEI_3830_JAU = (
    "Lei 3.830/2003 consolidada (Câmara de Jaú), lida 21/12/2026: "
    "https://leis.camarajau.sp.gov.br/arquivos/consolidadas/"
    "3830-2003ordinaria-cons.html"
)

ESPECIES_PROIBIDAS_JAU_ART19 = ("tulipa_africana", "leucena")

HISTORICO_PLANO_DIRETOR_JAU = {
    "LC_277_2006": "Plano Diretor; consta na página oficial; "
                   "vigência atual não comprovada pelos PDFs",
    "LC_389_2010": "alterações/UDP 01-09; idem LC 277/2006",
    "LC_578_2020": "declarada inconstitucional "
                   "(ADI 2036117-24.2021.8.26.0000); não usar",
}


@dataclass(frozen=True)
class ConfigConformidade:
    municipio: str
    cod_municipio_ibge: str
    tronco_unico_altura_preferencial_m: float | None = None
    canteiro_calcada_min_m2: float | None = None
    arvores_por_nova_edificacao: float | None = None
    especies_proibidas: tuple[str, ...] = ()
    dever_inventario: str | None = None
    fonte_legal: str | None = None
    verificacao_fonte: str = "PENDENTE"
    parametros_referencia: dict = field(default_factory=dict)
    recomendacoes: dict = field(default_factory=dict)

    def validar(self) -> None:
        if not (self.cod_municipio_ibge.isdigit()
                and len(self.cod_municipio_ibge) == 7):
            raise ValueError("cod_municipio_ibge deve ter 7 dígitos")
        for nome in ("tronco_unico_altura_preferencial_m",
                     "canteiro_calcada_min_m2",
                     "arvores_por_nova_edificacao"):
            v = getattr(self, nome)
            if v is not None and v < 0:
                raise ValueError(f"{nome} não pode ser negativo")


CONFIG_JAU = ConfigConformidade(
    municipio="Jaú/SP", cod_municipio_ibge="3525300",
    tronco_unico_altura_preferencial_m=2.00,
    canteiro_calcada_min_m2=0.25,
    arvores_por_nova_edificacao=1,
    especies_proibidas=ESPECIES_PROIBIDAS_JAU_ART19,
    dever_inventario=("inventário quali-quantitativo atualizado é "
                      "dever da Prefeitura (art. 7º, parágrafo "
                      "único, a)"),
    fonte_legal=(FONTE_LEI_3830_JAU + "; Lei 5.249/2019 "
                 "(1 árvore/nova edificação, Habite-se)"),
    verificacao_fonte="VERIFICADO_2026-12-21",
    parametros_referencia={
        "densidade_arvores_km": (73, "referência dos autores/literatura, não lei"),
        "shannon_h_min": (4, "referência dos autores/literatura, não lei"),
        "teto_pct_por_especie": (15, "referência dos autores/literatura, não lei"),
        "corte_medicao_censo_m2": (1.0, "corte censo Fatec, não é lei"),
    },
    recomendacoes={"canteiro_calcada_m2_svma_sp": (
        2.0, "recomendação SVMA/SP, não lei de Jaú")},
)

CONFIGS = {CONFIG_JAU.cod_municipio_ibge: CONFIG_JAU}


def avaliar_conformidade(config: ConfigConformidade, *,
                         tronco_unico_altura_m: float | None = None,
                         canteiro_calcada_m2: float | None = None) -> dict:
    """Sem medição/parâmetro: PENDENTE. Abaixo do preferencial de
    tronco NÃO é ilegalidade. 1 árvore/imóvel só p/ nova edificação."""
    config.validar()

    def _limiar(medido, limiar):
        if medido is None or limiar is None:
            return {"status": "PENDENTE", "medido": medido,
                    "limiar_legal": limiar}
        return {"status": "conforme" if medido >= limiar
                else "abaixo_do_limiar",
                "medido": medido, "limiar_legal": limiar}

    def _preferencial(medido, preferencial):
        if medido is None or preferencial is None:
            return {"status": "PENDENTE", "medido": medido,
                    "preferencial": preferencial}
        return {"status": "atende_preferencial" if medido >= preferencial
                else "abaixo_do_preferencial",
                "medido": medido, "preferencial": preferencial,
                "nota": "preferencial não é mínimo legal"}

    return {
        "municipio": config.municipio,
        "verificacao_fonte": config.verificacao_fonte,
        "tronco_unico_altura": _preferencial(
            tronco_unico_altura_m,
            config.tronco_unico_altura_preferencial_m),
        "canteiro_calcada": _limiar(canteiro_calcada_m2,
                                    config.canteiro_calcada_min_m2),
        "dever_inventario": config.dever_inventario,
        "nota": ("parâmetros de referência e recomendações não são "
                 "limiar legal; déficit 1/imóvel não é contagem de "
                 "ilegalidade"),
    }


def avaliar_especie_proibida(config: ConfigConformidade, especie: str,
                             contexto: str) -> dict:
    """Art. 19 (Jaú): proibida em vias e em área particular urbana.
    contexto: calcada | area_particular_urbana | canteiro_central |
    praca | outra_area_publica. Alcance de "vias" sobre
    canteiro_central = PENDENTE de leitura, nunca presumir."""
    if especie not in config.especies_proibidas:
        return {"especie": especie, "contexto": contexto,
                "status": "sem_proibicao_nomeada_na_config"}
    if contexto in ("calcada", "area_particular_urbana"):
        status = "proibida_art19"
    elif contexto == "canteiro_central":
        status = "PENDENTE_leitura_art19_vias_vs_canteiro_central"
    else:
        status = "PENDENTE_contexto_nao_transcrito_art19"
    return {"especie": especie, "contexto": contexto, "status": status,
            "fonte": config.fonte_legal}
