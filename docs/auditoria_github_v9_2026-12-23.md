# Auditoria GitHub × Cidade Viva v9 — 23/12/2026 (Tarefa C)

Método: varredura do repo local `repo-esqueleto` (src, app-captura, dashboard,
colaborativo, tools, docs, tests) + API GitHub autenticada (helper
`custom.github/bin/gh_api.py`, somente leitura) da conta `Marcslourenco`.
Critério: **existente só se importa/executa e tem teste**. Arquivo sem teste,
stub rotulado, dado sintético e tela sem backend = parcial/teatro, não pronto.
"Planejado" = análise v9 (`cidade_viva_360/analise_v9_2026-12-23.md`) e
ADR F0 (`docs/f0/ADR-001-arquitetura.md`: FastAPI + SQLite/SpatiaLite no
piloto → PostGIS na consolidação).

## Execução verificada nesta auditoria

- Imports: 28/28 módulos de `src/brazil_tech_mapeamentos/` importam sem erro
  (inclui `rotas_cam.py`, criado 23/12, ainda fora do remoto).
- Testes: pytest **não instalado** no sistema (`No module named pytest`);
  executadas as 144 funções `test_*` por runner mínimo em /tmp (stub de
  `raises/approx/skipif/tmp_path/monkeypatch`, asserções reais dos testes):
  **144 passaram, 0 falharam, 0 pulados** (ffmpeg presente). Não é CI verde:
  falta rodar `ruff + pytest` no mesmo run para declarar isso.
- Todo módulo de `src/` é citado por ≥1 arquivo de teste; `comparacao_dias`
  só via `tests/test_pipeline_rota.py::test_comparacao_dias` (sem arquivo próprio).
- Teatro procurado e **não achado** no código local: nenhum `random.choice`,
  nenhum acervo "maio/2025", nenhuma coordenada repetida como dado. O que há
  é sintético **rotulado**: dashboard DEMO (3 pontos, coordenadas distintas,
  selo SINTÉTICO), `IndiceOffline` sintético, stub de detector rotulado.
  Vira teatro se qualquer um for apresentado como dado/operação real.
- Repo local **não é repositório git** (sem `.git`); remoto
  `Marcslourenco/brazil-tech-mapeamentos-urbanos` (público, 141 arquivos,
  push 21/12/2026) está atrás do local (sem `rotas_cam.py`/teste e docs de 23/12).

## Quadro por componente v9

