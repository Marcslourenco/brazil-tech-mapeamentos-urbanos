# Cidade Viva 360 v9 — teste local (D) + correções de rótulo (E) — 23/12/2026

Feito: teste DOM executado no original e na cópia corrigida; cópia
`cidade_viva_360_v9_rotulos.html` gerada sem sobrescrever o original.
Travado: Chrome/Edge/celular reais NÃO testados (ver limites abaixo).
Preciso de você: nada para esta tarefa; decisão de uso/publicação segue sua.
Sem publicação e sem contato externo.

## Arquivos

- Original (intacto): `cidade_viva_360_v9.html` — 14.858.144 bytes —
  SHA-256 `d2e1cbf804e5f34bf0b24d6188f90b18b8dad776c32bebe66001662635508d1a`
- Cópia corrigida: `cidade_viva_360_v9_rotulos.html` — 14.811.273 bytes —
  SHA-256 `44dad999be8fce310abd32511c6e405c9ac936167a1c9c05ca945a493a8eae10`
  (46.871 bytes menor: imagem de trincas removida, ver E.7)
- Edições cirúrgicas por script Python, cada substituição com contagem
  assertiva (falha se o texto esperado não existir); nenhuma reescrita do
  arquivo inteiro, nenhum dado numérico alterado.

## D — Teste executado (e o que NÃO foi testado)

### Ambiente real do teste — VERIFICADO

- Sem browser live nesta sessão. O Chromium local
  (`/opt/meta-chromium/chrome`, "Muse Browser 158.0.8127.123") **não iniciou**
  em modo headless: erro `Hatch WebGL domain policy is required for browser
  startup`. Não foi contornado.
- Alternativa executada: **jsdom** (instalado só em `/tmp` para o teste,
  Node v24.22.1), `runScripts: dangerously`, executando o JS real do arquivo
  e simulando cliques/inputs por DOM.
- Limites do jsdom, declarados: recursos externos **não** carregados
  (Google Fonts, tiles Esri `server.arcgisonline.com`); canvas, `dialog`,
  `matchMedia` e `video.play` com stubs; **sem layout** — portanto
  aparência, quebra de linha, overflow mobile e desempenho visual
  **NÃO verificados**; download real em disco não gravado (o Blob CSV é
  criado e o clique no link gera `Not implemented: navigation` do jsdom,
  3 ocorrências, uma por CSV — limitação do jsdom, não erro da página);
  imprimir/PDF não testado.
- **Chrome, Edge e celular: NÃO testados.** Qualquer afirmação de
  compatibilidade com eles é PENDENTE de teste em aparelho/navegador real.

### Resultado — original e cópia corrigida (mesma bateria, 29 passos)

Console/exceções: **0 exceções JS** nas duas versões; únicos logs são os
3 `Not implemented: navigation` do jsdom nos downloads CSV.

