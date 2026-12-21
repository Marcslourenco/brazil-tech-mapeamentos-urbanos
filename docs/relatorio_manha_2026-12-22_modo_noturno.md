# Relatório da manhã — modo noturno 21→22/12/2026

Rota de vídeo: quarta, 23/12/2026. Sem contato externo, pagamento, treino com filas, publicação de pesos, Facebook ou reconstrução de decretos em escala.

## Pronto para a rota

- Folha Rota A (1 página): `folha_rota_a_2026-12-23.pdf` nesta pasta. Manifesto de segmentos em `brazil-tech-mapeamentos/adendo10/MANIFESTO_SEGMENTOS_ROTA_A_2026-12-23.md`.
- **Canteiro confirmado na rota:** Av. Dudu Ferraz, entre Av. João Ferraz Neto e Rua João Negreiros, pistas separadas, canteiro_central ≈3–5 m (INDÍCIO Esri/OSM; fecho por trena na quarta). Métricas separadas: ruas sem canteiro_central ≈4,79 km = validação limpa; Dudu Ferraz ≈1,63 km = teste de fusão, intervalo piso/teto largo declarado.
- **Divergência a decidir:** roteamento refeito no OSM local dá 6,76 km/~16 min a 25 km/h, não 5,80 km/~14 min; waypoints originais não arquivados e nenhuma variante fecha 5,80 km. Folha registra 6,76 km.
- Dry-run sintético realista reexecutado (rotulado, não é rota real): vídeo+GPX → 2 fps → lat/lon → detecção stub → fusão piso 13/pontual 13/teto 18 (ground truth 13) → mapa → HTML revisão. **Tempo: 8,43 s de processamento por minuto de vídeo**, zero intervenção manual no processamento. Não extrapolar para YOLO/1080p/celular.
- UDP 01: incerteza apertada por área conhecida 172,96 ha; retângulo Mapa 08 razão ≈3,07, eixo ≈122°, ≈2.304×751 m. Resíduo: calçada estimada ≈71,5 km vs 54.485 m publicados (+31%). **Comparação com 1.870 árvores é INDICATIVA, não validada.** Quadra-a-quadra PENDENTE.

## P2

- Placas BR v9: licença Public Domain reconfirmada; export só v9 retornou 429 em 21/12 19:04 BRT, Retry-After indica reabertura ~22/12 18:00 BRT (ESTIMATIVA). Nada baixado, nada em treino, SHA PENDENTE. Limite E1: Zenodo só regulamentação, 84,6% R-25a/b, sem advertência/indicação.
- F1.2 v4 verificado: mAP50 0,761→0,774; críticas arvore_caida 0,412, poste_caido 0,548, fumaca_incendio 0,518. Hashes e tabela em `docs/f1/evidencia_f12_v4.md`. Backup Drive PENDENTE humano. Held-out da rota PENDENTE.
- Decretos: N total PENDENTE — busca da Câmara é formulário interativo, decretos não indexados externamente; método reproduzível registrado, sem inventar N. Esforço N×~10 min (titularidade/destinação, não perímetro); não escalar.

## P3

- Ledger área: copa/não-copa no perímetro LC 389 (61,529 km²) PENDENTE — polígono/133 pontos com datum não estão no workspace; MapBiomas raster PENDENTE, camada separada CC-BY-SA por cautela. Proxy rotulado Sentinel-2 04/11/2026, 259 setores sede (38,587 km²): NDVI≥0,5 28,45%; 0,3–0,5 16,18%; <0,3 55,37%. Não é contagem de árvores; proibido comparar com copa Ribeirão 12,71%.
- Curadoria proposta: `revisao_curadoria_2026-12-22.html` nesta pasta, 734 itens (560 frutíferas triadas + 174 plant/Tree), aprovar/rejeitar/exportar CSV. Proposta ≠ aprovação; nada em treino.
- Nano: exports 320/416 + INT8 privados locais, sem publicar pesos; script `tools/benchmark_redmi_note15.py` pronto. Medição real PENDENTE do Redmi Note 15; nenhum resultado simulado.

## P4

- Separados: `canteiro_calcada_vazio` 405 (estado, cova sem árvore) e `arvore_removida_sem_replantio` 406 (evento, exige N=3 passadas). Código/rótulo antigos aposentados. Testes locais executáveis 130/130 via runner mínimo; pytest/ruff reais no CI.

## Bloqueios e decisões de Marcos

1. Rota A 6,76 km/~16 min: aceitar ou encurtar antes de quarta.
2. Placas v9: nova tentativa única após ~22/12 18:00 BRT (estimativa).
3. N de decretos: exige formulário da Câmara (navegador) ou Jornal Oficial.
4. Perímetro LC 389: fornecer arquivo/tabela 133 pontos com datum para fechar ledger.
5. Curadoria: decidir no HTML; benchmark no Redmi; backup Drive reconectar quando possível.
