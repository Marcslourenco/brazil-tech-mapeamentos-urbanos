# ADENDO 10 C1–C4, C6–C7 — canteiro_central, fusão por faixas, rota 23/12, UDP 01, protocolo de captura (21/12/2026)

Sem contato externo (R-GOV). Classificação: VERIFICADO = fonte lida/medida com
URL/data; INDÍCIO = medição com incerteza declarada; PENDENTE = ausente.
Artefatos: `~/workspace/brazil-tech-mapeamentos/adendo10/` (tiles, figuras,
mapa HTML/PDF, GeoJSON, scripts).

## C1. Largura do canteiro_central — Dudu Ferraz, João Franceschi, Anna Claudina

**Fontes.** (a) Esri World Imagery, tiles z18 baixados em 21/12/2026 de
`services.arcgisonline.com/arcgis/rest/services/World_Imagery/MapServer/tile/18/{y}/{x}`
(2 mosaicos 3×3 por avenida; 0,553 m/px na latitude de Jaú). **z19 não existe
para Jaú** — o serviço devolve "Map data not yet available" (VERIFICADO,
21/12/2026). Data de aquisição da imagem por tile: **não exposta pelo serviço
— PENDENTE**; a imagem é anterior a 21/12/2026 e pode não refletir obra
recente. (b) Eixos das pistas no OSM local (base 19/12/2026,
`mapa_base/raw/osm_jau.json`), sobrepostos à imagem com alinhamento visual
melhor que ~2 m nos trechos amostrados.

**Método.** Distância eixo–eixo das duas pistas (OSM, ponto→segmento) +
leitura da faixa não-asfalto entre pistas em perfil de brilho mediano de
transectos perpendiculares e em recorte com grade de 5,53 m
(`adendo10/figuras/*_crop_grade.png`, `*_overlay_osm.png`). Classificador de
cor automático foi tentado e **descartado**: copa das árvores do canteiro_central
cobre o asfalto nas três avenidas e o perfil vira "vegetação" de ponta a
ponta (`adendo10/medir_canteiro.py`, registro da falha).

| avenida (grafia OSM) | eixo–eixo OSM, mediana (p25–p75) | canteiro_central medido na imagem | leitura |
|---|---|---|---|
| Av. Dudu Ferraz | 17,4 m (16,8–18,6), n=126 | **≈3–5 m** nos trechos norte e sul amostrados | INDÍCIO |
| Av. João Franceschi | 18,7 m (17,7–19,8), n=129 | **≈9–11 m** no trecho leste (loteamento novo, perfil limpo: faixa clara de ~10 passos × 0,93 m entre pistas); trecho oeste sombreado, **≈5–8 m** | INDÍCIO (leste mais firme) |
| Av. Anna Claudina | 17,8 m (14,6–21,3), n=54 | **≈4–7 m** (copa contínua sobre as bordas; trecho oeste junto à rotatória mais largo) | INDÍCIO |

**Incerteza:** ±1 px por borda (±1,1 m no total) onde a borda é visível;
±2 m ou mais onde a copa cobre a borda (Dudu Ferraz e Anna Claudina).
Amostragem: 2 pontos por avenida, não a avenida inteira — largura pode variar
por trecho (a João Franceschi varia de fato). **Comparação com o declarado
pelo contratante (2–4 m):** compatível com a Dudu Ferraz (3–5 m, dentro da
incerteza); **não** descreve a João Franceschi leste (≈9–11 m) nem
necessariamente a Anna Claudina. Ou seja: "canteiro_central de 2–4 m" é propriedade
de trecho, não da cidade — o schema deve guardar largura por trecho, nunca
constante global. Fecho da medição: trena/laser em 2–3 pontos na rota de
23/12 (protocolo C7, item 9) — aí vira VERIFICADO.

**Consequência para a captura:** com canteiro_central de 3–5 m (Dudu), a árvore do
canteiro_central está a ~10–14 m da câmera na pista adjacente e a ~17–21 m da pista
oposta; com 9–11 m (João leste), até ~25 m. É essa geometria que motiva C3.

## C2. (implícito em C1/C3) Posição transversal

Erro transversal de homografia/GPS é da ordem da largura do canteiro_central estreito
(3–5 m): coordenada contínua não separa beirada de centro com segurança.
Decisão: faixa discreta (C3), com largura do canteiro_central por trecho como
metadado (C1), não como constante.

