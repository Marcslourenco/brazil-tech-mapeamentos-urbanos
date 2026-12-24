# Diagnóstico árvore — auditoria de caixas, colapso de classe, zero-shot (24/12/2026)

Ordem de Marcos executada na sequência: auditoria de caixas → colapso +
retreino → diagnóstico zero-shot. **Nenhum dado novo coletado.** Held-out
Luiz Zanola (campo = verdade) e vídeo seguem **fora de qualquer treino**;
fila plant/Tree 174 segue **fora** (não aprovada). R-GOV integral, custo
zero. LGPD: nenhum frame/foto neste documento, só contagens.

## 1. Auditoria de caixas dos 5 portes — DEFEITO DE DADO, não domínio

Dataset de treino/val F1.2 v4
(`f1/v4_work/dataset_unificado_v4`, privado), classes 0–4, leitura
integral dos labels:

| classe | train | val | caixa (cx, cy, w, h) — idêntica em 100% | área rel. | >80% | full-frame |
|---|---|---|---|---|---|---|
| arbusto | 51 | 9 | 0,500, 0,500, 0,400, 0,400 | 0,160 | 0 | 0 |
| arvore_pequena | 51 | 9 | 0,500, 0,500, 0,400, 0,500 | 0,200 | 0 | 0 |
| arvore_media | 51 | 9 | 0,500, 0,500, 0,450, 0,600 | 0,270 | 0 | 0 |
| arvore_grande | 51 | 9 | 0,500, 0,500, 0,500, 0,700 | 0,350 | 0 | 0 |
| arvore_muito_grande | 51 | 9 | 0,500, 0,500, 0,600, 0,800 | 0,480 | 0 | 0 |

Não é full-frame como as placas — é pior de diagnosticar: **gabarito fixo
centrado por classe**. Uma única caixa por imagem, centro sempre
(0,5, 0,5), tamanho constante por classe. A caixa não foi desenhada
sobre a árvore: o tamanho da caixa **codifica a classe**. Consequências:

- O mAP50 de origem dos portes (0,93–1,00) é **tautologia**: o modelo
  aprende "objeto centrado ocupando X% do quadro" e a validação, com o
  mesmo gabarito, confirma. Não mede localização nem porte.
- Em rua real (árvore na borda, copa truncada, várias por quadro, escala
  variando com a distância) não há o que disparar: 0/27 no vídeo e falha
  também nas fotos paradas é o comportamento esperado desse treino.
- Diagnóstico corrigido: **defeito de dado + erro de desenho de classe**
  (item 2). "Falha de domínio" fica substituído por esta causa; domínio
  pode existir além dela, mas não é a explicação primária nem foi isolado.

**Origem dos rótulos:** ZIP local `f1/datasets/dataset_yolov8.zip`
(SHA-256 `c1a0fe01…4647`), 300 imagens 1024×1024/1024×1536, 60/classe,
só train (`val: images/train` no yaml), sem README/proveniência Roboflow,
licença PENDENTE (auditoria 14/12/2026). Os labels **já vieram assim no
ZIP** (5 linhas únicas no arquivo inteiro, 60 repetições cada);
`limpar_datasets.py` só remapeou índices e re-splitou 85/15 (51+9) —
não gerou as caixas. Não há registro de aprovação humana dessas caixas
nem de quem as gerou: são gabarito automático de origem desconhecida que
entrou em treino sem auditoria geométrica. Declarado como violação do
espírito da regra "nada entra sem revisão" — a auditoria de 14/12 contou
instâncias e licença, não distribuições de caixa. Correção: caixas de
porte **aposentadas como dado de detecção** (não reutilizar); auditoria
de distribuição de bbox (área/centro/unicidade por classe) vira portão
de admissão de dataset, igual ao de vazamento.

**Fila 174:** confirmado fora. Nenhum stem plant/Tree/iNat nas imagens
novas da v4 (verificação 19/12) e os 255/45 de porte são todos
`portes__img_*` do ZIP acima. A fila de recortes SAM com porte proposto
segue aguardando revisão humana; nada dela foi usado aqui.

## 2. Colapso: porte é atributo, detector é `arvore` (106, índice 14)

- Taxonomia v8 (`taxonomy.yaml`): nova classe `arvore` código **106**
  (série 100, sem reutilizar aposentado), tarefa `deteccao`;
  101–105 viram `classificacao_recorte` — porte estimado no recorte com
  referência de escala, mesmo padrão de saúde 401–403 e placa_dano
  311/312. Sem referência de escala no recorte, porte = PENDENTE, nunca
  chute pela fração do quadro.
- Índices: 0–12 congelados (F1.2), 13 = placa_sinalizacao (310),
  **14 = arvore (106)**, append, nunca reindex. Slots 0–4 ficam legados
  sem dado de treino novo (`INDICES_LEGADO_SEM_TREINO` em
  `modelo_indices.py`; removê-los exigiria versão maior declarada).
  `data.yaml` versionado novo pareado por hash aos pesos do retreino.
