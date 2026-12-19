# MISSÃO — Brazil Tech Mapeamentos Urbanos e Ambientais
Agente responsável: Muse (Meta). Contratante: Marcos Lourenço. Início: 14/12/2026.

## 0. CRITÉRIO DE ACEITAÇÃO (binário — só então o projeto é "CONCLUÍDO")
Demonstrar, com vídeo de ≤5 min + artefatos no repositório:
A1. App Android instalável (APK via GitHub Releases) OU PWA instalável, capturando
    imagens com GPS+timestamp em rota real de carro/caminhão de lixo em Jaú-SP,
    com fila offline e sincronização posterior.
A2. Detecção e geolocalização dos eventos do catálogo (seção 2) sobre imagens reais
    da rota, plotados em mapa interativo com rua/bairro corretos.
A3. Rota repetida no dia seguinte NÃO gera eventos duplicados; evento novo aparece;
    evento que desapareceu é marcado resolvido/obsoleto após N dias configuráveis.
A4. Evento crítico (fumaça/incêndio, poste caído, árvore caída, galhos em fios)
    dispara alerta recebido no WhatsApp do contratante em ≤5 min do processamento,
    com foto, coordenadas, confiança e rótulo "detecção automática não confirmada".
    Espelho em Telegram.
A5. Dashboard com somatórios (árvores urbanas 5 portes + frutíferas 17 espécies,
    combinadas e separadas), filtros por categoria/cidade/bairro/data/status,
    exportação CSV/Excel/PDF e relatório semanal por rua/bairro.
A6. Cadastro colaborativo cidadão (foto + GPS + categoria) funcionando.
A7. Repositório público com README, instalação em 1 comando, CI verde
    (compileall + ruff + pytest), e nenhum módulo "simulado" apresentado como real.
Piloto de campo: 7 dias consecutivos de rota antes da aceitação final.

## 1. LEITURA OBRIGATÓRIA ANTES DE QUALQUER CÓDIGO
1.1. Repo original: github.com/Marcslourenco/mapeamento-urbano-ia — todos os
     arquivos, branches e histórico. Identificar o que é real vs placeholder.
1.2. TODOS os outros repositórios da conta Marcslourenco: inventariar ferramentas
     reutilizáveis. Há uma ferramenta chamada JEV — ler seu README/código e decidir
     se serve (não presumir; documentar a decisão).
1.3. Histórico conhecido de falhas a NÃO repetir: módulos placeholder vendidos como
     prontos; corrupção de aspas/f-strings (tokens "extquoteright"); erro
     "Câmera cam001 não encontrada" em event_manager.py; escopo inflado (MindMeld,
     biomassa, LLM) iniciado antes do núcleo funcionar.
1.4. Ultralytics: projeto hub.ultralytics.com/projects/AYrfqgzZtOYJJKvXnyPD e
     modelo hub.ultralytics.com/models/7FhyzOWeyIkmCm3elOwn. Auditar datasets
     existentes (contagem por classe, duplicatas, qualidade de rótulos).

## 2. CATÁLOGO CANÔNICO (taxonomy.yaml versionado; IDs estáveis)
- Árvores urbanas (5): arbusto, arvore_pequena, arvore_media, arvore_grande,
  arvore_muito_grande.
- Frutíferas (17, ordem alfabética): acerola, amoreira, bananeira, carambola,
  coqueiro, fruta_do_conde, goiabeira, jaqueira, laranjeira, limoeiro, mamoeiro,
  mangueira, maracujazeiro, pessegueiro, pitangueira, roma, tamarindo.
- Problemas urbanos (9): arvore_caida, galhos_fios, poste_caido, lixo_irregular,
  placa_danificada, mato_alto, entulho_construcao, buraco_asfalto, fumaca_incendio.
  mato_alto é UMA classe; "avenida/praça" é atributo de contexto vindo do mapa,
  não classe separada.
- Saúde da árvore (2º estágio, classificador sobre recorte): boa, media, ruim,
  cortada_sem_replantio (inclui toco/canteiro vazio).
