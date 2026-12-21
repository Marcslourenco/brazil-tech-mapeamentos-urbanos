"""Adequação de espécies por cidade (precisões 20/12/2026).

Jurisdição: SVMA/SP é referência técnica da capital, NÃO lei de Jaú.
Adequação entra como config por cidade: default técnico SVMA/CPFL +
lei local. Lei 3.830/2003 consolidada de Jaú LIDA em 21/12/2026
(Câmara, URL em conformidade.py): art. 19 lista proibições de
plantio em vias e veda tulipa-africana e leucena também em área
particular urbana. Leitura do trecho 'vias' quanto a
canteiro_central = PENDENTE (não afirmar alcance). Demais espécies:
adequação local além do art. 19 segue PENDENTE.

Fontes (acessadas 20/12/2026):
- Portaria Intersecretarial 05/SMMA-SIS/02 (SP capital), itens
  1.2.2 (preferencialmente frutos pequenos), 1.2.5 (em passeios não
  plantar Persea americana/Mangifera indica, entre outras) e 1.3
  (frutífera comestível = projeto específico). Manual SVMA reproduz:
  princípios p.5, Anexo I (Portaria) p.22, Tabela 4 inadequadas p.42.
  O veto manga/abacate em passeio EXISTE nessa Portaria de SP; não
  atribuir a Jaú nem afirmar "SVMA exclui" sem item/página.
- CPFL, Arborização Urbana Viária (guia público, sem licença de
  redistribuição declarada: citar/registrar, não copiar tabelas):
  4.2.1 pequeno/médio até 8 m indicado lado oposto à rede (romã
  Punica granatum exótica 5 m); 4.2.2 grande porte praças/parques
  (mangueira 12 m, pitangueira 10 m); 4.2.3 exóticas invasoras a
  evitar em passeio/rede (amoreira Morus nigra 9 m, goiabeira
  Psidium guajava 7 m). Mamoeiro: ausente do guia = PENDENTE.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# finalidade: plantio | manejo_risco | pendente
CLASSIFICACAO_7 = {
    "pitangueira": ("plantio", ("nativa fruto pequeno; CPFL 4.2.2 praças/"
                    "parques 10 m — plantio com porte/espaço, não sob rede")),
    "mangueira": ("manejo_risco", ("Portaria SP 05/02 item 1.2.5 não plantar "
                  "em passeios; CPFL 4.2.2 praças/parques 12 m")),
    "abacateiro": ("manejo_risco", ("Portaria SP 05/02 item 1.2.5 não plantar "
                   "em passeios (Persea americana)")),
    "roma": ("plantio", ("CPFL 4.2.1 lado oposto à rede, exótica, 5 m; "
             "frutífera comestível exige projeto específico (SP 1.3)")),
    "amoreira": ("manejo_risco", ("CPFL 4.2.3 exótica invasora, evitar em "
                 "passeio/rede, 9 m")),
    "goiabeira": ("manejo_risco", ("CPFL 4.2.3 exótica invasora, evitar em "
                  "passeio/rede, 7 m")),
    "mamoeiro": ("pendente", ("ausente do guia CPFL e da Portaria SP "
                 "consultados; não presumir")),
}
# 11 oportunistas: mesma classificação só quando aparecerem, com fonte.
OPORTUNISTAS_PENDENTES = (
    "acerola", "bananeira", "carambola", "coqueiro", "fruta_do_conde",
    "jaqueira", "laranjeira", "limoeiro", "maracujazeiro",
    "pessegueiro", "tamarindo",
)


@dataclass(frozen=True)
class ConfigAdequacao:
    municipio: str
    default_tecnico: str = "SVMA/SP Portaria 05/02 + CPFL (referência)"
    lei_local: str | None = None
    verificacao_lei_local: str = "PENDENTE"  # integral não lido
    classificacao: dict = field(default_factory=lambda: dict(CLASSIFICACAO_7))
    # Lei local verificada (Jaú art. 19); vazio noutras cidades.
    proibidas_lei_local: dict = field(default_factory=dict)

    def finalidade(self, especie: str) -> tuple[str, str]:
        if especie in self.proibidas_lei_local:
            return ("proibida", self.proibidas_lei_local[especie])
        if especie in self.classificacao:
            return self.classificacao[especie]
        return ("pendente", "sem fonte/página registrada; não presumir")


CONFIG_JAU_ADEQUACAO = ConfigAdequacao(
    municipio="Jaú/SP",
    lei_local=("Lei 3.830/2003 consolidada lida 21/12/2026 (Câmara); "
               "art. 19 proibições em vias, tulipa-africana/leucena "
               "também em área particular urbana; alcance de 'vias' "
               "sobre canteiro_central PENDENTE"),
    verificacao_lei_local="VERIFICADO_2026-12-21_parcial_art19",
    proibidas_lei_local={
        "tulipa_africana": "Lei 3.830/2003 art. 19 (vias e área particular urbana)",
        "leucena": "Lei 3.830/2003 art. 19 (vias e área particular urbana)",
    },
)


def indicador_risco_composto(*, fruto_grande: bool | None,
                             sob_fiacao: bool | None,
                             inclinacao: bool | None,
                             poda_drastica: bool | None) -> dict:
    """Derivado, sem modelo novo. Componente ausente = PENDENTE parcial.

    Referência de magnitude (não nosso dado): 961/1.870 árvores com
    poda drástica (51,4%) no censo Fatec UDP 01, Rezende & Fabricio
    2025 CC BY 4.0.
    """
    comp = {"fruto_grande": fruto_grande, "sob_fiacao": sob_fiacao,
            "inclinacao": inclinacao, "poda_drastica": poda_drastica}
    conhecidos = [v for v in comp.values() if v is not None]
    return {"componentes": comp, "pontos": sum(conhecidos),
            "maximo": 4, "completo": len(conhecidos) == 4,
            "status": "ok" if len(conhecidos) == 4 else "PENDENTE_parcial",
            "referencia_magnitude": "961 poda drástica Fatec UDP01 (autores)"}


def lista_substituicao_utility(registros: list[dict],
                               config: ConfigAdequacao = CONFIG_JAU_ADEQUACAO
                               ) -> list[dict]:
    """Utility preventiva: espécie inadequada sob rede -> substituição.

    Registro: {especie, sob_fiacao, trecho_id}. Só entra manejo_risco
    sob fiação; pendente não vira recomendação.
    """
    saida = []
    for r in registros:
        fin, fonte = config.finalidade(r["especie"])
        if r.get("sob_fiacao") and fin == "manejo_risco":
            saida.append({**r, "finalidade": fin, "fonte": fonte,
                          "acao": "lista_substituicao_preventiva",
                          "claim": "triagem; revisão humana antes de claim"})
    return saida


# Biodiversidade: HIPOTESE registrada, nao fato. Censo Fatec UDP 01:
# 64% dos individuos de especies exoticas; reseda+alfeneiro =
# 764/1.870 = 40,9%. Mecanismo em literatura (recursos florais/
# frutiferos para fauna em nativas indicadas), mas SEM levantamento
# de aves/polinizadores em Jau: causalidade NAO afirmada. Indicador
# de nativas frutiferas por face = POS-MVP (depende de ID de especie).
BIODIVERSIDADE_HIPOTESE = {
    "status": "HIPOTESE",
    "exoticas_pct_individuos": 64,
    "reseda_alfeneiro": "764/1870 = 40,9%",
    "causalidade": "NAO afirmada sem levantamento de fauna em Jau",
    "indicador_nativas_frutiferas_face": "POS-MVP",
    # Ressalva do artigo: origem por especie soma 120 vs 118 declarado;
    # registrar a divergencia ao citar, nao propagar nenhum dos dois
    # como exato sem a ressalva.
    "ressalva_origem": "soma 120 vs 118 especies declarado (divergencia)",
}
# Convergencia de plantio: nativas de fruto pequeno. Goiaba consta
# manejo_risco na classificacao das 7 (CPFL 4.2.3 invasora) — a
# convergencia abaixo e direcao declarada do contratante, nao
# recomendacao automatica; nunca manga/abacate em calcada.
PLANTIO_NATIVAS_FRUTO_PEQUENO = {
    "mvp": ("pitanga", "goiaba"),
    "pos_mvp": ("jabuticaba", "araca", "uvaia"),  # mirtaceas
    "nunca_calcada": ("mangueira", "abacateiro"),
}


def risco_por_posicao(especie: str, posicao: str | None) -> dict:
    """Posicao muda a classe de risco, nao so a contagem.

    Manga/abacate (fruto grande): calcada = risco pedestre;
    canteiro_central = risco pedestre menor, mas fruto em pista =
    risco de derrapagem. Sem posicao = PENDENTE.
    """
    if posicao is None:
        return {"especie": especie, "posicao": None,
                "classe_risco": "PENDENTE"}
    if especie in ("mangueira", "abacateiro"):
        classe = {
            "calcada": "risco_pedestre_queda_fruto",
            "canteiro_central": "risco_derrapagem_fruto_em_pista",
            "praca": "manejo_risco_area_publica",
            "outra_area_publica": "manejo_risco_area_publica",
        }.get(posicao)
        if classe is None:
            raise ValueError(f"posicao desconhecida: {posicao!r}")
        return {"especie": especie, "posicao": posicao,
                "classe_risco": classe}
    return {"especie": especie, "posicao": posicao,
            "classe_risco": "sem_risco_fruto_grande_declarado"}
