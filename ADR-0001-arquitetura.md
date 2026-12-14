# ADR-0001 — Arquitetura do MVP (RASCUNHO INICIAL para validacao F0)
Status: PROPOSTO (Muse valida/refina com evidencia; decisoes registradas aqui)
Data: 2026-12-14

## Contexto
Captura veicular diaria (carro/caminhao de lixo, mesma rota) em Jau-SP; custo zero;
historico de falhas por escopo inflado e placeholders; licenca AGPL-3.0 (Ultralytics).

## Decisoes
1. Captura simples, processamento inteligente: app/PWA grava frames 1-2 fps + GPS +
   timestamp com fila offline (SQLite) e sync Wi-Fi. Inferencia em lote no servidor
   (Colab/Kaggle GPU gratis ou PC local). Inferencia embarcada em tempo real = v2 (adiado).
   PLANO B garantido: Open Camera (intervalo + GPS EXIF) + Syncthing, sem codigo proprio.
2. Detector trocavel: camada de detector abstraida. Padrao Ultralytics YOLO (AGPL-3.0,
   repo publico); alternativa Apache-2.0 (RF-DETR) se codigo fechado for exigido no futuro.
3. Pipeline hibrido: deteccao para objetos discretos (arvores, frutiferas, postes, placas,
   lixo, fumaca); SEGMENTACAO para classes irregulares (buraco/fissura, mato_alto,
   entulho) com area m2 e severidade via escala local (faixas tracejadas/postes/placas).
4. Contagem e dedup: rastreamento (ObjectCounter/RegionCounter + Kalman/Hungarian) conta
   cada objeto UMA vez por passada; dedup entre dias por geohash8+classe+raio 12m;
   ciclo de vida novo->confirmado->resolvido/obsoleto; ausencia por N dias = resolvido.
5. Georreferenciamento: GPS do frame + escala local para refinar posicao do objeto;
   geocodificacao reversa OFFLINE (extratos OSM/Geofabrik + limites IBGE), sem API paga.
6. Alertas custo zero: Telegram (imediato) + WhatsApp Cloud API no desenho gratuito
   (1000 mensagens de servico/mes; janela 24h aberta pelo check-in diario da rota;
   backup janela gratuita 7 dias via Pagina/CTWA; templates utility pagos = nao usar;
   fase municipal: WABA da prefeitura com isencao governamental ate 31/12/2027).
7. LGPD: desfoque de rostos/placas antes de armazenar/publicar; sem audio; opt-in;
   retencao definida; alertas criticos rotulados "deteccao automatica nao confirmada".
8. Adiado ate MVP aceito: satelite/GEE/biomassa, Jan-Nano/LLM, MindMeld, Street View,
   inferencia embarcada tempo real. Apenas ganchos de arquitetura.

## Alternativas consideradas
- App nativo com inferencia embarcada ja no MVP: rejeitado (risco de cronograma; Plano B cobre).
- Geocodificacao via API paga: rejeitado (custo zero).
- Biblioteca nao-oficial de WhatsApp: rejeitado (risco de ban; canal oficial gratuito cobre).

## Consequencias
- App roda OFFLINE com modelo exportado embutido; Ultralytics so em dev/retreino.
- Portoes de evidencia por fase (F0-F7) e CI verde obrigatorios; nada simulado como real.
