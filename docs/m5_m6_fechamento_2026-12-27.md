# M5+M6 (27/12/2026) — poste/full-frame fechado; supressão de duplicatas implementada

Sem commit (coordenador commita), sem contato externo/pagamento (R-GOV),
nada apagado, nada entrou em treino. Held-out Luiz Zanola usado só como
teste/validação da supressão.

## M5.1 Manifesto de dedup do poste_caido — completo (VERIFICADO)

`docs/poste_caido_duplicatas_removiveis_2026-12-24.csv`: 1.040 linhas de
dados, todas `train`, arquivos removíveis únicos (1.040), 396 keepers
únicos, SHA-256 preenchido em todas. Nível 1 (mesmo nome-base): 909 imagens
/ 1.470 caixas; nível 2 (+dHash entre bases, revisar): 131 / 204 — bate com
`docs/itemF_resumo_2026-12-24.json` e com o fechamento do item F. Único
campo vazio: `motivos` da linha do cluster 9
(`f12_broken-pole_00580.jpg`, nível 2) — cosmético, o nível declara o
critério; não alterado para não reescrever manifesto alheio sem necessidade.

**Nada foi apagado.** Remoção efetiva é no próximo dataset versionado (v5),
com aprovação: nível 1 direto, nível 2 só após revisão visual.

## M5.1b Full-frame identificado por arquivo — manifesto novo

Faltava o registro por arquivo dos full-frame. Criado
`docs/full_frame_manifesto_2026-12-27.csv` (script reproduzível:
`tools/m5_manifesto_full_frame_2026-12-27.py`; critério w ≥ 0,999 e
h ≥ 0,999 nos labels do dataset bruto de 14 classes, leitura integral
train+val em 27/12/2026): 1.051 caixas full-frame.

| classe | train | val |
|---|---:|---:|
| entulho_construcao | 62 | 16 |
| arvore_caida | 17 | **0** |
| lixo_irregular | 6 | 4 |
| poste_caido | 4 | **0** |
| placa_danificada (aposentada, fora do F1.2) | 858 | 84 |

Os 4 full-frame de poste_caido são todos de **train** e são 2 fontes ×
(original + `_augflip`), mesma geometria (0,5 / 0,499937 / 1,0 / 0,999874),
2 caixas de poste por arquivo:

- `f12_broken-pole_02390.jpg` e `f12_broken-pole_02390_augflip.jpg`
- `poste_caido__POSTEEEEEES-CAIDOS-58-_png_jpg.rf.222e9e13c17557725de502da75305687.jpg`
  e o seu `_augflip`

Cruzamento com o manifesto de dedup: 3 dos 4 já estão como removíveis
(o par `f12_broken-pole_02390*` no cluster 50 e o `_augflip` do
POSTEEEEEES-58), mas o **keeper do cluster 50 é o próprio arquivo
full-frame** `poste_caido__POSTEEEEEES-CAIDOS-58-_png_...jpg` — ou seja,
dedup sozinho não elimina o full-frame do poste; no v5 ele precisa ser
removido/reanotado explicitamente (status registrado no manifesto novo:
`remover_ou_reanotar_no_v5_com_aprovacao`).

## M5.2 AP50 sem full-frame entulho/lixo — já fechado em 24/12, conferido

Método reproduzível existente: `tools/itemF_val_canonico_2026-12-24.py`
(`model.val` canônico, imgsz 640, conf 0,001, NMS IoU 0,7, max_det 300,
labels 14→13, subconjunto = val menos imagens com caixa full-frame da
classe), saídas em `docs/itemF_val_canonico_2026-12-24.json` e
`docs/itemF_resumo_2026-12-24.json`, fechamento em
`docs/fechamento_itemF_manchete_2026-12-24.md`. Conferência de 27/12 contra
os labels locais (leitura integral): entulho val 248 GT / 16 FF; lixo val
517 GT / 4 FF — idêntico ao registrado. Controle do recálculo no val
completo reproduziu o publicado ao dígito (entulho 0,741740; lixo 0,815101).

| classe | val completo | sem imagens FF | portão | segue? |
|---|---:|---:|---|---|
| entulho_construcao | 0,742 | **0,721** | 0,40 (não crítica) | sim |
| lixo_irregular | 0,815 | **0,812** | 0,60 (crítica) | sim |

Média simples das 8 com os valores sem FF: 0,662 (recalculada dos 8 AP50
do JSON: 0,6625). **"5 de 8" segue.**

