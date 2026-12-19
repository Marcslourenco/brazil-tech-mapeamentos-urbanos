# Frentes A + B + E (19/12/2026) — sintético rotulado, custo zero

Rota de vídeo ADIADA por chuva em Jaú; held-out intacto. Nada aqui é
medição real: testes sintéticos com erro documentado.

## A. Homografia/BEV limpa (`homografia.py`)
- Reimplementação própria (DLT normalizado, Python puro); nenhum código
  de terceiros copiado (Faraz sem licença = rejeitado no ADENDO 4).
- Marcos de via: cantos de faixa de pedestre, extremidades de faixa
  tracejada, base de poste (>= 4, pixel + posição métrica no solo).
- Saídas: posição métrica BEV, escala local m/px, offset GPS
  (câmera + rumo + offset), erro de reprojeção por marco + RMS.
- Erro no sintético: < 5 cm até 30 m (projeção conhecida). Erro real
  PENDENTE de trena/campo pós-rota; não usar como escala oficial antes.

## B. Reuso licenciado (`reuso_licenciado_registry.csv`)
- Só cvflow (MIT), RF-DETR (Apache, nunca `[plus]`), Ultralytics
  Solutions oficiais (AGPL, repo já AGPL) e OpenCV (Apache, extra
  opcional de warping). Integração sem dependência pesada: registry +
  desenho; import tardio quando usado.
- Decisões registradas: 17 frutíferas fixas (sem expansão; jabuticaba/
  caqui/jambolão pós-MVP); YOLOE-26 processo isolado AGPL gerando só
  arquivo de rótulos, treino RF-DETR lê rótulos+imagens e nunca importa
  YOLOE nem embarca pesos; SAM 3 adiado (YOLOE+MobileSAM).

## E. Ingestão vídeo+GPX (`ingestao.py`)
- Frames a 2 fps + interpolação timestamp -> lat/lon + manifesto CSV
  auditável; frame sem GPS marcado, nunca extrapolado.
- Teste sintético: vídeo ffmpeg 4 s + GPX sintético, 8 frames,
  interpolação conferida. Real espera a rota.
