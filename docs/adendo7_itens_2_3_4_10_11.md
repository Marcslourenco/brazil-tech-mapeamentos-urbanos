# ADENDO 7 — itens 2, 3, 4, 10, 11 (19/12/2026)

Princípio: zero dependência de documento por cidade; OSM+IBGE+visão+
Cemaden/INMET+Sentinel/Landsat no caminho crítico.

## Item 2 — IDs
501 `boca_lobo` (entrada na guia) e 502 `bueiro_tampa` (tampa/poço de
visita) mantidos; 503 `sarjeta_canaleta`, 504 `agua_parada`,
505 `erosao_solo` reservados na série, fora do baseline até auditoria
de licença; proposta 907–911 anulada (validador rejeita); 901
alagamento segue reservado. Taxonomy v3.

## Item 3 — Drenagem por visão
Ausência só com >=3 passadas com cobertura (default); oclusão reduz
confiança (`confianca_ajustada`); quatro estados + indeterminado, nunca
binário. Espaçamento só observado; déficit **PENDENTE** sem referência
declarada (norma/manual/local). Rede enterrada: "cadastro ausente".

## Item 4 — Bairros e faces
Unidade publicada: setor censitário e distrito/subdistrito oficial
IBGE. Bairro = aproximação não oficial rotulada. Denominador principal
Jaú: N=0 de M=9.084 faces oficiais (residencial 5.925); proxy OSM
7.595 camada separada. Portão Entorno/SIDRA 6591: PENDENTE casar
setores selecionados da pesquisa.

## Item 10 — Conformidade por config
`conformidade.py`: limiar por cidade em config, não hardcoded. Jaú:
fuste >=1,80 m altura e canteiro >=1,0 m² (Lei 3.830/2003), 1 árvore/
nova edificação Habite-se (Lei 5.249/2019) — valores do ADENDO 7,
verificação no compilado oficial **PENDENTE** (busca 19/12/2026 só
confirmou as leis via artigo SciELO; texto legal não lido). Déficit
2.107 = indicador ideal dos autores, não ilegalidade; 73/km, H'>4,
teto 15% = referência; SVMA/SP 2,0 m² = recomendação. Sem medição:
PENDENTE (F1.5/F8).

## Item 11 — Schema Silva Filho 2002
VERIFICADO SciELO 19/12/2026, Revista Árvore 26(5):629-642:
https://www.scielo.br/j/rarv/a/KtDyJNtBmFLkfPCxjGjfhPR/?lang=pt
Mapeamento e divergências em `schema_silva_filho.py` (I localização,
II dimensões, III biologia, IV entorno, V ações; espécie x indivíduo;
Iir fora do MVP).
