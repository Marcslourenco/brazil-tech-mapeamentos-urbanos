# ADENDO 7 itens 6 e 7 — retry/download e CEMADEN/INMET

Data: 19/12/2026. Custo zero; captcha não contornado; nada em treino.

## Item 6 — Retry com backoff (R7)

VERIFICADO na API do GitHub em 19/12/2026: `Marcslourenco/mcp-comexstat`
é MIT (LICENSE: copyright (c) 2025 luizzzvictor — fork), e
`src/ComexstatClient.ts` usa MAX_RETRIES=4, RETRY_BASE_DELAY_MS=1000,
MIN_REQUEST_INTERVAL_MS=500, CACHE_TTL_MS=300000 e Retry-After (segundos
ou data HTTP) com prioridade sobre backoff exponencial base×2^tentativa.

Implementado `src/brazil_tech_mapeamentos/download_retry.py`
(implementação Python própria, só parâmetros/padrão reaproveitados;
proveniência no cabeçalho e em
`f1/externos_drenagem/registry.csv`): intervalo mínimo entre
requisições, cache em disco com TTL (URL não gravada no cache — pode
conter credencial/assinatura), retry só em 408/425/429/5xx transitório
e erro de rede, teto de espera por tentativa de 120 s (Retry-After
maior é registrado e devolvido, não dormido nem martelado). Testes em
`tests/test_download_retry.py` (6, passando por runner manual; VM sem
pytest/ruff).

### Tentativa Roboflow drenagem (19/12/2026 ~19:21 BRT)

Script `f1/externos_drenagem/baixar_drenagem.py`, credencial via
surrogate, registro em `f1/externos_drenagem/downloads.json`:

- Metadados OK (200) nos dois: drain-overflow MIT, 302 imagens;
  ManHole CC BY 4.0, 1.160 imagens (licença reconfirmada na API).
- Export dos dois: **HTTP 429 `foreign_export_weekly_limit_exceeded`** —
  "Workspaces less than 30 days old are limited to 20 dataset exports
  per week from other workspaces". **Retry-After: 254.348 s (≈70,7 h)**,
  ou seja, janela reabre por volta de **22/12/2026 à noite (BRT)**.
  Não é bloqueio de licença nem de conta: é cota semanal de export
  estrangeiro de workspace novo (criado 15/12/2026).
- SHA256/versão de arquivo: PENDENTE até baixar. Nada entrou em treino.

Alternativas antes de declarar bloqueio (R7): (1) aguardar o
Retry-After e reexecutar o mesmo script a partir de 22/12 à noite —
caminho recomendado, zero custo; (2) fonte alternativa fora do
Roboflow localizada em busca de 19/12/2026: dataset brasileiro de
Campo Grande/MS (storm-drain + manhole, 297 imagens mobile mapping,
Sensors 2020, 20, 4450) — licença/download **não verificados**, não
baixado; candidatos Kaggle/HF com licença NC/gated rejeitados.
Declarado: **bloqueio temporal com data**, não definitivo.

## Item 7 — CEMADEN sem contornar captcha; INMET

### (a) Endpoint por trás dos gráficos públicos

VERIFICADO em 19/12/2026: Mapa Interativo
(https://mapainterativo.cemaden.gov.br/) exibe gráficos por estação e
acumulado 24h sem login, mas o download histórico mensal exige
"Confirmação de segurança" (captcha) e, para PCD Acqua/hidrológicas,
nome+e-mail com link por e-mail (FAQ oficial
http://www2.cemaden.gov.br/contato-cemaden/). Nenhuma API pública
documentada de série histórica localizada. Não foi feito scraping do
endpoint interno dos gráficos: seria contornar o mecanismo de acesso
declarado pelo órgão. Série oficial: PENDENTE de download humano do
CSV mensal (UF SP, município Jaú) ou de e-mail ao CEMADEN.

### (b) INMET/BDMEP

VERIFICADO em 19/12/2026: BDMEP (https://bdmep.inmet.gov.br/) pede
e-mail + confirmação por link para CSV por estação (cadastro gratuito;
**não criado sem Marcos**), e oferece pacote anual imediato de todas as
estações automáticas. Catálogo público
https://apitempo.inmet.gov.br/estacoes/T consultado: **não há estação
automática INMET em Jaú**; a mais próxima localizada é Bauru A705
(-22,358; -49,029), a dezenas de km — não substitui pluviômetro local
para evento convectivo de ~1h. INMET entra como contexto regional,
nunca como medição de Jaú.

### Eventos de dezembro/2026 — valores declarados, com fonte

Rotulados como declarados (jornalístico/oficial citado), série oficial
PENDENTE:

- **30/11/2026:** 105 mm/24h Jardim Novo Horizonte (Defesa Civil,
  balanço 01/12), ~80 mm em ~3h. Fontes no doc
  `drenagem_risco_hidrico.md`.
- **06–07/12/2026:** Rio Jaú transbordou, ~65 mm/24h (Defesa Civil via
  imprensa).
- **18/12/2026 à noite (não 19/12 — correção propagada):** Defesa
  Civil municipal declarou **98 mm em pouco mais de 1h**, 13 bairros,
  43 casas, ~20 carros; CEMADEN Jardim Novo Horizonte consultado em
  19/12 08h02: 103 mm/24h, 77 mm entre 19h–20h de 18/12, 96,6 mm
  18h–21h; Jardim Sanzovo 36,8 mm/24h. Fontes:
  https://jaumais.com.br/temporal-alaga-13-bairros-arrasta-carros-e-atinge-43-casas-em-jau-mais-de-100mm-no-medidor-do-novo-horizonte/
  e https://noticias.uol.com.br/cotidiano/ultimas-noticias/2026/12/18/enxurrada-arrasta-carros-e-provoca-alagamentos-em-jau-no-interior-de-sp.ghtm
  (consulta 19/12/2026). Divergência entre fontes registrada; nenhum
  número único afirmado sem a série oficial.

## Pendente humano

1. Reexecutar download Roboflow a partir de 22/12/2026 à noite
   (automático, sem ação) ou baixar pela interface logado.
2. CSV mensal CEMADEN de Jaú (captcha+e-mail) ou autorizar cadastro
   BDMEP com e-mail do projeto.
