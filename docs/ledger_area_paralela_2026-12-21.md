# Linha paralela — ativo verde por ÁREA (21/12/2026)
Não fura rota quarta. Sem contato/pagamento. Dois cadernos nunca somados:
indivíduos via/praça (rota) × hectares+%copa (mata ciliar/remanescente/bosque).
Praça entra nos dois, métodos distintos. Nome/destinação/titularidade: camada
documental separada, nunca inferida por imagem; verificado só 6 bosques 2019 e
94 praças edital 2023 sem lista nominal; resto PENDENTE. Mapa 02/2006 histórico.

## Estágio por item
1. PRONTO recorte: tabela 133 pontos UTM Mapa 05A LC389 OCR (RapidOCR) +
validação: área shoelace 61,567 km² vs declarada 61,529 (Δ0,06%); distâncias
de segmento conferem exceto arcos Des/R e 1 segmento divergente (OCR).
Datum não declarado: assumido SIRGAS2000/WGS84 UTM22S, incerteza dezenas m.
Arquivos mapa_base/ledger_area/perimetro_* (fora repo público: dado bruto).
MapBiomas atual é MUNICÍPIO 688 km², majoritariamente rural, rotulado assim.
2. PENDENTE copa calibrada: sem amostras conferência campo/alta resolução com
acurácia, hectares de copa NÃO afirmados. Candidato vegetação densa Sentinel-2
10m 04/11/2026 NDVI>=0,5 e NDMI>0 = 2.251,4 ha no perímetro (proxy, inclui
grama/agricultura). NDVI>=0,3 = 3.298,5 ha é métrica distinta, proibido como copa.
3. APROXIMAÇÃO declarada: 420 fragmentos candidatos >=0,2 ha, 2.172,7 ha,
ID FRAG-#### + ha + centroide/bbox em fragmentos_candidatos.csv (local).
Polígono fino por fragmento PENDENTE (bbox/centroide hoje).
4. PARCIAL APP: raio 50 m nas 8 nascentes aplicado (5,9 ha APP candidata,
5,5 ha candidato denso dentro). Faixa marginal 30 m hidrografia PENDENTE:
Overpass OSM 502 nas tentativas 21/12, ANA não baixada; largura rio ausente
no dado livre = aproximação declarada quando vier. Mata ciliar ainda não
separada de remanescente (classe no CSV é candidata por APP nascente só).
5. PRONTO parcial fragmentação: 420 frag, média 5,17 ha, maior 424,53 ha.
Borda/área e vizinho mais próximo PENDENTE (exige polígono).
6. Série MapBiomas municipal 1985-2025 já no adendo11, limite 30m/900m²;
fragmento <0,5 ha não medível; série por fragmento PENDENTE raster GEE.
7. Escala: MapBiomas 30m fragmento grande/série; Sentinel-2 10m >=0,2 ha;
alta resolução perímetro praça, data captura Esri PENDENTE.
8-9. Acima. 10. Este estágio.

## Correção 21/12/2026 (alerta 2.173 ha)
Os 420 fragmentos são "cobertura vegetal verde por índice, composição não
discriminada" — não mata, não remanescente, não copa. Ver
docs/alerta_2173ha_cobertura_verde_2026-12-21.md: triagem WorldCover mostra
maioria lavoura+campo; APP candidata ANA fechada (186,1 ha ciliares
candidatos); cruzamento MapBiomas PENDENTE de GEE/login.
