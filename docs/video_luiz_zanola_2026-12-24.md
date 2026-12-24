# Vídeo Rua Luiz Zanola (ida e volta) × held-out de campo — 24/12/2026

Teste de rua única, válido como primeiro teste. A rota de 15 min
multi-ruas continua **PENDENTE**. Held-out (campo = verdade) e vídeo
(insumo de teste) separados e **ambos fora de qualquer treino** —
treinar com o vídeo tornaria a validação circular. R-GOV integral.
Material bruto privado fora do repo:
`~/workspace/brazil-tech-mapeamentos/video_luiz_zanola_2026-12-24/privado/`
(vídeo, GPX/KML, frames). Nenhum frame neste documento (LGPD, item 5).

## 1. GPS × vídeo — cruzamento IMPOSSÍVEL, não PENDENTE

Arquivos no Drive (conta do projeto), baixados e conferidos por SHA-256:

- `Rua luiz zanola ida e volta.mp4` — 23.031.381 bytes, 96,28 s,
  1024×576, ~25 fps efetivos, áudio AAC. **Sem `creation_time`** no
  contêiner. Drive: modificado 2026-12-24T12:41:44-03:00 (relógio do
  aparelho, não verificado), enviado 13:44:03-03:00.
  SHA-256 `417981a8…ea2415`.
- `20261224-132348.gpx` (16.991 bytes, SHA-256 `be0ae437…bd62c`) e
  `20261224-132348.kml` (5.859 bytes, SHA-256 `3cddb014…85107`).
  Nome real no conteúdo: "GPS Logger 20261224-132348" (BasicAirData
  GPS Logger 3.3.0). **Mesmo log em dois formatos**: 113 coordenadas
  idênticas, mesma ordem — não somar, não são duas trilhas.

Conteúdo do log (tempos UTC do GPS): 2026-12-24T16:23:48Z a
16:28:00Z (= 13:23:48–13:28:00 em America/Sao_Paulo), 252 s,
113 pontos. Parado 16:23:48–16:24:03Z (16 pontos, velocidade 0),
lacuna de 141 s sem pontos, retomada 16:26:24Z e **movimento**
16:26:34–16:28:00Z: ida e volta de ~383 m declarados pelo logger
(388,7 m somando segmentos), ponto mais distante a 186,1 m do
início, retorno a 8,3 m do ponto inicial, velocidade máxima
29,8 km/h. Ou seja: não é só ponto parado — cobre um eixo de
~186 m ida e volta; serve como geometria/âncora dos extremos,
**não** como sincronia.

Por que o cruzamento timestamp→lat/lon é **IMPOSSÍVEL** (declarado,
não PENDENTE): (a) o coletor relata que o logger não gravou durante
o vídeo; (b) o vídeo não tem hora de criação interna; (c) os
`modifiedTime` dos arquivos GPX/KML no Drive (12:38:56 e 12:39:13
-03:00) são **anteriores ao fim do próprio conteúdo do log**
(13:28:00 -03:00) por ~49 min — relógio do aparelho e relógio GPS
divergem, e não há fonte que fixe qual está certo. **Nenhum offset
foi estimado nem aplicado.** Alinhar por deslocamento seria inventar
a sincronia que se quer validar.

Impossível por falta de GPS sincronizado: posição métrica por frame,
erro real da homografia, validação do sync da PWA de captura,
atribuição automática a faces IBGE. Cobertura: no máximo as
**2 faces ancoradas manualmente** desta rua, declarado; nenhuma
cobertura geral afirmada.

## 2. Segmentos e lados — marcos visuais, não suposição

Inspeção visual dos frames (privados): **descida 0–~42 s** (lixeira/
gaiola de lixo à direita em 0–4 s = topo do lado par, conforme
held-out; placa PARE R-1 à direita ~40–42 s na esquina da base);
**manobra/retorno ~42–58 s** na Rua Mario Meira Marcílio, vegetação
densa dos dois lados (mata ciliar, item 6); **subida ~58–96 s pela
mesma rua** — mesmas casas/carros em ordem inversa (ex.: carro prata
e casa de pedra do início reaparecem no fim), não é rua paralela;
fim ~92–96 s no topo com placa PARE à direita e "PARE" pintado no
asfalto. Logo o teste de fusão descida×subida se aplica em tese.

