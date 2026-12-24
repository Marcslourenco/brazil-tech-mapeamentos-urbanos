"""Guardas obrigatórias do produto (ordem de Marcos, 24/12/2026, itens
F/J/L/M/O do held-out Rua Luiz Zanola).

M. O produto NÃO emite laudo, NÃO autoriza corte, NÃO recomenda
supressão. Documenta, prioriza vistoria, mede antes/depois. Laudo é
ato de profissional habilitado. Neutralidade: nem ferramenta do
programa de corte, nem auditoria militante — documenta e mede.
schema_evento.validar() rejeita registros que afirmem o contrário.

F. Fiação aérea compartilhada (Jaú: distribuição + iluminação pública
+ telecom no mesmo poste, sem rede subterrânea): por imagem não se
sabe qual cabo o galho toca. tipo_rede é METADADO descritivo e NUNCA
rebaixa severidade. Todo contato copa-fiação em via urbana com rede
aérea = risco elétrico potencial. Portão de semântica mantido
(copa_fio.py): sobreposição 2D nunca gera "tocando".

L. Distinção legal (Lei 3.830/2003 art. 19, lida 21/12/2026):
espécie proibida por lei (leucena, tulipa-africana, inclusive em área
particular urbana; demais proibidas em vias) = substituição
legalmente devida, com base legal expressa. Árvore saudável/nativa
sob fiação = conflito de manejo, NÃO justificativa de corte.

J. Faixa de servidão de transmissão: o risco é vegetação na faixa
pegando fogo (desligamento sem contato físico, por calor/ionização),
não galho no condutor. Cruza classes existentes mato_alto +
fumaca_incendio com a faixa, sem modelo novo. Largura da faixa:
PENDENTE de fonte oficial — nunca inventar; sem largura, o resultado
é indeterminado quanto à faixa.

O. Destinação de ocorrência é CONFIG por cidade, nunca contato:
galhos_fios em Jaú -> SEMEIA (poda preventiva municipal); risco
iminente à rede pode acionar a concessionária em caráter
emergencial — decisão/ação humana, fora do produto (R-GOV).
"""

from __future__ import annotations

from .conformidade import ESPECIES_PROIBIDAS_JAU_ART19

# M — proibições registradas no schema e nos rótulos.
GUARDAS_PRODUTO = (
    "nao_emite_laudo",
    "nao_autoriza_corte",
    "nao_recomenda_supressao",
    "documenta_prioriza_vistoria_mede_antes_depois",
)
ROTULO_GUARDAS = (
    "documentação e priorização de vistoria — não é laudo, não "
    "autoriza corte nem recomenda supressão"
)
# Chaves em extras que, se verdadeiras, violam as guardas.
CHAVES_PROIBIDAS_EXTRAS = frozenset(
    {"emite_laudo", "autoriza_corte", "recomenda_supressao"})

# F — fiação compartilhada.
TIPOS_REDE = frozenset(
    {"iluminacao_publica", "distribuicao", "telecom", "indeterminada"})
ROTULO_GALHOS_FIOS = (
    "contato aparente copa–fiação aérea compartilhada — risco "
    "elétrico potencial, NÃO confirmado em campo")


def severidade_copa_fio(severidade: str, tipo_rede: str = "indeterminada") -> str:
    """tipo_rede nunca rebaixa (nem eleva) a severidade: é metadado.

    Por imagem não se sabe qual cabo o galho toca, e ele pode tocar
    vários; rebaixar por "é só telecom" seria afirmação sem evidência.
    """
    if tipo_rede not in TIPOS_REDE:
        raise ValueError(f"tipo_rede desconhecido: {tipo_rede!r}")
    return severidade


# L — espécie proibida x conflito de manejo.
ESPECIES_PROIBIDAS_VIAS_JAU = (
    "eucalipto", "guapuruvu", "figueira", "flamboyant", "paineira",
    "pinheiro", "espirradeira", "grevilea")
# Leucena/tulipa-africana: proibidas inclusive em área particular
# urbana, substituição em espaço público em 180/365 dias (art. 19).


def classificar_conflito_arvore(especie: str | None, *,
                                sob_fiacao: bool = False) -> str:
    """Distingue substituição legalmente devida de conflito de manejo.

    Nunca devolve recomendação de corte: quem decide é o órgão
    competente, com laudo de profissional habilitado.
    """
    if especie in ESPECIES_PROIBIDAS_JAU_ART19:
        return "especie_proibida_art19_substituicao_legalmente_devida"
    if especie in ESPECIES_PROIBIDAS_VIAS_JAU:
        return "especie_proibida_em_vias_art19"
    if sob_fiacao:
        return "conflito_de_manejo_sob_fiacao_nao_e_justificativa_de_corte"
    return "sem_conflito_registrado"


# J — faixa de servidão de transmissão (sem modelo novo).
CLASSES_RISCO_FAIXA_SERVIDAO = ("mato_alto", "fumaca_incendio")
# Largura oficial da faixa: PENDENTE de fonte. None = não inventar.
LARGURA_FAIXA_SERVIDAO_M: float | None = None
FONTE_TRACADO_ALTA_TENSAO = (
    "Mapa Arruamento 2022 (legenda 'alta tensão' verificada) — "
    "referência visual oficial; traçado aproximado, incerteza declarada")


def avaliar_risco_faixa_servidao(classe_id: str, *,
                                 dentro_da_faixa: bool | None = None,
                                 largura_faixa_m: float | None = None) -> str:
    """Vegetação/fumaça na faixa = risco de incêndio e desligamento
    sem contato físico. Sem largura oficial ou sem geometria da
    faixa, o enquadramento é indeterminado — nunca presumido."""
    if classe_id not in CLASSES_RISCO_FAIXA_SERVIDAO:
        return "classe_fora_do_cruzamento_faixa_servidao"
    if largura_faixa_m is None or dentro_da_faixa is None:
        return "indeterminado_faixa_servidao_largura_ou_geometria_PENDENTE"
    if dentro_da_faixa:
        return ("risco_vegetacao_em_faixa_de_servidao_incendio_e_"
                "desligamento_sem_contato_fisico")
    return "fora_da_faixa_de_servidao"


# O — destinação de ocorrência: config por cidade, nunca contato.
DESTINACAO_OCORRENCIA_JAU = {
    "galhos_fios": {
        "destino_config": "SEMEIA",
        "motivo": "poda preventiva é municipal em Jaú",
        "emergencial": ("risco iminente à rede pode acionar a "
                        "concessionária em caráter emergencial — "
                        "decisão e ação humanas, fora do produto"),
        "contato_automatico": False,
    },
}
