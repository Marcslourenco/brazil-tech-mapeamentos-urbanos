# Base geográfica oficial IBGE de Jaú (Bloco 2) — 19/12/2026

Dados brutos fora do repo público (`~/workspace/brazil-tech-mapeamentos/mapa_base/raw/`);
código em `mapa_base.py` (`carregar_faces_ibge`, `denominador_cobertura_oficial`,
`face_ibge_mais_proxima`), tabela `faces_ibge` no sqlite local.

## 2.1 Base de Faces de Logradouros 2022 — VERIFICADO, baixado
- Fonte: https://geoftp.ibge.gov.br/recortes_para_fins_estatisticos/malha_de_setores_censitarios/censo_2022/base_de_faces_de_logradouros_versao_2022_censo_demografico/json/SP_faces_de_logradouros_2022_json.zip
  (312 MB, arquivos de 07/06/2024; SHA256 do zip
  `0058f6774528008303f12eb142ae5d3f73f3f560ce6805a040ef165fc3410c51`;
  extraído só `3525300_faces_de_logradouros_2022.json`, 6,7 MB, zip SP apagado).
  Página do produto: https://www.ibge.gov.br/en/geosciences/territorial-organization/territorial-meshes/29117-base-de-faces-de-logradouros-do-brasil-2.html
  Licença: página de downloads declara "todos os arquivos aqui disponíveis
  são públicos"; licença formal não declarada — uso interno, citar IBGE,
  não redistribuir derivado sem confirmar termos (mesma ressalva dos setores).
- Jaú: 13.550 segmentos; **9.084 faces identificadas**
  (CD_SETOR+CD_QUADRA+CD_FACE únicos, sem duplicata), 1.093,5 km,
  mediana 92,2 m; **4.466 segmentos sem CD_FACE** (1.537,4 km, mediana
  126,6 m) NÃO são faces — fora do denominador. TOT_RES soma 54.833,
  TOT_GERAL 67.477; faces com TOT_RES>0: 5.925 (761,1 km).
- Compatibilidade com a Pesquisa Urbanística do Entorno: SIM na unidade —
  face é "cada um dos lados da quadra" nas duas (treinamento Entorno
  Censo 2022, https://censo2022.ibge.gov.br/treinamento-entorno/introducao__guia-de-estudos.php)
  e a identificação CD_SETOR/CD_QUADRA/CD_FACE é a do CNEFE. Ressalvas:
  (a) CD_SETOR vem da malha preliminar (sufixo P): 139 faces em 5 setores
  não casam com a malha final de setores; 8.907 casam como Urbana e 38
  como Rural; (b) o Entorno foi aplicado em setores selecionados e o
  universo divulgado é de faces com domicílios — denominador comparável
  ao Entorno é o subconjunto residencial (5.925), não as 9.084;
  (c) geometria é linha de alinhamento, sem lado de calçada deslocado;
  (d) PORTÃO METODOLÓGICO (ADENDO 7): comparar com Entorno/SIDRA 6591
  exige casar o universo de setores SELECIONADOS da pesquisa, não todos
  os residenciais — casamento **PENDENTE**, comparação bloqueada até lá.
- Rótulos distintos mantidos: `face_ibge_oficial` (9.084) e
  `face_quadra_proxy` OSM (7.595). Nunca somar; proxy não é unidade do Censo.

## 2.2 Malha de bairros IBGE — Jaú NÃO está
- Fonte: https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais/censo_2022/bairros/shp/UF/SP_bairros_CD2022.zip
  (4,3 MB, 12/11/2024; SHA256
  `65862259117fa5b3dbdf123d7f626b3bc6260471360c90d214dd5078aea5b0ce`).
- SP: 2.170 bairros em 58 municípios. **CD_MUN 3525300 ausente** (DBF
  conferido registro a registro). Contexto: bairros IBGE exigem lei
  municipal; em 2022 são 17.575 bairros em 895 municípios (Quadro
  Geográfico IBGE), não 853 — número do prompt não confirmado.
- Consequência (ADENDO 7): unidade publicada = setor censitário e
  distrito/subdistrito oficial IBGE. Bairro só aproximação não oficial
  rotulada (setores + OSM). Lei/malha da prefeitura removida do caminho
  crítico: zero dependência de documento por cidade.

## 2.3 Denominador recalculado
- Oficial: **N=0 de M=9.084 faces IBGE** (0,0%); subconjunto residencial
  M=5.925. Proxy OSM, à parte: N=0 de M=7.595. Rota adiada por chuva;
  sem passada = dado envelhecido, nunca ausência de árvore.
- Geocodificação reversa agora devolve também a face oficial mais próxima
  (teste Centro: RUA LOURENCO PRADO a 3,2 m).