- Porte/saúde por heurística monocular são estimativas: registrar confiança e
  fila de revisão humana. Identificar 17 espécies em veículo em movimento é
  difícil: meta gradual por classe, nunca prometer 95% sem evidência.
- IDs reservados p/ expansão: alagamento, lampada_queimada, animal_em_via,
  ciclovia, nascente, mata_ciliar.

## 3. REGRAS INEGOCIÁVEIS
R1. Custo zero: proibido cartão, assinatura, API paga ou serviço pago. Usar
    apenas free tiers: Colab/Kaggle GPU, GitHub free, créditos grátis e
    auto-anotação gratuita da plataforma Ultralytics, OSM/Leaflet, IBGE.
R2. Licenças: código AGPL-3.0 (compatível Ultralytics) com camada de detector
    abstraída (alternativa Apache-2.0: RF-DETR). Registrar licença e proveniência
    de CADA dataset externo em datasets_registry.csv.
R3. LGPD: desfoque de rostos e placas antes de armazenar/publicar; sem áudio;
    retenção definida; cadastro cidadão com consentimento.
R4. Alertas críticos: sempre com confiança + foto + "não confirmada"; nunca se
    apresentar como serviço oficial de emergência; contatos com opt-in.
R5. Segredos: jamais em código, repo, logs ou chat. Usar cofre de credenciais.
R6. Honestidade: nada de "testado" sem log/artefato. Simulações rotuladas como tal.
R7. Anti-limitação: proibido encerrar com "não consigo". Obrigatório: bloqueio
    real + 2 alternativas testadas + recomendação + pedido exato de ação humana
    ao contratante (criar conta, verificar SMS, aprovar ação). Contas novas são
    criadas pelo contratante, não pelo agente.

## 4. FASES (cada uma com portão de evidência; não avançar sem passar)
F0 — Acessos e inventário (dias 1–3): confirmar acessos (GitHub, Ultralytics,
   Gmail dedicado, Meta Developers/WhatsApp teste); inventário de repos e JEV;
   auditoria dos datasets; taxonomy.yaml; ADR de arquitetura; CI verde.
   Entrega: Relatório F0.
F1 — Dados e modelos (semanas 1–3): refinar datasets existentes com auto-anotação
   gratuita + revisão humana; incorporar externos com licença compatível:
   D-Fire (fogo/fumaça, ~21k imagens YOLO), RDD2022 (47k imagens de danos em
   asfalto), Kaggle urban-trees-ribeirao-preto, Roboflow Universe (buraco, lixo,
   poste, placa), Open Images, Mapillary. Deduplicar e balancear. Treinar via
   Colab/Kaggle gratuitos (notebook oficial do Ultralytics hub). Avaliar em
   conjunto held-out de imagens reais de ruas brasileiras.
   Portão: mAP50 ≥0.60 nas classes críticas (arvore_caida, poste_caido,
   fumaca_incendio, buraco_asfalto, lixo_irregular) e ≥0.40 nas demais;
   matriz de confusão + amostras anotadas + export best.pt e TFLite/NCNN.
F2 — Captura (semanas 2–4, paralelo): Plano A: app próprio (Flutter/Kotlin),
   serviço em primeiro plano, 1–2 fps + GPS + timestamp, SQLite offline, sync
   Wi-Fi. PLANO B GARANTIDO (se A atrasar): Open Camera (intervalo + GPS EXIF) +
   Syncthing para o servidor — o piloto NÃO pode esperar o app perfeito.
   Cadastro cidadão via formulário PWA (foto+GPS+categoria).
F3 — Backend: FastAPI + PostGIS (ou SQLite+SpatiaLite no piloto); geocodificação
   reversa offline com extratos OSM/Geofabrik + limites IBGE (sem API paga);
   ciclo de vida do evento (novo→confirmado→resolvido/obsoleto); DEDUP por
   geohash+classe+janela temporal; baseline da rota do caminhão + detecção de
   mudança dia-a-dia (evento ausente N dias = resolvido); mapa de cobertura.
