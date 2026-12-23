# Cidade Viva 360 v9 — teste real em navegador headless (Playwright/Chromium) — 23/12/2026

Feito: 14 telas em desktop e mobile, online e offline, busca/filtros/CSV/vídeo/zoom/ação/print/contraste executados em Chromium real; 67 capturas PNG exportadas para revisão do Qwen.
Travado: Chrome/Edge/celular físicos NÃO testados; tiles online só via interceptação (ver Ambiente).
Preciso de você: nada. Original não editado, nada publicado, nenhum contato externo.

Arquivo testado: `cidade_viva_360_v9.html` (original, 14.858.144 bytes,
SHA-256 `d2e1cbf804e5f34bf0b24d6188f90b18b8dad776c32bebe66001662635508d1a`,
conferido antes e depois — intacto). Protocolo `file://`.
Capturas: `capturas_v9_2026-12-23/` (67 PNG, 42 MB) + `downloads/` (5 CSV, 2 PDF).

## Ambiente — VERIFICADO, com limites declarados

- Playwright (Python, venv em `~/workspace/.pw-venv`) + Chrome Headless
  Shell 161.0.8219.4 baixado do CDN oficial do Playwright (gratuito, sem
  cartão). Instalação padrão falhou 2× por truncamento da rede (~135 de
  138 MB); resolvido com `curl -C -` (resume) do mesmo ZIP oficial.
  Alternativa testada e bloqueada: `/opt/meta-chromium/chrome` não inicia
  headless nesta VM (mesmo erro já registrado no teste jsdom).
- Viewports: desktop 1366×900; mobile 390×844 (touch, DSF 2, UA iPhone).
  Contextos: online, offline (`offline=True`), dark (`color_scheme=dark`),
  print (emulação + PDF).
- **Online com ressalva:** o Chromium headless não atravessa o proxy desta
  VM (`ERR_TUNNEL_CONNECTION_FAILED` em 100% dos pedidos externos, com e
  sem proxy configurado; `curl` pelo mesmo proxy responde 200). Para testar
  tiles/fontes de verdade, a rodada "online" interceptou os pedidos
  (Playwright route) e serviu o conteúdo real buscado na hora de
  `server.arcgisonline.com` e Google Fonts (185 respostas, 0 falhas).
  Ou seja: a página renderizou tiles Esri e fontes reais, mas o caminho de
  rede do navegador do usuário final segue PENDENTE de teste em máquina real.
  Capturas `desktop_*`/`mobile_*` sem sufixo são da rodada sem tiles
  (equivalem ao offline quanto a fundo de mapa); as com fundo de satélite
  completo são `desktop_online_*` e `mobile_online_arv.png`.
- Console: **0 exceções JS (`pageerror`) em todas as rodadas.** Erros de
  console são só de recurso: tiles/fontes sem rede (esperado offline) e
  `video_cv.mp4` ERR_FILE_NOT_FOUND a cada abertura da Apresentação (F3).
  Nenhum warning de aplicação.

## Tempos (arquivo local, máquina desta VM — não é rede nem celular)

