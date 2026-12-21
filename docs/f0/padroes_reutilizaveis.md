# Padrões reutilizáveis — inventário F0

Projeto: Brazil Tech Mapeamentos Urbanos e Ambientais. Data: 2026-12-13.
Escopo: inventário e decisão de reuso para o MVP. Nada aqui foi executado ou testado;
"reutilizar" significa candidato aprovado para a fase indicada, com licença registrada.
Classificação: VERIFICADO (fonte pública + data), INDÍCIO, HIPÓTESE, PENDENTE.

Regras que filtram todas as decisões: custo zero, AGPL-3.0 com detector trocável
(RF-DETR Apache-2.0 como alternativa), LGPD, técnicas obrigatórias do ADENDO 2 B2.

## (a) Repositórios do Marcos (conta Marcslourenco, 17 públicos)

VERIFICADO pelo agente principal em 2026-12-13: 17 repos públicos. O repo original
`mapeamento-urbano-ia` NÃO é público (privado); inventário dele depende do token de
leitura ainda não entregue — PENDENTE.

| Repo | Decisão p/ MVP | Motivo |
|---|---|---|
| brazil-tech-mapeamentos-urbanos | REUTILIZAR (é o repo do projeto) | Contém MISSAO.md + ADENDOS; destino de código e docs |
| jev-ultrafast | **NÃO REUTILIZAR no núcleo** | Fork de browser-use/jev-ultrafast: agente de navegação web, MIT, mas exige chaves de API pagas (TypeSafe/OpenRouter). Viola custo zero e não resolve captura/detecção. Uso possível futuro: automação de coleta web fora do MVP, só com chave gratuita — fora de escopo |
| jev-trader | NÃO REUTILIZAR | Domínio financeiro, sem relação com mapeamento urbano |
| atti-* (media-server, knowledge-packages, sofia-tools, rag-system, pipeline-integration, avatar-framework, influencer-os, digital-worker-platform, sports-influencer, agent-template) | NÃO REUTILIZAR código; INDÍCIO de padrões de orquestração de agentes/RAG | São do ecossistema ATTI/avatares; o MVP não tem LLM nem avatar (adiado). Reaproveitar só lições de estrutura de repo/CI se existirem — verificar quando houver token |
| humanosdigitais-website / -fix | NÃO REUTILIZAR | Site institucional de outro projeto |
| mcp-comexstat | NÃO REUTILIZAR | Comércio exterior, sem relação |
| skills | PENDENTE verificar | Conteúdo não inventariado nesta etapa; checar se há skills de anotação/CI reaproveitáveis |
| mapeamento-urbano-ia (privado) | PENDENTE | Inventário real vs placeholder exige token de leitura; histórico de falhas conhecido está na MISSAO.md §1.3 |

Decisão JEV, explícita: **fora do MVP**. Não é detector, não captura GPS, depende de
API paga. Registrar e não reabrir antes da aceitação do MVP.

## (b) Ecossistema Ultralytics Solutions

VERIFICADO em 2026-12-13 (docs.ultralytics.com/solutions): as solutions rodam sobre
Ultralytics YOLO e seguem a mesma licença — AGPL-3.0 para projeto aberto, ou licença
Enterprise para produto fechado. Como este projeto é AGPL-3.0, o uso é compatível;
a camada de detector trocável protege a rota Apache (RF-DETR).

| Solution | O que reutilizar | Fase | Licença |
|---|---|---|---|
| Object Counting (`ObjectCounter`) | Contagem por linha/polígono com rastreamento: cada objeto contado uma vez ao cruzar/entrar — base da contagem por passada | F3 | AGPL-3.0 |
| Region Counting (`RegionCounter`) | Ocupação por zonas nomeadas (ponto-em-polígono por caixa rastreada) — contagem por trecho/quadra | F3 | AGPL-3.0 |
| Speed Estimation (`SpeedEstimator`) | Escala pixel→metro (`meter_per_pixel`) e deslocamento de trilha — padrão para escala local por faixas tracejadas e refinamento de posição | F1/F3 | AGPL-3.0 |
| Parking Management | Padrão de zonas com estado ocupado/livre e analytics por zona — analogia para canteiro_calcada_vazio (estado) e vagas; arvore_removida_sem_replantio é evento N=3, não estado de zona | F3/F4 | AGPL-3.0 |
| Blur (solutions) | Desfoque de rostos/placas no pipeline — apoio LGPD | F2/F3 | AGPL-3.0 |
| Track mode (tracker embutido) | IDs persistentes entre frames; associação Kalman+Hungarian conforme ADENDO 2 B2(c) | F3 | AGPL-3.0 |