F4 — Mapa e relatórios: Leaflet/MapLibre + OSM; filtros e somatórios conforme A5;
   relatório semanal por rua/bairro (narrativa por template; LLM só depois).
F5 — Alertas custo zero: Telegram bot (imediato, ilimitado) + WhatsApp Cloud API:
   piloto com número de teste; produção com número comercial usando as 1.000
   mensagens de serviço grátis/mês — o check-in diário do motorista/secretaria
   abre a janela de 24h (a rota é diária, a janela se renova sozinha); backup:
   janela gratuita de até 7 dias via botão de Página Facebook/Click-to-WhatsApp.
   NÃO usar templates utility (pagos desde 01/10/2026). Fase municipal: WABA da
   prefeitura (órgãos públicos elegíveis têm serviço grátis além da cota até
   31/12/2027). Dedup suprime realerta do mesmo evento; log auditável.
F6 — Piloto de campo (semanas 5–6): 7 dias em Jaú, carro + rota do caminhão de
   lixo; métricas diárias (detecções, falsos positivos revisados, taxa de dedup,
   latência de alerta, precisão GPS); reinvestir imagens difíceis do piloto como
   hard negatives e retreinar (flywheel de dados da rota repetida).
F7 — Consolidação: README, scripts, testes, vídeo de demonstração, APK em
   Releases, backlog das fases adiadas. Só então solicitar aceitação formal.

## 5. EXPLICITAMENTE ADIADO (não iniciar antes da aceitação do MVP)
Satélite/GEE/biomassa/carbono; Jan-Nano/LLM; núcleo MindMeld multiagente;
inferência embarcada em tempo real (v2); agente Street View. Deixar apenas
ganchos de arquitetura. Escopo inflado antes do núcleo é o erro histórico nº 1.

## 6. RELATÓRIOS (formato fixo)
Ao fim de cada sessão de trabalho e resumo semanal:
- Tabela por módulo: Concluído / Em andamento / Bloqueado + link de evidência.
- Métricas da fase; bloqueios com alternativas testadas; próximos passos.
- Pedidos exatos ao contratante (ação humana, com passo a passo).
Cronograma honesto: 6–8 semanas até o MVP aceito, com demo semanal. Não prometer
48h. Marcos é estrategista de negócios, não programador: relatórios em português
claro, sem jargão desnecessário, tom sóbrio.

## 7. RECURSOS E STATUS DA PREPARAÇÃO (14/12/2026)
- Repositório: github.com/Marcslourenco/brazil-tech-mapeamentos-urbanos — CRIADO ✓
- GitHub PATs criados ✓ (serão entregues pelo cofre de credenciais do Muse):
  * muse-leitura-geral: todos os repositórios da conta, somente leitura.
  * muse-escrita-mapeamentos: escrita APENAS neste repositório
    (Contents, Workflows, Issues = read/write). Ambos expiram em 13/03/2027.
- Gmail dedicado: CRIADO ✓ (credenciais no cofre; para Roboflow/Kaggle/etc.)
- PENDENTE: gerar chave NOVA do Ultralytics e entregar pelo cofre. A chave antiga
  exposta em documento .docx está comprometida — NÃO usar.
- PENDENTE: app Meta Developers + número de teste do WhatsApp Cloud API (grátis,
  sem cartão; o número do contratante entra como destinatário de teste).
- PENDENTE: confirmar disponibilidade do Muse na conta/região do contratante.
- Ultralytics: projeto e modelo da seção 1.4.
- Colab: colab.research.google.com/github/ultralytics/hub/blob/main/hub.ipynb
- Cidade piloto: Jaú-SP (expansão: Bariri, Lins e interior paulista).

## 8. PRIMEIRAS AÇÕES (agora)
1) Confirmar cada acesso e reportar o que falhou (com alternativa).
2) Ler repo original + demais repos + JEV; produzir inventário.
3) Auditar datasets Ultralytics; publicar datasets_registry.csv.
4) Publicar taxonomy.yaml e o ADR de arquitetura.
5) Entregar o Relatório F0 e aguardar aprovação para F1.
## ADENDO 1 (14/12/2026) — Ultralytics: migração, recuperação e referências
A1. FATO: a HUB foi desligada em 31/07/2026; os links hub.ultralytics.com/projects/
    AYrfqgzZtOYJJKvXnyPD e /models/7FhyzOWeyIkmCm3elOwn e a chave antiga estão MORTOS.
    O trabalho foi migrado para platform.ultralytics.com na mesma conta.
