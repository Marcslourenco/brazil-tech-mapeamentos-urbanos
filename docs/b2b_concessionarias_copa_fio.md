# Linha B2B concessionárias — galhos_fios / copa-fio

Data: 19/12/2026. Estado: código + testes SINTÉTICOS rotulados.
Positivos reais brasileiros: **PENDENTE** da rota de Jaú (adiada por chuva;
held-out intacto). Nenhum dado real de concessionária foi usado ou gerado.

## Produto

Triagem de poda por trecho de rede a partir da classe `galhos_fios`
(código 302): para cada observação, distância mínima aparente copa↔fio,
severidade ordenável e agregação por trecho (`trecho_id`, rua, bairro,
face) em CSV/GeoJSON para a distribuidora priorizar inspeção/poda.

Módulo: `src/brazil_tech_mapeamentos/copa_fio.py`
(`medir`, `agregar_por_trecho`, `export_trechos_csv/geojson`).

## Métrica

- Geometria de entrada em pixels: polígono da copa + polilinha do fio.
- `distancia_px`: mínima entre borda da copa e traçado do fio;
  sobreposição 2D (fio cruza/dentro da copa) zera a distância.
- `clearance_aparente_m = distancia_px × escala`, escala explícita ou
  escala local da homografia/BEV existente (`homografia.py`) no ponto
  médio copa-fio.
- `incerteza_m`: combina incerteza relativa de escala (default 25%,
  parâmetro explícito) e erro de pixel (default 3 px). Copa e fio estão
  acima do plano do solo da homografia: a escala é aproximação e o erro
  real só se mede com trena/positivos da rota — PENDENTE.
- Sem escala: `clearance = None`, estado `indeterminado`. Nunca estimar
  em silêncio. Confiança abaixo do mínimo também é `indeterminado`.

## Portão de semântica (clearance ≠ tocando)

Imagem monocular 2D não distingue profundidade: galho à frente ou atrás
do fio projeta igual a galho tocando. Regras implementadas e testadas:

| Estado | Significado permitido |
|---|---|
| `sem_contato_aparente` | clearance aparente acima da faixa de proximidade |
| `proximidade` | clearance aparente dentro da faixa de triagem |
| `contato_aparente_nao_confirmado` | sobreposição/quase contato **em 2D** |
| `contato_confirmado_revisao_humana` | só com revisão humana nomeada |
| `indeterminado` | sem escala ou baixa confiança |

- O termo "tocando/contato confirmado" **não existe** na saída do
  detector; só após revisão humana registrada.
- `autorizar_claim_utility`: alerta/claim externo à concessionária exige
  dado real + revisão humana. Dado sintético nunca gera claim. Sem
  revisão, o permitido é triagem interna e export rotulado aparente.
- Limiares padrão (crítica ≤0,30 m; alta ≤1,00 m; média ≤2,00 m) são
  **HIPÓTESE operacional de triagem**, sem base normativa declarada.
  Antes de qualquer claim: registrar a norma/critério da distribuidora
  (fonte + data) e calibrar com positivos da rota.

## Export por trecho

CSV e GeoJSON (LineString com geometria do trecho, senão Point no
centroide) com: contagens por estado, menor clearance aparente, pior
severidade, nº de claims autorizados, `rotulo_dado`
(sintetico/real/misto) e campo `semantica` declarando que clearance é
aparente 2D e contato exige revisão humana.

## Pendente da rota / da concessionária

1. Positivos reais de galhos_fios em Jaú para calibrar escala, incerteza
   e limiares; erro real vs trena.
2. Norma de clearance da distribuidora-alvo (fonte primária) antes de
   claim; até lá, severidade é só ordenação de fila.
3. Geometria oficial dos trechos de rede (só com acordo/licença da
   concessionária; não presumir acesso).
