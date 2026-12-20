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
