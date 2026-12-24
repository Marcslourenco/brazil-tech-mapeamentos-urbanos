# Fechamento 24/12/2026 — auditoria das 8 classes, portão anti-vazamento, manchete republicada, tracking/fusão v3

Ordem de Marcos (8 itens) executada sem coletar dado novo. Held-out e vídeo
Luiz Zanola fora de qualquer treino; nenhum frame publicado (LGPD);
R-GOV integral; custo zero. Script da fusão:
`tools/tracking_fusao_v3.py`; saída completa:
`docs/fusao_v3_luiz_zanola_2026-12-24.json`.

## 1. Auditoria de caixas das outras 8 classes — sem gabarito, com full-frame infiltrado

Dataset F1.2 v4 (`f1/v4_work/dataset_unificado_v4`, privado), leitura
integral dos labels train+val. Índices abaixo são os do modelo F1.2
(13 classes); no dataset bruto de 14, mato_alto em diante estão +1
(placa_danificada ocupava o 9 e foi excluída antes do treino).

| idx F1.2 | classe | caixas (train/val) | geometrias únicas | geo dominante | centro dominante | área mediana | área >0,8 | full-frame |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 5 | arvore_caida | 4.455 (4.190/265) | 4.436 | 0,29% | 0,29% | 0,258 | 290 (6,5%) | 17 (0,4%; val 0) |
| 6 | galhos_fios | 1.587 (1.342/245) | 1.562 | 0,13% | 0,13% | 0,205 | 12 (0,8%) | 0 |
| 7 | poste_caido | 3.153 (2.322/831) | 2.448 | 0,25% | 0,25% | 0,182 | 40 (1,3%) | 4 (0,1%; val 0) |
| 8 | lixo_irregular | 1.835 (1.318/517) | 1.809 | 0,55% | 0,55% | 0,490 | 217 (11,8%) | 10 (0,5%; val 4) |
| 9 | mato_alto | 382 (333/49) | 382 | 0,26% | 0,26% | 0,212 | 5 (1,3%) | 0 |
| 10 | entulho_construcao | 992 (744/248) | 817 | 7,56% | 7,76% | 0,539 | 367 (37,0%) | **78 (7,9%; val 16/248 = 6,5%)** |
| 11 | buraco_asfalto | 1.237 (873/364) | 1.237 | 0,08% | 0,16% | 0,041 | 5 (0,4%) | 0 |
| 12 | fumaca_incendio | 4.748 (4.557/191) | 4.682 | 0,06% | 0,06% | 0,040 | 29 (0,6%) | 0 |

Leitura:

- **Nenhuma das 8 repete o gabarito dos portes**: geometria dominante
  máxima 7,6% (entulho, e é a caixa full-frame repetida), centros
  variados, áreas com distribuição larga. O defeito de gabarito era dos
  5 portes (e da placa_danificada aposentada: 942/942 full-frame).
- **Full-frame infiltrado existe** em 4 classes, vindo de subconjuntos
  com prefixo da própria classe (`entulho_construcao__*`,
  `lixo_irregular__*`, `f12_arboles-caidos__*`, `poste_caido__*`/
  `f12_broken-pole__*`): padrão de dataset de classificação misturado ao
  de detecção. Pelo portão atual (qualquer full-frame reprova), essas
  4 classes **reprovariam hoje** e precisam ter as caixas/imagens
  full-frame removidas ou reanotadas antes de qualquer retreino.
- **entulho_construcao é o caso sério**: 37% das caixas com área >0,8 e
  6,5% do val full-frame. O mAP50 de origem 0,742 está contaminado por
  validação parcialmente trivial; não é comparável às outras 7 sem
  ressalva. lixo_irregular (val 4/517 full-frame) tem contaminação
  pequena; arvore_caida e poste_caido, zero no val.
- poste_caido tem só 2.448 geometrias únicas em 3.153 caixas (duplicação
  de imagens/labels entre fontes, já conhecida do broken-pole/ghost04);
  não é gabarito, mas infla n efetivo. Declarado, não corrigido aqui.

## 2. Portão de admissão: vazamento de split

