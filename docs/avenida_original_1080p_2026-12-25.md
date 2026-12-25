# Avenida Dudu Ferraz — original 1080p + log completo (25/12/2026)

R-GOV integral; custo zero; held-out e vídeos fora de qualquer treino;
nenhum frame nem track neste relatório (LGPD). Substitui as premissas de
material do relatório de 24/12 onde divergirem; as ressalvas de contagem
daquele seguem valendo.

## A. Material — duas correções de premissa medidas no contêiner

- Original no Drive: `VID_20261224_165010.mp4`, 797.362.335 bytes,
  SHA-256 `79d25b89…687c`, MD5 confere com o Drive. **1920×1080 HEVC,
  7.439 frames, duração 313,67 s — não 331 s.** Início pelo nome
  16:50:10 BRT, fim ≈16:55:24 BRT. É a subida centro→bairro, passada
  única; a volta não foi enviada: **sem fusão entre passadas**.
- fps real médio **23,72 (VFR)**; a tag `com.xiaomi.normal_video=30` é o
  modo pedido, não o entregue. Bitrate ≈20,3 Mbps. moov presente (no
  fim do arquivo), sem truncamento. Há trilha de áudio AAC — não usada.
- Queda: corte de uso em **290,9 s**; 290,9–313,67 s descartado
  (interior, LGPD). Nenhuma calibração atravessa a queda.
- A cópia anterior era WhatsApp 854×480 (~20% dos pixels) sem
  `creation_time`: causa verificada da perda, não erro do coletor/câmera.
- **Não valida:** contagem (sem verdade de campo nesta avenida; 13/14/27
  é Luiz Zanola e não transfere), fusão entre passadas, IDF1/ID-switch.
  Cobertura: só o trecho dirigido (≈2,52 km úteis, item D).

## B. Log — o completo já chegou; não há "(2)" nem parcial no Drive

- Listagem do Drive em 25/12: só **dois** logs, `20261224-132348.gpx`
  (134.173 bytes) e `.kml` (39.934 bytes), modificados 25/12 11:09 BRT.
  Nenhum arquivo "(2)". Os SHA citados do parcial (`be0ae437…`,
  `3cddb014…`) não correspondem a nada presente.
- Conteúdo: **940 trackpoints + 3 anotações**, 16:23:48Z–20:03:05Z
  (13:23:48–17:03:05 BRT), 3:39:17, distância somada ≈5,56 km
  (cabeçalho do arquivo declara 5,52 km). Critérios de aceitação do
  completo atendidos: SHA diferente do parcial, ~940 pontos, tamanhos
  na ordem esperada. **Não aguardar exportação: já está em mão.**
- GPX do Drive × GPX anexado em 24/12: mesmo tamanho, SHA diferente
  (`96d10a1e…` × `83838ad1…`) por **uma única linha**, o `<time>` de
  exportação; track idêntico. KML: MD5 idêntico ao do Drive
  (`2b08731e…`), SHA-256 `2a706a63…`. GPX e KML = mesmo log, não somar.
- O prefixo de 113 pontos (até 16:28:00Z) é o retrato parcial antigo;
  depois há lacuna de 10.850 s até 19:28:50Z. O logger seguiu gravando
  a tarde toda, como relatado.

## C. Metadados do original

- `creation_time = 2026-12-24T19:55:26Z` (16:55:26 BRT) em formato e
  streams: é o instante de **finalização**, ≈2,3 s após o fim calculado
  pelo nome+duração (16:50:10 + 313,67 s). Nome e `creation_time`
  concordam sobre a linha do tempo com incerteza de ~2 s no início.
- `location`/`location-eng` **presentes** (valor omitido, LGPD): ponto
  único, sem trilha de posição por segundo no contêiner. O rótulo de
  local da galeria pode ser ponto de início ou aproximação do
  geocodificador; não se afirma rua a partir dele — duração, marcos
  visuais e o track dizem que é a avenida.
- `com.android.version=16`, fabricante/modelo e marketname do aparelho
  presentes. Qualquer derivado deve remover localização antes de sair
  do privado.

## D. Sincronia — primeiro material sincronizado do projeto

Janela útil 19:50:10Z–19:55:00,9Z (0–290,9 s de vídeo), início pelo
nome do arquivo com incerteza de ~2 s (item C):

- **291 pontos GPS dentro da janela, 1 Hz, lacuna máxima 1 s.** Sem
  filtro de distância mínima aparente nesta janela. Posição por frame
  por interpolação entre pontos de 1 s é legítima aqui; nenhuma
  lacuna é atravessada.
- Distância dentro da janela ≈**2.518,9 m**; velocidade média 31,2 km/h;
  parado nos primeiros ~13 s; máxima registrada 45,2 km/h na janela.
- As 3 anotações são Inicio 19:35:58,997Z, Retorno 19:36:35Z e Fim
  19:36:51Z — **14 min antes do vídeo**, mesmo ponto. Não são âncoras
  desta avenida e não foram usadas como tal. O offset de relógio não
  precisou de âncora: nome, `creation_time`−duração e GPS concordam
  dentro de ~2 s.