- Retreino: colapsar as 300 caixas-gabarito manteria o defeito, então o
  detector `arvore` foi treinado com as caixas **reais já existentes**
  plant/Tree (genéricas, variadas: plant 2.721 caixas/1.558 imgs, área
  mediana 0,187, 47 >0,8; Tree 276/200, mediana 0,413, 39 >0,8; CC BY
  4.0 declarado nos exports, proveniência de fork PENDENTE para
  redistribuição — uso privado de treino, nada publicado). Caixas com
  área >0,8 excluídas e declaradas. Fila 174 não usada.
- Resultado antes/depois: ver seção 2.1 (preenchida com o retreino).

### 2.1 Antes/depois (mesmas 26 fotos + frames 2 fps)

Retreino executado (CPU local, custo zero): subset declarado de 720
imagens (todos os 165 Tree elegíveis + plant elegível embaralhado seed
20261224 até 720; split 612 train/108 val, 1.039/168 caixas; área >0,8
excluída; dedup SHA-256 interno e contra held-out+frames, 0 conflitos).
Base yolo11n detect + pesos COCO de `yolo11n-seg.pt` (493/499 itens;
cabeça seg descartada; **não** partiu do best.pt F1.2 para não herdar o
gabarito), 20 epochs, imgsz 416, batch 16, freeze 10, mosaic 0,2, seed
20261224, 49,4 min. Val de origem (108 imgs, **não é aceitação**):
P 0,612, R 0,619, mAP50 0,622, mAP50-95 0,263. Pesos privados
`f1/arvore_colapsada_v3/runs/arvore_v3_e20_416_b16_m02/weights/best.pt`
SHA-256 `780893c1…2e94`, pareados ao `data_arvore_colapsada_v3.yaml`
SHA-256 `68c2eafe…363e` em `docs/f1/manifesto_arvore_v3.json`.

Re-teste imgsz 640, conf ≥0,10 com contagem também ≥0,25; antes =
classes F1.2 1–4, depois = classe 14. Detecções por frame repetido,
**não árvores únicas** (sem tracking/fusão nesta rodada):

| grupo | imgs | antes ≥0,25 | depois ≥0,10 | depois ≥0,25 | imgs c/ det ≥0,25 depois |
|---|---|---|---|---|---|
| foto ímpar | 15 | 1 | 44 | 26 | 13/15 |
| foto par | 8 | 3 | 28 | 15 | 8/8 |
| mata ciliar | 3 | 1 | 9 | 6 | 3/3 |
| vídeo descida | 85 | 0 | 256 | 119 (par 73, ímpar 46) | 71/85 |
| vídeo manobra/mata | 32 | 0 | 63 | 25 | 20/32 |
| vídeo subida | 76 | 0 | 185 | 79 (par 34, ímpar 45) | 54/76 |

Casos-limite depois (≥0,25): palmeira nº 23: 2 (antes 0); poda radical
nº 25: 1 (antes 0); mamoeiro nº 45: 3; amoreira (duplicata): 1+1;
nº 75 quatro árvores: 2+2 nas duas fotos (subcontagem); muda nº 95: 1
(conf 0,263); nº 40 quatro árvores: 1 ≥0,25 (7 ≥0,10); mamão
entrelaçado: 2. Conf máxima fotos 0,845, vídeo 0,772.

Leitura honesta: **a detecção recuperou** — de 0 no vídeo para 198
detecções ≥0,25 nas duas passadas de rua e presença em 125/161 frames
da via, com o mesmo material que o zero-shot nano não reconheceu.
Isso confirma a causa do item 1 (dado/classe), não absolve a captura:
sobra sobrecontagem por foto (fundo/duplicatas: palmeira e mamoeiro
retornam 2–3), subcontagem em grupo de 4, e **contagem única 13/14/27
segue não validada** — exige tracking + fusão piso/teto sobre estas
detecções e, depois, a rota multi-ruas com geometria corrigida. Modelo
v3 é diagnóstico/recuperação, não produção: subset de 720 de 1.676
elegíveis, imgsz de treino 416, domínio plant/Tree genérico, licença
declarada com proveniência de fork PENDENTE.

## 3. Diagnóstico zero-shot (YOLOE + MobileSAM, mesmos frames/fotos)

YOLOE-26n-seg, prompts separados `tree` e `árvore`, imgsz 1024, piso
conf 0,01; lado = metade da imagem. MobileSAM grade 6×4, imgsz 640,
dedup IoU>0,7 — **não classifica árvore**: proxy declarado
grande/vertical (área 1–40%, altura ≥30% de H, h/w ≥0,7), inclui poste/
casa/muro, nunca chamado de árvore. Resumo completo em
`diagnostico_arvore_zeroshot_resumo.csv`; CSVs por imagem privados.

