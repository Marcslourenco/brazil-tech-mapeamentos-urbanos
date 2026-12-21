# ADENDO 10 A+B — vocabulário, conformidade Lei 3.830 e 4 réguas (21/12/2026)

Sem contato externo (R-GOV). Ausente = PENDENTE. Classificação:
VERIFICADO = fonte primária lida com URL/data; demais itens marcados.

## A1. Vocabulário obrigatório

O termo isolado, sem sufixo, é **proibido** em código/docs principais
(src, docs, taxonomy.yaml, README, testes) — teste automático varre
esses artefatos. Só existem dois termos:

| termo | significado | onde vive |
|---|---|---|
| `canteiro_calcada` | área/cova de plantio na calçada, em m² | atributo `canteiro_calcada_m2` da árvore em `posicao=calcada`; objeto do limiar legal de área |
| `canteiro_central` | faixa entre pistas | valor de `posicao`; entra no ledger calçada+canteiro_central |

Confundir os dois mistura conformidade legal (área mínima) com
denominador de contagem (posição). `posicao` com o termo isolado é
rejeitada na validação com instrução de escolha.

P4 (21/12/2026) — estado ≠ evento, antes fundidos num rótulo
aposentado (código 404, nunca reutilizar):

| termo | natureza | definição |
|---|---|---|
| `canteiro_calcada_vazio` (405) | estado observável numa passada | cova de calçada sem árvore, oportunidade de plantio; `classe_id` com `posicao=calcada`; não afirma que houve árvore nem remoção; toco presente não é cova vazia |
| `arvore_removida_sem_replantio` (406) | evento longitudinal derivado | árvore antes registrada ausente e sem replantio, confirmado em N passadas com cobertura (default N=3); vai em `tipo_evento`, nunca classe de detector/recorte |

Ausência/oclusão em menos de N passadas é `nao_observado` — oclusão
não é remoção.

## A2. Conformidade Jaú — Lei 3.830/2003 consolidada

VERIFICADO: texto consolidado lido em 21/12/2026 na Câmara de Jaú,
https://leis.camarajau.sp.gov.br/arquivos/consolidadas/3830-2003ordinaria-cons.html
Código: `conformidade.py` (`CONFIG_JAU`, `avaliar_conformidade`,
`avaliar_especie_proibida`); espécies em `adequacao_especies.py`.

- **Art. 6º, f:** `canteiro_calcada` mínimo de **0,25 m²** (limiar legal).
- **Art. 12, redação da Lei 5.159/2017:** tronco único **preferencial**
  de **2,00 m**. Preferencial não é mínimo: abaixo dele o status é
  `abaixo_do_preferencial`, nunca ilegalidade automática.
- **Art. 7º, parágrafo único, a:** inventário quali-quantitativo
  atualizado é **dever da Prefeitura**. O produto serve a esse dever;
  não o transfere nem o cumpre sozinho.
- **Art. 19, V–IX:** proibições de plantio em vias; **tulipa-africana
  e leucena** vedadas também em área particular urbana.
  **Leitura do trecho "vias" quanto a `canteiro_central` = PENDENTE**:
  não afirmar que a proibição alcança, nem que não alcança,
  `canteiro_central` (status
  `PENDENTE_leitura_art19_vias_vs_canteiro_central`).
- Valores antigos **1,80 m / 1,0 m² estão SUPERADOS** (ADENDO 7, sem
  leitura do texto). 1,0 m² permanece só como corte de medição dos
  autores do censo Fatec (11% dos `canteiro_calcada` acima dele);
  SVMA/SP 2,0 m² é recomendação da capital, não lei de Jaú.
- Lei 5.249/2019: 1 árvore por **nova** edificação (Habite-se);
  déficit 2.107 contra ideal dos autores não é ilegalidade.

## A3. Histórico Plano Diretor de Jaú

- **LC 277/2006** (Plano Diretor) e **LC 389/2010** (alterações,
  UDP 01–09): constam na página oficial; PDFs analisados não
  comprovam vigência atual e não trazem inventário arbóreo, espécies
  nem meta quantitativa.
- **LC 578/2020:** declarada **inconstitucional**
  (ADI 2036117-24.2021.8.26.0000). Não usar como norma vigente.