- Pós-queda: o log **continua** — 22 pontos entre 290,9 s e o fim do
  vídeo, movimento até ≈307 s, parado ao fim da gravação, e track até
  17:03:05 BRT (com lacuna de 176 s e trecho de volta). Pelos
  timestamps, o logger não morreu na queda.
- Faces IBGE: distância dos 291 pontos ao segmento de face mais próximo
  (base local 2022): mediana **3,1 m**, p90 7,1 m, máxima 11,2 m, 100%
  até 15 m, 51 segmentos distintos. Atribuição por proximidade é
  viável; `id_face` não existe na base local carregada — ID segue
  PENDENTE. Homografia: **PENDENTE**, sem referência de escala; nenhum
  erro inventado.
- **Luiz Zanola segue IMPOSSÍVEL**: o vídeo (~12:41 BRT) terminou antes
  de o log começar (13:23:48 BRT). O log completo não muda isso.

## E. Reexecução 1080p × 854×480 — isola a compressão

Método: mesmos frames pareados por índice (7.439 nas duas fontes),
passo 12 (≈2 fps), 575 frames até 290,9 s, imgsz 640, conf ≥0,10
coletado e ≥0,25 reportado. 10–15 fps seletivo **não** rodado: sem
grupo de referência nesta avenida, ganho não seria mensurável; o fps
declarado é ~2. Custo de inferência nesta VM por minuto útil de vídeo:
original v3 16,0 s/min e F1.2 9,9 s/min; cópia v3 10,4 e F1.2 10,6
(decode sequencial fora dessa conta). **% de frames é presença, não
acurácia nem recall** — não há verdade de campo nesta avenida.

v3 `arvore` (índice 14, SHA `780893c1…2e94`), conf ≥0,25:

| fonte | det | det/frame | presença | det/100 m | máx simult. | pequenas* | conf média |
|---|---|---|---|---|---|---|---|
| original 1080p | 1.050 | 1,826 | 515/575 = 89,6% | 41,68 | 7 | 55 | 0,409 |
| cópia 854×480 | 868 | 1,510 | 503/575 = 87,5% | 34,46 | 7 | 21 | 0,418 |

\* área relativa da caixa <0,005 do quadro (objetos pequenos/distantes).

Pareado por frame: original detecta mais em 218 frames, cópia mais em
69, empate em 288. Por lado (esq/centro/dir): original 457/423/170;
cópia 418/334/116 — o ganho maior é centro e direita, onde a cópia
perdia detalhe. Por trecho (det, presença): 0–45 s original 222
(95,5%) × cópia 185 (89,9%); 45–185 s 464 (87,7%) × 384 (85,0%);
185–290,9 s 364 (89,5%) × 299 (88,5%). Máx simultâneas por trecho:
original 6/6/7 × cópia 7/4/4 — separação em grupo melhora no meio e
no fim, sem verdade de grupo para validar contagem. Em conf ≥0,10:
original 2.280 det, presença 98,8%; cópia 1.747, 98,3%.

Leitura: recuperar o original rende **+21% de detecções v3 ≥0,25**
(868→1.050) e +2,6× caixas pequenas, com presença quase igual. É ganho
de detalhe, não de contagem validada. v3 nunca treinou com a Luiz
Zanola; detectar nesta avenida é evidência de generalização da correção
do gabarito, não ajuste local.

F1.2 (0–12, portes VOID não usados), conf ≥0,25 — candidatos sem
verdade de campo, não ocorrências confirmadas:

| classe | original | cópia | leitura |
|---|---|---|---|
| buraco_asfalto | 30 | 25 | estável; ≥0,10: 100 × 100 |
| poste_caido | 7 | 2 | abaixo do portão (0,548); não prometer alerta |
| galhos_fios | 3 | 0 | só no original, trecho 0–45 s, centro; candidato |
| mato_alto | 1 | 8 | **cai** no original; ≥0,10: 3 × 19 |
| fumaca_incendio | 0 | 1 | abaixo do portão (0,518); ≥0,10: 7 × 8, conf máx 0,24 |

FN por DESENHO, separados de FN por dado/limiar: boca_lobo 501, placa
E1 310, frutíferas 202/211/212, poda/saúde — sem detector. Leitura de
fachada/número: **PENDENTE** — sem OCR instalado neste ambiente e sem
baixar ferramenta nova para isto; caixas pequenas e lado direito
melhoram no original, o que é indício, não leitura.

## F. Posição por trecho — contagem segue PENDENTE

Classificação por marco visual, sem somar como "árvore de via":

- 0–45 s: esquerda **faixa_servidao/faixa_lateral indeterminada**
  (torres de transmissão, fileira de palmeiras); direita
  calcada/área comercial quase sem árvore. Primeiro material real de
  faixa de servidão: `avaliar_risco_faixa_servidao()` devolve
  `indeterminado_faixa_servidao_largura_ou_geometria_PENDENTE` para
  mato_alto e fumaca_incendio — largura oficial PENDENTE, nunca "risco
  confirmado". Traçado de referência: Mapa Arruamento 2022, legenda
  "alta tensão", aproximado com incerteza declarada.
