# Posição, denominadores, Zenodo E1 — 20/12/2026

## (a) Mapa código↔índice no data.yaml versionado

`docs/f1/data_proximo_14classes.yaml` (v2, gerado por
`modelo_indices.gerar_data_yaml`): além de `names`, grava
`mapa_codigo_catalogo` (índice: código) e `mapa_id_catalogo`
(código: id) no próprio arquivo — **13: 310 / 310: placa_sinalizacao**
legível sem outro arquivo. O data.yaml do modelo atual F1.2
(`data_f12_13classes.yaml`, SHA pareado no manifesto) **não foi
reescrito**, para não quebrar o pareamento por hash.

## (b) Zenodo Basic Traffic Sign — distribuição (contagem direta no ZIP, 20/12/2026)

2.265 imagens JPG (train 1.959, valid 187, test 119), 2.444
instâncias, 1 label vazio. Só 6 classes, todas de **regulamentação**
(série R do CONTRAN):

| classe | instâncias | % |
|---|---|---|
| R-25b | 1.356 | 55,5 |
| R-25a | 712 | 29,1 |
| R-4b | 124 | 5,1 |
| R-3 | 105 | 4,3 |
| R-4a | 102 | 4,2 |
| R-26 | 45 | 1,8 |

**Declaração:** com esse dado, o E1 (`placa_sinalizacao` 310) **não
cobre advertência (série A) nem indicação** — só regulamentação, e
concentrado em R-25a/R-25b (84,6% das instâncias). Cobertura de
advertência/indicação depende do Placas BR (68 classes CONTRAN,
candidato pós-cota Roboflow) e da rota. Nada em treino sem revisão;
proveniência upstream não verificada (derivado de 4 datasets
Roboflow + augmentation), CC BY 4.0 do depósito Zenodo
(DOI 10.5281/zenodo.17900512), SHA256 registrado no registry.

## Campo `posicao`

`posicao ∈ {calcada, canteiro_central, praca, outra_area_publica}`
por árvore/detecção (`schema_evento.POSICOES`). Ausente = PENDENTE,
fora de qualquer denominador.

**Vocabulário (ADENDO 10 A):** o termo isolado, sem sufixo, é
**proibido** em código/docs principais. `canteiro_calcada` = área/cova
de plantio na calçada (m², atributo `canteiro_calcada_m2`, **não** é
posição); `canteiro_central` = faixa entre pistas (posição).

**Dois ledgers, nunca misturados**
(`schema_evento.denominadores_posicao`), denominador de densidade
sempre em **metros** percorridos do respectivo ledger (km é só
apresentação derivada; sem metros declarados, densidade PENDENTE):

- **Ledger só-calçada** — comparável ao censo Fatec UDP 01:
  **1.870 árvores, déficit 2.107 vs ideal dos autores, SÓ-CALÇADA**,
  exclui `canteiro_central`. Metros de calçada do censo e ano de
  campo (2017-18 citado) = **PENDENTE**, não afirmados.
- **Ledger calçada+canteiro_central** — comparável ao IBGE Entorno
  (face de quadra + `canteiro_central`).
- `praca` e `outra_area_publica` fora dos dois ledgers.

## Protocolo de captura (canteiro_central)

No trânsito brasileiro o `canteiro_central` fica à **esquerda**;
câmera só à direita não o vê. Em avenidas: enquadramento mais
aberto para incluir o `canteiro_central`. Oclusão por tráfego em vias de
várias faixas = **limite de cobertura declarado** (dado envelhecido/
sem cobertura, nunca ausência).

## Risco por posição

Posição muda a classe de risco, não só a contagem
(`adequacao_especies.risco_por_posicao`): manga/abacate na calçada =
risco pedestre (queda de fruto); no `canteiro_central` = risco
pedestre menor, mas fruto em pista = risco de derrapagem.

## Biodiversidade — HIPÓTESE, não fato

64% dos indivíduos de exóticas; resedá+alfeneiro = 764/1.870 =
40,9% (censo Fatec UDP 01). Mecanismo documentado em literatura
(recursos florais/frutíferos para fauna em nativas indicadas), mas
**sem levantamento de aves/polinizadores em Jaú não se afirma
causalidade**. Indicador de nativas frutíferas por face: pós-MVP
(depende de ID de espécie).

**Ressalva do artigo:** origem por espécie soma 120 vs 118
declarado — registrar a divergência ao citar, não propagar.

## Plantio

Convergir para nativas de fruto pequeno: pitanga e goiaba no MVP
(goiabeira segue manejo_risco na classificação das 7 por CPFL
4.2.3 — convergência é direção declarada, não recomendação
automática); pós-MVP jabuticaba, araçá e uvaia (mirtáceas).
**Nunca recomendar plantio de manga ou abacate em calçada.**
