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
- Denominador PRINCIPAL (ADENDO 7): **N=0 de M=9.084 faces oficiais IBGE**
  (residencial 5.925; docs/base_oficial_ibge_jau.md). Proxy OSM, camada
  separada: M=7.595 faces proxy urbanas, 5.778 nomeadas, 683,8 km,
  mediana 29,4 m. Nunca somar. Sem passada = dado envelhecido.
- Banco local: `mapa_base_jau.sqlite` (faces/setores/bairros) +
  `setores_jau.geojson` (806 KB).

## Limites honestos
- Bairro (ADENDO 7): unidade publicada = setor censitário e
  distrito/subdistrito oficial IBGE. Bairro só como **aproximação não
  oficial** (setores + rótulos OSM), rotulada; Jaú fora da malha oficial
  de bairros IBGE e documento de prefeitura fora do caminho crítico
  (zero dependência de documento por cidade).
- Portão Entorno/SIDRA 6591: **PENDENTE** casar setores selecionados da
  pesquisa; denominador residencial 5.925 não basta para comparar.
- Geocodificação reversa testada em ponto real do Centro: setor
  352530005000332, Rua 7 de Setembro a 32,7 m, bairro Centro (nó a 482 m).
