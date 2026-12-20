# Export alinhado a política federal/estadual — verificação 19/12/2026

## PlaNAU — VERIFICADO, narrativa (não obrigação legal)
Correção 20/12/2026: Portaria lida integralmente, sem sanção/prazo/condicionalidade. Export banda >=3 mantido por alinhamento ao indicador IBGE quesito 4.01 + diretriz 3-30-300, NÃO por obrigação legal. Resolução SEMIL 36: PENDENTE, não perseguir.
- Portaria GM/MMA nº 1.639, de 12/03/2026, DOU:
  https://www.in.gov.br/web/dou/-/portaria-gm/mma-n-1.639-de-12-de-marco-de-2026-692415392
  (acessada em 19/12/2026; texto via índice do DOU)
- Meta 7.1: 65% de moradores com três árvores ou mais no entorno do
  domicílio até 2045. Meta 7.3: 100% dos entes federativos com
  instrumentos de planejamento para a arborização urbana até 2045.
  Ciclo 2026–2045, revisões a cada cinco anos.
- Página MMA: https://www.gov.br/mma/pt-br/assuntos/meio-ambiente-urbano-recursos-hidricos-qualidade-ambiental/cidades-verdes-resilientes/areas-verdes-e-arborizacao-urbana/planau
- **Baseline 45,5%: INDÍCIO.** Não consta do texto da Portaria acessado;
  aparece em apresentações municipais e fontes secundárias. Não afirmar
  como verificado sem o documento técnico detalhado do MMA (art. 2º).

## PMVA-SP — VERIFICADO com divergência
- SEMIL: https://semil.sp.gov.br/verdeazuldigital/o-projeto/ (19/12/2026)
  Dez diretivas: Governança Ambiental, Adaptação às Mudanças Climáticas,
  Educação Ambiental, Saneamento Básico, Resíduos Sólidos, Qualidade do
  Ar e Mitigação de GEE, Biodiversidade, **Arborização Urbana**, Recursos
  Hídricos, Zoneamento Ecológico-Econômico.
- Certificado: SEMIL diz nota **superior a 75**; Agência SP diz **igual
  ou superior a 75**. Divergência registrada — confirmar na Resolução
  SEMIL nº 36/2024 antes de usar ">=75" em relatório externo.

## Export implementado
- `banda_ibge_ge3` em GeoJSON/CSV (além de 0/1-2/3-4/>=5).
- `export_politica.agregar_faces`: bandas + >=3 com denominador
  explícito (faces e moradores); sem passada = sem dado, nunca banda 0.
- `relatorio_instrumento`: instrumento de planejamento da arborização
  + seção PMVA. **Sem comparação Jaú x nacional** até confirmar
  definição/denominador (moradores/entorno x faces de quadra).
