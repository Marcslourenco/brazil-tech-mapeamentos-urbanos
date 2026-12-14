# RELATÓRIO F0 — Brazil Tech Mapeamentos Urbanos e Ambientais

Data: 13/12/2026 · Fase F0 (acessos e inventário) · Contratante: Marcos Lourenço
Estado: aguardando aprovação para F1. Nada foi publicado no GitHub ainda (token de escrita não entregue).

## Tabela por módulo

| Módulo | Estado | Evidência |
|---|---|---|
| Leitura da MISSAO.md + ADENDO 1 e 2 | Concluído | Leitura integral em 13/12/2026 |
| Acesso ao repo novo | Concluído | Público, branch main, MISSAO.md + README.md, 4 commits |
| Acesso ao repo original mapeamento-urbano-ia | Bloqueado | Privado; exige token muse-leitura-geral, ainda não no cofre |
| Publicação no repo novo | Bloqueado | Exige token muse-escrita-mapeamentos, ainda não no cofre; esqueleto pronto localmente |
| Inventário de repos da conta (17 públicos) | Concluído (públicos) | padroes_reutilizaveis.md; repo original e `skills` PENDENTE (token) |
| JEV (jev-ultrafast) | Concluído — decisão: fora do MVP | Fork de agente web, API paga, viola custo zero |
| Inventário Viet + ecossistema Ultralytics | Concluído | padroes_reutilizaveis.md; LinkedIn PENDENTE (login), técnicas cobertas pelos docs |
| Datasets: auditoria/decisão | Concluído com pendências | datasets_registry.csv (9 linhas, licenças verificadas ou PENDENTE_VERIFICAR) |
| taxonomy.yaml | Concluído | 5 portes + 17 frutíferas + 9 problemas + 4 saúde + 6 reservados, IDs estáveis |
| ADR de arquitetura | Concluído | ADR-001-arquitetura.md |
| Esqueleto do repo + CI | Concluído localmente | compileall exit 0; ruff All checks passed; pytest 11 passed (ci_evidencia.txt) |
| CI no GitHub Actions | Bloqueado | Só roda após o primeiro push (token de escrita) |
| Recuperação Ultralytics | Em andamento | recuperacao_ultralytics.md com escada B1 e minuta do chamado para aprovação |
| Gmail dedicado / Meta Developers WhatsApp | PENDENTE | Credenciais não confirmadas no cofre; app Meta ainda não criado (ação do contratante) |

## Métricas da fase

- Repos inventariados: 17 públicos da conta + ecossistema (Ultralytics Solutions, Viet, 2 repos de buracos).
- Datasets registrados: 9, com decisão por linha.
- Classes da taxonomia: 41 (35 ativas + 6 reservadas).
- CI local: 11 testes passando, ruff limpo, compileall limpo.
- Custo incorrido: zero.

## Decisões registradas

- JEV e repos atti-*/humanosdigitais: sem reuso de código no MVP.
- Ultralytics Solutions: reutilizar padrão/código AGPL-3.0 (VERIFICADO nos docs em 13/12/2026).
- FarzadNekouee pothole-seg: MIT verificado, reutilizável. tamagusko: CC-BY-NC-ND-4.0 verificado, só referência.
- D-Fire CC0; Open Images e Mapillary com ressalvas de licença; HUB original: reconstruir sem bloquear.

## Bloqueios com alternativas

1. **Tokens GitHub ausentes do cofre.** Alternativa já executada: inventário público completo e esqueleto local pronto para publicar. Falta só a entrega dos tokens pelo link seguro.
2. **Conta Ultralytics original sob outra identidade.** Alternativas: escada de recuperação em 2 dias úteis (minuta pronta) e, em paralelo, workspace novo com o Gmail dedicado; sem recuperação, reconstruir datasets e treinar do zero no Colab/Kaggle gratuitos.
3. **Kaggle urban-trees-ribeirao-preto não localizado** e **licença do RDD2022 divergente entre fontes**: marcados PENDENTE_VERIFICAR, sem invenção; confirmar slug/licença antes de usar.

## Próximos passos (após aprovação)

F1 — Dados e modelos: coleta/anotação SAM em keyframes, datasets externos licenciados, treino Colab/Kaggle, portão mAP50 ≥0,60 nas classes críticas e ≥0,40 nas demais.

## Pedidos exatos ao contratante

1. Entregar os tokens GitHub pelo link seguro já enviado (escrita primeiro; leitura em seguida se o cofre pedir um por vez).
2. Aprovar (ou corrigir) a minuta do chamado de suporte à Ultralytics em recuperacao_ultralytics.md e executar a escada B1: buscar "Ultralytics" nos seus emails e testar Google login com cada Gmail.
3. Criar o workspace novo na platform.ultralytics.com com braziltech.mapeamentos@gmail.com e gerar a chave nova em Settings > API Keys, entregando pelo cofre.
4. Aprovar a F1 ou indicar ajustes neste relatório.
