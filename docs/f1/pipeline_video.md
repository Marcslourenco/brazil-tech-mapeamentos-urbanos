# Pipeline de captura por vídeo — F1

Decisão formal do contratante (2026-12-15): vídeo contínuo 1080p30 + trilha
GPS (.gpx/.srt), dashcam com loop, substitui captura por fotos.

## Módulos (src/brazil_tech_mapeamentos/)
- `captura_video.py` — extração de frames a 2 fps via ffmpeg do sistema
  (sem dependência Python nova; OpenCV não necessário). Frame i tem
  instante i/2 s desde o início do vídeo.
- `trilha_gps.py` — parse GPX 1.1 e SRT de dashcam (coordenada decimal ou
  hemisfério, data/hora absoluta ou deslocamento + início do vídeo);
  interpolação linear timestamp→(lat,lon); fora do intervalo devolve None,
  nunca extrapola em silêncio.
- `pipeline_rota.py` — frames+GPS→detector plugável→contagem por
  rastreamento (mesma classe em frames consecutivos e posição próxima conta
  UMA vez por passada)→dedup entre dias (duplicate_filter, geohash/classe/
  janela + haversine). `DetectorYOLO` usa ultralytics com import tardio e
  pesos locais; o app não depende de conexão com a Ultralytics.
- `comparacao_dias.py` — novo/resolvido/persistente por chave
  geohash(7)+classe. Limite: objetos distintos da mesma classe na mesma
  célula de ~153 m colidem; dedup fino por distância é camada complementar.

## Teste ponta a ponta — SINTÉTICO (rotulado)
Vídeo desenhado (20 s) + GPX sintético de Jaú-SP + detector STUB
determinístico (NÃO é modelo real). Resultado medido em 2026-12-15:
40 frames extraídos a 2 fps, 0 sem GPS, 29 detecções brutas do stub →
2 objetos contados (buraco_asfalto, arvore_caida) com lat/lon interpolados;
comparação entre dias sintética: 1 novo, 1 persistente, 1 resolvido.
Mapa HTML de exemplo gerado e rotulado SINTÉTICO. Nada disto é evidência
de detecção real; a rota real depende do contratante.

## Keyframes SAM preparatórios (plant/Tree)
Fila privada gerada de amostra determinística dos datasets plant (1.558
imgs) e Tree (200 imgs): 174 recortes de árvore (98 plant + 76 tree) +
CSV com classe de porte/saúde PENDENTE_REVISAO e status
AGUARDANDO_SAM_E_REVISAO_HUMANA. SAM não executado: sem modelo SAM
gratuito instalado localmente; fila pronta para segmentação assistida +
revisão humana. Sem promessa de acurácia.

## CI
compileall OK, ruff limpo, 39 testes passando (6 novos desta etapa).
