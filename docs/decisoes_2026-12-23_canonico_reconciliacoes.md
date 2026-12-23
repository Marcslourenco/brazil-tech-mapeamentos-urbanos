# Decisões 23/12/2026 — conjunto canônico ZIP 21/12 e reconciliações Jaú

Decisão de Marcos (23/12/2026): o ZIP `dados_jau_painel_2026-12-21.zip` é o
conjunto **canônico**. Números do painel gerados pelo método anterior
(420 fragmentos / 2.172,7 ha / candidato 2.251,4 ha / APP 256,6 ha em grade)
ficam **SUBSTITUÍDOS — histórico de método**, não vigentes. Canônico **não
validado em campo**. Rótulo obrigatório mantido: **cobertura vegetal verde
por índice, composição não discriminada** — não é mata, remanescente nem
hectares de copa (PENDENTE calibração).

## A. Recálculo sobre o conjunto canônico (23/12/2026)

Método: geometrias do ZIP (`09_fragmentos_cobertura_verde.geojson`,
`06_app_candidata.geojson`, `04_perimetro_urbano_lc389.geojson`) projetadas
a UTM 22S/WGS84 (fórmula do projeto, `f8lite_jau.lonlat_to_utm22s`) e
interseção vetorial exata (GEOS/shapely). Validação do método: perímetro
reproduz 61,567 km² e fragmentos somam 2.145,26 ha, iguais aos declarados.

| valor | resultado | leitura |
|---|---|---|
| Fragmentos canônicos | **412 polígonos, 2.145,3 ha** (Sentinel-2 04/11/2026, NDVI≥0,5, NDMI>0, máscara SCL, componente ≥0,2 ha, simplificação 5 m) | substitui 420 / 2.172,7 ha |
| Distribuição | 0,2–0,5 ha: 205 frag / 64,1 ha; 0,5–1: 92 / 64,8; 1–5: 90 / 207,4; ≥5: 25 / 1.808,9; maior 420,3 ha | recalculada dos `area_ha` do ZIP |
| APP candidata declarada | **238,8 ha** (buffer vetorial 30 m hidrografia ANA BHO base 2015 + raio 50 m nascentes 2008; largura do rio ausente = aproximação) | substitui 256,6 ha (grade 10 m) |
| APP candidata — geometria do ZIP | **236,0 ha** em UTM 22S (236,5 ha geodésico aprox.) | **não reproduz os 238,8 declarados: Δ2,8 ha (1,2%), origem PENDENTE** — não ajustar silenciosamente; derivados abaixo usam a geometria, com denominador declarado |
| APP ∩ fragmentos | **169,0 ha** (71,6% da APP geométrica; 7,9% dos fragmentos) | substitui 186,1 ha; 31 fragmentos com APP > 0 |
| APP fora dos fragmentos | **67,1 ha** (236,0 − 169,0, mesma base geométrica) | substitui ~71 ha; INDÍCIO de APP sem verde candidato, nunca constatação de degradação |
| Fragmentos fora da APP | 1.976,3 ha | "não ciliar por esta base"; córrego não mapeado = INDETERMINADO |
| Recorte no perímetro LC 389 | APP dentro 234,6 ha, **fora 1,4 ha**; fragmentos dentro 2.142,6 ha, fora 2,7 ha; interseção dentro 168,9 ha; APP sem verde dentro do perímetro 65,7 ha | a geometria vaza o perímetro apesar de o LEIAME dizer "dentro do perímetro" — declarar, não recortar em silêncio |

Não usar 238,8 − 169,0 = 69,8 ha como "APP sem verde": mistura total
declarado com interseção geométrica. Valor vigente: **67,1 ha** (base
geométrica), com a discrepância 238,8 × 236,0 PENDENTE de explicação na
origem (área pré-simplificação? outro CRS? — não verificado).

### PENDENTE — não recalculado, com motivo

- **Triagem ESA WorldCover sobre o canônico: PENDENTE.** O raster
  (2021 v200, tile S24W051) não está no ZIP nem localizado localmente —
  a triagem anterior foi leitura pública AWS não arquivada. Sem raster
  local, não recalcular e **não transportar** a composição antiga
  (lavoura 787,2 / campo 665,6 / arbórea 625,4 / construída 166,9 ha,
  ~65% lavoura+campo) do candidato histórico de 2.251,4 ha para os
  2.145,3 ha canônicos: universos e geometrias diferentes.
- **Candidato total canônico (incl. componentes <0,2 ha): PENDENTE.**
  O ZIP só traz fragmentos ≥0,2 ha regenerados; 2.251,4 ha é do método
  anterior. Não subtrair 2.251,4 − 2.145,3 para inventar o resíduo.
- **Composição dos 412 fragmentos / hectares de copa: PENDENTE**
  (triagem acima + calibração de campo inexistente).
- **Origem dos 238,8 ha** vs 236,0 ha da geometria: PENDENTE.
- Validação de campo do conjunto canônico: **não feita**.

Painel `painel_estagio_jau_2026-12-21.html` alinhado em 23/12/2026:
textos e números no canônico e círculos de fragmentos substituídos pelos
412 centroides do ZIP (área do ZIP; APP por fragmento recalculada acima,
soma 169,0 ha). Histórico substituído aparece só rotulado como tal.

## B. Tabela única de reconciliações (universo / método / data / fonte)