| Passo | Esperado | Obtido (original = cópia, salvo rótulos) |
|---|---|---|
| Abertura | título, nav, busca, hero | OK; 14 itens de nav (ini, cid, arv, cal, calor, bue, cam, rio, live, pref, bib, acao, meta, rel) |
| Dialog de acesso | abre, "entrar" fecha e troca o cabeçalho | OK no DOM; rótulo era o problema (falha F1) |
| 14 telas via nav | cada uma renderiza h2/conteúdo | OK, todas; Leaflet inicializa nas telas com mapa (arv/cal/bue/calor/rio/live); tiles externos não baixados no jsdom |
| Busca `Luiz Zanola` (clique e Enter) | achar a rua e abrir detalhe | OK: 1 sugestão `RUA LUIZ ZANOLA — Rua`; abre Árvores com `sr=RUA LUIZ ZANOLA`, detalhe "4 quadras, 20 árvores no mínimo, 4 de 4 lados com árvore" |
| Busca `Santa Rosa` e `santa rosa` | achar o bairro, sem depender de caixa/acento | OK: 1 sugestão `JARDIM SANTA ROSA`; abre com `sb=JARDIM SANTA ROSA`, "31 quadras, 306 árvores no mínimo, 82 de 105 lados com árvore" |
| Busca inexistente `xyzqq` | mensagem de não encontrado | OK: "Nenhum bairro ou rua encontrado." |
| Filtro bairro→rua (Árvores) | select de ruas repovoa, detalhe recalcula | OK: JARDIM SANTA ROSA lista as ruas; 1ª rua (Av. Benedito Ferraz de Almeida Prado) recalcula o detalhe |
| Filtros Drenagem/Calçadas | troca de tema mantém selects | OK: 120 opções de bairro (incl. "Todos") nas duas |
| Download CSV seleção (Árvores, Santa Rosa) | gerar CSV da seleção | OK no DOM: Blob `text/csv` de 10.065 bytes (original) / 10.110 (cópia, cabeçalhos novos); gravação em disco não testável no jsdom |
| Relatórios: Bairros (CSV) e Ações (CSV) | gerar os dois CSV | OK: Blobs de 3.676 / 3.721 bytes e 46 bytes |
| Ações: adicionar + exemplo fictício | contador sobe, item entra na tabela | OK: "1 Em aberto", item "Teste rótulo" na tabela; `#ex` é o botão "Ver exemplo fictício" (não é exportar — sem bug) |
| Dados da prefeitura: upload | listar arquivo sem enviar | OK: lista `teste.csv (0 KB)`; nenhum envio (arquivo tem 0 `fetch`/XHR/WebSocket/localStorage — VERIFICADO por contagem no fonte) |
| Tempo real | vídeo + nota de simulação | OK no DOM: vídeo presente, nota presente (rótulo reforçado na cópia, F2); reprodução real do vídeo NÃO verificada (stub) |
| Ocorrências (cam) | categorias com 0 registros | OK: 12 categorias "0 registros" (rótulo reforçado na cópia, F6) |

### Falhas encontradas (original) — tela / passos / esperado / obtido / gravidade / correção

- **F1 — ALTA — Acesso.** Passos: abrir "Entrar / trocar município".
  Esperado: deixar claro que não há login. Obtido: título "Acesso da
  prefeitura", campo de senha e, após "Entrar", cabeçalho "Jaú (SP),
  perfil: Prefeito" — lia como sessão autenticada (a nota "sem
  autenticação real" existia, mas pequena e só dentro do dialog).
  Correção na cópia: ver E.1.
- **F2 — ALTA — Vídeo/tempo real/contadores.** Passos: hero, botão
  "Ver em tempo real", nav "Tempo real", tela live, galeria, contadores
  de Ações/Ocorrências. Esperado: "simulado/ilustrativo" em toda tela.
  Obtido: qualificador parcial ("ilustrativas", "Demonstração") e
  ausente no botão/nav; palavra "simulado" ocorria 0 vezes no arquivo.
  Correção: E.2.
- **F3 — MÉDIA — Temperatura.** Telas Cidade (38,4 °C), Apresentação e
  Desempenho (37,7 °C). Esperado: método declarado nos dois números.
  Obtido: 38,4 já dizia "média simples dos setores"; 37,7 dizia só
  "média da superfície"/"superfície média", sem método — parecia
  contradição. Correção: E.3.