Atribuição de lado: descendo, direita = par, esquerda = ímpar;
subindo, inverte (direita = ímpar, esquerda = par). Confirmado pelos
marcos (lixeira do topo par à direita na descida).

Ancoragem: posição apenas por ancoragem visual entre esquinas
(topo Av. Dudu Ferraz; base Rua Mario Meira Marcílio) e marcos do
relato de campo (nº 23/25/45/75/95 ímpar; 40/84/160 par; 207 na
base). Rótulo obrigatório: **"posição por ancoragem visual,
incerteza de dezenas de metros"** — nunca GPS. Números de fachada
não foram lidos de forma confiável nos frames 1024×576; a âncora é
a esquina/marco, não o número.

## 3. Detecção F1.2 — resultado: não detecta a rua

Modelo: F1.2 `best.pt` (13 classes índices 0–12), frames a 2 fps
(193 frames), imgsz 640, conf ≥ 0,10, ByteTrack. Saída completa em
`video_luiz_zanola_2026-12-24_deteccoes.csv` (32 linhas).

- **Árvores (arbusto/pequena/média/grande/muito grande): 0 detecções**
  em 193 frames, nas duas passadas e nos dois lados.
- **galhos_fios: 0. lixo_irregular: 0. mato_alto: 3** (57,5–58,0 s,
  conf 0,10–0,24, na manobra junto à mata — não é ocorrência de via).
- Espúrias de baixa confiança: buraco_asfalto 24 (conf 0,10–0,23,
  sombras/remendos; nenhum buraco confirmado em campo nesta rua),
  fumaca_incendio 5 (conf 0,11–0,20, copa/céu). Nenhuma detecção
  ≥ 0,25 em todo o vídeo. **Nenhum track** formado (track_id = -1 em
  tudo): ID-switch e IDF1 **indefinidos**, não zero.
- Classes pedidas que **não existem no modelo**: boca_lobo (ID 501,
  fora dos índices 0–12), placa_sinalizacao (E1, índice 13 futuro,
  não treinado), frutíferas 202/211 e poda/saúde (sem classe de
  detector). Para essas, FN é por desenho, não por limiar.

Verificação anti-bug (duas alternativas testadas antes de concluir):
(a) amostra de 20 frames com conf ≥ 0,01 e com imgsz 1280 — continua
sem classe de árvore (só espúrias buraco/fumaça/poste_caido/
arvore_caida); tiling em 3 recortes por frame — idem. (b) fotos do
próprio held-out (26 imagens, conf ≥ 0,25): só 4 detecções de árvore
(mamoeiro nº 45 como arvore_pequena 0,39; topo/lixeira arvore_media
0,61; duas de galhos em fio como arvore_media/pequena 0,57/0,59) e
1 entulho_construcao espúrio na boca de lobo difícil (0,26).
Palmeira nº 23, poda radical nº 25, as 4 árvores do nº 75, muda
nº 95, 4 árvores do nº 40 e mamoeiro entrelaçado: **sem detecção**
mesmo em foto parada de perto. Baseline (pré-F1.2) igual ou pior.
Conclusão: **falha de domínio** — mAP50 de origem 0,774 não transfere
para árvore de calçada vista de carro nem para foto de campo desta
rua. Origem não é aceitação; este é o primeiro número de aceitação
e ele reprova o modelo para contagem de via no estado atual.

## 4. Tabela H preenchida (esperado campo × detectado vídeo)

Sem acurácia única. Detectado = F1.2, 2 fps, conf ≥ 0,10.

