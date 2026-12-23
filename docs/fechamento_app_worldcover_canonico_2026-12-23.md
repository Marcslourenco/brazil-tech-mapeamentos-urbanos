# Fechamentos 1–3 — APP e triagem WorldCover sobre o canônico (23/12/2026)

Conjunto canônico: ZIP `dados_jau_painel_2026-12-21.zip`
(SHA256 `7e9119b51bba8e85ca009284f27110ce74733ff355ba90fa03ee93eccaa9ba2e`),
412 fragmentos / 2.145,3 ha, APP candidata vetorial, perímetro LC 389.
Script reprodutível: `fechamento_app_worldcover_canonico_2026-12-23.py`
(mesma pasta; saída em `fechamento_app_worldcover_canonico_2026-12-23.json`;
dependências shapely/pyproj/rasterio/numpy). Áreas em EPSG:32722
(UTM 22S/WGS84), interseção vetorial exata (GEOS). Nada commitado —
consolidação central. Rótulo mantido: **cobertura vegetal verde por índice,
composição não discriminada**; nenhum número abaixo é mata, remanescente,
hectares de copa ou mata ciliar. Canônico não validado em campo.

Correção de premissa: o resíduo não é interno a dentro+fora. Dentro+fora
fecha exato com a geometria do ZIP; o Δ é entre o **total declarado**
(238,8 ha, propriedade `area_ha` e LEIAME) e a **geometria** (236,031357 ha).

## 1) Resíduo APP — causa geométrica testada

| valor | precisão cheia (ha) | exibido (ha) |
|---|---|---|
| APP declarada (ZIP/LEIAME) | 238,8 (1 casa, origem) | 238,8 |
| APP geometria do ZIP (14 partes, UTM 22S) | 236,031357 | 236,0 |
| APP ∩ fragmentos (dentro) | 168,949348 | 168,9 |
| APP − fragmentos (fora) | 67,082009 | 67,1 |
| dentro + fora | 236,031357 | 236,0 |
| **resíduo interno** (geometria − dentro − fora) | **−0,00000000002** | **0,0** |
| **Δ declarado − geometria** | **2,768643** (1,16% do declarado) | **2,8** |

Hipóteses testadas e excluídas, com medida:

- **Sobreposição entre partes da APP**: soma das 14 partes = união =
  236,031357 ha; sobreposição = 0,000000 ha. Geometria válida
  ("Valid Geometry"). Menor parte 0,022365 ha, maior 169,852680 ha —
  sem sliver que explique 2,77 ha.
- **Arredondamento**: declarado tem 1 casa (±0,05 ha no máximo);
  Δ = 2,768643 ha é 55× isso. Coordenadas do GeoJSON com precisão cheia.
- **CRS/projeção**: SIRGAS2000 UTM 22S (EPSG:31982) = 236,031357 ha
  (Δ ≈ 5×10⁻⁹ ha); área geodésica WGS84 = 235,848949 ha (−0,182 ha);
  UTM 23S (fuso errado) = 236,441489 ha (+0,410 ha, ainda 2,359 ha aquém
  de 238,8); Web Mercator (EPSG:3857) = 276,801708 ha. Nenhum CRS usual
  reproduz 238,8.
- **Recorte no perímetro**: APP dentro do perímetro = 234,581859 ha,
  fora = 1,449498 ha — a geometria vaza o perímetro apesar de o LEIAME
  dizer "dentro do perímetro"; o vazamento afasta ainda mais do declarado,
  não explica o Δ. Fragmentos: dentro 2.142,589149 ha, fora 2,670851 ha.
  APP∩fragmentos dentro do perímetro = 168,926727 ha; APP fora dos
  fragmentos dentro do perímetro = 65,655132 ha (fora do perímetro:
  1,426877 ha).
- **Soma sem dissolver**: soma dos buffers individuais clipados ao
  perímetro (591 trechos ANA + 8 nascentes, sem união) = 247,697653 ha ≠ 238,8.
- **Reconstrução do buffer das fontes do próprio ZIP** (30 m hidrografia
  ANA BHO base 2015 + 50 m nascentes 2008): buffer→clip perímetro =
  237,272197 ha; linhas clipadas→buffer→clip = 235,560420 ha; linhas
  clipadas→buffer sem clip final = 244,100550 ha. Nenhuma ordem reproduz
  238,8 nem a geometria do ZIP (diferença simétrica reconstrução×ZIP =
  12,292378 ha). Vértices por parte da APP do ZIP: 653, 114, 47, 42, 38,
  32, 13, 10, 10, 9, 7, 7, 5, 5 — partes pequenas com 5–13 vértices
  indicam simplificação forte da geometria exportada.

