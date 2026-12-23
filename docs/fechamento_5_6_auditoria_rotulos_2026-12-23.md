# Fechamentos 5–6 — auditoria GitHub, bloco B e rótulos (23/12/2026)

Fontes lidas (originais, 23/12/2026):
`repo-esqueleto/docs/auditoria_github_v9_2026-12-23.md`,
`repo-esqueleto/docs/decisoes_2026-12-23_canonico_reconciliacoes.md`,
`repo-esqueleto/docs/contrato_rota_painel_receita_multi_municipio_2026-12-23.md`,
`cidade_viva_360/analise_v9_2026-12-23.md`,
`cidade_viva_360/teste_v9_rotulos_2026-12-23.md`.
Existência local conferida em 23/12/2026 para os caminhos citados abaixo
(`src/brazil_tech_mapeamentos/`, `app-captura/`, `dashboard/`,
`colaborativo/`, `f1/f8lite/f8lite_jau.py`, `mapa_base/gerar_painel_visual.py`,
`rotas_cam.py` + `tests/test_rotas_cam.py`). Caminhos remotos são os
registrados na auditoria (API GitHub, conta `Marcslourenco`, 23/12/2026) —
não re-verificados nesta consolidação. Sem commit, sem edição do HTML,
sem contato externo (R-GOV).

## 5a. Manchete da auditoria GitHub — reconciliação 15 × 20

**Manchete numérica vigente: 20 componentes auditados = 5 prontos
(biblioteca testada) + 10 parciais + 5 ausentes. Nenhum componente de
produto com servidor está pronto.**

Os dois números estão certos; medem universos diferentes:

| | Análise v9 (`analise_v9_2026-12-23.md`) | Auditoria GitHub (`auditoria_github_v9_2026-12-23.md`) |
|---|---|---|
| Linhas na tabela | **15** componentes de tela/produto da v9 | **20** componentes (tela + bibliotecas + backend) |
| Critério de "pronto" | dado/tela existe para Jaú | importa/executa **e tem teste**; stub/sintético/tela sem backend = parcial |
| Pronto | 2 (IBGE entorno = dado; calor = Jaú) | 5 (bibliotecas, ver abaixo) |
| Parcial | 9 | 10 |
| Ausente | 4 (servidor, login, LGPD, tempo real) | 5 (os 4 + ingestão KML/SHP/PDF) |

Por que 15 vira 20 (+5, desdobramentos — nada foi inventado, cada linha
nova já era citada dentro de uma linha da análise):