## C3. Fusão por faixas discretas — implementada e testada

Código: `src/brazil_tech_mapeamentos/fusao_faixas.py`; testes:
`tests/test_fusao_faixas.py` (**6/6 passando** em 21/12/2026, executados sem
pytest — ambiente da VM sem pytest; os testes de `test_fusao_contagem.py`
também passam exceto o que usa `pytest.approx`, limitação do executor, não do
código). Regra declarada antes de medir: **b5-faixas-v1**.

- Faixa ∈ {beirada_a, centro, beirada_b} = terço transversal do
  canteiro_central, nomeada pela pista adjacente (sentido da via), não pelo
  lado da câmera — a mesma beirada troca de lado entre ida e volta.
- Candidato a mesmo objeto entre passadas: mesma faixa ou faixas adjacentes
  (beirada↔centro) e |Δ longitudinal| ≤ 12 m (tolerância a calibrar na rota
  real — PENDENTE). **beirada_a ↔ beirada_b nunca funde.**
- Saída em intervalo, espírito B5, sem fila humana: **PISO** = emparelhamento
  máximo de todos os candidatos; **TETO** = só pares certos (mesma faixa,
  prob ≥ 0,9); **pontual** = candidatos com prob ≥ 0,5. Conjuntos aninhados
  ⇒ piso ≤ pontual ≤ teto por construção (assert no código).
- Emparelhamento máximo exato por busca com poda (trechos com dezenas de
  candidatos); se um trecho real passar de ~60 candidatos, trocar por
  Blossom registrando a troca.
- Limites: dedup dentro da passada é pré-requisito; falso positivo dentro da
  passada infla o teto; prob. de mesmo objeto vem de discriminador automático.

Viável: sim, já está no repo. O que falta é dado real para calibrar
tolerância longitudinal e limiares — sai da rota (held-out), não de simulação.

## C4/C6. Rota de quarta 23/12/2026 — 3 opções de ~15 min

Mapa: `adendo10/mapa_rotas_2026-12-23.html` (SVG offline sobre OSM local) e
`.pdf`. Distâncias calculadas por roteamento sobre o grafo OSM local
(Dijkstra, excluindo rodovias/vias de pedestres); tempo = distância ÷
velocidade média declarada, sem trânsito/sinaleiros — estimativa, não promessa.

| opção | distância | a 25 km/h | cobre | não cobre |
|---|---|---|---|---|
| **A (recomendada)** centro → Dudu Ferraz → retorno residencial | 5,80 km | ~14 min | UDP 01 vizinha/grade densa sem canteiro_central; canteiro_central estreito (3–5 m) + drenagem (boca_lobo) na Dudu; rua sem canteiro_central no retorno (Paulo Botelho/Sta. Luzia/São Norberto) | arborização rala; galhos_fios forte |
| B João Franceschi leste | 5,19 km | ~12 min | canteiro_central largo (9–11 m); arborização **rala** de loteamento novo; retorno residencial novo | centro/UDP 01; densa |
| C centro/UDP 01 + Anna Claudina | 6,22 km | ~15 min | grade densa do centro (Saldanha Marinho/Marechal Bitencourt); copa sobre fiação na Anna Claudina (galhos_fios) | canteiro_central estreito tipo Dudu; rala |

Sequências de ruas por opção estão no HTML do mapa (geradas do roteamento).
**Alta tensão: NÃO VERIFICADA em nenhuma opção.** O extrato OSM local não tem
camada `power`; o mapa de arruamento oficial tem legenda de alta tensão mas
sem georreferenciamento. A opção C passa onde há copa sobre fiação aérea
visível na imagem (INDÍCIO de galhos_fios), sem afirmar tensão da rede.
Confirmar visualmente na rota e registrar onde houver torre/poste de
transmissão — vira dado de campo, não premissa.

Recomendação: **A** na quarta (é a que junta UDP 01 vizinha + canteiro_central
estreito + drenagem + rua sem canteiro_central num giro só); B e C ficam como segunda
e terceira passadas quando houver janela, sem redesenhar.

## C6. UDP 01 georreferenciada (aproximada)

