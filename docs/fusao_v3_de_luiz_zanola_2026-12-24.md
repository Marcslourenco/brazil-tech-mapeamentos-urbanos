# Fusão v3 itens D+E — Luiz Zanola, 24/12/2026

Material: `f1/arvore_colapsada_v3/resultados/eval_depois_v3.csv`, conf ≥ 0,25,
198 detecções, 44 centrais. Estação-proxy = tempo no passe (sem GPS), nunca
posição. Verdade de campo: ímpar 13, par 14, total 27. Base reproduzida
(tol 0,12): descida 17 (ímpar 7/par 10), subida 13 (ímpar 9/par 4),
9 casamentos, piso/pontual/teto = 19/21/30, largura 11.
Código: `tools/tracking_fusao_v3_de.py` (reusa `tracking_fusao_v3.py`);
números completos em `docs/fusao_v3_de_luiz_zanola_2026-12-24.json`.
IDF1/ID-switch: NÃO computáveis (sem identidade ground-truth por árvore).

**Premissa corrigida registrada** (código + `ausencia.py` + comentário
superado em `fusao_faixas.py`): espaçamento é AGRUPADO (<1 m em grupos,
trechos vazios); espaçamento médio/típico NUNCA é parâmetro de casamento,
tolerância ou densidade. Tolerância aqui é sobre o erro da estação-proxy.
Distribuição empírica de espaçamento: **PENDENTE do coletor/campo**, não
estimada.

## D1 — Varredura de tolerância |Δs|

Piso = max(descida, subida) e teto = soma por lado: não dependem da
tolerância; só casados/pontual mudam. Largura (teto−piso) = 11 em todas.

| tol | casados | ímpar piso/pontual/teto | par piso/pontual/teto | total piso/pontual/teto |
|---|---|---|---|---|
| 0,02 | 4 | 9/13/16 | 10/13/14 | 19/26/30 |
| 0,03 | 6 | 9/12/16 | 10/12/14 | 19/24/30 |
| 0,05 | 8 | 9/11/16 | 10/11/14 | 19/22/30 |
| 0,12 (ref.) | 9 | 9/11/16 | 10/10/14 | 19/21/30 |
| rel. span k=0,5 | 8 | 9/11/16 | 10/11/14 | 19/22/30 |
| rel. span k=1,0 | 9 | 9/11/16 | 10/10/14 | 19/21/30 |

Relativa implementada e declarada: `|Δs| ≤ max(0,02, k·max(span_desc,
span_sub))`, span = extensão de estação-proxy em que o track ficou visível
(proxy de tempo de travessia, não tamanho físico nem espaçamento).
k=0,5 troca o casamento Δ=0,0433 pelo Δ=0,0523 vs tol 0,05 — mesmo total,
composição diferente; não melhora nada mensurável sem GT por árvore.

Leitura: pontual sobe ao apertar porque casa menos, não porque enxerga
mais. Mesmo em 0,02, pontual 26 < 27. **Gargalo = recall do
detector/tracking, não tolerância**: melhor passada por lado é ímpar 9/13
e par 10/14; nenhuma tolerância defensável (≥0,03) passa de pontual 24.
Teto 30 contém a verdade, mas pode conter FP/duplicata — sem GT por
árvore, FN e FP não se separam.

## D2 — Singleton × singleton entre passadas

Singletons: descida 5 (ímpar 3/par 2), subida 6 (ímpar 3/par 3).
Regra anti-dupla-contagem declarada: casamento confirmado×confirmado roda
antes; singleton só é elegível se fora da tolerância de todo confirmado da
passada oposta no mesmo lado (senão é provável fragmento do confirmado);
cada singleton em no máximo um par, guloso. Par confirmado soma +1 em
piso, pontual e teto (árvore fora dos conjuntos confirmados, vista 2×);
singleton não pareado fica fora.

| tol | elegíveis desc/sub | excluídos perto de confirmado | pares | novo total piso/pontual/teto |
|---|---|---|---|---|
| 0,02 | 3/3 | 5 | 0 | 19/26/30 |
| 0,03 | 1/3 | 7 | 1 (ímpar, s 0,9286×0,9067, Δ=0,0219) | 20/25/31 |
| 0,05 | 1/2 | 8 | 0 | 19/22/30 |
| 0,12 | 1/1 | 9 | 0 | 19/21/30 |

Efeito máximo +1 e instável: o único par some em 0,05 porque a
elegibilidade exclui mais singletons perto de confirmados. Não fecha o
gap para 27. Sensibilidade (não usar como teto): contando todos os
singletons como árvores, teto iria a 40–41 — inflado por fragmento/FP.

## D3 — Faixa central incluída no rastreio

Associação igual à base; restrição de lado só entre laterais; central
junta a track compatível com lado provisório indeterminado; lado do track
= lado das detecções laterais; confirmado = ≥2 dets e ≥1 lateral; track
inteiramente central descartado; s representativo = maior área lateral.

| passada | confirmados (base → D3) | por lado | c/ detecção central | centrais absorvidas | só-centrais descartados |
|---|---|---|---|---|---|
| descida | 17 → 18 | ímpar 7, par 11 (+1 par) | 4 | 22 | 3 tracks, 10 dets (3 com ≥2 dets) |
| subida | 13 → 13 | ímpar 9, par 4 | 2 | 11 | 1 track, 1 det |