A2. RECUPERAÇÃO (F0): o contratante tentará login na Platform (Google/GitHub/código
    por email). Se houver projetos/datasets/modelos migrados: baixar datasets em
    formato YOLO + pesos best.pt, registrar em datasets_registry.csv. Verificar
    Trash (30 dias) se algo faltar. Se nada for recuperável: reconstruir datasets
    (F1) e retreinar do zero no Colab/Kaggle gratuitos — SEM bloqueio da missão.
A3. ARQUITETURA: o app NÃO depende de conexão com a Ultralytics para rodar. O
    modelo treinado é exportado (.tflite/.onnx/.pt) e embutido no app/backend.
    Platform/Colab são usados apenas em desenvolvimento e retreino.
A4. LEITURA DIRIGIDA (obrigatória em F1/F3, não "ler o site inteiro"):
    - docs.ultralytics.com/solutions (índice de soluções prontas)
    - docs.ultralytics.com/guides/speed-estimation (YOLO26 + escala pixel→metro)
    - docs.ultralytics.com/guides/parking-management (contagem por região/zona)
    - github.com/ultralytics/ultralytics (pasta solutions: código reutilizável)
    - github.com/vietnh1009 (Viet Nguyen: apps práticos com Ultralytics)
A5. TÉCNICA OBRIGATÓRIA DE AVALIAÇÃO (F1→F3): calibração de escala local por
    referências de tamanho conhecido (faixas tracejadas conforme normas CONTRAN,
    postes, placas), como no speed-estimation de Viet Nguyen, para: (a) estimar
    porte/altura real das árvores a partir do vídeo veicular; (b) refinar a
    posição GPS do objeto detectado ao longo da via. Documentar erro estimado.
A6. O repo original mapeamento-urbano-ia não é visível publicamente; acessar via
    token de leitura. Inventariar o que é código real vs placeholder (F0).
## ADENDO 2 (14/12/2026) — Conta Ultralytics, técnicas Viet e reuso
B1. CONTA ULTRALYTICS: login com braziltradesp@gmail.com e com GitHub caíram em
    onboarding (workspace novo). A conta HUB original está sob identidade ainda
    não identificada. Escada: (1) buscar "Ultralytics" em todos os emails do
    contratante; (2) testar Google login com cada Gmail; (3) chamado ao suporte
    da Platform pedindo localizar workspace migrado do projeto HUB
    AYrfqgzZtOYJJKvXnyPD / modelo 7FhyzOWeyIkmCm3elOwn (Muse redige, contratante
    aprova/envia; NUNCA enviar a chave antiga). PRAZO: 2 dias úteis; depois,
    reconstrução F1 sem bloqueio. Workspace novo deve ser criado com o Gmail
    dedicado braziltech.mapeamentos@gmail.com; chave nova em Settings > API Keys;
    registrar no cofre qual identidade é dona de qual workspace.
B2. TÉCNICAS OBRIGATÓRIAS (origem: Viet Nguyen / ecossistema Ultralytics):
    a) F1: anotação assistida por SAM em poucos keyframes dos vídeos de rota →
       treinar YOLO26 → propagar para os demais frames → fila de revisão humana.
       Usar Smart Annotation gratuito da Platform quando disponível.
    b) F3: contagem por rastreamento (ObjectCounter/RegionCounter): cada árvore/
       evento contado UMA vez por passada; combinar com dedup geohash+classe+
       janela temporal entre dias.
    c) F3: associação frame-a-frame com Kalman + Hungarian; suavização
       Savitzky-Golay para telemetria GPS e sinal de presença/ausência.
    d) F1/F3/F4: classes irregulares (buraco_asfalto, fissuras, mato_alto,
       entulho) como SEGMENTAÇÃO (máscara), não só caixa; com escala local,
       calcular área m² e grau de severidade para relatórios.
    e) F1: avaliar tarefa de profundidade do YOLO26 como alternativa para porte.
    f) Escala local por faixas tracejadas: ver ADENDO 1 A5.
