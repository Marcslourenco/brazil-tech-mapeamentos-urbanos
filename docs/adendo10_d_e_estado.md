# ADENDO 10 — D+E estado (2026-12-21)
Sem contato externo (R-GOV). Ausente = PENDENTE.

## D1 Benchmark Redmi Note 15 — PENDENTE humano
VERIFICADO local: proxy VM 77,3 ms/quadro 640, 1 thread (docs/adr_edge_first.md) NÃO é o aparelho; export fixo 640 rejeita menor.
Falta medir no aparelho: fps sustentado a 2 fps, latência, aquecimento 15 min, bateria, resolução reduzida.
Alternativas se não aguentar (declaradas, não testadas no aparelho): (a) re-export dinâmico/416/320 e remedir; (b) fase 2 só triagem de mudança no aparelho + análise fora; (c) fase 1 piloto vídeo→Wi-Fi→análise→descartar (vigente). Sem benchmark, tempo real NÃO afirmado.

## D2 Ledger área mata ciliar/remanescente/praça — método, sem download
Arquivo: docs/adendo10_ledger_areas.csv (áreas PENDENTE, nenhuma inventada).
Método proposto: MapBiomas Brasil (Landsat 30 m, classes floresta/formação savânica/área urbanizada etc.) recortado ao município/setores IBGE; mata ciliar = vegetação nativa ∩ buffer APP hidrográfica (largura por lei/classe de rio — parâmetro a declarar, não presumir); remanescente = vegetação nativa fora de praça/bosque urbano; praça/bosque = polígono municipal/OSM, denominador separado, nunca somado a calçada.
Incerteza: pixel 30 m não resolve praça pequena/canteiro_calcada/canteiro_central; erro de classificação da coleção a citar por classe; ano/coleção fixados no ledger antes de calcular.
Licença — CONFLITO, download NÃO feito: toolkit oficial MapBiomas (github.com/mapbiomas/user-toolkit, consultado 2026-12-21) declara dados CC BY 4.0; factsheet brasil.mapbiomas.org (Coleção 8 quilombolas) declara CC-BY-SA; Alerta MapBiomas guia 2026 declara CC-BY-SA. Divergência BY × BY-SA afeta derivado comercial/AGPL. Decisão: NÃO baixar até página oficial Brasil da coleção escolhida fixar licença; registrar URL+data+coleção no registry antes.

## D3 Schema praça/destinação — incerteza declarada
Arquivo: docs/adendo10_schema_praca.csv
VERIFICADO (memória 2026-12-21): sem cadastro oficial consolidado por bairro/setor; edital 2023 cita manutenção em 94 praças sem lista nominal localizada; notícia oficial 2019 cita Bosques Urbanos em seis bairros. 94 e 6 são contagens citadas, NÃO lista.
Fontes fragmentadas: leis de denominação, decretos de loteamento, OSM (aproximação). Cada item exige fonte por item + grau de incerteza; destinação (praça/bosque/área verde/institucional) só com ato/fonte, senão PENDENTE. Uso: posicao=praca, denominador separado, priorização. Fora do caminho crítico.

## D4 Nascentes baseline — PENDENTE, método
Nenhuma contagem de nascentes de Jaú localizada/verificada nesta passada: baseline = PENDENTE (não zero).
Método: cabeceiras da Base Hidrográfica Ottocodificada ANA/SNIRH (dados abertos, crédito à ANA — gov.br/ana, consultado 2026-12-21; serviço portal1.snirh.gov.br dados_abertos/Hidrografia) ∩ limite municipal, marcadas como nascente_cartografica (escala nacional, não confirma olho d'água); validação só em campo/rota; estado (preservada/degradada) PENDENTE sem visita. Não baixar nesta passada sem fixar versão/escala no registry.

## E1 F1.2 — já rodou (2026-12-16)
VERIFICADO f1/relatorio_f12.md: dataset v4 treino 12.817/val 2.184; mAP50 0,761→0,774, mAP50-95 0,492→0,496; 10/13 no portão; abaixo: arvore_caida 0,412, poste_caido 0,548, fumaca_incendio 0,518 (piorou). Métrica de origem ≠ aceitação; held-out Jaú PENDENTE.
Hashes SHA256: best.pt 7ec9adfb687735fedae7bbcb3c7d03997b41799bbf741606ac108277b9d52df0; best.onnx b147b8ff5ef78e1dd46fec54139d547eea775800a3d262a88da3ba31941f8e49; best.tflite 8f210c70612233e2a1c189e9b548746088470219f4a50c1cee909a6b60479f64.
Backup Drive resultados_f12.zip PENDENTE desde 2026-12-16 (erro 400/SMS 2026-12-17; cópias local/Kaggle). Não pressionar reconexão.

## E2 Placas — não antecipar
Retomada única Placas de Transito BR v9 noite 22/12/2026 (cota Roboflow 20/semana; reabertura é ESTIMATIVA). Nada baixado hoje. Zenodo placas já baixado, CC BY 4.0 declarado, só regulamentação, proveniência upstream não verificada, nada em treino — limite mantido.

## E3 Curadoria — canceladas/fora de treino
267 iNat árvore-inteira candidata, 261 closes (pré-treino/visual prompt), 32 sem máscara; plant/Tree 133 mantidos com escala, 41 fora. Filas triadas 2026-12-20, fora de treino sem aprovação; placa_danificada ramo rejeitado, fila 41 placas cancelada. Nenhuma curadoria executada nesta passada.

## E4 Facebook — PENDENTE
Não conectado em 2026-12-21; nenhuma página lida (Magesto Jaú, Central da Notícia, Isso é Jaú). Protocolo pronto em mapa_base/fontes_alerta_cidadao.md; sinal cidadão = fila de verificação, nunca fato/contagem; sem contato.