| grupo | imgs | tree ≥0,10 | árvore ≥0,10 | árvore ≥0,25 | conf máx árvore |
|---|---|---|---|---|---|
| vídeo descida | 85 | 0 | 0 | 0 | 0,055 |
| vídeo manobra/mata | 32 | 0 | 0 | 0 | 0,066 |
| vídeo subida | 76 | 0 | 0 | 0 | 0,065 |
| foto ímpar | 15 | 6 | 6 | 2 | 0,284 |
| foto par | 8 | 3 | 6 | 3 | 0,478 |
| mata ciliar | 3 | 0 | 0 | 0 | 0,031 |

- Vídeo via (161 frames): **zero ≥0,10 nos dois prompts**; ≥0,05,
  `árvore` dá 5 dets (par 1, ímpar 4), `tree` 1. Conf máxima na via
  0,065 — uma ordem abaixo das fotos.
- Fotos da via (23): `árvore` 12 dets ≥0,10 em 11/23 imgs, 5 ≥0,25
  (F1.2: 4 ≥0,25); `tree` 9 ≥0,10, 0 ≥0,25. Prompt em português rendeu
  mais que o inglês neste nano. Subcontagem mesmo nas fotos boas (foto
  de 4 árvores retorna 1–2); poda radical, muda, mamão entrelaçado e
  mata ciliar: 0 ≥0,10.
- MobileSAM: ~14 máscaras/img no vídeo, proxy grande/vertical em
  152/161 frames da via (descida 178, subida 185; por lado mapeado par
  193, ímpar 170 — contagem por frame repetido, não árvores únicas).

Leitura: **imagens não estão vazias nem inutilizáveis** — SAM segmenta
estrutura e YOLOE responde quando a árvore preenche o quadro (foto
1280×960, conf até 0,478). O zero do vídeo é escala/enquadramento
(1024×576, árvore lateral distante/cortada) somado a nano fraco em
absoluto. Zero-shot nano é diagnóstico, não detector de inventário.
Não medido: borrão/compressão (HIPÓTESE). Isso **não** absolve o treino
F1.2: a causa primária do 0/27 dele é o gabarito do item 1; o zero-shot
mostra que, mesmo com modelo são, esta geometria de captura é hostil —
as duas correções são necessárias (dado/classe e captura).

## 4. Captura — 1024×576 e copas truncadas

- Arquivo: 1024×576, ~25 fps efetivos (2.413 frames/96,28 s), H.264
  High, 1,59 Mbps, sem tag de encoder nem `creation_time`. 1024×576 não
  é resolução nativa típica de câmera de celular (720p/1080p/4K): é
  compatível com recompressão no envio/compartilhamento ou modo economia
  do app, mas **a causa é PENDENTE** — o contêiner não a prova e não se
  afirma sem o aparelho. Não explica a falha nas fotos 1280×960 (causa é
  o item 1), mas limita boca de lobo e leitura de fachada.
- Protocolo corrigido (`app-captura/`): PWA passa a **conferir e mostrar
  a resolução real da trilha** e avisar se <1920×1080; plano B fixa
  1920×1080 30 fps, teste de 10 s conferindo propriedades do arquivo
  antes da rota, envio do original sem passar por app que recomprime.
- Enquadramento: inclinar levemente para cima ou lente mais aberta,
  copas inteiras, mínimo de capô/painel. Registrado: com câmera para
  frente a árvore aparece bem só na borda do quadro; copa truncada no
  topo + faixa inferior ocupada é geometria hostil a detector de árvore
  inteira — a próxima passada deve nascer com a geometria corrigida,
  qualquer que seja o modelo.

## 5. Ordem mantida

Auditoria → colapso/retreino → zero-shot executados sem coletar dado
novo. Resultado: o retreino colapsado **recuperou a detecção** no mesmo
material (seção 2.1); o zero-shot provou que a geometria de captura é
hostil mesmo para modelo são (seção 3). Logo não é caso de coletar dado
novo para "ensinar árvore" — o próximo passo é tracking/fusão sobre o
v3 e a rota multi-ruas com captura corrigida (1080p, inclinação,
GPS antes/depois) como validação de contagem. Coleta de treino em
**outras ruas** (nunca Luiz Zanola: held-out intacto) só para os gaps
que restarem depois disso (grupo de árvores, poda, muda, frutíferas,
boca/placa), com revisão humana e portão de bbox do item 1.

## 6. Marco e leituras mantidas

- **Primeiro número de aceitação real do projeto**: pipeline ponta a
  ponta (vídeo → frames → inferência → CSV → tabela contra verdade de
  campo) rodou; o instrumento funciona, o modelo F1.2 reprova para
  árvore de via no estado atual (0/27). mAP de origem 0,774 não é
  aceitação — agora com causa identificada (item 1), não só prova.
- FN por desenho (boca_lobo 501, placa E1 310, frutíferas 202/211,
  poda/saúde sem classe de detector) separado de FN por
  limiar/domínio/dado. FP=0 nas classes-alvo é **silêncio, não
  precisão**.
- Impossível/pendente como estava: sincronia GPS deste material,
  posição métrica, homografia, atribuição automática de face; fusão
  piso/teto **não validada** por ausência de detecção. Rota multi-ruas
  segue PENDENTE e é a próxima validação de contagem/fusão.
