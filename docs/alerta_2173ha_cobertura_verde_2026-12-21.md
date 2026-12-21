# Alerta 2.173 ha — cobertura vegetal verde por índice (21/12/2026)

RÓTULO OBRIGATÓRIO até classificação calibrada: **cobertura vegetal verde por
índice, composição não discriminada**. PROIBIDO "mata urbana", "remanescente"
ou "hectares de copa" para estes números. Hectares de copa: PENDENTE.

## Perímetro
LC 389/2010, 133 pontos UTM, área calculada 61,567 km² vs 61,529 declarada
(Δ0,06%, aceito). Datum NÃO declarado na fonte; conversão assumida
SIRGAS2000/WGS84, zona UTM 22S (meridiano central −51°), incerteza de dezenas
de metros. Se o datum original for SAD69, deslocamento adicional da mesma ordem.

## Método que gerou os 420 (reprodutível)
Sentinel-2 L2A cena S2C_22KGA_20261104_0_L2A, 04/11/2026, 10 m/px.
Máscara válida: SCL fora de {0,1,3,8,9,10,11}. Candidato:
NDVI ≥ 0,5 E NDMI > 0, dentro do perímetro = 2.251,4 ha.
Componentes conexos 8-vizinhos ≥ 20 px (0,2 ha) = 420 fragmentos, 2.172,7 ha.
NDVI≥0,3 = 3.298,5 ha é métrica distinta, proibida como copa.

## Aritmética do alerta (confirmada)
2.172,7 / 2.610 ha de formação florestal municipal (MapBiomas Col.11, 2025)
= 83% da floresta do município dentro de 9% do território: implausível como
floresta. Mancha urbana MapBiomas 3.761 ha vs perímetro legal 6.157 ha →
2.396 ha não construídos; fragmentos cobrem 91% disso. Logo: verde de
qualquer tipo (cana, pasto, lote vago, praça, canteiro_central), não floresta.

## Cruzamento por classe — MapBiomas PENDENTE, triagem ESA WorldCover
Raster MapBiomas Col.11 não está em mão: só estatísticas municipais CSV.
Acesso ao raster é via GEE (asset
projects/mapbiomas-public/assets/brazil/lulc/collection11/mapbiomas_brazil_collection11_coverage_v3,
conta GEE exigida) ou plataforma com login. Sem conta nova: cruzamento
MapBiomas por fragmento = PENDENTE. Alternativas: (a) conta GEE do
contratante + toolkit oficial; (b) download por bioma na plataforma logada.

Triagem executada com ESA WorldCover 2021 v200, 10 m, tile S24W051
(CC BY 4.0, leitura pública AWS), reamostrado à grade Sentinel, dentro dos
2.251,4 ha candidatos: lavoura 739,2 ha; campo/pasto 633,5 ha; cobertura
arbórea 525,8 ha; área construída 335,8 ha; solo exposto 14,3 ha; água
2,4 ha; arbustivo 0,4 ha. Ou seja, só ~23% do candidato é cobertura arbórea
nessa classificação; ~61% é lavoura+campo. Confirma o alerta.
Ressalva: WorldCover 2021/10 m ≠ MapBiomas 2025/30 m ≠ Sentinel nov/2026;
cruzamento é TRIAGEM, não verdade absoluta. Classes WorldCover não são
classes MapBiomas (Formação Florestal/Savânica/Pastagem/Cana/Mosaico).

## Distribuição de tamanho (420 fragmentos ≥0,2 ha)
<0,2 ha: 0 fragmentos por construção do corte (78,7 ha candidatos fora dos
fragmentos, não contados). 0,2–0,5 ha: 212 frag, 65,1 ha. 0,5–1 ha: 92 frag,
64,6 ha. 1–5 ha: 91 frag, 207,8 ha. ≥5 ha: 25 frag, 1.835,2 ha (84% da
área). Praça e canteiro_central caem nas faixas pequenas e não são
remanescente; faixas não somadas num total de "mata".

## APP candidata — buffer fechado com ANA
Hidrografia: ANA BHO bacia do Tietê, trechos de drenagem (SIRGAS 2000,
base 2015, acesso livre SNIRH), 152 trechos no bbox de Jaú, SHA256 do ZIP
c21fe201de59a01b2c52679210b139efdb43657e9334811d7af7dd55b31e89d6, baixado
21/12/2026. Buffer de 30 m por lado desenhado como faixa de ~70 m na grade
de 10 m (aproximação declarada; largura do rio ausente no dado, faixa legal
varia com a largura do curso) + raio de 50 m nas 8 nascentes de 2008.
APP candidata dentro do perímetro: 256,6 ha. Candidato verde dentro da APP:
187,4 ha; dentro dos 420 fragmentos: 186,1 ha ciliares candidatos vs
1.986,6 ha não ciliares. Composição do candidato em APP (WorldCover,
triagem): arbórea 94,6 ha, campo 38,9, lavoura 33,0, construída 20,1.
OSM local não tem hidrografia (extrato só vias) e Overpass retornou
502/406 nas tentativas; OSM subestima córrego/nascente, APP por OSM
subestimaria. Ausência de trecho ANA/OSM não prova ausência de curso:
fragmento fora do buffer = "não ciliar por esta base", indeterminado
quanto a córregos não mapeados. Sem concluir ausência.

## Estágio
PRONTO: perímetro, método, distribuição, APP candidata ANA, triagem
WorldCover. PENDENTE: cruzamento MapBiomas por fragmento (GEE/login),
copa calibrada, hectares de copa.
