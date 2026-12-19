# Mapa base de Jaú (item 1) — 19/12/2026

Código: `src/brazil_tech_mapeamentos/mapa_base.py` (stdlib apenas).
Dados brutos e banco ficam FORA do repo público
(`~/workspace/brazil-tech-mapeamentos/mapa_base/`): OSM é ODbL
(atribuição + share-alike de base derivada) e o extrato IBGE de SP tem 77 MB.

## Fontes e licenças (registradas em 19/12/2026)
- OSM via Overpass API, área relação 298378 (Jaú), timestamp_osm_base
  2026-12-19T20:50:27Z. Licença ODbL 1.0, © OpenStreetMap contributors.
  Query salva junto aos dados (`raw/q.txt`): highways + nós place +
  boundary admin 9/10.
- IBGE Malha de Setores Censitários Censo 2022:
  https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/setores/shp/UF/SP_setores_CD2022.zip
  (77 MB, arquivos de 12/11/2024; SIRGAS 2000). Página de downloads declara
  arquivos públicos; licença formal não declarada na página — uso interno,
  não redistribuir derivado sem confirmar termos.
- Código IBGE de Jaú 3525300 verificado na API de localidades do IBGE
  (estados/SP/municipios) em 19/12/2026.

## Números reais obtidos
- Setores de Jaú: 297 (276 urbanos, 20 rurais, 1 sem situação), área somada
  687,1 km². Distritos: Jaú e Potunduva.
- OSM: 4.690 vias highway (2.483 nomeadas); 13 nós place; nenhum polígono
  de bairro (só boundary admin_level 9 dos distritos).
- Denominador de cobertura: M = 7.595 faces proxy urbanas (trecho de via
  entre cruzamentos, ponto médio em setor urbano IBGE), 5.778 nomeadas,
  683,8 km, mediana 29,4 m (fragmentação OSM). N = 0 com passada (rota
  adiada) → cobertura 0,0%. Sem passada = dado envelhecido, nunca ausência.
- Banco local: `mapa_base_jau.sqlite` (faces/setores/bairros) +
  `setores_jau.geojson` (806 KB).

## Limites honestos
- Bairro: NM_BAIRRO do IBGE vazio nos 297 setores de Jaú e OSM sem
  polígono de bairro (11 nós suburb/neighbourhood/quarter). Bairro no
  reverso = nó place mais próximo, rotulado aproximado. Fonte oficial de
  bairros (prefeitura/lei municipal) = PENDENTE.
- Face de quadra é proxy OSM, não a face IBGE do Censo (não vem na malha
  de setores). Comparar contagem por face com banda IBGE exige essa
  ressalva ou a base de faces do IBGE.
- Geocodificação reversa testada em ponto real do Centro: setor
  352530005000332, Rua 7 de Setembro a 32,7 m, bairro Centro (nó a 482 m).