**Conclusão (VERIFICADO nas medidas; origem HIPÓTESE/PENDENTE):**
dentro+fora fecha com a geometria, resíduo interno zero. Os 2,768643 ha
são divergência declarado×geometria, não explicada por sobreposição,
topologia, recorte, CRS nem arredondamento. HIPÓTESE restante: o 238,8
foi calculado sobre geometria anterior à simplificação/recorte exportado,
ou sobre subconjunto hidrográfico distinto do arquivo 05 do ZIP — o script
de geração do ZIP não está neste workspace, origem **PENDENTE**.
Denominador vigente: **geometria, 236,031357 ha**. Proibido misturar:
238,8 − 168,949348 = 69,851 ha não é "APP sem verde". Valor vigente fora
dos fragmentos: **67,082009 ha** (base geométrica total); se o recorte
declarado for o perímetro, **65,655132 ha** — declarar o denominador
sempre, não trocar em silêncio.

Fragmentos (conferência): 412 polígonos, soma = união = 2.145,260000 ha
(sobreposição entre fragmentos ≈ 1×10⁻¹² ha; soma das propriedades
`area_ha` idêntica). 138 fragmentos inválidos na origem (anéis que se
tocam, típico de poligonização de pixel); `make_valid` não altera a área
total. Perímetro recalculado: 61,566729 km².

## 2) Triagem ESA WorldCover 2021 v200 sobre o canônico

Fonte: ESA WorldCover 2021 v200, 10 m, tile S24W051, **CC BY 4.0**,
leitura pública AWS em 23/12/2026
(`https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_S24W051_Map.tif`);
recorte local salvo ao lado do script
(`worldcover_2021_v200_recorte_jau.tif`, SHA256
`d3034cba44b860ac1c36e540fa0a7c37496abcb6f54fa6ba029ed8189ffe27a8`,
bounds lon −48,615667…−48,480167, lat −22,351750…−22,243167; o raster não
estava no ZIP nem local antes desta leitura).
Método: interseção **exata** pixel×polígono em UTM 22S — cantos de cada
pixel candidato projetados, área da interseção somada por classe; sem
amostragem de centroide, sem reamostragem. Soma das classes fecha com a
área do polígono; resíduo sem classe/nodata medido abaixo. Percentuais
exibidos (2 casas) podem somar 99,99 por arredondamento; a soma em
precisão cheia é 100.

**Ressalvas obrigatórias da triagem:** época **2021** × fragmentos
Sentinel-2 de **04/11/2026** (desencontro de ~5 anos); resolução 10 m nos
dois, grades distintas; classe 10 *tree cover* é cobertura arbórea e
**inclui silvicultura** (plantio) — não é mata, remanescente nem hectares
de copa; triagem de composição, **não verdade** nem validação de campo.
Os percentuais antigos (61%/65% sobre 2.251,4 ha) **não** foram
reaproveitados: tudo abaixo foi recalculado sobre os 412 fragmentos /
2.145,260000 ha canônicos.

### 2a) 412 fragmentos — 2.145,260000 ha

| classe WorldCover 2021 | ha (precisão cheia) | ha exibido | % |
|---|---|---|---|
| 40 cropland (lavoura) | 768,083833 | 768,1 | 35,80 |
| 30 grassland (campo/pasto) | 644,492134 | 644,5 | 30,04 |
| 10 tree cover (arbórea, incl. silvicultura) | 599,844563 | 599,8 | 27,96 |
| 50 built-up (construída) | 126,656856 | 126,7 | 5,90 |
| 60 bare/sparse (solo exposto/esparso) | 4,059553 | 4,1 | 0,19 |
| 80 permanent water (água) | 1,860748 | 1,9 | 0,09 |
| 20 shrubland (arbustiva) | 0,254385 | 0,3 | 0,01 |
| 90 herbaceous wetland | 0,007928 | 0,0 | 0,00 |
| **soma das classes** | **2.145,260000** | **2.145,3** | **100,00** |
| resíduo sem classe/nodata (classe 0) | −0,00000005 (numérico; nodata ausente) | 0,0 | 0,00 |

Leitura permitida: dentro do verde por índice de nov/2026, a triagem de
2021 classifica a maior parte como lavoura+campo/pasto
(768,083833 + 644,492134 = 1.412,575967 ha, 65,85% — soma recalculada
neste universo, não o número antigo transportado) e 599,844563 ha como
cobertura arbórea incluindo silvicultura. Composição continua
**não discriminada** para fins de mata/copa: separar plantio de
remanescente exige cruzamento próprio (MapBiomas silvicultura × formação
florestal, PENDENTE) e calibração de campo inexistente.

### 2b) APP ∩ fragmentos — 168,949348 ha (cruzamento por classe)

