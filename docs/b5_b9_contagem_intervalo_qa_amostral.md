# B5/B9/D/E/F/G — contagem com intervalo, QA amostral e correções (20/12/2026)

Objeção do contratante aceita: revisão humana por árvore em produção é
inviável; nenhuma prefeitura paga isso. Este documento substitui o B5
anterior e registra D/E/F/G. Código: `fusao_contagem.py` + testes.

## B5 — fusão entre passadas sem fila humana de contagem

- Par incerto (mesma árvore ou duas?) não vai para revisor. Publica-se
  contagem com **intervalo**: PISO = fundir todos os incertos; TETO =
  separar todos; estimativa pontual por regra automática declarada antes de
  medir (regra `b5-v1`: funde se prob. automática de mesmo objeto ≥ 0,5).
- **Largura do intervalo = KPI de qualidade**, reduzida por engenharia
  (protocolo ida-e-volta, câmera para frente, GPS, discriminador visual),
  nunca por contratação de revisor.
- Uso do limite por finalidade: **déficit/plantio = PISO** (não superestimar
  o que existe); **risco = TETO** (não subestimar exposição).

## B9 — QA por amostra, não censo de revisão

Auditoria amostral de N trechos uma vez por cidade → erro, viés, fator de
correção e intervalo publicados (`qa_amostral`). Re-amostrar só em mudança
material: modelo, cidade ou estação.

Precedente municipal VERIFICADO em 20/12/2026 no PDF oficial: *Inventário
Amostral da Arborização de Acompanhamento Viário… de Ribeirão Preto (SP):
Documento Síntese*, Secretaria Municipal do Meio Ambiente, **março de 2022**
(contrato 316/2020 com Ecossis; coleta 12/03–30/11/2021).
https://ftp.coderp.sp.gov.br/portal/pdf/ambiente18202205.pdf
Percentuais lidos no PDF antes de uso público: amostra de **10% da malha
viária** (290,8 km lineares, 80 parcelas amostrais), 26.669 indivíduos
(92/km de calçada), 28.811 vazios arbóreos (99/km) e índice de cobertura
vegetal de **12,71%** do perímetro urbano (Planet NCIFI 4,7 m, EVI,
21/10/2021; estratos arbustivo+arbóreo). Método amostral é, portanto,
aceito e já executado por prefeitura paulista — citar como método, não como
número de Jaú.

## D — proibido comparar NDVI de Jaú com copa de Ribeirão

**Proibido** comparar "44,6% da área com NDVI ≥ 0,3" (Jaú, Sentinel-2,
F8-lite) com cobertura de copa de Ribeirão Preto (**23,58%** em 2012,
WorldView-2 classificado; **12,7%** em 2021, Planet/EVI — ver B9). Métricas
distintas: fração de área acima de limiar de índice espectral ≠ fração de
área sob copa classificada. Comparação Jaú × Ribeirão fica **PENDENTE** até
haver classificação copa/não-copa em Jaú com método declarado.

## E — alerta crítico: produto prioriza, não certifica

"Revisão humana nomeada" em alerta crítico = **confirmação em campo pela
equipe da concessionária/prefeitura**, no fluxo que ela já executa. Não é
revisor nosso nem etapa nova do cliente. O produto prioriza; não certifica.

## F — filas são curadoria de treino, não operação do cliente

As filas de placas/frutíferas/plant-Tree são **curadoria de treino nossa e
única**, rotuladas como custo de construção; fora de qualquer treino até
aprovação. Confirmação cidadã (A6) **eleva confiança; nunca é
pré-requisito** da contagem.

## G — regra 3-30-300 (Konijnendijk)

Os "30% de cobertura" são a regra **3-30-300** de Cecil Konijnendijk
(2021; J. For. Res. 34:821–830, 2022, DOI 10.1007/s11676-022-01523-z,
verificado em 20/12/2026): **3** árvores bem estabelecidas visíveis de cada
casa/escola/trabalho; **30%** de copa arbórea em cada bairro; **300 m** até
área verde pública de qualidade (≥ 0,5 ha). Diretriz de planejamento
baseada em evidência — **não é norma OMS nem lei**. Relação com o PlaNAU: o
pilar "3 árvores" conversa com a meta de moradores com ≥3 árvores no
entorno do domicílio (Portaria GM/MMA 1.639/2026); os 30% são copa por
bairro, métrica que só medimos após classificação copa/não-copa (item D) —
não afirmar 30% a partir de NDVI.
