# ADR-002 — placa_danificada fora do detector baseline

Data: 2026-12-15. Decisão do contratante.

## Contexto
100% das bbox de placa_danificada no dataset local são full-frame
(classificação de imagem inteira). Não ensinam localização e inflam o mAP.

## Decisão
Excluir placa_danificada do detector baseline (13 classes: 5 portes +
8 problemas), por filtro no notebook de treino, sem regenerar o ZIP.
As 942 imagens danificadas e 851 saudáveis ficam na fila de re-anotação
SAM (v2), para voltar como classe localizável ou classificador de recorte.

## Consequências
Baseline não mede placa; portão da classe fica PENDENTE até a re-anotação.
Nenhuma imagem é descartada do acervo privado.