| teste | esperado | detectado | FP | FN | incerteza/nota |
|---|---|---|---|---|---|
| árvores ímpar | 13 | 0 | 0 | 13 | descida esq + subida dir |
| árvores par | 14 | 0 | 0 | 14 | descida dir + subida esq |
| árvores total | 27 | 0 | 0 | 27 | piso=teto=0 detectado |
| fusão descida×subida | 27 únicos | 0 tracks | — | 27 | dupla contagem não testável: nada detectado p/ fundir; ID-switch/IDF1 indefinidos |
| mamoeiro 211 | 2 | 0 | 0 | 2 | sem classe de espécie; nem como árvore no vídeo (na foto nº 45: arvore_pequena 0,39) |
| amoreira 202 | 1 | 0 | 0 | 1 | só pelo fruto; 1 imagem (duplicata já registrada) |
| bocas_lobo ímpar | 2 | 0 | 0 | 2 | classe 501 inexistente no modelo |
| bocas_lobo par | 0 observadas | 0 | 0 | — | ausência observada respeitada por omissão, não por acerto |
| galhos_fios par | 3 | 0 | 0 | 3 | rótulo: contato aparente copa–fiação aérea compartilhada — risco elétrico potencial, NÃO confirmado em campo |
| galhos_fios ímpar | 0 | 0 | 0 | — | idem |
| poda radical nº 25 | 1 | 0 | 0 | 1 | sem classe de saúde; foto também sem detecção |
| muda nº 95 | 1 com mato | 0 | 0 | 1 | limite inferior não atingido; foto: arbusto 0,14–0,15 (< 0,25) |
| lixeira topo par | não é lixo_irregular | 0 lixo | 0 | — | FP evitado por omissão; na foto, árvore ao lado detectada 0,61 |
| placa PARE R-1 (base ~40 s e topo ~94 s) | 2 placas | 0 | 0 | 2 | E1 não treinado; "PARE" pintado no asfalto (~94 s) também não gerou FP — por omissão |
| mato_alto via | 0 declarado | 3 na manobra/mata | 3* | — | *fora da via (ledger de área); conf ≤ 0,24 |
| buraco_asfalto | 0 declarado | 24 espúrias | 24 | — | conf 0,10–0,23; a conf ≥ 0,25: 0 |
| fumaca_incendio | 0 | 5 espúrias | 5 | — | conf 0,11–0,20; a conf ≥ 0,25: 0 |
| portes | médio/grande/muda | 0 | 0 | todos | PARCIAL segue: sem muito grande/pequena/arbusto declarados |
| canteiro_central | não observado | — | — | — | pista única confirmada no vídeo |

Leitura honesta: FP = 0 nas classes-alvo porque o modelo não dispara
nada nelas; isso não é precisão, é silêncio. A contagem por
passada/lado e o intervalo piso/teto do B5 ficam **não validados**:
intervalo detectado [0, 0] contra verdade 27.

## 5. LGPD — material real, privado

Há placas de veículos legíveis em vários trechos e pessoa em porta
(~84–86 s, relato do coletor). Frames, contact-sheets e vídeo ficam
no armazenamento privado; **nenhum frame** entrou neste documento,
no CSV ou no commit. Antes de qualquer frame sair (relatório,
painel, captura, apresentação): desfoque de rostos e placas, com
conferência frame a frame. O CSV de detecções não contém imagem nem
placa.

## 6. Mata ciliar — ledger de área

Vegetação densa ~42–58 s (manobra na Mario Meira Marcílio / Córrego
dos Pires) pertence ao ledger de ÁREA, separada da contagem de via:
não contar indivíduos por frame de mata, nenhum hectare afirmado a
partir de vídeo. As 3 detecções mato_alto desse trecho não viram
ocorrência de via.

## 7. Lição de protocolo (sem culpar o coletor)

GPS ligado **antes** do vídeo e desligado **depois** do vídeo; sair
do logger por Home/seletor de apps, nunca pelo botão Voltar (que pode
encerrar a gravação); alternativas: dois aparelhos (um filma, outro
loga) ou a PWA de captura, que grava vídeo+GPS juntos. Conferir o
relógio do aparelho contra a hora da rede antes da rota — neste
material, aparelho × GPS divergem ~49 min nos metadados. A rota de
15 min multi-ruas (Rota A) continua PENDENTE e é ela que valida
contagem/fusão em escala; este teste de rua única já reprova o
modelo atual para árvore de via e deve orientar o próximo dado de
treino **de outras ruas** (nunca desta: held-out intacto).

## 8. O que fica impossível / pendente

- IMPOSSÍVEL: sincronia vídeo×GPS deste material; posição métrica,
  homografia e atribuição automática de face a partir dele.
- NÃO VALIDADO: contagem por lado/passada, fusão piso/teto,
  ID-switch/IDF1 — por ausência total de detecção, não por desenho.
- PENDENTE: rota multi-ruas com GPS antes/depois; dado de treino de
  árvore de calçada em vista de rua (outras ruas); classes
  boca_lobo/placa/frutífera/poda no detector; desfoque LGPD se algum
  frame for um dia publicado.