- 45–185 s: esquerda **canteiro_central** gramado largo com fileira
  contínua; direita calcada/fachadas. Pista dupla **não confirmada**
  pelo quadro (a outra pista não aparece); largura do canteiro_central
  PENDENTE de medição — faixas beirada A/centro/B indeterminadas.
- 185–290,9 s: esquerda faixa gramada com copas grandes (mangueiras
  prováveis, espécie não confirmada; frutífera é FN por desenho),
  possível via de serviço além: **canteiro_central × faixa_lateral
  indeterminado**; direita calcada/paisagismo. Palmeira em servidão,
  mangueira em faixa e paisagismo não somam; só calçada é o que o IBGE
  conta por face. Sem posição resolvida, **contagem = PENDENTE**.
- mato_alto: os candidatos da cópia (8 ≥0,25, esquerda) **não se
  confirmam no original** (1 ≥0,25; 3 ≥0,10, trecho 45–185 s). Positivo
  visível relatado ≠ detecção estável: registrar como candidato fraco,
  não ocorrência. Não confundir com a faixa de servidão: leituras
  distintas do mesmo objeto.
- Placas reais abundantes (PARE R-1, lombada, 30 km/h, proibido
  estacionar, travessia): E1 310 FN por desenho; material para
  anotação futura com revisão humana e portões de bbox/anti-vazamento.
  Não treinar agora. "PARE" pintado e faixa de pedestre não são placa.

## G. PWA app-captura — auditoria de código; campo NÃO validado

Sem acesso ao Redmi Note 15 neste ambiente: nenhum item abaixo é
validação em campo. Estado por item, lido do código
(`app-captura/app.js`):

- Resolução: pede `width/height/frameRate {ideal: 1920/1080/30}` —
  ideal não é garantia; HUD mostra a resolução real da trilha e avisa
  se <1920×1080. Sem `videoBitsPerSecond`: bitrate é do navegador.
  Mime preferido WebM/VP9 (CPU/calor e compatibilidade a medir).
- GPS: `watchPosition` alta precisão, `maximumAge: 0`, sem timeout
  declarado; taxa real depende do aparelho — não medida.
- Tela apagada/segundo plano: **sem WakeLock e sem tratamento de
  visibilidade** no código. Risco crítico conhecido de PWA: câmera e
  geolocalização podem pausar/throttlar. Não testado.
- Mesma base de tempo: `startedAt = Date.now()` é marcado antes de
  `watchPosition` e de `recorder.start()`; pontos GPS usam
  `pos.timestamp` (mesmo relógio epoch). Base comum existe, offset de
  partida não é medido nem gravado — sincronia fina PENDENTE de teste.
- 5 min contínuos: aquecimento/bateria não medidos.
- Offline/fila: IndexedDB + service worker; sync manual preferindo
  Wi-Fi; sem `SYNC_URL`, baixa vídeo+GPX e **apaga da fila após disparar
  o download** — risco de perda se o download falhar. Diagnóstico ao
  vivo degrada para fila de frames com estado visível.
- Distribuição por link sem instalar/conta segue a vantagem para
  terceiros, mas **até o teste no aparelho passar nos itens críticos
  (resolução real, tela apagada, 5 min, mesma base de tempo), o plano
  recomendado para terceiros é DOIS APARELHOS** (um filma, outro loga).
  Nenhum app de terceiros sem decisão expressa do contratante.

## H. Folha de captura

Acréscimos registrados em `docs/folha_captura_2026-12-25.md`: conferir
na aba "arquivo" do logger, antes de sair da rua, um log com horário
casando o início do vídeo; galeria→Drive em Wi-Fi direto, nunca
WhatsApp/Telegram nem Google Photos com economia; conferir
resolução/tamanho já no Drive; só apagar após conferir.

## I. Próximos testes — distinção mantida

- **Descida da avenida** (próximos dias): segunda passada para fusão e
  geometria no canteiro_central de duas beiradas. Sem verdade de campo:
  não valida contagem.
- **Luiz Zanola com captura corrigida**: contagem contra 13/14/27,
  teste de maior valor, isola a variável de captura.
- Suporte firme antes de qualquer nova passada. Verdade de uma rua não
  transfere para a outra.

## J. LGPD

Log completo bruto privado (3h39 de trajeto pessoal): derivado recorta
só a janela da rota; nenhum ponto/coordenada neste relatório, só
agregados. Localização do metadado do vídeo omitida e a remover de
qualquer derivado. Interior pós-290,9 s descartado. Placas/pessoas
exigiriam desfoque antes de qualquer frame sair do privado — nenhum
saiu. FP=0 nas classes-alvo seria silêncio, não precisão; porte sem
escala = PENDENTE; mata ciliar no ledger de área; estação proxy só
onde não há GPS — aqui há, com incerteza de ~2 s declarada.