Ressalva: reutilizar o padrão e, quando couber, o código AGPL; não acoplar o app à
plataforma Ultralytics em tempo de execução (modelo exportado e embutido — ADENDO 1 A3).

## (c) Viet Nguyen e segmentação de buracos

- **vietnh1009** (INDÍCIO, verificado pelo agente principal): repos públicos
  majoritariamente antigos (ASCII-generator, Detectors, Yolo-v2-pytorch). As soluções
  recentes citadas (object-counting, speed-estimation, pothole segmentation, Apple
  Counter) estão nos docs/repos da Ultralytics e nos posts LinkedIn do ADENDO 2 B3.
  Decisão: reutilizar as **técnicas** (contagem por rastreamento, escala local,
  segmentação de buraco), não código específico dos repos antigos. Posts LinkedIn:
  PENDENTE leitura (podem exigir login; alternativa GitHub/docs/YouTube, sem travar).
- **FarzadNekouee/YOLOv8_Pothole_Segmentation_Road_Damage_Assessment** — VERIFICADO
  em 2026-12-13 na página do repo: **licença MIT**, YOLOv8n-seg, dataset de 780
  imagens 640×640 (720 treino / 60 validação), notebook + app de avaliação em tempo
  real + pesos `.pt`. Reutilizar: pipeline de segmentação de buraco como referência
  (máscara → área/severidade) e o dataset associado (ver datasets_registry.csv).
  Atenção: pesos derivados de YOLOv8 carregam as condições AGPL da Ultralytics;
  MIT do repo cobre o código do autor, não elimina a licença do modelo-base.
- **tamagusko/pothole-detection** — VERIFICADO em 2026-12-13 na página do repo:
  licença **CC-BY-NC-ND-4.0** (GitHub classifica como "Other/NOASSERTION"). Paper
  comparativo YOLOv4/v5/v8, 665 imagens. Decisão: **não reutilizar código nem
  dados** (NC-ND incompatível com produto AGPL/comercial futuro); usar só como
  referência bibliográfica de comparação de modelos.

## (d) Padrões aplicáveis a agro / logística / indústria (só inventário)

Fora do escopo do MVP (ADENDO 2 B5). Registro para reuso futuro:

| Padrão | Origem neste projeto | Aplicação potencial |
|---|---|---|
| Contagem por linha/região com rastreamento | ObjectCounter/RegionCounter | Esteira industrial, contagem de frutas/animais, portaria de CD logístico |
| Segmentação de danos com área m² + severidade | buraco/fissura/mato/entulho | Inspeção de pavimento industrial, defeito em peça, mancha em lavoura |
| Escala local por referência conhecida | Faixas tracejadas → porte/posição | Altura de planta, tamanho de fruto, distância em galpão |
| Dedup geohash+classe+janela entre dias | Rota repetida sem duplicata | Inventário florestal, inspeção recorrente de ativos, ronda patrimonial |
| Anotação SAM keyframes → propagar → revisão | Vídeos de rota | Qualquer vídeo repetitivo (esteira, drone agrícola, câmera fixa) |
| Alerta com foto+confiança+rótulo não confirmado | Eventos críticos urbanos | Segurança do trabalho, vazamento, animal em via interna |

## Lacunas deste inventário

- Repo original privado e `skills`: PENDENTE (token de leitura).
- Posts LinkedIn do Viet: PENDENTE (login); técnicas já cobertas pelos docs Ultralytics.
- Licenças dos repos atti-*: não verificadas — irrelevante enquanto não houver reuso.
