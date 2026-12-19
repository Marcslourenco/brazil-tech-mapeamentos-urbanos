"""Export alinhado a PlaNAU/PMVA-SP (item 2, 19/12/2026).

Verificação em fonte primária em 19/12/2026:
- PlaNAU: Portaria GM/MMA nº 1.639, de 12/03/2026 (DOU) — meta 65% de
  moradores com >=3 árvores no entorno do domicílio até 2045; ciclo
  2026-2045; 100% dos entes com instrumento de planejamento.
  https://www.in.gov.br/web/dou/-/portaria-gm/mma-n-1.639-de-12-de-marco-de-2026-692415392
  Baseline 45,5%: NÃO consta do texto da Portaria acessado; aparece em
  apresentações municipais/secundárias — INDÍCIO, não VERIFICADO aqui.
- PMVA-SP (SEMIL): dez diretivas, incl. Arborização Urbana.
  https://semil.sp.gov.br/verdeazuldigital/o-projeto/
  Limiar do certificado DIVERGE entre páginas oficiais: SEMIL diz nota
  "superior a 75"; Agência SP diz "igual ou superior a 75". Registrar a
  divergência; não afirmar >=75 como fechado sem a Resolução SEMIL 36/2024.

Regra: NUNCA comparar Jaú x nacional sem definição/denominador
confirmados (moradores vs faces; entorno do domicílio vs face de quadra).
O export expõe banda >=3 (3-4 + >=5) além de 0/1-2/3-4/>=5, sempre com
denominador explícito.
"""
from __future__ import annotations

from .schema_evento import BANDAS_IBGE, banda_ibge

REFERENCIAS = {
    "planau_portaria": "Portaria GM/MMA nº 1.639, de 12/03/2026 (DOU)",
    "planau_url": ("https://www.in.gov.br/web/dou/-/"
                   "portaria-gm/mma-n-1.639-de-12-de-marco-de-2026-692415392"),
    "planau_meta_2045_pct_moradores_ge3": 65.0,
    "planau_baseline_pct": None,  # 45,5% = INDÍCIO secundário, não verificado na Portaria
    "pmva_url": "https://semil.sp.gov.br/verdeazuldigital/o-projeto/",
    "pmva_certificado_limiar": "divergente: SEMIL '>75' x Agência SP '>=75'",
    "verificado_em": "2026-12-19",
}


def banda_ge3(contagem_face: int) -> bool:
    """True se a face tem >=3 árvores (3-4 ou >=5)."""
    banda_ibge(contagem_face)  # valida >= 0
    return contagem_face >= 3


def agregar_faces(faces: list[dict]) -> dict:
    """Agrega faces {contagem_face, moradores?} por banda + >=3.

    Denominadores explícitos: faces e, se houver, moradores. Sem passada/
    contagem (None) entra em 'sem_dado', nunca como banda 0.
    """
    por_banda = {b: {"faces": 0, "moradores": 0} for b in BANDAS_IBGE}
    sem_dado = {"faces": 0, "moradores": 0}
    tem_moradores = any(f.get("moradores") is not None for f in faces)
    for f in faces:
        moradores = f.get("moradores") or 0
        contagem = f.get("contagem_face")
        alvo = sem_dado if contagem is None else por_banda[banda_ibge(contagem)]
        alvo["faces"] += 1
        alvo["moradores"] += moradores
    total_faces = sum(v["faces"] for v in por_banda.values())
    total_mor = sum(v["moradores"] for v in por_banda.values())
    ge3_faces = por_banda["3-4"]["faces"] + por_banda[">=5"]["faces"]
    ge3_mor = por_banda["3-4"]["moradores"] + por_banda[">=5"]["moradores"]
    return {
        "por_banda": por_banda,
        "sem_dado": sem_dado,
        "denominador_faces_com_dado": total_faces,
        "denominador_moradores_com_dado": total_mor if tem_moradores else None,
        "ge3": {
            "faces": ge3_faces,
            "pct_faces": round(100 * ge3_faces / total_faces, 2) if total_faces else None,
            "moradores": ge3_mor if tem_moradores else None,
            "pct_moradores": (round(100 * ge3_mor / total_mor, 2)
                              if tem_moradores and total_mor else None),
        },
        "comparacao_nacional": "NÃO COMPARAR: definição/denominador não confirmados",
    }


def relatorio_instrumento(agregado: dict, municipio: str = "Jaú-SP") -> str:
    """Relatório 'instrumento de planejamento da arborização' + PMVA."""
    g = agregado["ge3"]
    linhas = [
        f"# Instrumento de planejamento da arborização — {municipio}",
        "",
        "Entregável alinhado ao PlaNAU (Portaria GM/MMA nº 1.639/2026, DOU):",
        "meta nacional de 65% de moradores com >=3 árvores no entorno do",
        "domicílio até 2045 e 100% dos entes federativos com instrumento de",
        "planejamento da arborização urbana. Baseline nacional de 45,5%:",
        "INDÍCIO (fontes secundárias); não verificado no texto da Portaria",
        "acessado em 19/12/2026.",
        "",
        "## Bandas IBGE por face de quadra",
        "",
        "| banda | faces | moradores |",
        "|---|---|---|",
    ]
    for banda in BANDAS_IBGE:
        v = agregado["por_banda"][banda]
        linhas.append(f"| {banda} | {v['faces']} | {v['moradores']} |")
    linhas += [
        f"| **>=3 (3-4 + >=5)** | **{g['faces']}** | **{g['moradores']}** |",
        (f"| sem dado (sem passada) | {agregado['sem_dado']['faces']} | "
        f"{agregado['sem_dado']['moradores']} |"),
        "",
        (f"Denominador: {agregado['denominador_faces_com_dado']} faces com dado; "
        f"{agregado['denominador_moradores_com_dado']} moradores com dado. "
        f">=3 = {g['pct_faces']}% das faces; {g['pct_moradores']}% dos moradores."),
        "",
        "**Não comparar com o índice nacional** sem confirmar definição e",
        "denominador (moradores no entorno do domicílio x faces de quadra).",
        "Face sem passada é dado envelhecido, nunca ausência de árvore.",
        "",
        "## PMVA-SP",
        "",
        "Dez diretivas (SEMIL), incl. Arborização Urbana, planejamento e",
        "cobertura vegetal. Certificado Município VerdeAzul: limiar",
        "divergente entre páginas oficiais em 19/12/2026 — SEMIL: nota",
        "superior a 75; Agência SP: igual ou superior a 75. Confirmar na",
        "Resolução SEMIL nº 36/2024 antes de afirmar >=75.",
        "",
        f"Fontes (verificadas em {REFERENCIAS['verificado_em']}):",
        f"- {REFERENCIAS['planau_url']}",
        f"- {REFERENCIAS['pmva_url']}",
    ]
    return "\n".join(linhas) + "\n"