33 das 44 centrais absorvidas em confirmados; 11 dets em 4 tracks
só-centrais seguem descartadas (lado irresolúvel neste material).
Intervalo D3: tol 0,02 → 20/26/31 (5 casados); tol 0,05 e 0,12 →
**20/22/31** (9 casados; ímpar 9/11/16, par 11/11/15). Ganho real de
+1 no piso e no pontual vs base; largura segue 11.

## D4 — Discriminador por contexto (recorte dilatado 2,0×)

Sim = interseção de histograma RGB 4×4×4. Sem limiar mágico:
distribuições dos 9 casados (tol 0,12) vs não casados próximos (mesmo
lado, |Δs|≤0,12, fora do guloso, n=16) e faixa 0,12<|Δs|≤0,25 (n=20).

| conjunto | sim caixa min/med/max | sim contexto 2× min/med/max |
|---|---|---|
| casados (9) | 0,3301 / 0,5381 / 0,7627 | 0,5049 / 0,5977 / 0,7939 |
| não casados próximos (16) | 0,2842 / 0,5903 / 0,8320 | 0,4717 / 0,6606 / 0,8184 |
| não casados 0,12–0,25 (20) | — | 0,4473 / 0,7070 / 0,8320 |

Critério exploratório declarado (sim_contexto ≥ p75 dos não casados
próximos = 0,7109; nearest-rank): **sobrevivem 3/9, desfazem 6/9** —
incluindo o casamento Δs=0,0005 (sim_contexto 0,5977), o mais certo pela
estação. Ranking dos 9 por sim_contexto no JSON. Conclusão: histograma
RGB de contexto 2× **não discrimina** neste material (mediana dos casados
abaixo da dos não casados); não usar como veto. HIPÓTESE: contexto
invertido entre ida/volta + fundo comum (rua/céu/casas) domina o
histograma. Frames privados: só histogramas numéricos saíram.

## E — Intervalo por trecho (lado × terço da estação-proxy, tol 0,12)

Terço de tempo-proxy não é terço físico da rua (velocidade não constante,
sem GPS): trecho é unidade de triagem/vistoria, não face. Entidade
pontual: par casado conta 1 no terço da média de s; não casado, no seu.
Confiança por largura relativa = largura/max(pontual,1): alta ≤0,34;
média ≤0,67; baixa >0,67; pontual 0 = sem_detecção (nunca ausência).
Exceção declarada: uma passada zerada rebaixa para
`baixa_uma_passada_sem_deteccao` (largura 0 ali é artefato da fórmula).

| lado/terço | desc/sub | piso | pontual | teto | largura | larg. rel. | confiança |
|---|---|---|---|---|---|---|---|
| ímpar 1 | 1/4 | 4 | 4 | 5 | 1 | 0,25 | alta |
| ímpar 2 | 2/3 | 3 | 3 | 5 | 2 | 0,67 | média |
| ímpar 3 | 4/2 | 4 | 4 | 6 | 2 | 0,50 | média |
| par 1 | 3/2 | 3 | 3 | 5 | 2 | 0,67 | média |
| par 2 | 3/0 | 3 | 3 | 3 | 0 | 0,00 | baixa (uma passada sem detecção) |
| par 3 | 4/2 | 4 | 4 | 6 | 2 | 0,50 | média |

Soma dos pontuais por trecho = 21 (= pontual global); soma dos tetos = 30;
soma dos pisos por trecho = 21 ≠ piso global 19 (máximo por trecho não
soma como piso global — não somar). Em tol 0,05 muda só par/terço 1
(pontual 4, soma 22). Nenhum trecho fora de [piso, teto] do próprio
trecho. **Fila curta de vistoria: par, terço 2** (subida sem nenhuma
detecção confirmada ali — ausência não observada naquela passada, não
ausência confirmada). Demais trechos: largura 1–2, confiança média/alta
pela régua declarada — largura relativa alta em trecho pequeno é ruído de
contagem pequena, declarar junto.

## E — Schema de ausência (`src/brazil_tech_mapeamentos/ausencia.py`)

- `ausencia_confirmada`: ≥2 passadas com boa visibilidade sobre o
  trecho/face e nenhuma detecção da classe.
- `ausencia_nao_observada`: todo o resto sem detecção (0/1 passada,
  visibilidade parcial/ruim/não avaliada). **Nunca FN**, nunca remoção:
  `conta_como_fn` é sempre False; FN exige GT de campo.
- Não confundir com `arvore_removida_sem_replantio` (schema_evento.py,
  árvore individual, N=3): ausência confirmada de trecho não afirma
  remoção de árvore específica.
- Auditoria estratificada registrada no módulo: `aberto` × `grupo_denso`
  separados, nunca taxa única misturada (grupo denso concentra FN por
  oclusão/fusão de copas); estrato não classificado = `pendente`, nunca
  presumir aberto. `resumo_auditoria_estratificada()` expõe contagem por
  estrato × estado sem calcular recall (sem GT aqui).
- Distribuição de espaçamento: parcial/PENDENTE do coletor — não
  inventada; premissa agrupada registrada (ver topo).

Testes: `tests/test_ausencia.py` (6 testes). pytest/ruff ausentes neste
ambiente; testes executados via shim mínimo em /tmp: 6/6 PASS, imports
dos módulos tocados OK. Rodar `pytest`/`ruff` onde houver ambiente.
Sem commit.