- **F4 — MÉDIA — Bairro.** Busca, filtros, rankings (Árvores/Calçadas/
  Drenagem/Calor), Relatórios. Esperado: "aproximação" junto do dado.
  Obtido: só uma nota parcial no ranking dos temas ("nomes do cadastro
  do IBGE, aproximados"); sugestão da busca dizia apenas "Bairro".
  Correção: E.4.
- **F5 — MÉDIA — IBGE 2022.** Cards Cidade/Apresentação, Desempenho,
  Relatórios, detalhe por rua. Esperado: faixa/presença e total como
  faixa mínima. Obtido: detalhe por rua já explicava "no mínimo = piso
  da faixa", mas cards e tabelas diziam só "IBGE 2022"/"Sem árvore".
  Correção: E.5.
- **F6 — MÉDIA — Sem passada × sem problema.** Tela Ocorrências e
  Relatórios. Esperado: zero = falta de coleta. Obtido: "Nenhuma
  ocorrência registrada ainda" + 12× "0 registros", sem a ressalva.
  Correção: E.6.
- **F7 — MÉDIA — "Sem boca de lobo".** Cards, legenda, ranking, detalhe,
  popup do mapa, tabela e CSVs. Esperado: presença/ausência declarada
  no Censo 2022, sem afirmar ausência atual. Obtido: "sem boca de lobo"
  seco (5 ocorrências), popup "Boca de lobo: não". Correção: E.6.
- **F8 — BAIXA (direito de uso: tratar como ALTA para publicação) —
  Imagem de trincas.** Galeria "Dinâmicas e eventos" exibia a imagem
  `tri` ("Trincas e remendos") com marca de terceiro e direito PENDENTE
  (análise de 23/12). Correção: E.7 (imagem removida do arquivo).
- **F9 — BAIXA — Faltam árvore caída/entulho na galeria.** Sem espaço
  declarado, a ausência podia ser lida como "não monitora". Correção:
  E.8 (placeholders PENDENTE, sem inventar imagem/registro).
- **Não é falha (verificado):** buscas, filtros, CSVs, adicionar ação,
  upload-listagem e troca de telas funcionam no DOM sem exceção JS.
  Persistência não existe por desenho (protótipo): ação digitada some
  ao fechar — a própria tela já avisa; mantido e reforçado o aviso.

### Riscos residuais / não verificado

- Layout real (desktop/mobile), vídeo tocando, tiles Esri e fontes com
  internet, imprimir/PDF, desempenho dos 14,8 MB em celular: **PENDENTE**
  de teste em Chrome/Edge/celular reais.
- Os contadores/marcações **dentro** do vídeo embutido não são editáveis
  por rótulo HTML; a legenda abaixo do vídeo cobre a tela, mas um recorte
  do vídeo sozinho perde o aviso. MÉDIA residual se o vídeo circular solto.
- O campo de senha continua existindo na demonstração (agora rotulado
  "não usar senha real"; nada é enviado — 0 fetch/XHR no fonte).
  Recomendação para a próxima versão: remover o campo.
- Botão do cabeçalho ficou longo ("Demonstração sem autenticação /
  trocar município"); quebra em tela estreita não verificada (sem layout
  no jsdom).

## E — Correções de rótulo aplicadas na cópia

1. **ALTA — Acesso = demonstração sem autenticação, visível:**
   cabeçalho inicial "Jaú (SP) — demonstração sem autenticação"; botão
   "Demonstração sem autenticação / trocar município"; título do dialog
   "Acesso da prefeitura — demonstração sem autenticação"; nota em
   negrito "Demonstração sem autenticação: nenhum usuário é validado, a
   senha não é conferida e nada nesta cópia é protegido por login";
   placeholder "Senha — demonstração sem autenticação (não validada;
   não usar senha real)"; botão "Entrar na demonstração (sem
   autenticação)"; após entrar, "Jaú (SP) — demonstração sem
   autenticação (perfil simulado: …)".
