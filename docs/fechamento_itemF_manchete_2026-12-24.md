# Item F (24/12/2026) — manchete fechada: segue 5 de 8, mesmo sem full-frame

Ordem de Marcos, item F. Sem dado novo, sem treino, nada apagado, sem
commit. Scripts: `tools/itemF_manchete_2026-12-24.py` (prefixos, poste,
diagnóstico por predições) e `tools/itemF_val_canonico_2026-12-24.py`
(AP50 oficial). Saídas: `docs/itemF_resumo_2026-12-24.json`,
`docs/itemF_val_canonico_2026-12-24.json`,
`docs/poste_caido_duplicatas_removiveis_2026-12-24.csv` (1.040 linhas).
Ambiente: venv anterior `f1/.venv-sam` (ultralytics 8.4.241, torch
2.15.0+cpu); Python do sistema sem ultralytics, nenhuma instalação nova.

> ## ⚠ ALERTA URGENTE — 3 classes abaixo do portão: NÃO prometer alerta
>
> **arvore_caida 0,412 · poste_caido 0,548 · fumaca_incendio 0,518**
> (mAP50 de origem F1.2, portão de classe crítica 0,60). São justamente
> classes de alerta urgente e as três estão abaixo. **Nenhum alerta
> automático deve ser prometido nessas classes** com o modelo atual —
> no máximo, fila de revisão humana rotulada como detecção não
> confirmada. fumaca_incendio ainda **regrediu** vs baseline
> (0,549 → 0,518, −0,031) apesar de mais instâncias: a base D-Fire foi
> subamostrada a **678 de 21.527 por teto, sem critério de qualidade**
> (correção registrada em 19/12) — é problema de dado/seleção, não de
> limiar. poste_caido tem n efetivo muito menor que o nominal (item 3).
> Origem não é aceitação: held-out de rua segue sendo o critério.

## 1. AP50 sem imagens full-frame — entulho 0,721, lixo 0,812; placar 5 de 8

Mapeamento confirmado: dataset bruto v4 tem 14 classes
(`entulho_construcao`=11, `lixo_irregular`=8, `poste_caido`=7,
`placa_danificada`=9); o modelo F1.2 tem 13 (placa removida no notebook
`treino_f12.ipynb` célula 10, classes >9 renumeradas −1), logo no modelo
entulho=10, lixo=8, poste=7. Critério full-frame exato da auditoria
anterior (`auditoria_bbox.py`): **w ≥ 0,999 e h ≥ 0,999** (sem exigência
de centro; na prática as caixas são 0,5/0,5/1,0/1,0). Contagens
reproduzidas: entulho val 16/248 caixas full-frame, lixo val 4/517.
Cada imagem full-frame dessas classes contém só essa caixa (conteúdo
único verificado) — excluir a imagem não remove GT de outra classe.

Método oficial (VERIFICADO): `model.val` canônico replicando a origem
(notebook célula 16: `imgsz=640`, defaults conf=0,001, NMS IoU=0,7,
max_det=300; aqui batch=4, workers=0, CPU), labels remapeados 14→13,
subconjunto = **val completo menos as imagens com caixa full-frame da
classe** (mantém o universo de FP das demais imagens). Controle: no val
completo o recálculo reproduz o publicado ao dígito em entulho
(0,741740) e lixo (0,815101).

| classe | val completo (publicado = recálculo) | sem imagens FF | imagens / GT sem FF | delta | ≥0,60? | portão da classe |
|---|---:|---:|---|---:|---|---|
| entulho_construcao | 0,742 | **0,721** | 2.168 / 232 | −0,021 | sim | 0,40 (não crítica) — passa |
| lixo_irregular | 0,815 | **0,812** | 2.180 / 513 | −0,003 | sim | 0,60 (crítica) — passa |

**Manchete fechada: segue 5 de 8** (galhos_fios 0,733; lixo_irregular
0,812 sem FF; mato_alto 0,659; entulho_construcao 0,721 sem FF;
buraco_asfalto 0,896 — contra arvore_caida 0,412; poste_caido 0,548;
fumaca_incendio 0,518). Média simples das 8 com os dois valores sem FF
substituídos: **0,662** (era 0,665 com os valores contaminados; média
das métricas por classe, não recálculo de mAP geral). O asterisco do
entulho na manchete anterior sai: o número limpo é 0,721, não 0,742.

Ressalvas que continuam valendo:

- Sem full-frame ≠ validação de rua. Restam caixas enormes no val:
  entulho 74/232 GT com área >0,8 mesmo sem as FF (31,9%); lixo
  64/513 (12,5%). Close-up de dataset de origem continua inflando
  facilidade vs cena de rua.
- O **treino** segue contaminado (entulho train 62 FF, lixo train 6 FF):
  tirar FF do val não descontamina os pesos. Remover/reanotar antes do
  v5, como já ordenado.
- Diagnóstico por predições (`predict` + AP trapézio 101 pontos,
  classes=[8,10], no JSON): entulho sem FF 0,702, lixo 0,812; nas
  imagens FF isoladas, AP 0,941 (entulho, 15/16 TP em conf≥0,25) e
  0,995 (lixo, 4/4) — confirma que FF era quase trivial. O nível do
  método por predições subestima entulho vs val canônico já no val
  completo (0,723 vs 0,742; causa não isolada — HIPÓTESE: max_det=300
  entre classes e/ou fórmula de AP), mas o delta sem FF é consistente
  (−0,021 vs −0,021 canônico). Número oficial é o do `model.val`.