| classe WorldCover 2021 | ha (precisão cheia) | ha exibido | % de 168,949348 |
|---|---|---|---|
| 10 tree cover (arbórea, incl. silvicultura) | 106,731870 | 106,7 | 63,17 |
| 30 grassland (campo/pasto) | 32,159136 | 32,2 | 19,03 |
| 40 cropland (lavoura) | 23,925848 | 23,9 | 14,16 |
| 50 built-up (construída) | 4,345649 | 4,3 | 2,57 |
| 80 permanent water (água) | 1,168711 | 1,2 | 0,69 |
| 60 bare/sparse (solo exposto/esparso) | 0,618134 | 0,6 | 0,37 |
| **soma** | **168,949348** | **168,9** | **100,00** |
| resíduo sem classe/nodata | −0,000000004 | 0,0 | 0,00 |

Isto é **classe de triagem 2021 dentro da interseção geométrica** — não é
"mata ciliar", não é "APP com mata", não é APP legal confirmada. O 63,17%
não substitui nem confirma percentual antigo algum.

### 2c) APP fora dos fragmentos — 67,082009 ha (contexto do item 3)

| classe WorldCover 2021 | ha (precisão cheia) | ha exibido | % de 67,082009 |
|---|---|---|---|
| 50 built-up (construída) | 33,243639 | 33,2 | 49,56 |
| 10 tree cover (arbórea, incl. silvicultura) | 16,046834 | 16,0 | 23,92 |
| 40 cropland (lavoura) | 7,292197 | 7,3 | 10,87 |
| 30 grassland (campo/pasto) | 7,251115 | 7,3 | 10,81 |
| 80 permanent water (água) | 2,006188 | 2,0 | 2,99 |
| 60 bare/sparse (solo exposto/esparso) | 1,242037 | 1,2 | 1,85 |
| **soma** | **67,082009** | **67,1** | **100,00** |
| resíduo sem classe/nodata | −0,000000002 | 0,0 | 0,00 |

Nota de coerência: 16,046834 ha aparecem como tree cover em 2021 mas fora
dos fragmentos NDVI≥0,5/NDMI>0 de nov/2026 — desencontro de data, limiar e
grade; reforça que o item 3 é INDÍCIO, não constatação.

## 3) Rótulo exato dos 67,082009 ha (exibido: 67,1 ha)

Rótulo vigente, sem variação:

> **APP sem cobertura vegetal detectada por índice — 67,1 ha (INDÍCIO)**

com as três ressalvas visíveis junto ao número, sempre:

1. **Largura do rio desconhecida** — a faixa é buffer de 30 m sobre a
   hidrografia ANA BHO (base 2015) + raio de 50 m nas nascentes de 2008,
   aproximação declarada; a faixa legal varia com a largura do curso,
   ausente no dado.
2. **Desencontro de datas** — cobertura por índice Sentinel-2 de
   04/11/2026 × hidrografia ANA base 2015/nascentes 2008 × triagem
   WorldCover 2021; ausência no índice de 2026 não prova ausência no
   terreno nem em outra data.
3. **APP urbana com regra própria** — município pode fixar faixa diferente
   por lei/estudo próprio; esta é APP **candidata**, não APP legal
   confirmada, e a faixa pode diferir.

Classificação: **INDÍCIO**, nunca constatação de degradação, desmatamento
ou irregularidade. Denominador: geometria do ZIP (236,031357 ha);
dentro do perímetro LC 389 o mesmo rótulo vale para 65,655132 ha
(exibido 65,7 ha) — publicar um dos dois com o recorte declarado.
Proibido derivar de 238,8 − 168,9.

## Fontes, datas e licenças

- ZIP canônico 21/12/2026 (LEIAME interno): fragmentos Sentinel-2C
  04/11/2026 NDVI≥0,5, NDMI>0, máscara SCL, componente ≥0,2 ha,
  simplificação 5 m (Copernicus, uso livre com atribuição); APP buffer
  30 m hidrografia ANA BHO bacia do Tietê base 2015 (acesso livre SNIRH)
  + 50 m nascentes dissertação EESC/USP 2008; perímetro LC 389/2010
  vetorizado dos 133 pontos UTM (datum assumido SIRGAS2000/WGS84).
- ESA WorldCover 2021 v200, tile S24W051, 10 m, CC BY 4.0 — leitura
  pública AWS 23/12/2026, recorte local arquivado (SHA256 acima).
- Recálculo: 23/12/2026, script e JSON ao lado deste relatório.
  Sem contato externo, sem pagamento, held-out intacto.

## PENDENTE

- Origem dos 238,8 ha declarados (script de geração do ZIP ausente aqui).
- Validação de campo do canônico e calibração de composição/copa.
- Cruzamento MapBiomas silvicultura × formação florestal sobre o canônico.
- Decisão de publicação: 67,082009 ha (geometria total) × 65,655132 ha
  (dentro do perímetro), com denominador declarado.
