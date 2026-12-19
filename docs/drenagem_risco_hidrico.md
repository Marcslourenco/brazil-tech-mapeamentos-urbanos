# Drenagem (Bloco 3) + risco hídrico como contexto (Bloco 4)

Data: 19/12/2026. Rota adiada por chuva; nada aqui é dado real de campo.
Sintético sempre rotulado. Held-out intacto.

## Três camadas (não confundir)

- **(a) Dispositivo visível:** `boca_lobo` (501, entrada na guia) !=
  `bueiro_tampa` (502, tampa/poço de visita); reservados na série
  `sarjeta_canaleta` 503, `agua_parada` 504, `erosao_solo` 505
  (taxonomy v3); proposta 907–911 **anulada**; 901 alagamento reservado. **Não entram no baseline
  atual.** Coleta sem custo marginal: keyframes da rota → bootstrap
  YOLOE-26 zero-shot (processo isolado AGPL, só rótulos) + MobileSAM →
  fila de revisão humana → treino só no ciclo seguinte. Não atrasa F1.
- **(b) Derivado:** estado `livre/obstruida/soterrada/danificada/
  indeterminado` (atributo, nunca binário), oclusão reduz confiança
  (`confianca_ajustada`, fator 0,5 declarado), espaçamento apenas
  **observado** (descritivo) e ausência só com >=3 passadas com
  cobertura; **déficit PENDENTE sem referência declarada**
  (norma/manual/local) — limiar não inventado.
  Cruzamento com `area_risco` e lixo/entulho/mato próximos em
  `risco_obstrucao_drenagem` (derivação, não classe).
- **(c) Rede subterrânea:** não detectável por câmera. Só cadastro
  oficial (prefeitura/SAEMJA/Águas de Jaú) se existir e for fornecido;
  até lá o registro é **"cadastro ausente"** — achado, nunca inferência.
  Cadastro/mapas são enriquecimento opcional, fora do caminho crítico.

Código: `src/brazil_tech_mapeamentos/drenagem.py`; testes sintéticos em
`tests/test_drenagem.py`. Relatório Defesa Civil de 1 página:
`relatorio_defesa_civil()` — obstrução (limpeza) × déficit (obra) × área
de risco oficial (contexto), com foto/GPS/data/classe e "detecção
automática não confirmada". Déficit nunca como prova de descumprimento
de TAC.

## Externos candidatos (licença verificada na fonte antes de baixar)

Consulta à API Roboflow Universe em 19/12/2026 (busca "storm drain",
"drain overflow", "manhole"). **Download bloqueado: export retornou
HTTP 429** nos dois candidatos baixáveis — parada imediata, sem retry.
SHA256/versão de arquivo: **PENDENTE** até baixar. Nada entrou em treino.

| Projeto | URL | Licença (API, 19/12/2026) | Imagens/classes | Veredito |
|---|---|---|---|---|
| drain overflow | https://universe.roboflow.com/chaitanya-kharche/drain-overflow | MIT | 302; closed/open manhole (not overflowing), open drainage (overflowing/not), drainage overflow (repair), fake manhole | Candidato p/ atributo estado; download PENDENTE (429) |
| ManHole | https://universe.roboflow.com/hazard-road-detection/manhole-v6vat | CC BY 4.0 | 1.160; manhole 1.558 inst. | Candidato p/ bueiro_tampa; download PENDENTE (429) |
| Storm drain model | https://universe.roboflow.com/new-workspace-zyqyt/storm-drain-model | CC BY 4.0 | 1.000; classes numéricas 0–6 sem semântica | Rejeitado sem semântica (provável defeito interno de tubulação; não usar como boca de lobo de rua) |

Regra mantida: dataset de emissário/outfall não vira boca de lobo de rua;
proveniência de fork Roboflow segue bloqueando redistribuição de derivados.

## Risco hídrico como contexto (Bloco 4)