| tema | números | universo, método, data, fonte | leitura permitida / proibida |
|---|---|---|---|
| Faces IBGE | **9.084** / **8.869** / **5.925** | 9.084 = faces identificadas na Base de Faces de Logradouros 2022 (arquivos 07/06/2024; 13.550 segmentos, 4.466 sem CD_FACE fora). 8.869 = faces da Pesquisa Urbanística do Entorno 2022 no ZIP (setores selecionados, experimental, divulgado 16/12/2026). 5.925 = subconjunto residencial da base de faces (TOT_RES>0) | Cobertura do projeto: **0 de 9.084**. Entorno não se compara às 9.084 nem direto às 5.925: exige casar os setores selecionados da pesquisa — **PENDENTE**, comparação bloqueada até lá. Proxy OSM 7.595 é outra unidade, nunca somar |
| APP | **238,8 ha** declarados (236,0 geometria) × **3.774,9 ha** FBDS | 238,8 = buffer 30 m ANA BHO (base 2015) + 50 m nascentes, recorte perímetro urbano LC 389 (61,567 km²). 3.774,9 = APP FBDS do **município inteiro**, faixas por classe de largura do curso/massa d'água, arquivos no servidor 24/08/2023, ano-base das imagens PENDENTE (LEIAME do ZIP FBDS/MapBiomas 21/12/2026) | Universos distintos (perímetro × município) e métodos distintos: não é divergência nem soma. Nenhum dos dois é APP legal confirmada (APP urbana pode ter faixa própria por lei/estudo municipal) |
| Nascentes | **255** FBDS × **8** de 2008 | 255 = pontos modelados/derivados da hidrografia FBDS, município inteiro, ano-base PENDENTE. 8 = levantamento de campo/GPS da dissertação de Valéria Lopes Rodrigues (EESC/USP 2008, Tabela 5.4, UTM SAD69 convertido, incerteza de dezenas de metros), recorte do estudo | 255 não é contagem de campo; 8 não é censo municipal. Não subtrair, não declarar 247 "novas/perdidas" |
| Mata nativa em APP | **856,0 ha = 22,7%** | Interseção FBDS APP × uso do solo, sobre os 3.774,9 ha de APP municipal; silvicultura 0,2 ha; antropizada 2.759,5 ha. **Ano-base desconhecido** (arquivos 2023, imagem PENDENTE) | Histórico municipal, não estado atual; não aplicar 22,7% aos 238,8/236,0 ha do perímetro nem chamar de mata ciliar urbana atual |
| Temperatura LST | **38,4 °C** × **37,7 °C** | Landsat 9, 14/11/2026 ~13:16 UTC, temperatura de superfície (não do ar). 38,4 = média **simples** das médias setoriais, 268 setores urbanos com LST válido (sede + Potunduva). 37,7 = média **ponderada por pixels** LST válidos, só sede (251 setores com dado). Recalculado 23/12 de `ndvi_lst_por_setor.csv`: sede simples 38,6; todos ponderada 37,5 | Diferem em universo **e** ponderação: citar sempre os dois com método/universo; nenhum é "a temperatura de Jaú" |
| Bairro | **201 → 186** | 201 = rótulos distintos de localidade CNEFE (`dsc_locali`) nas 8.869 faces do Entorno; 186 = os que têm ao menos uma face com domicílio particular permanente >0 (recalculado 23/12 do ZIP). Grafias com erro existem (ex.: "C0HAB", "COBDOMINIO FLAMBOYANT"). Jaú está **fora** da malha oficial de bairros IBGE 2022. OSM traz 13 nós `place`, outra aproximação | Aproximação rotulada, **proibido desenhar limite/polígono de bairro** a partir disso. Unidade publicável: setor censitário e distrito |
| Boca de lobo | "57% sem boca" → reescrito | Entorno 2022, 8.869 faces: registro de bueiro/boca de lobo **sim 3.834 (43,2%)**, **não 5.035 (56,8%)** (recalculado 23/12 do ZIP) | Frase vigente: "em 56,8% das faces pesquisadas em 2022 não há registro de boca de lobo **naquela face**". Proibido "57% da cidade sem drenagem": a boca pode estar na face vizinha/esquina; registro é presença na face em 2022, não funcionamento nem capacidade |
| Arborização IBGE | faixas, não contagem | Entorno 2022 por face: sem árvores 1.623; 1–2: 1.432; 3–4: 1.313; 5+: 4.501 (códigos de faixa, teto aberto) | Piso aritmético = 1.432×1 + 1.313×3 + 4.501×5 = **27.876 árvores no mínimo** nas faces pesquisadas — é **mínimo de faixa, não contagem**; não comparar direto com inventário/censo que conta árvore a árvore |
| Estudo Fatec/UFSCar (ABRHidro) | 2 mortes, 864 residências, 139 estabelecimentos, déficit de mata >70% a montante | Números atribuídos ao estudo, **PDF fonte não localizado nos documentos do projeto em 23/12/2026** | **INDÍCIO até ler o PDF fonte** (universo, data do evento, método do déficit PENDENTES). Não misturar com relatos de **85 / ~500 famílias** (fontes/datas próprias, PENDENTE — famílias ≠ residências) nem com números **rurais** (universo distinto). O "864 residências" também aparece como relato da cheia de 29–30/01/2022 no LEIAME do ZIP: se é a mesma origem, PENDENTE confirmar — não somar nem duplicar |
