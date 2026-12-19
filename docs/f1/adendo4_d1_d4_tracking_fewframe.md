# ADENDO 4 — D1 Tracking + D4 Few-frame (19/12/2026)

## D1 — model.track() substitui o artesanal
- Ultralytics verificado no PyPI em 19/12/2026: última 8.4.250
  (>= 8.4.244 exigida); não instalado nesta VM — dependência opcional
  extra `[tracking]`, import tardio, pesos locais (app não depende de
  conexão com a Ultralytics).
- `src/brazil_tech_mapeamentos/tracking.py`: `TrackerYOLO`
  (`model.track(persist=True)`, ByteTrack padrão), `contar_uma_vez`
  (uma contagem por classe+track por passada, critério A3),
  `RastreadorAlphaBeta` (D4) e métricas ID-switch/IDF1/HOTA próprias.
- Delta no SINTÉTICO ROTULADO (2 árvores cruzando, 1 ocluída 4 frames;
  held-out real de Jaú PENDENTE, sem vídeo real ainda):
  alpha-beta IDF1 0,80 / HOTA 0,724 / 2 objetos contados vs abordagem
  anterior IDF1 0,60 / HOTA 0,619 / 3 objetos (recontagem pós-oclusão).
  ID-switches 2 nos dois (cruzamento é o caso duro do sintético).
- No vídeo da rota: rodar TrackerYOLO e alpha-beta sobre os mesmos
  frames, rotular GT de uma amostra e reportar ID-switch/HOTA/IDF1
  reais antes de declarar ganho.

## D4 — Receita few-frame para classes raras
Precedente: RF-DETR Keypoint fine-tunado com 47 frames. Receita:
1. Coletar dezenas de frames da classe rara (rota/keyframes revisados).
2. Congelar backbone, treinar só cabeça, augmentation só no train,
   early stopping, validação intocada (disciplina anti-vazamento v3.1).
3. RF-DETR (Apache-2.0) permanece detector trocável no ADR-001;
   YOLO (AGPL-3.0) é o caminho atual — trocar sem reescrever pipeline
   (interface Detector/TrackerYOLO).
4. Filtro alpha-beta como alternativa leve ao Kalman: implementado,
   sem dependência, mantém track sob oclusão por velocidade estimada.
5. Classe só entra em produção após portão no held-out real, não no
   sintético nem na validação de origem.