Schema por face/trecho em `schema_evento.RegistroEvento` e
`drenagem.ContextoRisco`: `area_risco_inundacao` (bool|null),
`historico_alagamento` (datas), `fonte_do_dado`
(`mapa_oficial|registro_cidadao`), `data_fonte`. **NULO até fonte
oficial** — validação rejeita risco sem fonte; `None` é desconhecido,
nunca "não é risco". Não treinar alagamento (901 reservado). Sem modelo
hidrológico, previsão de cota/vazão ou mancha de inundação.

## CEMADEN — PCD Jaú

VERIFICADO em 19/12/2026: pluviômetros CEMADEN em Jaú existem e são
públicos no Mapa Interativo (https://mapainterativo.cemaden.gov.br/);
download histórico mensal por UF/município atrás de confirmação de
segurança (captcha) e, para PCD Acqua/hidrológicas, nome+e-mail com link
por e-mail (FAQ oficial: http://www2.cemaden.gov.br/contato-cemaden/).
Sem API pública documentada localizada; **captcha não contornado**.
Ingestão preparada: humano baixa o CSV mensal de Jaú (ação humana,
custo zero) → `ler_serie_cemaden_csv()` + `acumulado_janela()` cruzam
por timestamp/estação com obstrução detectada e alagamento relatado.
Série ingerida nesta frente: **nenhuma (PENDENTE do download humano)**.

Estações citadas em fonte secundária (consulta 19/12/2026): Jardim Novo
Horizonte, Jardim Sanzovo, Jardim Pedro Ometto (Fatec, divergência
interna — cautela). Códigos oficiais das estações: PENDENTE do download.

## Eventos dez/2026 — registro com correção de datas

Os valores citados no ADENDO foram conferidos; **as datas estavam
deslocadas** (evento ≠ data da notícia/balanço):

- **30/11/2026 (não 01/12):** temporal em Jaú; 105 mm em 24h no Jardim
  Novo Horizonte (Defesa Civil, balanço de 01/12), ~80 mm em pouco mais
  de 3h (radar Defesa Civil estadual); 34 casas evacuadas, 136
  desalojados; morte na Av. Dudu Ferraz confirmada em 01/12. Fontes:
  https://noticias.uol.com.br/cotidiano/ultimas-noticias/2026/12/01/dono-de-oficina-morre-apos-ficar-preso-sob-carro-em-enxurrada.ghtm
  e https://jaumais.com.br/temporal-alaga-13-bairros-arrasta-carros-e-atinge-43-casas-em-jau-mais-de-100mm-no-medidor-do-novo-horizonte/
  (INDÍCIO jornalístico; série CEMADEN oficial PENDENTE).
- **06–07/12/2026:** Rio Jaú transbordou, 7 pontos de alagamento,
  ~65 mm/24h em Jaú (Defesa Civil via imprensa). Fonte:
  https://www.interativasm.com/noticia/3045048/fortes-chuvas-provocam-transbordamento-de-rios-alagamentos-e-interdicoes-em-rodovias-no-interior-de-sp
- **18/12/2026 à noite (não 19/12):** 13 bairros alagados, 43 casas,
  ~20 carros arrastados. Chuva divergente por fonte: Defesa Civil
  municipal 98 mm em ~1h; g1/TV TEM 65 mm em 1h; CEMADEN Jardim Novo
  Horizonte 103 mm/24h, 77 mm entre 19h–20h, 96,6 mm 18h–21h (consulta
  jornalística em 19/12 08h02). Não afirmar um número único sem a série
  oficial. Fontes: jaumais.com.br (acima) e
  https://noticias.uol.com.br/cotidiano/ultimas-noticias/2026/12/19/chuva-forte-alaga-13-bairros-e-causa-danos-em-jau.ghtm

Nomes de vítimas não republicados aqui como fato de produto; contexto
operacional apenas.

## Pendente

Rota (keyframes/dispositivos reais); referência declarada para déficit;
download Roboflow pós-429; CSV CEMADEN; revisão humana antes de treino.
Cadastro oficial/mapa de risco: enriquecimento opcional.