1. `backend.py` (lógica) separado de "Servidor/API/banco geo" (+1);
2. `colaborativo` (cidadão) separado de "Ocorrências/ações/OS" (+1);
3. `alertas.py` dry-run separado de Ocorrências/Tempo real (+1);
4. `schema_evento` explicitado (estava implícito em Ocorrências) (+1);
5. `comparacao_dias.py` explicitado (na análise só aparecia em "o que
   falta executar", item 6) (+1).

Correspondências restantes (sem mudança de contagem): HTML arquivo único
+ Leaflet/Esri (2) → `dashboard` + painel vetorial offline (2); IBGE
entorno → importação IBGE/multi-município; calor → f8lite;
FBDS/ANA/MapBiomas/OSM → `ledger_area`; visão → pipeline detecção/contagem;
captura → app-captura; Desempenho VerdeAzul/PlaNAU/ODS → `export_politica`;
relatórios → relatórios; dados prefeitura → ingestão KML/SHP/PDF.

Mudanças de estado entre as duas tabelas são de critério/recorte, não de
fato novo: IBGE "pronto (dado)" → importador **parcial** (Jaú fixo no
código, sem importação por código IBGE); calor "pronto (Jaú)" → f8lite
**parcial** (fora do repo, sem teste); dados prefeitura "parcial"
(GeoJSON/CSV existem) → KML/SHP/PDF **ausente** (o recorte auditado é
exatamente o formato que falta). Por isso as manchetes 2/9/4 e 5/10/5
**não são comparáveis diretamente**; citar sempre com a tabela de origem.

Contagem conferida linha a linha na tabela da auditoria (20 linhas
numeradas): prontos = itens 4, 5, 6, 7, 8; parciais = 9, 10, 11, 12, 13,
14, 15, 17, 18, 20; ausentes = 1, 2, 3, 16, 19.

- **Prontos (5, biblioteca testada, sem servidor):** `comparacao_dias.py`,
  `alertas.py` em dry-run (envio real ausente — tokens PENDENTES de
  Marcos), `export_politica.py`, `schema_evento.py`, `ledger_area.py`
  (modelo/validação; pipeline de dados parcial fora do repo). Caminhos:
  `repo-esqueleto/src/brazil_tech_mapeamentos/<nome>.py`, conferidos
  localmente; remoto `Marcslourenco/brazil-tech-mapeamentos-urbanos`
  atrás do local (push 21/12/2026, sem `rotas_cam.py` e docs de 23/12).
- **Parciais (10):** f8lite NDVI/LST (fora do repo:
  `~/workspace/brazil-tech-mapeamentos/f1/f8lite/f8lite_jau.py`, sem
  teste), app-captura PWA (`repo-esqueleto/app-captura/`, sync ausente),
  painel vetorial offline (fora do repo:
  `~/workspace/brazil-tech-mapeamentos/mapa_base/gerar_painel_visual.py`,
  sem teste), `backend.py` (lógica em memória), colaborativo
  (`repo-esqueleto/colaborativo/index.html`, só imprime JSON — teatro se
  apresentado como canal ativo), dashboard (`repo-esqueleto/dashboard/index.html`,
  3 registros DEMO sintéticos rotulados), pipeline detecção/contagem
  (código testado com stub rotulado; held-out real PENDENTE, 3 classes
  críticas <0,60 na origem), ocorrências/OS (registro/estado sim; OS,
  responsável, prazo, persistência não), relatórios (GeoJSON/CSV/markdown
  sim; PDF/servidor não), importação IBGE (Jaú como biblioteca;
  replicação multi-município não).
- **Ausentes de fato (5)** — ver tabela abaixo.

### Ausentes na v9: o que já existe em algum repo nosso × ausente de fato

Nenhum dos 5 ausentes existe pronto em repo nosso. O que existe é
**padrão parcial fora do Brazil Tech**, reaproveitável como referência,
não como componente:

| Ausente (v9/BT) | Já existe em repo nosso (repo + caminho registrado) | O que continua ausente de fato |
|---|---|---|
| 1. Servidor HTTP + PostGIS multi-tenant | `atti-media-server:app/main.py` — FastAPI real (health/TTS/Celery, X-API-Key, rate-limit), domínio avatar, **sem PostGIS nem tenant geo** (testes do repo não executados na auditoria). `atti-digital-worker-platform`: só `tenant_id` decorativo — teatro, não reaproveitar | Servidor do BT, PostGIS, multi-tenant por código IBGE: **desenvolver**; reaproveitar só o padrão FastAPI+API-key+rate-limit |
| 2. Ingestão KML/SHP/PDF (prefeitura) | Parcial de formato vizinho no BT: leitura GeoJSON/CSV/JSON em `repo-esqueleto/src/brazil_tech_mapeamentos/mapa_base.py` e exports de `schema_evento.py` (conferidos localmente) | Parser KML/SHP/PDF + validação + proveniência/licença por arquivo: **desenvolver** (zero código desses formatos em `src/`) |
| 3. LGPD desfoque/retenção | Só regra: docs/README do BT, `audio:false` no app-captura, checkbox de consentimento no colaborativo | Código de desfoque (sem cv2/PIL em `src/`), retenção/expiração, controle de acesso: **desenvolver antes de qualquer imagem real pública** — bloqueia publicação de imagem real |
| 16. Login município/perfil | `atti-media-server:auth/api_key.py` — X-API-Key por env, sem usuário/perfil/RBAC (o próprio arquivo manda trocar por JWT/OAuth2+RBAC) | Autenticação de servidor com usuário/perfil: **desenvolver**; API-key só serve serviço-a-serviço. Na v9, login é só tela = risco ALTA |
| 19. Tempo real (frota) | Nada em tempo real; `tools/benchmark_*.py` existem no BT (registrado na auditoria), `alertas.py` é dry-run | Frota/tempo real: **desenvolver só após benchmark no Redmi Note 15 (PENDENTE)**; não prometer |

Não encontrados: `tradetwin` e `collectors` — nenhum repo sob
`Marcslourenco` com esses nomes na consulta de 23/12/2026 (busca só
retornou terceiros / vazia). **PENDENTE: nome/owner corretos, se
existirem.** Repos privados de organizações/terceiros onde Marcos seja
colaborador não foram enumerados (consulta `affiliation=owner`); não se
afirma inexistência. Código fora de repo (f8lite, painel, dados Jaú,
modelo F1.2) existe só no workspace local, sem versionamento.

## 5b. Bloco B — estado item por item (9)

Critério: **fechado** = a pergunta de reconciliação está respondida e a
leitura permitida/proibida está registrada (não = validado em campo);
**parcial** = reconciliação registrada mas falta peça que bloqueia um uso
declarado; **pendente** = fonte primária não lida. Commit não é prova:
o repo local não é repositório git e o remoto está atrás (auditoria,
"Execução verificada"); o registro é o arquivo datado abaixo. Registro
principal dos 9: `repo-esqueleto/docs/decisoes_2026-12-23_canonico_reconciliacoes.md`,
seção **B. Tabela única de reconciliações** (uma linha por item), salvo
indicação contrária.

| # | Item | Estado | Onde está registrado | O que falta |
|---|---|---|---|---|
| 1 | Faces **9.084 / 8.869 / 5.925** — denominadores distintos: 9.084 faces Base de Faces 2022 (13.550 segmentos, 4.466 sem CD_FACE fora); 8.869 faces Entorno 2022 no ZIP (setores selecionados, experimental); 5.925 subconjunto residencial (TOT_RES>0). Cobertura do projeto: **0 de 9.084**. Proxy OSM 7.595 é outra unidade, nunca somar | **parcial** | Decisões 23/12, seção B, linha "Faces IBGE" | Casar os setores selecionados do Entorno antes de comparar 8.869 com 9.084/5.925 — **PENDENTE, comparação bloqueada até lá** |
| 2 | APP **238,8 ha** urbana (buffer 30 m ANA BHO base 2015 + 50 m nascentes, perímetro LC 389; geometria do ZIP mede 236,0 ha) × **3.774,9 ha** FBDS município inteiro (faixas por largura; arquivos 24/08/2023). Universos e métodos distintos: não é divergência nem soma; nenhum dos dois é APP legal confirmada | **parcial** (reconciliação fechada) | Decisões 23/12, seção A (recálculo canônico) + seção B, linha "APP" | Origem do Δ2,8 ha (238,8 declarado × 236,0 geometria) **PENDENTE** — não ajustar em silêncio; ano-base das imagens FBDS PENDENTE; largura do rio ausente = buffer é aproximação |
| 3 | Nascentes **255** FBDS modeladas (município, ano-base PENDENTE) × **8** GPS de campo 2008 (dissertação Valéria Lopes Rodrigues, EESC/USP, Tabela 5.4, UTM SAD69 convertido). 255 não é contagem de campo; 8 não é censo; proibido declarar 247 novas/perdidas | **fechado** (leitura) | Decisões 23/12, seção B, linha "Nascentes" | Ano-base FBDS PENDENTE; vistoria atual das 8 não feita (análise v9, risco BAIXA) — não desenhar como confirmado |
| 4 | Mata nativa em APP **856,0 ha = 22,7%** dos 3.774,9 ha FBDS municipais (silvicultura 0,2 ha; antropizada 2.759,5 ha), **ano-base desconhecido** → histórico municipal, não estado atual; proibido aplicar 22,7% aos 238,8/236,0 ha do perímetro ou chamar de mata ciliar urbana atual | **fechado** como histórico | Decisões 23/12, seção B, linha "Mata nativa em APP" | Ano-base da imagem FBDS **PENDENTE** (arquivos 2023); sem ano, nunca citar como atual |
| 5 | Temperatura LST Landsat 9, 14/11/2026 ~13:16 UTC, superfície (não ar): **38,4 °C** média simples das médias setoriais (268 setores, sede + Potunduva) × **37,7 °C** média ponderada por pixels (só sede, 251 setores). Recalculado 23/12 de `ndvi_lst_por_setor.csv` (sede simples 38,6; todos ponderada 37,5). Diferem em universo **e** ponderação; nenhum é "a temperatura de Jaú" | **fechado** | Decisões 23/12, seção B, linha "Temperatura LST"; rótulo aplicado na cópia em `teste_v9_rotulos_2026-12-23.md`, E.3 | Nada na reconciliação; falta só o rótulo com método em toda tela onde o número aparecer (seção 6) |
| 6 | Bairro **201 → 186**: 201 rótulos de localidade CNEFE nas 8.869 faces; 186 com ≥1 face com domicílio particular permanente >0 (recalculado 23/12). Grafias com erro existem; Jaú fora da malha oficial de bairros IBGE 2022; OSM 13 nós `place` é outra aproximação. **Proibido desenhar limite/polígono ou usar como área**; unidade publicável = setor censitário e distrito | **parcial** | Decisões 23/12, seção B, linha "Bairro"; contrato 23/12, seção G (linha "Bairro aproximado") | Limite oficial vetorial de bairros **não localizado — PENDENTE** (não perseguir sem decisão); rankings/filtros por bairro herdam a aproximação e devem dizê-lo |
| 7 | Boca de lobo: registro Entorno 2022 nas 8.869 faces — sim 3.834 (43,2%), não 5.035 (56,8%), recalculado 23/12. **Texto reescrito exato:** "em 56,8% das faces pesquisadas em 2022 não há registro de boca de lobo **naquela face**". Proibido "57% da cidade sem drenagem" (boca pode estar na face vizinha/esquina; presença 2022 ≠ funcionamento/capacidade) | **fechado** | Decisões 23/12, seção B, linha "Boca de lobo"; substituição aplicada na cópia em `teste_v9_rotulos_2026-12-23.md`, E.6 (resíduo "sem boca de lobo" = 0) | Nada na reconciliação; manter o texto exato em cards/legenda/ranking/popup/CSV (seção 6) |
| 8 | IBGE Entorno 2022 = **faixa/presença por face, não contagem**: sem árvores 1.623; 1–2: 1.432; 3–4: 1.313; 5+: 4.501. Piso aritmético 1.432×1 + 1.313×3 + 4.501×5 = **27.876 árvores no mínimo** nas faces pesquisadas — **mínimo de faixa, nunca contagem nossa nem total real**; não comparar direto com inventário árvore a árvore | **fechado** | Decisões 23/12, seção B, linha "Arborização IBGE"; contrato 23/12, seção F (faixa nunca vira total) e G | Nada na reconciliação; contagem pontual só da rota, em campo próprio com piso/teto (B5) — held-out PENDENTE |
| 9 | Estudo ABRHidro Fatec/UFSCar: 2 mortes, 864 residências, 139 estabelecimentos, déficit de mata ciliar >70% a montante (rural). **INDÍCIO até ler o PDF fonte** — PDF não localizado nos documentos do projeto em 23/12/2026. Não misturar com 85 / ~500 famílias (fontes/datas próprias, famílias ≠ residências) nem com números rurais em leitura urbana | **pendente** | Decisões 23/12, seção B, linha "Estudo Fatec/UFSCar (ABRHidro)" | Localizar e ler o PDF: universo, data do evento, método do déficit **PENDENTES**; confirmar se o "864" é a mesma origem do relato da cheia de 29–30/01/2022 no LEIAME do ZIP — não somar nem duplicar até lá |

Resumo do bloco B: **5 fechados** (3, 4, 5, 7, 8), **3 parciais**
(1, 2, 6), **1 pendente** (9). Nenhum item está validado em campo; o
conjunto canônico (ZIP 21/12: 412 fragmentos, 2.145,3 ha, APP candidata
238,8 ha declarados) segue **não validado em campo**, com triagem
WorldCover, composição/hectares de copa e origem dos 238,8 ha PENDENTES
(decisões 23/12, seção A).

## 6. Coordenação Claude × Muse e rótulos ALTA (texto exato)

Divisão: **Claude** é dono da casca/layout/textos da v9 (HTML);
**Muse** é dono de dados/contrato/arquitetura/regras de rótulo. A ponte
é **pacote de dados versionado + esta lista de rótulos obrigatórios**.
Este documento não edita o HTML do Claude; os textos abaixo são para
substituição literal por quem edita a casca. (Referência do que já foi
aplicado na cópia de teste `cidade_viva_360_v9_rotulos.html`:
`teste_v9_rotulos_2026-12-23.md`, seção E — cópia de teste, não a casca
oficial; teste em Chrome/Edge/celular reais segue PENDENTE.)

### Rótulos obrigatórios — texto exato para substituição

1. **Login (ALTA)** — onde houver acesso/perfil, visível sem abrir dialog:
   > Jaú (SP) — demonstração sem autenticação
   > Demonstração sem autenticação: nenhum usuário é validado, a senha não é conferida e nada nesta cópia é protegido por login.
   Botão: `Entrar na demonstração (sem autenticação)`. Após "entrar":
   `Jaú (SP) — demonstração sem autenticação (perfil simulado: …)`.
   Proibido: "Acesso da prefeitura" seco, "perfil: Prefeito" como sessão.
   Recomendação registrada: remover o campo de senha na próxima versão;
   se ficar, placeholder `Senha — demonstração sem autenticação (não validada; não usar senha real)`.

2. **Vídeo / tempo real / contadores (ALTA)** — em **toda** tela onde
   aparecem (hero, nav, botão, tela live, galeria, Ações, Ocorrências):
   > Tempo real (simulado)
   > Vídeo simulado/ilustrativo de apresentação, com marcações e contadores simulados — não é câmera ao vivo nem registro real.
   > Simulado/ilustrativo: marcações e contadores são simulados, não são medições.
   Contadores de Ações: `refletem só o digitado nesta sessão; no exemplo, dados fictícios/simulados`.
   Ressalva: contadores **dentro** do vídeo embutido não são editáveis por
   rótulo HTML — recorte do vídeo sozinho perde o aviso (risco MÉDIA se
   circular solto).

3. **Temperatura com método** — nunca o número seco:
   > 38,4 °C — temperatura de superfície (Landsat 9, 14/11/2026), média simples dos setores do município (268 setores, sede + Potunduva); método distinto dos 37,7 °C.
   > 37,7 °C — temperatura de superfície (Landsat 9, 14/11/2026), média ponderada por pixels, só sede (251 setores); método distinto dos 38,4 °C.
   Proibido: "a temperatura de Jaú", temperatura do ar.

4. **Bairro = aproximação** — em busca, filtros, rankings, relatórios, CSV:
   > Bairro (aproximação)
   > Bairro é aproximação (sem limite oficial vetorial confirmado); filtros e rankings por bairro herdam essa aproximação.
   Proibido desenhar limite/polígono de bairro ou usar bairro como área.
   CSV: coluna `bairro_aproximacao`.

5. **IBGE 2022 faixa/mínimo**:
   > IBGE 2022: faixa/presença por face, não contagem exata; total de árvores derivado é faixa mínima/piso, nunca total real.
   > 27.876 árvores no mínimo nas faces pesquisadas (piso da faixa IBGE 2022) — mínimo, não contagem.
   Coluna: `Árvores (faixa mínima IBGE 2022)`; CSV:
   `arvores_faixa_ibge2022`, `sem_arvore_faixa_ibge2022`.

6. **Sem passada ≠ sem problema** (Ocorrências, Relatórios, popup):
   > Nenhuma passada de câmera processada. Sem passada ≠ sem problema: "0 registros" é ausência de coleta, não ausência de ocorrência.
   Cards: `0 registros (sem passada processada)`.

7. **Boca de lobo** — substituir todo "sem boca de lobo" seco por:
   > em 56,8% das faces pesquisadas em 2022 não há registro de boca de lobo naquela face
   > sem registro de boca de lobo (IBGE 2022) — presença/ausência por face; não prova ausência hoje, nem, sozinha, risco de alagamento.
   Legenda: `com registro (IBGE 2022)`; popup: `com registro` / `sem registro`;
   CSV: `sem_registro_boca_de_lobo_ibge2022`, `boca_de_lobo_registro_ibge2022`.

8. **Imagem de trincas de terceiro — não usar** (direito PENDENTE):
   > PENDENTE — imagem removida/não usar; direito de uso de terceiro não confirmado.
   Sem `<img>` até o direito ser confirmado e a imagem ser reposta de
   fonte própria/licenciada.

9. **Árvore caída / entulho — espaço declarado, sem inventar registro**:
   > PENDENTE — sem imagem licenciada. Espaço reservado declarado; imagem PENDENTE, nenhum registro inventado.

10. **APP sem verde candidato — 67,1 ha, com as 3 ressalvas juntas,
    nunca o número sozinho**:
    > 67,1 ha de APP candidata fora dos fragmentos de cobertura vegetal verde por índice (base geométrica: 236,0 − 169,0 ha). Ressalvas: (1) o total declarado da APP é 238,8 ha e a geometria mede 236,0 ha — discrepância de 2,8 ha com origem PENDENTE, por isso não se usa 238,8 − 169,0; (2) é INDÍCIO de APP sem verde candidato, nunca constatação de degradação — buffer de 30 m sobre hidrografia ANA (base 2015) sem largura do rio, aproximação declarada; (3) composição não discriminada: proibido chamar de mata ciliar, déficit de mata ciliar ou hectares de copa até a triagem sobre o conjunto canônico (WorldCover PENDENTE) e classificação calibrada.
    Rótulo permanente dos fragmentos: `cobertura vegetal verde por índice, composição não discriminada` — não é mata, remanescente nem hectares de copa.

### Pacote de dados versionado (ponte Muse → Claude)

Especificação (o pacote em si é gerado na consolidação; nada aqui afirma
que ele já existe):

- **Nome/versão propostos:** `cidade_viva_360_dados_jau_2026-12-23_v1.zip`
  (município + data + versão; qualquer mudança de número gera `v2`, nunca
  sobrescreve a anterior). Dentro, `MANIFESTO.json` com nome, versão,
  data de geração, lista de arquivos e **SHA-256 de cada arquivo e do
  ZIP — hash a gerar na consolidação** (não inventar hash antes de gerar;
  conferir na entrega, como feito com os HTML da v9 em
  `teste_v9_rotulos_2026-12-23.md`).
- **Conteúdo mínimo:** (a) conjunto canônico ZIP 21/12
  (`dados_jau_painel_2026-12-21.zip`: fragmentos 412/2.145,3 ha, APP
  candidata, perímetro LC 389) com o recálculo de 23/12 (APP∩fragmentos
  169,0 ha; APP fora 67,1 ha; discrepância 238,8 × 236,0 declarada);
  números substituídos (420/2.172,7/2.251,4 ha, APP 256,6 ha em grade) só
  em seção "histórico de método", rotulados SUBSTITUÍDOS; (b) tabela
  única de reconciliações do bloco B (seção 5b acima) em CSV/JSON;
  (c) IBGE Entorno 2022 por face (faixa/presença, com denominadores
  9.084/8.869/5.925 declarados); (d) LST por setor com método
  simples × ponderada; (e) `rotulos_obrigatorios.md` = seção de rótulos
  acima, texto exato; (f) `LEIAME.md` com fonte, data, licença e
  denominador de cada camada, e lista de PENDENTES (triagem WorldCover,
  origem 238,8 ha, ano-base FBDS, limite oficial de bairros, PDF
  ABRHidro, direito da imagem de trincas).
- **Contrato `rotas_cam.json`** (contrato 23/12, seção F; implementado e
  testado em `repo-esqueleto/src/brazil_tech_mapeamentos/rotas_cam.py` +
  `tests/test_rotas_cam.py`, conferidos localmente): chave `id_face`;
  por face `data_passada` (ISO com fuso), `faixa_arvores` na régua IBGE
  (`0`/`1-2`/`3-4`/`>=5`), `boca_lobo`, `calcada`, `obstaculo_calcada`,
  `ocorrencias[]`, `cobertura` (completa/parcial), `fonte`.
  **Não observado = `null`, nunca zero** — zero/faixa `0` é observação.
  **IBGE 2022 não é sobrescrito:** painel exibe as duas fontes lado a
  lado, cada uma com data; passada atualiza só o que a câmera viu.
  Contagem pontual da rota vai em campo próprio com piso/teto (B5),
  nunca derivada da faixa.
- **Regras da ponte:** Claude consome o pacote como está (não recalcula
  número na casca); divergência número × rótulo volta para Muse como
  PENDENTE, não se corrige no HTML; dado de Jaú nunca entra em outra
  cidade (receita multi-município é documentação, contrato seção G;
  segunda cidade só após rota held-out aceita); imagem real pública só
  após LGPD implementada (desfoque/retenção — hoje ausente, item 3 da
  auditoria); publicação só com decisão expressa de Marcos.

Feito: reconciliação 15×20, contagem 5/10/5, ausentes × reaproveitável,
bloco B 5 fechados/3 parciais/1 pendente, rótulos exatos e especificação
do pacote. Travado: nada nesta tarefa (pendências nomeadas acima são do
projeto, não desta consolidação). Preciso de você: decisão de uso/
publicação e nome/owner de `tradetwin`/`collectors`, se existirem.
