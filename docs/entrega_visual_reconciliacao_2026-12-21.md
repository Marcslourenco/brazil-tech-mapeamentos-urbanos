# Entrega visual — reconciliação e painel local (21/12/2026)

Não publicar sem decisão expressa de Marcos. Painel local:
`~/workspace/your_files/brazil-tech/painel_estagio_jau_2026-12-21.html`
(Leaflet embutido; camadas vetoriais abrem offline, fundo OSM exige internet).
Gerador: `mapa_base/gerar_painel_visual.py`. Sem camada de nascentes, sem
contagem de árvores, sem hectares de copa, sem "mata/remanescente" como fato,
sem placeholder.

## 0a. 2.173 vs 2.251 ha — causa e valor único
Candidato total = **2.251,4 ha** (Sentinel-2 L2A 04/11/2026, 10 m,
NDVI ≥ 0,5 e NDMI > 0, máscara SCL, dentro do perímetro LC 389).
Fragmentos ≥ 0,2 ha = 420, somando **2.172,7 ha**. Diferença de 78,7 ha =
componentes conexos < 0,2 ha, fora dos fragmentos. Não é limiar novo nem
perímetro novo: são dois recortes do mesmo candidato. Valor único do
candidato: 2.251,4 ha; valor dos fragmentos: 2.172,7 ha, sempre rotulados.

## 0b. Residual de 352 ha — classificado
Triagem ESA WorldCover dentro dos 2.251,4 ha: lavoura 739,2; campo/pasto
633,5; cobertura arbórea 525,8; **construída 335,8; solo exposto 14,3;
água 2,4; arbustiva 0,4**. O residual 739+634+526 → faltantes são
construída+solo+água+arbustiva = 352,9 ha. Arbustiva (0,4 ha) pode ser
regeneração/cerrado; não some no total sem classe.

## 0c. WorldCover — versão, época, licença, limites
ESA WorldCover 2021 v200, 10 m, tile S24W051, CC BY 4.0 (leitura pública
AWS). "Tree cover" é cobertura arbórea e **inclui silvicultura** (plantio).
Desencontro temporal: época 2021 vs Sentinel nov/2026 — triagem, não verdade
absoluta. Separar plantio de remanescente exige cruzar MapBiomas
Silvicultura × Formação Florestal: PENDENTE (raster MapBiomas exige conta
GEE ou login na plataforma; sem conta nova). 525,8 ha NÃO é hectares de copa.

## 0d. 526 ha arbóreos — mancha construída vs periurbano
Mancha urbana MapBiomas = 3.761 ha; perímetro legal = 6.157 ha. O total
arbóreo não é "arborização urbana de Jaú". Separação por proxy declarado
no painel (raster MapBiomas não está em mão).

## 0e. APP candidata — método e ressalva
256,6 ha no perímetro; 186,1 ha dentro dos fragmentos. Buffer de 30 m sobre
hidrografia ANA BHO bacia do Tietê (SIRGAS 2000, base 2015, acesso livre
SNIRH em 21/12/2026) + raio de 50 m em nascente. Largura do rio ausente no
dado = aproximação declarada; faixa legal varia com a largura do curso.
APP urbana tem regra própria: município pode fixar faixa diferente com
estudo/lei. Os ~71 ha de APP sem cobertura verde candidata (257 − 186) são
INDÍCIO, nunca constatação de degradação. Rótulo: "APP candidata", nunca
mata ciliar confirmada. Ausência de trecho mapeado não prova ausência de
curso; fragmento fora do buffer é indeterminado quanto a córregos não
mapeados.

## Painel — camadas
Rota A/B/C e UDP 01 ±300 m; perímetro LC 389 (61,567 km², erro 0,06%,
datum assumido SIRGAS2000/WGS84 UTM 22S); setores com NDVI (Sentinel-2
04/11/2026) e LST (Landsat 9 14/11/2026); fragmentos por centroide com
rótulo de triagem; cobertura 0 de 9.084 faces em destaque; semáforo com
commit/data. Faces IBGE individuais não embutidas (9.084 geometrias);
denominador declarado no painel.

## Correção — triagem recomputada (21/12/2026, noite)
A soma da triagem informada fechava (2.251,4 ha, residual 0,0), mas a
composição NÃO reproduz com alinhamento geodésico correto (WorldCover
amostrado no centro de cada pixel Sentinel-2; conferido por subpixel 2×2 e
pela grade WorldCover). Recomputado dentro do candidato: lavoura 787,2;
campo/pasto 665,6; arbórea 625,4; construída 166,9; solo exposto 4,3;
água 1,9; arbustiva 0,3 ha. HIPÓTESE: erro de registro de ~45 m na triagem
original (deslocar ~5 px aproxima os valores antigos). Valores antigos
(739/634/526/336) ficam superseded; não usar sem refazer a origem.
Separação dos 625,4 ha arbóreos por proxy declarado (built-up WorldCover
dilatado ≤100 m; mancha proxy 4.013,7 ha, +6,7% vs mancha MapBiomas
3.761 ha informada, raster não em mão): dentro 382,0 ha (61,1%), fora
243,4 ha (38,9%, periurbano/expansão/bordas, ainda dentro do perímetro
LC 389). Sensibilidade: raio 50 m → 291/334; 300 m → 529/96 ha.
