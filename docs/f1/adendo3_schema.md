# ADENDO 3 C2 — Schema (enablers baratos)

Produto: inventário + monitoramento contínuo (C1). Nada aqui bloqueia o baseline F1.

## Taxonomia
Faixas de altura dos 5 portes restauradas como atributo `altura_faixa_m`
(min/max em metros; max null = sem teto): arbusto 0,0–1,0; arvore_pequena
1,1–2,0; arvore_media 2,1–4,0; arvore_grande 4,1–8,0;
arvore_muito_grande >8,0. IDs/códigos estáveis inalterados; validação exige
a faixa nos portes.

## Schema de evento/inventário (`schema_evento.py`, stdlib)
RegistroEvento: id, classe, lat/lon, tipo_evento
(novo/caido/removido/podado/resolvido/persistente), confiança; opcionais
altura/inclinação estimadas + incerteza (F1.5); dap_cm e volume_copa_m3
NULOS até LiDAR (F8); cod_municipio_ibge (7 dígitos), setor_censitario,
face_quadra; cobertura ultima_passada + gps_precisao_m; banda_ibge derivada
da contagem por face (0 / 1-2 / 3-4 / >=5); idade_dado_dias derivada.
Export GeoJSON e CSV com os códigos IBGE.

## Freshness
`classificar_freshness`: atual/envelhecido por limiar configurável de dias
desde a última passada. Sem passada recente = "dado envelhecido", nunca
ausência de árvore (C1).

## Testes
45 testes passando (6 novos: faixas de porte, banda IBGE, validação,
exports, freshness). CI local: compileall + ruff + pytest verdes.
