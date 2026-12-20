# ADR — Placa de sinalização em 2 estágios (20/12/2026)

Decisão de Marcos: rejeição em lote do ramo `placa_danificada`; fila das 41
cancelada. Fora do baseline atual. Nada treina sem licença registrada + revisão.

## Evidência da origem (verificado 20/12/2026)
- Metadados locais do fork: `marcos-jau/multi-label-damaged-signs-object-detection-8mgpd`
  v1, exportado 26/05/2025, CC BY 4.0 declarado, 1.793 imagens, classes
  Bending/Damage/Healthy/Vandalism/Wear (`f1/placa_src/README.*`, `data.yaml`).
- Contagem direta dos labels: 2.987 instâncias, **2.987/2.987 bbox full-frame**
  (w>0,99 e h>0,99); 942 imagens multi-label. Damage 942, Healthy 851,
  Wear 621, Bending 300, Vandalism 273 instâncias.
- Amostragem visual estratificada (3/classe, seed 20261220): close-ups de placas
  não brasileiras (STOP, END, WRONG WAY) preenchendo o quadro — tarefa de
  classificação de recorte, não detecção em cena de rua.
- Upstream "Damaged Signs Multi-label" de Jayke Boghean: **não localizado** em
  busca web em 20/12/2026; autoria upstream = INDÍCIO não confirmado. A rejeição
  não depende dela: full-frame + multi-label + domínio não-BR bastam.

## Arquitetura (espelha saude_arvore)
- E1 `placa_sinalizacao` (310, deteccao): detectar placa brasileira, bbox.
- E2 `placa_dano` (311) / `placa_integra` (312), classificacao_recorte sobre o
  recorte E1. Código 305/`placa_danificada` aposentado, validador rejeita reuso.

## Candidatos (licença na fonte primária, 20/12/2026)
| Candidato | Licença verificada | Estado |
|---|---|---|
| Placas de Transito BR (Roboflow, stefano-tommasini-coelho-euf67) | Public Domain na API, object-detection, 2.963 imgs, 68 classes CONTRAN, versões 1–9 | Download BLOQUEADO_TEMPORAL: export 429 `foreign_export_weekly_limit_exceeded`, Retry-After 177.597 s (~49 h, reabre ~22/12 à noite BRT). Versão-alvo 9 (tentativa registrada foi v1 por ordem da lista). SHA256 PENDENTE. Caveat: declaração do uploader; proveniência das imagens-base = risco de fork. Uso previsto: treino E1 + hard negatives E2, após revisão. |
| BTSW (github.com/jean2612/Dataset-Placas-Transito) | **Sem arquivo LICENSE** na raiz (só dataset/, README.md, tcc1.ipynb; conferido 20/12/2026) | NÃO BAIXADO. 3.613 imgs/4.127 placas GoPro7 RS/BA, 3 categorias legais — só com licença clara futura. |
| BRTSD (Dalborgo et al., Sensors 2023, 23:5919) | Artigo CC BY 4.0; **dataset não público**: "The data are not publicly available due to further project application" (PMC10346319) | NÃO BAIXÁVEL. Interesse mantido: classe oclusão por vegetação (17 classes, 5.631 imgs/8.065 objetos) liga com galhos_fios; sem contato (R-GOV). |

Descartados registrados: Mendeley jbpsr4fvg9 (research-only + origem YouTube);
BRTS/UFSC 322.844 (não localizado); workspace "Placas Brasileiras" (0 imgs);
UFPR-ALPR/RodoSol (placa de veículo, fora de escopo).

## Gap declarado
Dano brasileiro real vem da rota + confirmação cidadã. Sem promessa de acurácia
antes de held-out real. Igual a frutíferas/saúde: gap com plano, não placeholder.

## Indices, cota e alternativos R7 (20/12/2026)
- ID de catalogo != indice de treino: modulo `modelo_indices.py` + manifesto
  `docs/f1/manifesto_modelo_f12.json` pareando data.yaml (SHA256) com
  best.pt/ONNX/TFLite. Atual (F1.2, 13): 0 arbusto, 1 arvore_pequena,
  2 arvore_media, 3 arvore_grande, 4 arvore_muito_grande, 5 arvore_caida,
  6 galhos_fios, 7 poste_caido, 8 lixo_irregular, 9 mato_alto,
  10 entulho_construcao, 11 buraco_asfalto, 12 fumaca_incendio (o data.yaml
  original de 14 tinha placa_danificada no 9; exclusao+remapeamento foi
  pre-treino e fica congelado/declarado). Proximo: append 13
  placa_sinalizacao (310). Remapeamento silencioso proibido por validador.
- 311/312 classificacao_recorte validados em codigo: nunca detector, so 310
  detecta; placa_integra = hard negative do E2 (indices locais E2: 0 dano,
  1 integra).
- Cota nomeada: Roboflow, `foreign_export_weekly_limit_exceeded` — workspace
  com <30 dias limitado a 20 exports/semana de outros workspaces. Retry-After
  registrado 177.597 s em 20/12/2026; "~22/12 a noite" e ESTIMATIVA derivada
  desse Retry-After, nao verificada (hora exata da tentativa nao registrada).
- R7 alternativos: (a) projetos/brazilian-traffic-signs — API 20/12/2026:
  MIT e 657 imgs (diverge de ~3.013/CC BY citado), versoes 1-3; export 429
  mesma cota. (b) Zenodo Basic Traffic Sign Detection Dataset
  (DOI 10.5281/zenodo.17900512) CC BY 4.0 no deposito: BAIXADO, 2.265 imgs,
  6 classes de regulamentacao, SHA256
  0341380081427670ea26f97c2d567ed51747075fff8a569b04b163f86badcabb;
  derivado de 4 datasets Roboflow + augmentation, licencas upstream nao
  verificadas = risco de proveniencia; uso E1 so apos revisao.
  BTSW fora, BRTSD encerrado, Placas BR candidato pos-cota.