| Métrica | Desktop | Mobile (emulado) | Offline desktop |
|---|---|---|---|
| goto → load | 1,59 s | 1,13 s | 1,37 s |
| DOMContentLoaded | 1.567 ms | 1.106 ms | — |
| First contentful paint | 500 ms | 312 ms | — |
| Transferido (file://) | 14.510 KB | — | — |
| Heap JS após abertura | 54 MB | — | — |

Troca de tela: instantânea no clique; mapas Leaflet montam em <1,5 s
(espera aplicada no roteiro). Carregamento dos 14,9 MB por rede móvel e
em celular real: PENDENTE (não estimar a partir daqui).

## Telas — 14/14 renderizam, desktop e mobile, online e offline

Nav real em runtime: Apresentação, A cidade, Árvores, Calçadas, Calor,
Drenagem, Ocorrências, Rios e matas, Tempo real, Dados da prefeitura,
Soluções, Ações, Desempenho, Relatórios. Overflow horizontal: **0 px em
todas** as telas/contextos. Captura por tela em desktop (`desktop_<tela>`)
e mobile (`mobile_<tela>`); offline: ini/cid/arv/calor/rio/live/rel
desktop e ini/arv mobile; dark: ini/arv desktop.

- Mapas (Árvores/Calçadas/Drenagem/Calor/Rios/Tempo real): Leaflet monta,
  zoom +/− funciona, clique numa face abre popup (rua, bairro, setor/
  quadra/face, faixa de árvores, boca de lobo, obstáculo, "IBGE, Censo
  2022", "Atualização por câmera: ainda não feita", links Google Maps).
  Atribuição presente ("Leaflet | Imagem Esri (data não informada);
  Sentinel-2 Copernicus 04/11/2026; IBGE; FBDS"); sem escala gráfica.
  Online (interceptado): tiles 15/15 em Árvores/Calor/Rios desktop, 9/9
  mobile; Tempo real 6/13 após 4 s (mapa secundário ainda carregando).
  Offline: tiles Esri ausentes, mas a imagem Sentinel embutida e as faces
  coloridas seguem visíveis no centro, com margens cinza — mapa utilizável,
  sem nenhum aviso na tela de que falta o fundo (F4).
- A cidade: cards 18% sem árvore (1.623/8.869), 57% sem boca de lobo, 62%
  calçadas com obstáculo, 38,4 °C "média simples dos setores" declarado.
- Ocorrências: 12 categorias "0 registros", texto "Nenhuma ocorrência
  registrada ainda" (ressalva sem-passada ausente — já era F6 do jsdom).
- Relatórios: tabela 119 bairros; Desempenho: tabela 5 linhas; Soluções e
  Dados da prefeitura renderizam; upload lista o arquivo sem enviar
  (`teste_upload.csv (0 KB)`), igual ao jsdom.

## Busca (lupa) — clique real e Enter

- `Luiz Zanola` → 1 sugestão "RUA LUIZ ZANOLA — Rua"; clique e Enter abrem
  Árvores com detalhe: 4 quadras, 20 árvores no mínimo, 4/4 lados com
  árvore, 4/4 com boca de lobo, 3/4 com obstáculo. Idêntico offline e a
  partir de Árvores/Calçadas/Drenagem (mantém a camada, aplica o detalhe).
- `Santa Rosa` e `santa rosa` → "JARDIM SANTA ROSA — Bairro"; detalhe
  31 quadras, 306 no mínimo, 82/105 lados com árvore, 36/105 boca de lobo,
  63/105 obstáculo; 26 ruas no select. Idêntico no mobile.
- Em **Calor**: busca funciona e aproxima o mapa nos setores do bairro
  (captura mostra RUA LUIZ ZANOLA rotulada) com detalhe abaixo do mapa.
  Em **Rios e matas**: busca aceita a sugestão e **nada muda** (F2).
- `xyzqq` → "Nenhum bairro ou rua encontrado." Caixa alta/baixa ok;
  acento em nome próprio não testado (PENDENTE menor).
- Conferência com base local (`mapa_base/mapa_base_jau.sqlite`):
  `faces_ibge` tem RUA LUIZ ZANOLA em **6 faces / 5 quadras / 3 setores**,
  contra 4 quadras / 4 lados na v9; total de lados v9 = 8.869 contra
  9.084 faces locais. INDÍCIO de bases/filtros diferentes (a v9 parece
  usar subconjunto com entorno); reconciliar fonte antes de citar (F6).
  JARDIM SANTA ROSA **não existe** na base local (bairros = 11 nomes OSM;
  nenhum logradouro Santa Rosa) — resultado da v9 não conferível aqui;
  internamente consistente: CSV da seleção = 105 registros = 105 lados.

## Filtros, rankings, tabelas, downloads

- Árvores/Calçadas/Drenagem: select de bairro com 120 opções (119 +
  "Todos"), select de rua repovoa (Santa Rosa: 27 opções), detalhe e
  tabela por rua/quadra recalculam. Ranking por bairro presente nas três
  (119 itens). Calor: sem selects; ranking-tabela "do mais quente ao mais
  fresco" com 183 linhas de bairro (F7) e clique no nome aproxima o mapa.
  Rios: botões Rio Jaú/Mata do Botelho/Município/Lago do Silvério/
  8 nascentes e select com 20 itens (rios, 8 fragmentos com ha, praças)
  funcionam e redesenham o mapa.
- Downloads capturados em disco (`capturas_v9_2026-12-23/downloads/`):
  `jau_ibge2022.csv` 10.065 bytes/105 registros (seleção Santa Rosa,
  cabeçalho `setor;quadra;face;bairro;rua;arvores;boca_de_lobo;obstaculo;fonte`,
  BOM UTF-8, `;`); `bairros.csv` 3.676 bytes (119 bairros);
  `acoes.csv` 46 bytes (só cabeçalho, sem ação cadastrada);
  `acoes_com_registro.csv` 91 bytes (1 ação); `offline_bairros.csv`
  idêntico online. Ordem do `bairros.csv` difere da tabela na tela (F10).

## Vídeo, imagens, ação, print, contraste

- Tempo real: vídeo embutido (data URI MP4, 1280×720, 20,01 s, controls,
  autoplay muted) **toca** em desktop, mobile e offline (currentTime
  4,4 s / 3,9 s / 3,6 s após ~3 s, readyState 4, sem erro). Legenda na tela:
  "Demonstração. O vídeo é ilustrativo e a posição no mapa é hipotética…
  Nenhuma câmera está conectada." Nav e botão do hero dizem só "Tempo
  real"/"Ver em tempo real", sem "simulado" (F1, já conhecida).
- Hero da Apresentação: tenta carregar `video_cv.mp4` externo (ausente ao
  lado do HTML) e cai para animação em canvas/vídeo embutido; visual ok,
  erro no console a cada abertura (F3).
- Galeria (Apresentação, 10 imagens `.evs` 560×420 + destaque 1600×900):
  clique numa `.evs` abre o dialog de zoom (560×420, sem ampliar além do
  natural), Esc fecha. Imagem de destaque não tem zoom. Alt do zoom vazio
  (F9). Nenhuma imagem quebrada fora os tiles.
- Cadastrar ação: formulário grava na tabela, contador 0→1, gráfico mês a
  mês atualiza; "Ver exemplo fictício" mostra 6 ações rotuladas fictícias;
  após reload volta a 0 (a tela avisa "o que for digitado some ao fechar").
- Print: `@media print` esconde aside/header/botões (verificado);
  PDF gerado via Chromium: Apresentação 2.776.884 bytes, Árvores
  586.569 bytes (`downloads/print_*.pdf`); capturas `desktop_print_*`.
  Impressão física/diálogo do usuário: PENDENTE.
- Contraste (amostragem computada, limiar WCAG 4,5:1 texto / 3:1 grande):
  Árvores/Tempo real/Ações claro e Apresentação dark — todas as amostras
  ≥4,94:1 (mínimo: link Leaflet 4,94; texto secundário 4,98; nav ativa
  6,39; corpo 13,13). Hero claro: texto branco sobre verde-escuro,
  legível na captura; o cálculo automático falhou por fundo em gradiente
  (falso positivo descartado pela captura `desktop_ini.png`).

## Falhas — tela / passos / esperado / obtido / gravidade / correção

- **F1 — ALTA — Rótulo login/tempo real (conhecida, confirmada em
  navegador real).** Dialog "Acesso da prefeitura" com senha; após entrar,
  cabeçalho "Jaú (SP), perfil: Prefeito" (some o "demonstração" inicial).
  Nav/botão "Tempo real" sem "simulado". Correção: já aplicada na cópia
  `cidade_viva_360_v9_rotulos.html` (E.1/E.2 do relatório anterior);
  decidir qual arquivo circula.
- **F2 — MÉDIA — Busca em Rios e matas sem efeito.** Passos: abrir Rios,
  buscar "Santa Rosa", clicar na sugestão. Esperado: aproximar/destacar ou
  avisar. Obtido: sugestão fecha, mapa e texto idênticos (3.419 chars
  antes/depois). Correção: aplicar o mesmo zoom do Calor ou desabilitar a
  lupa nessa tela com aviso.
- **F3 — MÉDIA — `video_cv.mp4` externo ausente.** Cada abertura da
  Apresentação gera ERR_FILE_NOT_FOUND; se o HTML circular sozinho (caso
  atual), o hero depende do fallback. Correção: embutir ou remover a
  tentativa e deixar só o fallback declarado.
- **F4 — MÉDIA — Offline sem aviso.** Sem rede, fundo Esri some (margens
  cinza) e fontes caem para system-ui, sem mensagem na tela; usuário pode
  ler como defeito ou como mapa completo. Correção: detectar falha de tile
  e mostrar "fundo de satélite indisponível offline; dados locais ativos".
- **F5 — MÉDIA — Mobile: menu ocupa a primeira tela.** 14 itens abertos
  antes de qualquer conteúdo; placeholder da busca truncado ("Buscar
  bairro ou ru"); cabeçalho quebra em 3 linhas. Sem overflow, mas a
  primeira dobra é só navegação. Correção: menu recolhível/hambúrguer e
  busca em largura total.
- **F6 — MÉDIA — Divergência de base (INDÍCIO).** Luiz Zanola 4 quadras/
  4 lados (v9) × 6 faces/5 quadras (`faces_ibge` local); total 8.869 ×
  9.084. Não é prova de erro da v9 (filtros podem diferir), mas os dois
  números não podem circular sem reconciliação declarada (universo/método/
  data/fonte), como já decidido para os demais conjuntos.
- **F7 — MÉDIA — Ranking do Calor com bairros duplicados/grafia.** 183
  linhas contra 119 bairros nos filtros; exemplos na tela: VILA MARIA e
  VILAMARIA, NETINHO PRADO / VILA NETINHO PRADO / JARDIM NETINHO PRADO,
  REDIDENCIAL FREI GALVAO, JADIM MARIA LUIZA I, CHACARA PECCIOLLI;
  JARDIM EUROPA e JAU VINTE com 100% sem árvore. É a aproximação de
  bairro vazando para o ranking sem nota na tela. Correção: normalizar/
  deduplicar nomes e rotular "bairro (aproximação)" também no Calor.
- **F8 — BAIXA — Acessibilidade.** Selects uf/ci/pf do dialog sem label/
  aria; tiles Leaflet sem alt (decorativos, mas contam como imagem sem
  alt); sem skip-link (1º Tab cai no menu); botões todos com nome;
  `lang=pt-BR` e meta viewport corretos.
- **F9 — BAIXA — Zoom de imagem limitado.** Abre no tamanho natural
  (560×420), alt vazio no dialog, imagem de destaque sem zoom. Correção:
  alt da figura no zoom e `max-width` maior se houver fonte maior.
- **F10 — BAIXA — CSVs.** `bairros.csv` em ordem diferente da tabela;
  `acoes.csv` vazio sai só com cabeçalho, sem aviso. Conteúdo e encoding
  corretos nos demais.
- **Não é falha (verificado):** 0 exceções JS; 14/14 telas nos 4
  contextos; busca/filtros/rankings/downloads/vídeo/zoom/ação/upload/
  print funcionam; contraste amostrado dentro do limiar; offline mantém
  dados, busca, vídeo e CSV (só perde tiles Esri e fontes).

## Capturas (67 PNG em `capturas_v9_2026-12-23/`)

- Desktop por tela (sem tiles): desktop_ini, desktop_arv, desktop_cal,
  desktop_bue, desktop_calor, desktop_rio, desktop_cam, desktop_live,
  desktop_acao, desktop_rel, desktop_meta, desktop_bib, desktop_pref.
- Desktop online (tiles Esri reais via interceptação): desktop_online_ini,
  desktop_online_cid, desktop_online_arv, desktop_online_calor,
  desktop_online_rio, desktop_online_live.
- Desktop interações: desktop_dialog_acesso, desktop_apos_entrar,
  desktop_busca_real_luiz_zanola, desktop_busca_real_santa_rosa,
  desktop_busca_calor_santa_rosa, desktop_busca_rio_santa_rosa,
  desktop_arv_filtro_santa_rosa, desktop_rio_jau, desktop_rio_bot,
  desktop_rio_mun, desktop_rio_lago, desktop_rio_nas,
  desktop_ini_zoom_evs, desktop_live_video_tocando,
  desktop_acao_cadastrada, desktop_acao_exemplo, desktop_pref_upload,
  desktop_print_ini, desktop_print_arv, desktop_dark_ini, desktop_dark_arv.
- Mobile por tela: mobile_ini, mobile_cid, mobile_arv, mobile_cal,
  mobile_bue, mobile_calor, mobile_rio, mobile_cam, mobile_live,
  mobile_acao, mobile_rel, mobile_meta, mobile_bib, mobile_pref,
  mobile_online_arv, mobile_busca_real_santa_rosa, mobile_live_video,
  mobile_offline_ini, mobile_offline_arv.
- Offline desktop: offline_ini, offline_cid, offline_arv, offline_calor,
  offline_rio, offline_live, offline_rel, offline_busca_real_luiz_zanola.
- downloads/: jau_ibge2022.csv, bairros.csv, acoes.csv,
  acoes_com_registro.csv, offline_bairros.csv, print_ini.pdf, print_arv.pdf.

PENDENTE (não afirmar): Chrome/Edge e celular físicos; rede real do
usuário (tiles/fontes sem interceptação); tempo de carga dos 14,9 MB em
rede móvel; impressão física; busca com acento em nome próprio; direito
de uso da imagem de trincas (galeria exibe "Trincas e remendos" no
original testado).