B3. LEITURA/INVENTÁRIO AMPLIADO (F0/F1): github.com/vietnh1009 (todos os repos
    públicos); posts LinkedIn (se exigirem login, usar GitHub/docs/YouTube como
    alternativa, sem travar):
    - linkedin.com/feed/update/urn:li:activity:7533216135203147776 (Apple Counter)
    - linkedin.com/feed/update/urn:li:activity:7536437560982740992 (Speed)
    - linkedin.com/feed/update/urn:li:activity:7519062623380852737 (Pickleball)
    - linkedin.com/feed/update/urn:li:activity:7508888957225721857 (Apple v2)
    - linkedin.com/feed/update/urn:li:activity:7497671385570246656 (Pothole seg)
    docs.ultralytics.com/guides/object-counting, /region-counting,
    /speed-estimation, /parking-management; github.com/ultralytics/ultralytics
    (pasta solutions); github.com/FarzadNekouee/YOLOv8_Pothole_Segmentation_
    Road_Damage_Assessment; github.com/tamagusko/pothole-detection; Kaggle
    "Pothole Image Segmentation Dataset" (Farzad Nekouei). Licenças e proveniência
    em datasets_registry.csv.
B4. REGRA DE REUSO: preferir componente mantido e pronto a reescrever; documentar
    a decisão; camada de detector trocável (AGPL Ultralytics vs Apache RF-DETR).
B5. PADRÕES REUTILIZÁVEIS: criar padroes_reutilizaveis.md registrando padrões
    (contagem em esteira/região, segmentação de danos, rastreamento) aplicáveis a
    agro/logística/indústria — APENAS inventário; fora do escopo do MVP.
## ADENDO 3 (16/12/2026) — Produto de monitoramento contínuo, padrão IBGE e métricas
C1. FRAMING DE PRODUTO (cláusula, não opinião): o entregável é INVENTÁRIO +
    MONITORAMENTO CONTÍNUO. Eventos de mudança (novo/caído/removido/podado/
    resolvido) são deliverable de primeira classe. Dashboard mostra séries por
    bairro e "idade do dado" por rua/face (freshness). SLA proposto: rotas
    cobertas atualizadas a cada passada; ruas sem passada recente marcadas
    como "dado envelhecido", nunca como ausência de árvore.
C2. SCHEMA (enablers baratos, agora): restaurar em taxonomy.yaml as faixas de
    altura dos 5 portes (<=1,0 / 1,1-2,0 / 2,1-4,0 / 4,1-8,0 / >8,0 m) como
    atributo, não só nome; adicionar campos opcionais: altura_estimada_m +
    incerteza, inclinacao_graus + incerteza, dap_cm e volume_copa_m3 como
    NULOS até fase com LiDAR; cod_municipio_ibge, setor_censitario, face_quadra;
    cobertura (ultima_passada, gps_precisao_m) e banda_ibge (0/1-2/3-4/>=5).
    Export GeoJSON/CSV com esses códigos. Nada disso bloqueia o baseline F1.
C3. PESQUISA DIRIGIDA (sem download antes de licença): r-lidar/arbor (MLS),
    SegmentAnyTree, TreeLearn, PDAL/lidR/CloudCompare; google/auto-arborist
    (termos na página do dataset; licenças por cidade; imagens desfocadas;
    cidades NA = domain shift, usar como pré-treino/benchmark, não como
    ground-truth brasileiro); OpenTreeMap/otm-core como referência do módulo
    colaborativo; Manual técnico de arborização urbana de SP (protocolo de
    DAP/altura/fitossanitário); awesome-forests. Registrar tudo no registry.
