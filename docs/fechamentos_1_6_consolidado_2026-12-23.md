# Fechamentos 1–6 — consolidado (2026-12-23)

Rota held-out segue prioridade 1. R-GOV integral. Canônico não é validado em campo.

## 1. Partição da APP — causa do resíduo
Dentro+fora fecha exato com a geometria; o Δ é declarado × geometria, não buraco interno.
UTM 22S, precisão cheia: geometria ZIP **236,031357 ha** (14 partes, válida);
declarado 238,8 ha; **Δ=2,768643 ha (1,16%)**. Dentro (APP∩fragmentos) **168,949348**
+ fora **67,082009** = 236,031357; resíduo interno ≈0 (−2×10⁻¹¹ ha).
Excluídos com medida: sobreposição entre partes 0,000000 ha; arredondamento (máx ±0,05);
CRS (SIRGAS2000 idêntico; geodésica 235,848949; UTM 23S 236,441489; Mercator 276,801708);
recorte perímetro (dentro 234,581859, vazamento 1,449498 — afasta do declarado);
soma sem união 247,697653; reconstruções de buffer das fontes do ZIP
237,272197/235,560420/244,100550 — nenhuma reproduz 238,8 nem a geometria
(diferença simétrica 12,292378 ha; partes de 5–13 vértices indicam simplificação).
HIPÓTESE/PENDENTE: 238,8 calculado sobre geometria pré-simplificação/recorte ou
subconjunto hidrográfico distinto; script de geração do ZIP não está no workspace.
**Denominador vigente: geometria 236,031357 ha.** 238,8 fica como declarado histórico
não reproduzido. PROIBIDO 238,8 − 168,949348. Detalhe/script/JSON:
`mapa_base/ledger_area/fechamento_app_worldcover_canonico_2026-12-23.{md,py,json}`.

## 2. Triagem WorldCover canônica (412 fragmentos / 2.145,260000 ha)
WorldCover 2021 v200, 10 m, CC BY 4.0, tile S24W051 lido 23/12/2026, interseção exata
pixel×polígono. Época 2021 × Sentinel-2 04/11/2026; tree cover inclui silvicultura;
triagem, não verdade. 61%/65% antigos não reaproveitados.
Lavoura 768,083833 ha (35,80%); campo/pasto 644,492134 (30,04%);
tree cover 599,844563 (27,96%); construída 126,656856 (5,90%); solo 4,059553;
água 1,860748; arbustiva 0,254385; wetland 0,007928. Soma fecha;
resíduo sem classe/nodata −5×10⁻⁸ ha (nodata ausente).
APP∩fragmentos 168,949348 ha por classe: tree cover 106,731870 (63,17%),
campo 32,159136, lavoura 23,925848, construída 4,345649, água 1,168711, solo 0,618134.
**Sem rótulo de "mata ciliar"/"APP com mata"** — tree cover 2021 não é mata ciliar calibrada.
APP fora 67,082009 ha: construída 33,243639 (49,56%), tree cover 16,046834,
lavoura 7,292197, campo 7,251115, água 2,006188, solo 1,242037.

## 3. Rótulo dos 67,1 ha (texto exato)
> **APP sem cobertura vegetal detectada por índice — 67,1 ha (INDÍCIO)**
> Ressalvas: (i) largura do rio desconhecida — buffer de 30 m sobre hidrografia ANA é
> aproximação declarada; (ii) desencontro de datas — Sentinel-2 04/11/2026 × hidrografia
> 2015/2008 × WorldCover 2021; (iii) APP urbana tem regra própria — a faixa pode diferir
> por lei/estudo municipal. INDÍCIO, nunca constatação de degradação.
Dentro do perímetro o mesmo rótulo vale para 65,655132 ha; publicação exige denominador
declarado (67,082009 total da geometria × 65,655132 no perímetro) — decisão de Marcos.

## 4. Teste real da v9 (Playwright/Chromium headless)
Chrome Headless Shell 161.0.8219.4, desktop 1366×900 + mobile 390×844, online e offline,
dark e print. 14/14 telas, overflow 0 px, 0 exceções JS. Load local 1,59 s desktop /
1,13 s mobile emulado / 1,37 s offline; FCP 500/312 ms; heap 54 MB.
Ressalva: headless não atravessa o proxy da VM; rodada online serviu conteúdo real
Esri/Google Fonts por interceptação (185 respostas) — renderização com tiles VERIFICADA,
caminho de rede do usuário final PENDENTE. Chrome/Edge/celular físicos PENDENTES.
Busca Luiz Zanola e Santa Rosa OK (clique, Enter, mobile, offline; Árvores/Calçadas/
Drenagem/Calor); divergência de base Luiz Zanola/total × mapa_base local = F6 INDÍCIO;
Santa Rosa não existe na base local, não conferível aqui. Vídeo embutido toca
(20,01 s, 1280×720); CSV, zoom, cadastrar ação, print PDF, contraste ≥4,94:1 OK.
**Falhas: 1 ALTA, 6 MÉDIA, 3 BAIXA** — F1 ALTA login/"Tempo real" sem "simulado";
F2 busca Rios e matas sem efeito; F3 `video_cv.mp4` externo ausente; F4 offline perde
fundo/fontes sem aviso; F5 mobile menu 14 itens ocupa 1ª tela; F6 base divergente;
F7 ranking Calor 183 "bairros" duplicados/grafia × 119 filtros; F8–F10 acessibilidade/
zoom/CSV. Detalhe tela/passos/esperado/obtido/gravidade/correção:
`cidade_viva_360/teste_real_v9_playwright_2026-12-23.md`.
**67 capturas PNG** em `cidade_viva_360/capturas_v9_2026-12-23/` (+5 CSV, 2 PDF print);
ZIP `capturas_v9_2026-12-23.zip` 38 MB, SHA-256
`67451a1c4602e66ef78ef9fc5bc8a698cc1e9b396aea59a8ea8ec4c982c403eb` — para o Qwen revisar.