Arquivo: `adendo10/udp01_aproximado.geojson`. Método: retângulo de
1.900 × 910 m = 1.729.000 m², calibrado pela área publicada da UDP 01
(1.729.621 m²; 137 quadras; Rezende & Fabricio, Ciência Florestal 35:e89163,
2025 — VERIFICADO na fonte em 21/12/2026), centro na área central
(−22,2955; −48,5565), eixo maior NE–SW conforme o retângulo laranja do
Mapa 08 — Unidades de Paisagem (Prefeitura de Jaú, dez/2010; PDF sem
GeoPDF/coordenadas, só escala gráfica — registrado em
`mapa_base/planodiretor/REGISTRO.md`). Cantos: (−22,29233; −48,54684),
(−22,28651; −48,55310), (−22,29867; −48,56616), (−22,30449; −48,55990).

**Incerteza declarada: ±300 m nas bordas, ±15° na rotação.** Serve para
dizer "trecho dentro/fora/vizinho da UDP 01" em nível de bairro e para
planejar rota comparável ao censo (1.870 árvores só-calçada); **não** serve
para atribuir quadra à UDP 01 nem para denominador quadra-a-quadra — isso
segue PENDENTE de perímetro oficial vetorial ou de digitalização ancorada em
vias nomeadas do Mapa 08 em resolução maior.

## C7. Protocolo de captura final (quarta 23/12/2026)

Antes de sair (5 min, parado):
1. Celular carregado, espaço livre conferido, modo avião **desligado** (GPS
   precisa de fix; dados móveis podem ficar ligados — nada sobe em tempo real).
2. App de gravação de trilha GPX aberto e gravando **antes** de o carro andar;
   conferir fix de GPS na tela.
3. Câmera: vídeo 1080p (ou a maior resolução estável), **sem áudio** (LGPD),
   lente limpa, celular fixo no para-brisa apontando para frente, levemente
   para a direita (calçada direita + canteiro_central à esquerda no mesmo quadro).
4. Foto do painel/relógio do celular no início (sincronia vídeo × GPX) e
   anotação da hora de saída.

Durante (~15 min, opção A):
5. Dirigir a rota do mapa sem anotar nada dirigindo; velocidade urbana normal,
   sem parar para fotografar. Se errar uma rua, seguir — registrar depois
   onde desviou; não voltar de ré nem refazer trecho na mesma passada.
6. Chuva forte, neblina ou contraluz que apague a calçada = abortar e remarcar
   (held-out contaminado não serve). Garoa leve: decisão do contratante,
   registrada.
7. Sem passageiros identificáveis no quadro sempre que possível; placas e
   rostos serão desfocados antes de qualquer publicação (regra vigente).

Paradas curtas permitidas (só onde estacionar é seguro e legal):
8. Início e fim: foto do ponto de partida/chegada.
9. **Trena do canteiro_central:** 2–3 pontos na Av. Dudu Ferraz (e 1 na Anna Claudina
   se opção C): medir a largura do canteiro_central entre meios-fios, foto da
   trena no chão + foto do entorno com referência de rua/esquina. É o fecho
   VERIFICADO do C1.
10. Boca_lobo visível junto ao canteiro_central: foto rápida com referência de
    esquina (drenagem, sem abrir tampa, sem entrar na pista).

Ao voltar:
11. Parar a gravação do GPX, exportar o arquivo; copiar vídeo + GPX + fotos
    sem renomear o original; enviar ao agente pelos canais já usados.
12. Anotar em 3 linhas: hora saída/chegada, desvios, qualquer parada.
13. A passada é **held-out**: nunca entra em treino. Ao recebê-la, o agente
    extrai quadros a 2 fps, cruza com o GPX, roda o modelo e devolve mapa,
    contagem por classe/faixa (C3) e keyframes para revisão.

## Pendências que esta passada não fecha

- Data de aquisição da imagem Esri por tile: PENDENTE (serviço não expõe).
- Largura do canteiro_central por trecho além dos 2 pontos/avenida: PENDENTE da trena
  (C7.9) e de amostragem maior se o produto exigir.
- Alta tensão georreferenciada em Jaú: PENDENTE (sem camada no OSM local;
  arruamento oficial sem georreferência). Não afirmar trecho de alta tensão
  antes de dado de campo ou fonte vetorial.
- Perímetro UDP 01 quadra-a-quadra: PENDENTE (aproximação ±300 m vigente).
- Calibração da fusão por faixas (tolerância 12 m, limiares 0,5/0,9):
  PENDENTE do held-out da rota.
