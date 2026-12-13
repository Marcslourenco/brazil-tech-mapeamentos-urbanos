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