2. **ALTA — Vídeo/tempo real/contadores = simulado/ilustrativo em toda
   tela onde aparecem:** nav "Tempo real (simulado)"; botão do hero
   "Ver em tempo real (simulado)"; h2 "Veja em tempo real
   (simulado/ilustrativo)" (nas 3 versões da tela no fonte); legenda do
   vídeo "Vídeo simulado/ilustrativo de apresentação, com marcações e
   contadores simulados — não é câmera ao vivo nem registro real";
   aria-label equivalente; imagem de destaque "simulada/ilustrativa —
   não é registro real"; galeria "marcações de detecção
   simuladas/ilustrativas… contadores/marcações não são medições" e
   cada foto com "imagem ilustrativa/simulada"; nota da tela live
   "Simulado/ilustrativo… marcações e contadores são simulados";
   contadores de Ações ("refletem só o digitado nesta sessão; no
   exemplo, dados fictícios/simulados" e "Dados fictícios/simulados
   (contadores simulados)"); Ocorrências ("contadores… estado da
   demonstração (simulado/ilustrativo até haver coleta real)"); card
   "Frota ao vivo (simulado/ilustrativo nesta demonstração)".
   Contagem no fonte: "simulado" 0 → 19 ocorrências.
3. **MÉDIA — Temperatura, método:** 38,4 °C = "média simples dos setores
   do município (… método distinto dos 37,7 °C, média ponderada da
   sede)"; 37,7 °C = "média ponderada da sede (… método distinto dos
   38,4 °C, média simples dos setores)" na Apresentação e em
   Desempenho; nota da tela Calor declara os dois métodos lado a lado.
   Nenhum número foi alterado — só o rótulo do método.
4. **MÉDIA — Bairro = aproximação:** nota dos temas ("Bairro é
   aproximação (sem limite oficial vetorial confirmado); filtros e
   rankings por bairro herdam essa aproximação"); ranking, tela Calor
   e Relatórios idem; busca "Buscar bairro (aproximação) ou rua" e
   sugestão "Bairro (aproximação)"; cabeçalhos "Bairro (aproximação)"
   em Calor/Relatórios; CSVs com `bairro_aproximacao`.
5. **MÉDIA — IBGE 2022 faixa/mínimo:** nota dos temas ("faixa/presença
   por face, não contagem exata; total de árvores derivado é faixa
   mínima/piso, nunca total real"); cards "presença/faixa por face —
   IBGE 2022, faixa/presença, não contagem"; detalhe "é faixa mínima,
   não contagem nem total real" e coluna "Árvores (faixa mínima IBGE
   2022)"; Desempenho "presença por face IBGE — faixa, não contagem de
   árvores"; Relatórios e CSVs (`arvores_faixa_ibge2022`,
   `sem_arvore_faixa_ibge2022`).
6. **MÉDIA — Sem passada ≠ sem problema; "sem boca de lobo" reescrito:**
   Ocorrências: "nenhuma passada de câmera processada. Sem passada ≠
   sem problema: '0 registros' é ausência de coleta, não ausência de
   ocorrência" e cards "0 registros (sem passada processada)";
   Relatórios e popup do mapa com a mesma ressalva. "Sem boca de lobo"
   (5 ocorrências) → "sem registro de boca de lobo (IBGE 2022) /
   presença/ausência por face; não prova ausência hoje" em cards,
   legenda ("com registro (IBGE 2022)"), ranking, detalhe, tabelas
   ("Boca de lobo (registro 2022)"), popup ("com registro/sem
   registro") e CSVs (`sem_registro_boca_de_lobo_ibge2022`,
   `boca_de_lobo_registro_ibge2022`). Descrição de Drenagem reescrita:
   "não prova ausência atual da estrutura nem, sozinha, risco de
   alagamento". Resíduo "sem boca de lobo" no fonte da cópia: 0.
7. **Imagem de trincas (marca de terceiro, direito PENDENTE):** data
   URI da imagem `tri` **removida do arquivo** (51.648 caracteres) e a
   galeria mostra placeholder "PENDENTE — imagem removida/não usar;
   direito de uso de terceiro não confirmado", sem `<img>`. Não usar
   até o direito ser confirmado e a imagem ser reposta de fonte própria.
8. **Árvore caída/entulho:** dois placeholders declarados ao fim da
   galeria — "PENDENTE — sem imagem licenciada / Espaço reservado
   declarado; imagem PENDENTE, nenhum registro inventado." Galeria
   passa a 12 figuras (9 fotos ilustrativas + trincas PENDENTE +
   árvore caída PENDENTE + entulho PENDENTE), verificado no DOM.

## Reteste da cópia corrigida

Mesma bateria jsdom (29 passos): **29/29 OK**, 0 exceções JS, mesmos
3 logs de limitação do jsdom nos CSVs; buscas `Luiz Zanola`/`Santa
Rosa`, filtros e CSVs com os mesmos resultados numéricos do original
(ex.: Santa Rosa 31 quadras/306 no mínimo; CSV seleção 10.110 bytes).
Rótulos conferidos no DOM renderizado (cabeçalho, dialog, hero, live,
cam, temas, galeria com 3 placeholders sem imagem).

PENDENTE (não executado, não afirmar): teste em Chrome, Edge e celular
reais; layout/responsivo; vídeo reproduzindo; tiles/fontes online;
imprimir/PDF; direito de uso da imagem de trincas; imagens licenciadas
de árvore caída/entulho.