- No recálculo canônico completo, arvore_grande (0,874 vs publicado
  0,879) e arvore_muito_grande (0,918 vs 0,931) divergem do publicado;
  fora do escopo do item F, registrado sem correção — portes seguem
  VOID de qualquer forma.

## 2. Prefixo de origem: não codifica origem em entulho/lixo

Prefixo = nome do arquivo antes de `__`. Resultado: **100% um único
prefixo** (o nome da própria classe) nas duas classes — o prefixo não
separa fonte/subconjunto, diferente dos `f12_*` de poste/caída/fumaça.
Origem fina não é recuperável do nome; o que dá para decompor é o
padrão depois do `__` (nome-base sem `.rf.<hash>`):

| classe / recorte | n | prefixo (train/val) | padrão após `__`: numérico | texto/outro | uuid |
|---|---:|---|---:|---:|---:|
| entulho total | 992 | entulho_construcao 992 (744/248) | 554 (55,9%) | 438 | — |
| entulho área >0,8 | 367 (37,0%) | entulho_construcao 367 (277/90) | 256 (69,8%) | 111 | — |
| entulho full-frame | 78 (7,9%) | entulho_construcao 78 (62/16) | 57 (73,1%) | 21 | — |
| lixo total | 1.835 | lixo_irregular 1.835 (1.318/517) | 68 | 1.438 | 329 |
| lixo área >0,8 | 217 (11,8%) | lixo_irregular 217 (149/68) | 6 | 139 | 72 |
| lixo full-frame | 10 (0,5%) | lixo_irregular 10 (6/4) | 0 | 5 | 5 |

Leitura (INDÍCIO): em entulho, caixa gigante/full-frame concentra no
subconjunto de nome numérico (`00093_jpg.rf.…`): 73% das FF vs 56% do
total — compatível com subconjunto de classificação misturado, mas o
nome não prova a fonte; tratar os 78 FF + revisão dos >0,8 numéricos
antes do v5. Em lixo, FF é resíduo pequeno e espalhado (uuid/texto).

## 3. poste_caido: duplicata é fonte repetida no train, não arquivo idêntico

Universo: imagens com caixa poste_caido (conteúdo único, sem outras
classes) — train 1.436 imagens/2.322 caixas; val 526/831.

- **SHA-256 de imagem: 0 duplicatas** (1.962 hashes únicos em 1.962
  imagens; hash+geometria também 0 excesso). Não há arquivo repetido.
- **Geometria sozinha: 2.448 únicas / 3.153 caixas** (excesso 705;
  train 1.619/2.322, val 830/831). Geometria repetida em imagem
  distinta não prova duplicata — não é critério de remoção isolado.
- A duplicação real é **mesma fonte com nomes/versões distintas**:
  nome-base (sem prefixo, sem `.rf.<hash>`, sem `_augflip`) colapsa o
  train de 1.436 para **527 fontes** (718 imagens são `_augflip` só do
  train; val sem nenhuma duplicata de nome-base). Somando dHash exato
  normalizado para flip entre bases distintas (ex.: `f12_broken-pole_*`
  ≡ `poste_caido__IMG_*`, mesmo acervo com outro nome), os clusters
  caem para **396 fontes efetivas no train**.

Manifesto `poste_caido_duplicatas_removiveis_2026-12-24.csv` (1.040
linhas, nada apagado; keeper = não-augflip, prefixo poste_caido, mais
caixas, nome estável), em dois níveis:

| nível | critério | removíveis train | n efetivo train | n efetivo val |
|---|---|---:|---|---|
| 1 | mesmo nome-base (fonte provada pelo nome) | 909 imagens / 1.470 caixas | **527 imagens / 852 caixas** | 526 / 831 (inalterado) |
| 2 | + dHash exato entre bases (revisar visualmente) | +131 imagens / 204 caixas | **396 imagens / 648 caixas** | 526 / 831 (inalterado) |

Ou seja: o n nominal de treino do poste (2.322 caixas) é **2,7× o
efetivo nível 1 e 3,6× o nível 2** — augmentation/versões Roboflow
embutidas, não cenas novas. Para o v5: dedup nível 1 direto (augmentação
volta a ser do treinador), nível 2 só após revisão visual das 131
(dHash 9×8 exato pode colidir em cenas parecidas). Val está limpo de
duplicata interna; restam **4 pares suspeitos cross-split** por dHash
próximo (Hamming 3–4, bases distintas: val IMG_8435×train IMG_8564,
IMG_8511×IMG_8594, POSTEEEEEES-CAIDOS-2×IMG_8431,
POSTEEEEEES-CAIDOS-35×IMG_8735, cada um também contra o `_augflip` do
train) — INDÍCIO de mesma cena, não prova de vazamento; revisar antes
do v5 e, se confirmar, tirar do train (nunca do val já publicado sem
declarar).

## 4. Fechamento

- Manchete vigente: **5 de 8 no portão, média simples 0,662**, com
  entulho 0,721 e lixo 0,812 já sem full-frame no val. Sem asterisco.
- As 3 abaixo do portão são as de alerta urgente (destaque no topo):
  não prometer alerta em arvore_caida, poste_caido e fumaca_incendio.
- Antes do v5, nesta ordem de evidência: remover/reanotar FF de
  entulho/lixo/caída/poste (train incluído); dedup poste nível 1
  (909) e revisão nível 2 (131) + 4 pares cross-split; fumaça exige
  seleção de dado com critério, não mais teto cego do D-Fire.
- Limite: tudo é val de origem. Aceitação continua sendo held-out de
  rua; nenhum número deste fechamento autoriza operação.