Segue **parcialmente inflado** (INDÍCIO, ressalvas do item F conferidas nos
labels): (i) o treino continua contaminado — entulho train 62 FF, lixo 6,
arvore_caida 17, poste 4; tirar FF do val não descontamina os pesos;
(ii) restam caixas enormes no val sem FF: entulho 74/232 GT com área > 0,8
(31,9%), lixo 64/513 (12,5%) — close-up de origem, mais fácil que cena de
rua. Sem FF ≠ validação de rua; aceitação segue sendo held-out.

## M5.3 arvore_caida e poste_caido sem full-frame — idêntico por construção

VERIFICADO na leitura integral dos labels (27/12): arvore_caida val 265 GT
/ **0 FF**; poste_caido val 831 GT / **0 FF**. O subconjunto "val sem
imagens full-frame da classe" é o próprio val completo, logo o AP50 sem FF
é o já calculado no recálculo canônico de 24/12, sem necessidade de rodar
de novo: **arvore_caida 0,412; poste_caido 0,548** — ambos abaixo do
portão crítico de 0,60, como já declarado. O full-frame dessas duas
classes é só de treino (17 e 4): contamina peso, não a métrica do val.

## M6 Supressão de duplicatas de árvore — implementada

Novo módulo `src/brazil_tech_mapeamentos/supressao_duplicatas.py`
(implementação própria, sem código de terceiro; não altera pipeline de
contagem/fusão). Mesma classe apenas; mantém a de maior confiança; suprime
se **contenção** (interseção/área da menor caixa) ≥ `limiar_contencao`
(padrão **0,80**) ou **IoU** ≥ `limiar_iou` (padrão **0,50**), ambos
parametrizáveis. Justificativa do 0,80, medida nas detecções v3 salvas das
fotos do held-out (`f1/arvore_colapsada_v3/resultados/eval_depois_v3.csv`):
duplicatas conhecidas com contenção 0,930–1,000; vizinhas distintas de
grupo ≤ 0,632 (nº 75) e ≤ 0,202 (nº 40). Ponto de partida, PENDENTE
calibração em mais ruas. Toda suprimida volta registrada (mantida, motivo,
contenção, IoU) — nada descartado em silêncio.

Resultado nas fotos conhecidas (detecções v3 salvas, sem rodar modelo):

| foto | piso conf | antes | depois | leitura |
|---|---:|---:|---:|---|
| mamoeiro nº 45 | 0,25 | 3 | **2** | caixa 0,260 contida 0,998 na de 0,296 → suprimida |
| mamoeiro nº 45 | 0,10 | 4 | **2** | idem + caixa 0,225 contida 1,000 na principal |
| palmeira nº 23 | 0,25 | 2 | **2** | caixas **disjuntas** (contenção 0): geometria não suprime — limite declarado |
| palmeira nº 23 | 0,10 | 5 | **4** | caixa 0,105 contida 0,930 na de 0,448 → suprimida |
| grupo nº 75 (2 fotos) | 0,25 e 0,10 | 2/2/3 | iguais | nenhuma vizinha suprimida |
| grupo nº 40 | 0,25 / 0,10 | 1 / 7 | iguais | nenhuma vizinha suprimida |

Ou seja: a supressão resolve a duplicata contida (mamoeiro) sem colapsar
grupo; a duplicata disjunta da palmeira ≥ 0,25 **não** é resolvida por
geometria (pode ser fundo/outra árvore) — segue como problema de
classificação/fusão, não mascarado aqui.

Testes: `tests/test_supressao_duplicatas.py` (7 sintéticos + 3 das fotos,
com skip declarado se o CSV privado v3 não existir no ambiente).
pytest não está instalado neste ambiente (sistema nem `f1/.venv-sam`) e
nenhuma instalação nova foi feita; os 10 testes foram executados com
runner próprio em `/tmp` (stub mínimo de `approx`/`raises`/`skipif`):
**10 passaram, 0 falharam, 0 pulados** (as fotos rodaram — CSV presente).
Ruff (`f1/.venv-sam/bin/ruff`) nos 3 arquivos novos: **All checks passed**.
Rodar `pytest tests/test_supressao_duplicatas.py` no ambiente do
coordenador/CI segue recomendado como confirmação formal (PENDENTE só essa
confirmação; o conteúdo dos testes já executou integralmente).

## Pendências

- v5 (com aprovação): aplicar manifesto de dedup nível 1 (909), revisar
  nível 2 (131) + 4 pares cross-split; remover/reanotar os 109 full-frame
  das classes de problema (manifesto novo), incluindo o keeper full-frame
  do poste.
- Calibrar limiar de contenção 0,80 em mais ruas antes de uso em contagem.
- Duplicata disjunta (palmeira) e subcontagem em grupo seguem abertas —
  fusão/classificação, fora do M6.
