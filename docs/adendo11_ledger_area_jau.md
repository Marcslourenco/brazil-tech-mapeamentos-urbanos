# ADENDO 11 — Ledger de ÁREA Jaú (2026-12-21)

Sem contato externo (R-GOV), custo zero. Não fura a rota de quarta 23/12.
Dois ledgers, denominadores nunca somados: indivíduos (via/praça, rota) ×
hectares+%copa (mata ciliar/remanescente/área verde, pixel). Número único de
"total de árvores" PROIBIDO.

## 1. MapBiomas — licença e dado baixado

VERIFICADO em 21/12/2026, divergência registrada:
- Toolkit oficial (github.com/mapbiomas/user-toolkit): dados **CC BY 4.0**,
  código MIT. Catálogo GEE (developers.google.com): Terms **CC-BY-4.0**.
- Guia MapBiomas Alerta 2026 e factsheet Brasil: **CC-BY-SA**.
- FAQ oficial Brasil (brasil.mapbiomas.org/faq/?tema=dados): "públicos e
  gratuitos mediante simples referência da fonte", sem nomear licença.
Consequência: tratar derivado como **CC-BY-SA por cautela** (share-alike)
até a página da coleção fixar; atribuição sempre. Não redistribuir raster
bruto no repo; publicar só agregados com citação.

Baixado: estatísticas municipais Coleção 11 (30 m, 1985–2025), página
https://brasil.mapbiomas.org/downloads/estatisticas/ (link Drive da tabela
Biomas/Estados/Municípios), acesso 21/12/2026.
ZIP SHA256 c223fd84dcdd21e49d651788ff5a726a7e3aa04d2eab730e99407dd80a8d3e30;
XLSX SHA256 8de70a35fdd35f943e059763d128825ee08c0978948311ac03c769e0f178abfe.
Recorte Jaú geocode 3525300 extraído (30 linhas, Cerrado+Mata Atlântica,
total constante 68.707,6 ha = município inteiro, NÃO perímetro urbano).
Asset GEE da cobertura: projects/mapbiomas-public/assets/brazil/lulc/
collection11/mapbiomas_brazil_collection11_coverage_v3 — raster recortado
ao perímetro LC 389 PENDENTE (exige conta GEE; download direto GCS 403
nesta tentativa). Nenhum número de perímetro urbano afirmado.

## 2. Escala — limite declarado

30 m = 900 m²/pixel. Serve mata ciliar, remanescentes, fragmentos.
NÃO praça pequena/floresta de bolso (200 m² subpixel): Sentinel-2 10 m
cobertura grosseira + alta resolução perímetro. Árvore individual: rota/drone.

## 3. Ledger municipal (hectares, Coleção 11, município inteiro)

| classe | 1985 | 2000 | 2010 | 2020 | 2025 | Δ85-25 |
|---|---|---|---|---|---|---|
| Formação florestal (3) | 3.166,3 | 2.490,0 | 2.688,7 | 2.649,8 | 2.609,9 | −556,4 |
| Formação savânica (4) | 30,0 | 1,7 | 0,0 | 1,3 | 1,1 | −28,9 |
| Campo alagado (11) | 344,7 | 255,2 | 560,7 | 420,7 | 359,1 | +14,4 |
| Silvicultura (9) | 149,4 | 15,8 | 15,6 | 154,9 | 80,4 | −69,0 |
| Área urbanizada (24) | 1.184,1 | 2.313,2 | 3.201,7 | 3.621,3 | 3.760,5 | +2.576,4 |
| Água (33) | 1.221,7 | 1.055,2 | 1.014,3 | 974,6 | 1.002,1 | −219,6 |

Leitura: perda florestal concentrada 1985–2000, recuperação parcial até
2010, queda lenta depois. Erro de classificação por classe: PENDENTE citar
da coleção. Fragmentação/conectividade e polígonos: PENDENTE raster.
APP candidata = vegetação nativa ∩ buffer hidrografia OSM/ANA, largura de
rio ausente no dado livre = aproximação declarada, ainda não calculada.
Mapa 02 Áreas Verdes (set/2006): camada histórica de destinação, não atual.
Recorte-alvo: perímetro urbano LC 389/2010, 61,529 km², tabela 133 pontos
UTM (datum não declarado no mapa; incerteza a declarar na conversão).

## 4. Schema titularidade/destinação

Código: src/brazil_tech_mapeamentos/ledger_area.py + testes.
titularidade ∈ {publica_por_afetacao, privada, indeterminada};
destinacao ∈ {verde_lazer, institucional, APP, indeterminada};
fonte_documento+URL+data obrigatórios para afirmar qualquer um dos dois.
PROIBIDO inferir titularidade por imagem/cobertura. Floresta de bolso:
candidata só verde_lazer pública por afetação com fonte; institucional =
risco (destino construir); APP pode ser privada; indeterminada = não plantar.
RPPN Amadeu Botelho (Mapa 02): área verde privada, exemplo registrado.

## 5. Fato legal

VERIFICADO 21/12/2026, Lei 6.766/1979 art. 22, Planalto
https://www.planalto.gov.br/ccivil_03/leis/l6766.htm : desde o registro do
loteamento passam ao domínio do Município vias, praças, espaços livres e
áreas destinadas a edifícios públicos/equipamentos urbanos do projeto e
memorial. Art. 17: destinação não alterável pelo loteador desde a aprovação.
Percentual de áreas públicas NÃO é federal. Percentual local de Jaú:
PENDENTE — decretos aprovam "nos termos LC 277/2006 e LC 443/2012", texto
integral com percentual não localizado nesta passada; percentuais
observados nos decretos-piloto não são a regra. Institucional ≠ área verde.
Desafetação existe (ex. Lei Jaú 5.302/2020 desafeta área municipal);
PL 3007/26: não localizado em fonte oficial nesta busca = PENDENTE,
tratar como projeto, não lei. Matrícula CRI paga: não perseguir.

## 6. Piloto de reconstrução (amostra)

| decreto | gleba m² | institucional | verde/lazer | esforço |
|---|---|---|---|---|
| 7.833/2020 Jardim dos Ipês | 628.266,89 | 32.907,21 (5,24%, 2 áreas) | Áreas Verdes 135.303,37 (21,54%, 9 áreas numeradas); sistema de lazer vazio no quadro | ~15 min (quadro é imagem, leitura visual) |
| 7.884/2020 Majuí | 677.065,80 | 35.136,46 (5,19%) | Áreas Verdes/APP 181.111,51 (26,75%) + Sistema de Lazer 4.797,17 (0,71%) | ~8 min (texto extraível) |
| Lei 5.294/2020 Praça Jaciro Castro | PENDENTE | — | denominação de área verde, Rua Humberto Campana | ~3 min |

Fontes: Jornal Oficial 974 (13–19/11/2020) e 979 (18–24/12/2020),
jau.sp.gov.br/uploads/imprensa_oficial/. Indeterminado em todos: perímetro/
coordenadas de cada área numerada, registro efetivo no CRI (aprovação ≠
registro; art. 22 só vale do registro), desafetações posteriores.
Escalar: ~10 min/decreto quando texto extraível; quadro-imagem dobra.
Decisão de escalar é do CTO com esse número.
