# Histórico de ocorrências x estado atual — 27/12/2026

Requisito de Marcos (27/12/2026), item H-schema. Implementação:
`src/brazil_tech_mapeamentos/historico_ocorrencias.py` (módulo novo;
`schema_evento.py`/`backend.py` não foram alterados — há ponte
`ocorrencia_de_registro()`). Testes:
`tests/test_historico_ocorrencias.py`. Sem commit nesta entrega.

## Desenho

Duas visões sobre o mesmo histórico imutável (tupla de `Ocorrencia`,
funções puras; nenhuma função remove ocorrência):

- **Estado atual** — `estado_atual(historico, referencia)`: só
  ocorrências ativas, com idade do dado (`idade_horas`/`idade_dias`
  desde a observação), instâncias, severidade e flag de confirmação.
  Candidata não confirmada aparece marcada, não some nem é promovida.
- **Histórico de ocorrências** — `historico_agregado(...)`: todas as
  ocorrências (ativas + resolvidas) por classe × período
  (dia / semana ISO / mês / ano) × unidade espacial
  (face / trecho / setor). Reporta `ocorrencias` e `instancias`
  separados, ativas/resolvidas, `por_resolved_by`, severidade máxima
  e quantas estão sem severidade.

Regras implementadas:

- **Resolvido nunca é apagado.** `resolver_ocorrencia()` devolve
  histórico do mesmo tamanho/ordem, com a ocorrência marcada
  resolvida; sai do estado atual, permanece em toda agregação e na
  recorrência. Re-resolver é erro (não reescreve o registro).
- **Instâncias, não presença.** `instancias >= 1` por ocorrência;
  2 focos = 2 em estado atual, agregação e hotspot.
- **Recorrência/hotspot** — `detectar_hotspots()`: mesmo local
  (classe × unidade) com ≥ N ocorrências em alguma janela deslizante
  inclusiva de T dias. Resolvidas contam ("hoje não há" não apaga
  hotspot). Sem a unidade escolhida, a ocorrência fica fora do
  cálculo (desconhecidos não são o mesmo local); na agregação, cai
  no balde `PENDENTE`, nunca some.
- **Confirmação por tipo de classe** — `avaliar_confirmacao()` /
  `ConfigConfirmacao`: transitória confirma com 1 observação +
  revisão humana; persistente exige N passadas
  (`registrar_observacao()` soma passadas até confirmar).
- **`resolved_by` ∈ {`extincao_natural`, `intervencao`,
  `desconhecido`}**, obrigatório ao resolver, default declarado
  `desconhecido`. Fogo que apaga sozinho não é "corrigido pela
  prefeitura"; sem evidência, não se atribui a resolução.
  Valor fora do conjunto é rejeitado; ocorrência ativa não tem
  `resolved_by`.
- **Severidade ordinal** `baixa < media < alta < critica`;
  `severidade=None` = PENDENTE/não avaliada (nunca presumir "baixa").
- **Instante exige fuso** (datetime com tzinfo ou ISO 8601 com
  offset); sem fuso é rejeitado, não convertido em silêncio.
- `id_ocorrencia` duplicado é erro; dedup de detecção continua sendo
  a camada anterior (`dedup.py`/`backend.py`).

## Decisões declaradas

- **Classes transitórias = {`fumaca_incendio` (309)}.** É a única
  classe ativa do `taxonomy.yaml` v8 (24/12/2026) cujo fenômeno
  desaparece sozinho. **Classe fora da lista = persistente por
  padrão**, inclusive desconhecida. Reservadas de natureza
  possivelmente transitória (`alagamento` 901, `animal_em_via` 903)
  ficam persistentes enquanto reservadas; classificá-las ao ativar
  é decisão de Marcos.
- **Escala de severidade adotada: ordinal `baixa/media/alta/critica`
  como estrutura CONFIG/HIPÓTESE.** O catálogo não tem escala geral
  (tem `alerta` critico/normal/nenhum, outra coisa, e a escala
  específica copa-fio, válida só para clearance). Nenhum limiar
  quantitativo foi adotado: `LIMIARES_SEVERIDADE = None` (PENDENTE).

## Config/HIPÓTESE (não é norma)

| Parâmetro | Default | Natureza |
|---|---|---|
| `ConfigConfirmacao.min_observacoes_transitoria` | 1 + revisão humana | requisito 27/12 |
| `ConfigConfirmacao.min_passadas_persistente` | 3 | HIPÓTESE/config; mesmo default já usado no projeto p/ ausência/remoção, parametrizável |
| `ConfigHotspot.n_minimo` / `janela_dias` | 3 ocorrências / 30 dias | HIPÓTESE operacional declarada |
| Escala de severidade | baixa/media/alta/critica | estrutura CONFIG/HIPÓTESE |

## Pendências de decisão de Marcos

1. **Limiares de severidade por classe** (que medição — área, altura,
   contagem, duração — vira baixa/media/alta/critica). Estrutura
   pronta; nenhum valor inventado.
2. **N/T de hotspot** (default HIPÓTESE 3 em 30 dias) e se hotspot
   deve pesar instâncias/severidade, não só nº de ocorrências.
3. **N de passadas da persistente** neste uso (default 3 herdado da
   regra de ausência/remoção; confirmar se vale para poste/árvore
   caída ou se cada classe tem o seu).
4. **Reservadas transitórias** (`alagamento`, `animal_em_via`) ao
   serem ativadas: entram na lista ou não.
5. Persistência/armazenamento do histórico (banco/arquivo) e ligação
   com backend/alertas: fora deste item; aqui é schema + funções
   puras testáveis.