| # | Componente | Planejado | Repo + caminho | Estado | Ação |
|---|---|---|---|---|---|
| 1 | Servidor HTTP + PostGIS multi-tenant | sim (ADR F0, pós-MVP) | BT: nenhum servidor; `backend.py` é biblioteca em memória. `atti-media-server:app/main.py` FastAPI real (health/TTS/Celery, X-API-Key, rate-limit), sem PostGIS nem tenant geo. `atti-digital-worker-platform`: só `tenant_id` num dataclass | **ausente** no BT; padrão reaproveitável fora | **desenvolver** no BT; reaproveitar só o padrão FastAPI+API-key+rate-limit do media-server, sem copiar domínio avatar |
| 2 | Ingestão KML/SHP/PDF (prefeitura) | sim | BT: leitura GeoJSON/CSV/JSON (`mapa_base.py`, `schema_evento.py` exports); zero código KML/SHP/PDF em src | **ausente** (parcial só GeoJSON/CSV) | **desenvolver** (parser + validação + proveniência/licença por arquivo) |
| 3 | LGPD desfoque/retenção | sim, antes de imagem real pública | BT: regra em docs/README, `audio:false` no app-captura, checkbox de consentimento no colaborativo; nenhum código de desfoque (sem cv2/PIL em src), retenção/expiração ou controle de acesso | **ausente** (só regra + sem-áudio) | **desenvolver** antes de qualquer publicação de imagem real |
| 4 | `comparacao_dias.py` | sim | BT local+remoto `src/.../comparacao_dias.py` (61 linhas, geohash7+classe, novo/persistente/resolvido, limite 153 m declarado); teste em `test_pipeline_rota.py` | **pronto** no escopo (biblioteca; sem passada real ainda) | **reaproveitar**; ligar às passadas reais quando houver rota |
| 5 | `alertas.py` dry-run | sim | BT `src/.../alertas.py` (235 linhas): Telegram/WhatsApp, transporte injetável, `despachar(dry_run=True)` padrão, supressão dedup, log JSONL sem token; `tests/test_alertas.py` passa | **pronto** em dry-run; envio real **ausente** (tokens pendentes de Marcos, R-GOV) | **reaproveitar**; não ativar envio sem tokens/decisão |
| 6 | `export_politica` | sim | BT `src/.../export_politica.py`: banda ≥3, agregação por face, `relatorio_instrumento` markdown, referências PlaNAU/PMVA com divergência declarada; teste próprio | **pronto** (export/biblioteca) | **reaproveitar** |
| 7 | `schema_evento` | sim | BT `src/.../schema_evento.py` (350 linhas): RegistroEvento validado, banda IBGE, export GeoJSON/CSV, freshness, denominadores, N=3 remoção; 6 arquivos de teste citam | **pronto** (biblioteca) | **reaproveitar** como contrato central |
| 8 | `ledger_area` | sim | BT `src/.../ledger_area.py` (54 linhas): AreaLedger + validação titularidade/destinação só com documento, ganho/perda ha; teste próprio. Dados fora do repo: `mapa_base/ledger_area*`, CSVs em docs | **pronto** (modelo/validação); pipeline de dados **parcial** fora do repo | **reaproveitar** modelo; **anexar** scripts de geração ao repo |
| 9 | f8lite (NDVI/LST) | sim (Jaú) | Fora do repo BT: `~/workspace/brazil-tech-mapeamentos/f1/f8lite/f8lite_jau.py` (16 KB, Sentinel-2/Landsat via STAC/Range) + saídas CSV/GeoJSON/PNG de 19/12; sem teste, bbox/setores fixos de Jaú | **parcial** (rodou p/ Jaú, não é módulo testado nem multi-município) | **anexar** ao repo com teste de parsing e parâmetros por município; não tratar saída como copa |
| 10 | app-captura (PWA) | sim | BT `app-captura/` (app.js 130 linhas): MediaRecorder sem áudio + GPS watchPosition + GPX + fila IndexedDB + SW; `SYNC_URL=""` (download manual); teste é só estrutural (strings/arquivos), captura real não validada | **parcial** | **reaproveitar** e validar na rota; sync depende do item 1 |
| 11 | Painel vetorial offline | sim | Fora do repo: `mapa_base/gerar_painel_visual.py` gera HTML autocontido c/ camadas vetoriais embutidas (tiles OSM exigem internet); sem teste; depende de arquivos locais e `/tmp/reconciliacao_visual.json` | **parcial** | **anexar** gerador+teste ao repo; declarar tiles online × vetor offline |
| 12 | backend (lógica) | sim | BT `src/.../backend.py` (92 linhas): transições de ciclo de vida, Inventario em memória c/ dedup, freshness, geocodificação **stub sintética**; teste próprio | **parcial** (lógica pronta, persistência/servidor ausentes) | **reaproveitar** lógica sobre o servidor do item 1 |
| 13 | colaborativo (cidadão) | sim | BT `colaborativo/index.html` (26 linhas): formulário foto+GPS+consentimento que só imprime JSON na tela; nenhum envio/persistência/fila real; sem teste | **parcial/teatro** se apresentado como canal ativo | **desenvolver** backend de fila de revisão; manter como protótipo rotulado |
| 14 | dashboard | sim | BT `dashboard/index.html` (32 linhas): Leaflet CDN + tiles OSM + 3 registros DEMO sintéticos rotulados, filtros funcionais sobre o demo; sem leitura de GeoJSON real, sem teste | **parcial** (vitrine sintética honesta) | **desenvolver** ligação com exports reais; não apresentar demo como operação |
| 15 | Pipeline detecção/contagem | sim | BT `pipeline_rota.py`+`tracking.py`+`fusao_contagem.py`+`duplicate_filter.py`+`ingestao.py`+`captura_video.py`+`trilha_gps.py`: detector plugável (YOLO import tardio), contagem uma-vez, piso/teto, testes com stub rotulado e vídeo sintético; modelo F1.2 fora do repo, held-out real PENDENTE, 3 classes críticas <0,60 na origem | **parcial** (código testado, acurácia real não provada) | **reaproveitar**; rota held-out decide, nada de prometer contagem antes |
| 16 | Login município/perfil | sim | BT: nada. Fora: `atti-media-server:auth/api_key.py` (X-API-Key por env, sem usuário/perfil/RBAC; próprio arquivo diz trocar por JWT/OAuth2+RBAC no futuro) | **ausente** | **desenvolver** autenticação de servidor; API-key só serve p/ serviço-a-serviço |
| 17 | Ocorrências / OS | sim | BT: `schema_evento`+transições do `backend.py`+`alertas` dry-run cobrem registro/estado; sem OS, responsável, prazo, antes/depois, notificação ou persistência | **parcial** | **desenvolver** OS sobre schema/backend existentes |
| 18 | Relatórios | sim | BT: export GeoJSON/CSV (`schema_evento`), markdown PlaNAU/PMVA (`export_politica`), `relatorio_defesa_civil` (`drenagem.py`); sem PDF, sem relatório servidor/agendado | **parcial** | **reaproveitar** exports; **desenvolver** PDF/servidor se exigido |
| 19 | Tempo real (frota) | fase 2/3 ADR edge | BT: nada em tempo real; `tools/benchmark_*.py` existem, benchmark Redmi Note 15 PENDENTE; alertas são dry-run | **ausente** | **desenvolver** só após benchmark no aparelho; não prometer |
| 20 | Importação IBGE / multi-município | sim | BT `mapa_base.py`: carrega faces/setores de arquivo local p/ SQLite, denominador oficial, face mais próxima; código de Jaú fixo (`COD_MUN_JAU=3525300`, contagens fixas), sem download/importação por código IBGE genérica; teste próprio | **parcial** (Jaú pronto como biblioteca; replicação ausente) | **reaproveitar** núcleo; **desenvolver** importador parametrizado por código IBGE |