`auditoria_bbox.auditar_vazamento_split()` acrescentado ao portão, com
testes: reprova `val` igual a `train`, `val` apontando para pasta cujo
último componente é `train` (o defeito real do ZIP dos portes,
`val: images/train`) e qualquer sobreposição de hash SHA-256 de imagem
entre val e train. Sem hashes fornecidos, só o caminho declarado é
auditado e isso fica declarado — ausência de hash não aprova conteúdo.
Conferência no v4 atual: train 12.817 imagens/12.817 hashes únicos,
val 2.184/2.184, **sobreposição 0**; `val: images/val` declarado
correto. O vazamento histórico era do ZIP de origem dos portes, não do
v4 montado.

## 3. Manchete de aceitação republicada — "10 de 13" está VOID

As 5 classes de porte tinham métrica tautológica (gabarito fixo) e
foram aposentadas como dado de detecção; porte é atributo de recorte
com referência de escala, sem escala = PENDENTE. Manchete vigente,
só sobre as 8 classes de problema (mAP50 de origem F1.2, val do v4 —
**origem não é aceitação**):

- **5 de 8 no portão**: galhos_fios 0,733; lixo_irregular 0,815
  (crítica); mato_alto 0,659; entulho_construcao 0,742* (crítica não;
  *val contaminado por full-frame, item 1); buraco_asfalto 0,896
  (crítica).
- **3 abaixo, todas críticas**: arvore_caida 0,412; poste_caido 0,548;
  fumaca_incendio 0,518 (piorou vs baseline 0,549).
- Média simples do mAP50 das 8: **0,665** (média das métricas por
  classe já publicadas, não recálculo de mAP geral a partir de
  predições). O "mAP50 geral 0,774" também está VOID como manchete:
  incluía as 5 tautológicas.
- Aceitação real segue sendo held-out de rua: F1.2 reprovou em árvore
  (0/27); v3 diagnóstico recuperou detecção e a fusão abaixo é o
  primeiro número de contagem única contra verdade de campo.

## 4. Tracking/fusão v3 — 198 detecções viram intervalo [19, 30], pontual 21 vs 27

Método (`tools/tracking_fusao_v3.py`, parâmetros declarados no código):
conf ≥0,25; faixa central cx∈[0,42, 0,58] excluída da contagem
(44 das 198 detecções — perto do ponto de fuga o lado é incerto;
árvore real central vira lateral ao aproximar); associação frame a
frame gap ≤2 (1 s a 2 fps), mesmo lado, IoU ≥0,20 ou distância de
centro ≤0,15; track confirmado ≥2 detecções; fusão entre passadas por
mesmo lado + estação-proxy (tempo-no-passe normalizado, descida 0–42 s,
subida invertida) com |Δs| ≤0,12; similaridade visual de recorte
(histograma RGB, frames privados) reportada nos 9 casamentos
(0,33–0,76), sem veto — copa verde é parecida demais para vetar.

| lado | descida | subida | casados | piso | pontual | teto | verdade |
|---|---:|---:|---:|---:|---:|---:|---:|
| ímpar | 7 | 9 | 5 | 9 | 11 | 16 | 13 |
| par | 10 | 4 | 4 | 10 | 10 | 14 | 14 |
| **total** | 17 | 13 | 9 | **19** | **21** | **30** | **27** |

- A verdade (27) está dentro do intervalo, mas a **largura 11 (41% da
  verdade) é KPI ruim** e o pontual subconta 6 (−22%): ímpar 11/13,
  par 10/14. Fusão **não validada** como contagem; é instrumento com
  intervalo honesto, ainda largo demais para inventário.
- **Viés de lado direito do quadro**: tracks confirmados à direita
  10 (descida/par) + 9 (subida/ímpar) = 19; à esquerda 7 + 4 = 11.
  Cada passada enxerga melhor o lado direito (câmera/passageiro,
  copas truncadas à esquerda — HIPÓTESE de geometria, a confirmar na
  rota corrigida). É por isso que duas passadas em sentidos opostos
  ajudam e uma só não basta.
- Sensibilidade: incluindo singletons (5 descida, 6 subida), piso 24 /
  teto 41 — singleton mistura fragmento e FP, não entra no pontual.
  Associação frouxa (IoU ≥0,05, gap 3) funde árvores vizinhas em
  cadeia: 17/15 tracks brutos e contagem menor; associação é o ponto
  frágil com caixas grandes a 2 fps.