## 5a. Manchete auditoria GitHub
20 componentes auditados = **5 prontos** (biblioteca testada: comparacao_dias,
alertas dry-run, export_politica, schema_evento, ledger_area-modelo) + **10 parciais**
+ **5 ausentes**; nenhum produto com servidor pronto. Divergência 15×20: análise v9 tem
15 linhas de tela/produto (2 prontos-dado/9 parciais/4 ausentes); auditoria desdobra +5
e troca critério para importa/executa+teste — manchetes não comparáveis diretamente.
Ausentes de fato: servidor/PostGIS multi-tenant, ingestão KML/SHP/PDF, LGPD, login,
tempo real — nenhum pronto em repo nosso; só padrão parcial fora do Brazil Tech
(`atti-media-server:app/main.py` FastAPI sem PostGIS/tenant; `atti-media-server:auth/api_key.py`
sem usuário/RBAC). `tradetwin`/`collectors` não encontrados sob Marcslourenco =
PENDENTE nome/owner. Não reconstruir o que está pronto/parcial listado.

## 5b. Bloco B item a item (commit não é prova)
Fechados (5): 3 nascentes 255 modelado × 8 GPS 2008; 4 mata APP 856 ha/22,7% FBDS
histórico ano desconhecido; 5 temperatura 38,4 °C simples × 37,7 °C ponderada;
7 boca de lobo reescrito (56,8%, texto exato no relatório 5–6); 8 IBGE faixa/mínimo 27.876.
Parciais (3): 1 faces 9.084/8.869/5.925 (casamento de setores PENDENTE, comparação
bloqueada); 2 APP 238,8 declarada × 236,031357 geometria × 3.774,9 FBDS municipal
(origem do Δ PENDENTE, item 1); 6 bairro 201→186 aproximação, limite oficial não
localizado PENDENTE, proibido desenhar/usar como área.
Pendente (1): 9 ABRHidro Fatec/UFSCar INDÍCIO até ler o PDF; não misturar 85/~500 famílias;
">70% a montante" é rural. Registro arquivo+seção por item:
`cidade_viva_360/fechamento_5_6_auditoria_rotulos_2026-12-23.md`.

## 6. Coordenação e rótulos ALTA (texto exato para substituição)
Claude = casca/layout/textos; Muse = dados/contrato/arquitetura/regras de rótulo.
Ponte = pacote de dados versionado + esta lista. Não editar a camada do outro.
Textos exatos completos (10 rótulos) no relatório 5–6; manchetes:
- Login: "Jaú (SP) — demonstração sem autenticação" / "Demonstração sem autenticação:
  nenhum usuário é validado, a senha não é conferida e nada nesta cópia é protegido por login."
- Vídeo/tempo real/contadores, em TODA tela: "Vídeo simulado/ilustrativo de apresentação,
  com marcações e contadores simulados — não é câmera ao vivo nem registro real."
- Temperatura sempre com método e universo (38,4 simples × 37,7 ponderada).
- Bairro: "aproximação por endereço (CNEFE/OSM) — sem limite oficial; não é área."
- IBGE 2022: "faixa/presença de 2022 — total é MÍNIMO, não contagem nossa."
- "Sem passada" ≠ "sem problema"; boca de lobo reescrito (item 7).
- Imagem de trincas de terceiro: direito PENDENTE, não usar.
- Árvore caída/entulho sem imagem: espaço declarado, não inventar.
- APP 67,1 ha: rótulo do item 3; proibido "mata ciliar" até classificação calibrada.
Pacote proposto: `cidade_viva_360_dados_jau_2026-12-23_v1.zip` (especificado no
relatório 5–6, manifesto SHA-256 na geração; não afirmado existente).
Contrato `rotas_cam.json`: null ≠ zero, IBGE 2022 não sobrescrito, fontes lado a lado com data.

## Pendentes declarados
Origem dos 238,8 ha; denominador de publicação APP (67,082009 × 65,655132);
validação de campo/calibração; MapBiomas silvicultura × formação florestal;
Chrome/Edge/celular físicos e rede do usuário; nome/owner tradetwin/collectors;
PDF ABRHidro; marca "Cidade Viva 360" (contratante). Nada publicado sem decisão expressa.