C4. FASEAMENTO: F1.5 (pós-baseline) = altura e inclinação calibradas por escala
    local com incerteza + fila de revisão; F8 (parqueado) = DAP/volume via MLS/
    LiDAR com hardware ou parceiro; validação pontual de amostra com LiDAR de
    smartphone como ground-truth, sem promessa de acurácia no MVP.
C5. OFERTA (hipótese a validar, não compromisso): nota de 1 página mapeando
    nossas saídas para (a) indicador IBGE de entorno (faixas por face) e
    (b) gestão municipal (poda/risco/plantio). Caso de abertura: Jaú é 10ª
    concentração urbana mais arborizada do Censo 2022 (95,6%); 8 das 15 primeiras
    são do interior paulista. comprador-alvo = prefeitura; IBGE = alinhamento
    metodológico/validação, não contrato prometido.
C6. GUARDRAILS inalterados: custo zero; MVP antes de expansão; nada simulado
    como real; métrica sem evidência = PENDENTE; benchmark Metro Cúbico
    (MMS+LiDAR, 650k árvores/96 distritos/3 anos) é referência de métricas e
    prazo, não de escopo nosso.
## ADENDO 4 (16/12/2026) — Reuso dirigido do ecossistema YOLO/SAM (ganhar tempo)
D1. TRACKING (P0): substituir Kalman/Hungarian artesanal por model.track()
    (Ultralytics Tracker >=8.4.244, recuperação de caixas suprimidas por NMS em
    sobreposição + detecções fracas atualizando tracks). Medir ID-switch e HOTA/IDF1
    no vídeo da rota; reportar delta vs abordagem anterior. Objetivo: cada árvore/
    poste contado UMA vez por passada sob oclusão (critério A3).
D2. BOOTSTRAP ZERO-SHOT (P0): rodar YOLOE-26 LOCAL (Colab/Kaggle grátis, pesos HF)
    com prompts de texto/visual nos keyframes da rota + recortes de plant/Tree para
    gerar hipóteses de rótulo de: 17 frutíferas, 4 estados de saúde, poste_caido
    (semântica caído-no-solo), toco/canteiro vazio. Fila de revisão humana obrigatória;
    só entra em treino após aprovação. VLM da API Ultralytics só dentro de créditos
    grátis; preferir YOLOE local. Nada de API paga.
D3. ESCALA/GEORREFINO (P1): resolver o link do Match Review Studio (Faraz Shafique)
    e reaproveitar o módulo de homografia/marcos -> vista de cima métrica para
    (a) escala local além das faixas tracejadas e (b) offset GPS do objeto em relação
    à câmera. Registrar licença no registry antes de copiar código.
D4. FEW-FRAME (P1): receita de fine-tune com dezenas de frames (precedente RF-DETR
    Keypoint em 47 frames) para classes raras; manter RF-DETR (Apache-2.0) como
    detector trocável no ADR; filtro alpha-beta como alternativa leve ao Kalman.
D5. SAM 3 LOCAL (P1): usar SAM 3/3.1 para anotação assistida open-vocabulary sob a
    SAM License (comercial permitido, restrições militar/armas; pesos grátis).
    Registrar licença+versão no registry; NÃO redistribuir pesos no repo público.
D6. INVENTÁRIO DIRIGIDO: github.com/Dairus01, RizwanMunawar, repositório do Faraz
    (resolver lnkd.in/dYvPYtCa), repositório do Erik Kokalj (digital twin RF-DETR),
    vietnh1009. Registrar licença/proveniência de cada componente antes de copiar;
    rejeitar NC/ND e qualquer coisa sem licença clara.
D7. NÃO ADOTAR como dependência: YOLOvX/Wiserli (comercial; LGPD de streaming para
    nuvem de terceiro; controle da relação comercial). Usar só como referência do
    loop captura->sync->anota->retreino, que já é nosso desenho com ferramentas abertas.
D8. GUARDRAILS: custo zero; nada de novo escopo antes do MVP (D1-D5 são melhorias de
    F1/F3, não produtos novos); F8 segue parqueado; cada mudança = commit + CI verde +
    delta de métrica; held-out real de Jaú continua o portão de aceitação; nada
    simulado como real.