- **IDF1/ID-switch: NÃO COMPUTÁVEIS** — não há identidade
  ground-truth por árvore no vídeo, só contagem por lado. Proxy de
  fragmentação/fusão indevida: span de estação dos tracks (máx. 0,27
  da rua num track da subida = provável cadeia de árvores distintas
  fundidas; demais ≤0,13).
- Correção de fotos: amoreira close ≡ contexto (mesmo SHA) ⇒ fotos de
  via **únicas = 22** (não 23) e detecções ≥0,25 nelas = **40**
  (41 incluía a duplicata, que tinha 1 detecção; 41−1=40). Idem
  zero-shot: denominador de fotos da via é 22.

## 5. Dois modelos → plano de fusão num modelo único (append, sem reindexar)

Hoje: F1.2 (13 classes, 5 void) + v3 (1 classe `arvore`, índice 14)
= duas passadas de inferência. Plano, sem executar treino nesta ordem:

1. Dataset v5 único: classes de problema mantêm índices F1.2 5–12
   (com full-frame removido/reanotado — item 1 — e portão bbox +
   anti-vazamento aplicados); `arvore` entra no índice **14** com
   caixas reais (plant/Tree elegíveis completos, não só o subset de
   720, após revisão de proveniência); `placa_sinalizacao` no **13**
   só quando o E1 passar no portão. Slots 0–4 ficam legados sem dado
   (append nunca reindex; remover exige versão maior declarada e
   quebra pareamento com pesos antigos) e são **mascarados na
   inferência** para nunca emitir porte como detecção.
2. `data.yaml` v5 versionado com mapa código↔índice embutido, SHA-256
   pareado aos pesos no manifesto (regra vigente de
   `modelo_indices.py`); nenhum remapeamento silencioso.
3. Treino único yolo11n, val por classe nas 8 + arvore, e reteste no
   held-out Luiz Zanola (fotos + vídeo, fora do treino) comparando
   contagem fundida vs 13/14/27 antes de qualquer rota nova valer como
   aceitação. Critério de troca: uma passada só, sem perder as classes
   de problema vs F1.2 e sem voltar a 0 em árvore.
4. v3 segue **diagnóstico privado**: subset 720/1.676 elegíveis,
   treino imgsz 416 × teste 640, domínio plant/Tree genérico,
   proveniência de fork PENDENTE — pesos não publicados, nada
   redistribuído.

## 6. Gaps confirmados — depois da fusão, dado de OUTRAS ruas

Nunca Luiz Zanola (held-out intacto), sempre com revisão humana e
portões do item 2: grupo de árvores (4 → 1–2 nas fotos), sobrecontagem
por fundo/duplicata (palmeira 2, mamoeiro 3), poda radical, muda,
frutíferas (202/211 sem classe), boca_lobo (501), placa E1 (310).
Full-frame de entulho/lixo/caída/poste sai ou é reanotado antes de
entrar em qualquer treino novo.

## 7. Rota multi-ruas — depois da fusão, captura corrigida

Protocolo registrado (não executado): teste de 10 s conferindo
propriedades do arquivo (1920×1080, 30 fps) **antes** de sair; envio
do original sem app que recomprime; inclinar levemente para cima,
copas inteiras, mínimo de capô/painel; GPS ligado antes do vídeo e
desligado depois, saindo do logger por Home/seletor, nunca Voltar;
conferir relógio do aparelho contra hora da rede (neste material
divergiram ~49 min). A rota é a validação de contagem/fusão com
geometria corrigida; sem ela, intervalo [19, 30] é o estado da arte
declarado, não inventário.

## 8. Leituras mantidas

FP=0 nas classes-alvo do F1.2 é **silêncio, não precisão**. FN por
desenho (boca_lobo 501, placa E1 310, frutíferas 202/211, poda/saúde
sem classe de detector) separado de FN por dado/limiar. Porte sem
referência de escala = PENDENTE, nunca fração do quadro. Mata ciliar
no ledger de área, denominadores nunca somados à via. Held-out e
vídeo fora de qualquer treino. LGPD: nenhum frame/foto neste
fechamento, só contagens e histogramas agregados. Sincronia GPS,
posição métrica, homografia e face automática seguem impossíveis
neste material; estação aqui é proxy de tempo, declarado.
