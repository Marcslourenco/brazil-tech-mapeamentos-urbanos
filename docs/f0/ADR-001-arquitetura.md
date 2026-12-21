# ADR-001 — Arquitetura do MVP (detecção, segmentação, contagem, dedup, alertas)

Status: proposto na F0 (2026-12-13), aguardando aprovação do contratante para F1.
Fontes: MISSAO.md + ADENDO 1 + ADENDO 2 (repo Marcslourenco/brazil-tech-mapeamentos-urbanos).

## Contexto

Capturar imagens+GPS em rota real de carro/caminhão de lixo em Jaú-SP, detectar e
geolocalizar o catálogo canônico (5 portes, 17 frutíferas, 9 problemas urbanos,
saúde da árvore), sem duplicar eventos em rota repetida, com resolução automática
do que sumiu, mapa+dashboard+relatórios e alerta crítico em ≤5 min. Restrições:
custo zero, AGPL-3.0 com detector trocável, LGPD, piloto de 7 dias, nada de
placeholder contado como pronto. Adiados até o MVP: satélite/biomassa/GEE, LLM,
MindMeld, inferência embarcada em tempo real, Street View.

## Decisão

### 1. Captura (Plano A e Plano B garantido)
- Plano A: app Android/PWA próprio, serviço em primeiro plano, 1–2 fps + GPS +
  timestamp, fila offline em SQLite, sincronização posterior (Wi-Fi).
- Plano B (se A atrasar, o piloto não espera): Open Camera com intervalo + GPS no
  EXIF + Syncthing para o servidor.
- Cadastro cidadão: formulário PWA (foto + GPS + categoria) com consentimento.
- Sem áudio. Desfoque de rostos e placas antes de armazenar/publicar (LGPD).

### 2. Modelos — detecção + segmentação + classificação de recorte
- Detector trocável atrás de interface única: Ultralytics YOLO (AGPL-3.0) como
  padrão; RF-DETR (Apache-2.0) como alternativa. O app/backend NÃO dependem de
  conexão com a Ultralytics: modelo exportado (.onnx/.tflite/.pt) e embutido.
- Detecção (caixa): portes, frutíferas, arvore_caida, galhos_fios, poste_caido,
  placa_danificada, fumaca_incendio.
- Segmentação (máscara + área m² + severidade): buraco_asfalto, mato_alto,
  entulho_construcao, lixo_irregular (ADENDO 2 B2d).
- Classificação sobre recorte (2º estágio): saúde da árvore
  (boa/media/ruim; estado canteiro_calcada_vazio e evento arvore_removida_sem_replantio separados, P4 21/12/2026).
- Anotação: SAM em poucos keyframes → treinar → propagar → revisão humana
  (ADENDO 2 B2a). Smart Annotation gratuito da Platform quando disponível.
- Escala local por faixas tracejadas (normas CONTRAN) e referências conhecidas
  para porte/altura e refinamento da posição do objeto; erro estimado documentado.
  Avaliar profundidade do YOLO26 como alternativa para porte (B2e).
- Porte/saúde monoculares são estimativas: confiança registrada + fila de revisão.

### 3. Contagem e rastreamento (uma vez por passada)
- Contagem por rastreamento no padrão ObjectCounter/RegionCounter: cada
  árvore/evento contado UMA vez por passada, não por frame.
- Associação frame-a-frame com Kalman + Hungarian; suavização Savitzky-Golay para
  telemetria GPS e sinal de presença/ausência (ADENDO 2 B2c).

### 4. Backend e dedup entre dias
- FastAPI + SQLite/SpatiaLite no piloto → PostGIS na consolidação.
- Geocodificação reversa offline com extratos OSM/Geofabrik + limites IBGE
  (rua/bairro sem API paga).
- Dedup por geohash + classe + janela temporal: rota repetida não gera duplicata.
- Ciclo de vida do evento: novo → confirmado → resolvido/obsoleto. Baseline da
  rota + mudança dia-a-dia: evento ausente por N dias configuráveis = resolvido.
- Mapa de cobertura da rota; somatórios combinados e separados (5 portes +
  17 frutíferas), filtros por categoria/cidade/bairro/data/status, exportação
  CSV/Excel/PDF e relatório semanal por rua/bairro (template, sem LLM no MVP).
- Mapa Leaflet/MapLibre + OSM.

### 5. Alertas custo zero
- Telegram bot: canal imediato, espelho de todos os alertas críticos.
- WhatsApp Cloud API no desenho gratuito: 1.000 mensagens de serviço/mês com
  janela de 24h aberta pelo check-in diário da rota (renova sozinha); NÃO usar
  templates utility (pagos). Fase municipal: WABA da prefeitura com isenção
  governamental até 31/12/2027.
- Alerta crítico sempre com foto + coordenadas + confiança + rótulo "detecção
  automática não confirmada". Dedup suprime realerta do mesmo evento. Log auditável.
  Contatos com opt-in. Nunca se apresentar como serviço oficial de emergência.

### 6. LGPD e licenças
- Desfoque de rostos/placas antes de armazenar/publicar; sem áudio; retenção
  definida; consentimento no cadastro cidadão.
- Código AGPL-3.0; cada dataset externo com licença e proveniência em
  datasets_registry.csv. Datasets share-alike (CC BY-SA) exigem cuidado na
  redistribuição de derivados; dataset NC-ND não entra.

## Alternativas consideradas

- Inferência embarcada em tempo real no celular: adiada (v2). No MVP, captura no
  aparelho e processamento no servidor após sincronização — mais simples de validar
  e suficiente para alerta em ≤5 min do processamento.
- Só detecção (caixa) para tudo: rejeitada. Buraco/mato/entulho/lixo precisam de
  máscara para área m² e severidade (técnica obrigatória B2d).
- Contagem por frame + dedup só por GPS: rejeitada. Gera duplicata dentro da mesma
  passada; rastreamento conta uma vez e o dedup geohash resolve entre dias.
- PostGIS desde o dia 1: adiado. SQLite/SpatiaLite basta no piloto e reduz atrito;
  migração prevista na consolidação.
- Templates utility do WhatsApp: rejeitados (pagos desde 01/10/2026; viola custo zero).
- JEV como núcleo: rejeitado (agente web com API paga; ver padroes_reutilizaveis.md).

## Consequências

- Positivas: custo zero preservado; licença coerente (AGPL) com saída Apache;
  piloto não depende do app perfeito (Plano B); dedup em duas camadas (passada e
  entre dias) ataca o critério A3 diretamente; alertas auditáveis.
- Negativas/riscos: identificação de 17 espécies em movimento é difícil (meta
  gradual por classe); porte/saúde monoculares são estimativas com revisão humana;
  janela de 24h do WhatsApp depende do check-in diário acontecer; datasets externos
  não são de Jaú — validação held-out em imagens reais da rota é obrigatória (F1).
- Portões de evidência por fase (F0–F7) continuam valendo; este ADR não autoriza
  pular fase nem contar simulação como pronto.