- Constante em código: `conformidade.HISTORICO_PLANO_DIRETOR_JAU`.

## B1. Tabela das 4 réguas — conflito é de definição, não de número

As quatro réguas medem coisas diferentes; **nenhuma substitui outra**
e divergência entre elas não é erro de nenhuma.

| # | régua | numerador | denominador (unidade) | valor Jaú conhecido | o que NÃO prova |
|---|---|---|---|---|---|
| 1 | Presença IBGE Entorno | moradores em face com árvore; banda por face | moradores / faces de quadra (inclui `canteiro_central`) | 95,65% dos moradores (SIDRA 6591) | densidade, qualidade, conformidade; presença alta coexiste com déficit |
| 2 | Densidade só-calçada Fatec UDP 01 | árvores de calçada (1.870; déficit 2.107 vs ideal dos autores; 137 quadras) | **metros** de calçada percorrida — PENDENTE de confirmação | contagem publicada; densidade só com metros declarados | total da cidade; exclui `canteiro_central` e praças; ano de campo 2017-18 **PENDENTE**, não afirmado |
| 3 | Conformidade individual Lei 3.830/2003 | indivíduos conforme art. 6º f / art. 12 / art. 19 | indivíduos medidos (sem medição = PENDENTE) | limiares verificados; medição de campo pendente da rota | adequação técnica (SVMA 2,0 m² é recomendação); tronco preferencial não é mínimo |
| 4 | Cobertura de área NDVI/copa | área acima do limiar espectral ou sob copa classificada | área total (m²), por sensor/método/ano declarados | Jaú: 44,6% da área com NDVI ≥ 0,3 (Sentinel-2, F8-lite) | copa de outra cidade; ver proibição B3 |

Precedente de método (não é número de Jaú): inventário amostral de
Ribeirão Preto (2022) mediu 92 árvores/km de calçada e 99 vazios/km
sobre 290.800 m amostrados — denominador em metros, método amostral
aceito por prefeitura paulista (`docs/b5_b9_contagem_intervalo_qa_amostral.md`).

## B2. Dois ledgers, denominadores em metros

`schema_evento.denominadores_posicao` mantém **dois ledgers que nunca
se somam nem se misturam**:

1. `ledger_so_calcada_fatec` — só `posicao=calcada`; comparável à
   régua 2. Denominador: metros de calçada percorrida.
2. `ledger_calcada_canteiro_central_ibge` — calçada +
   `canteiro_central`; comparável à régua 1 (IBGE Entorno).
   Denominador: metros do percurso correspondente.

Regras: denominador de densidade é sempre declarado em **metros**
(árvores/100 m e árvores/km são derivações); sem metros
medidos/declarados, densidade = **PENDENTE**, nunca estimada;
`praca`/`outra_area_publica` fora dos dois ledgers (denominador
próprio, ver ledger de áreas do ADENDO 10 D); sem posição = PENDENTE
fora dos dois. Contagem com intervalo PISO/TETO (B5) aplica-se
dentro de cada ledger, sem cruzar ledgers.

## B3. Proibição NDVI × Ribeirão

**Proibido** comparar "44,6% da área com NDVI ≥ 0,3" (Jaú, Sentinel-2)
com cobertura de copa de Ribeirão Preto (23,58% em 2012, WorldView-2
classificado; 12,7% em 2021, Planet/EVI). Fração de área acima de
limiar de índice espectral ≠ fração de área sob copa classificada;
sensor, método e ano diferem. Comparação Jaú × Ribeirão fica
**PENDENTE** até haver classificação copa/não-copa em Jaú com método
declarado. Idem: não afirmar 30% da regra 3-30-300 a partir de NDVI.

## B4. Pendências declaradas

- Ano de campo do censo Fatec UDP 01 (2017-18 citado): **PENDENTE**.
- Metros de calçada do censo UDP 01 e perímetro quadra-a-quadra: **PENDENTE**.
- Alcance de "vias" (art. 19) sobre `canteiro_central`: **PENDENTE**.
- Medição de `canteiro_calcada_m2`/tronco em campo: **PENDENTE** da rota.