Resumo: prontos (biblioteca testada) 5 — comparacao_dias, alertas dry-run,
export_politica, schema_evento, ledger_area(modelo). Parciais 10. Ausentes 5 —
servidor/PostGIS multi-tenant, ingestão KML/SHP/PDF, LGPD implementação,
login, tempo real. Nenhum componente de produto com servidor está pronto.

## Repos varridos (conta Marcslourenco, API 23/12/2026)

17 repos owner, todos públicos. Árvore completa lida nos marcados ●;
demais por listagem/descrição (sem relação com v9):

- ● `brazil-tech-mapeamentos-urbanos` — repo principal (141 arquivos, push
  21/12/2026); local está à frente e sem git.
- ● `atti-media-server` — FastAPI+Celery+Redis, auth API-key, rate-limit,
  tenants só como pasta de assets (`app/assets/tenants/default/`); domínio
  avatar/TTS. Único padrão de servidor reaproveitável. Testes existem no
  repo, **não executados** nesta auditoria (dependências pesadas).
- ● `atti-digital-worker-platform` — 9 arquivos, 2 KB: router/worker-pool em
  memória, `tenant_id` decorativo, README importa pacote inexistente
  (`atti_digital_worker_platform`), `tests/` só `__init__.py`, orchestrator
  vazio. **Teatro** para multi-tenant; não reaproveitar como base.
- ● `jev-ultrafast` — agente de browser (TypeSafe), 40 arquivos, testes
  próprios; sem relação com Cidade Viva. Não reaproveitar.
- ● `humanosdigitais-website` / `humanosdigitais-website-fix` — HTML estático
  + assets; sem login/backend reaproveitável.
- `atti-agent-template`, `atti-avatar-framework`, `atti-influencer-os`,
  `atti-knowledge-packages`, `atti-pipeline-integration` (1 arquivo),
  `atti-rag-system`, `atti-sofia-tools`, `atti-sports-influencer` — ecossistema
  ATTI/avatar, árvores listadas; nada de geo/PostGIS/login municipal.
- `jev-trader`, `skills`, `mcp-comexstat` — sem relação.

## Não acessíveis / não encontrados

- `tradetwin`: nenhum repo de `Marcslourenco` com esse nome (busca API só
  retornou repos de terceiros). PENDENTE: nome/owner corretos, se existir.
- `collectors`: nenhum repo de `Marcslourenco` (busca `collectors
  user:Marcslourenco` vazia). Idem PENDENTE.
- Repos privados de organizações/terceiros onde Marcos seja colaborador:
  não enumerados (consulta foi `affiliation=owner`); não afirmo inexistência.
- Código fora de repo usado pela v9 (f8lite, painel, dados Jaú, modelo F1.2):
  existe só no workspace local, sem versionamento — risco de perda/divergência
  já visível no painel × ZIP registrado na memória do projeto.

## Ação consolidada (ordem)

1. Rota held-out primeiro (destrava 10, 15, 17 com dado real).
2. Anexar ao repo BT: f8lite, gerador do painel, scripts ledger (com testes).
3. Desenvolver servidor mínimo (FastAPI + SQLite→PostGIS, auth real,
   multi-tenant por código IBGE) reaproveitando lógica de `backend.py` e
   padrão de API-key/rate-limit do media-server; LGPD (desfoque/retenção)
   junto, antes de imagem real.
4. Ingestão KML/SHP/PDF + importador IBGE parametrizado.
5. Só depois: OS completa, relatórios PDF, tempo real (pós-benchmark).
Sem código novo nesta auditoria; nenhum contato externo (R-GOV).
