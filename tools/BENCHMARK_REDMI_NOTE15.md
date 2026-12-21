# Benchmark Redmi Note 15 — instruções (medição PENDENTE no aparelho)

Estado 21/12/2026: modelos exportados e script prontos. **Nenhum resultado de
aparelho existe ainda** — fps/latência/aquecimento/consumo só valem medidos no
Redmi Note 15 de Marcos. Não afirmar tempo real antes disso (ADR edge-first).

## Modelos (privados, fora do repo — nunca publicar pesos)

Em `f1/nano_privado_2026-12-21/` (detalhe e hashes no README de lá):
`best_f12_320.onnx`, `best_f12_320_int8dyn.onnx`, `best_f12_416.onnx`,
`best_f12_416_int8dyn.onnx` — detector F1.2 13 classes, resolução reduzida.
Alvo declarado: **2 fps sustentados, p95 ≤ 500 ms**, em 320 (preferencial)
ou 416.

## Rota A — Termux no aparelho (tentar primeiro)

1. Instalar Termux + Termux:API (bateria/temperatura) no Redmi.
2. Copiar para o aparelho: `benchmark_redmi_note15.py` + os 2 modelos 320
   (cabo/USB ou pasta compartilhada; nada de nuvem pública com pesos).
3. No Termux: `pkg install python && pip install numpy onnxruntime`
   — **limite declarado:** wheel oficial do onnxruntime para Android/Termux
   pode não existir para a arquitetura/versão; se o pip falhar, registrar o
   erro exato e ir para a Rota B. Não instalar de fonte desconhecida.
4. Rodar, aparelho fora do carregador, brilho fixo, anotar % inicial:
   `python3 benchmark_redmi_note15.py best_f12_320_int8dyn.onnx --duracao 300`
   Repetir com `best_f12_320.onnx` e, se 320 passar folgado, os 416.
5. Devolver os JSON gerados. Critério no próprio JSON (`criterio_2fps`).

## Rota B — se Termux/onnxruntime não instalar

ONNX Runtime Web (WASM/WebGPU) numa página local no Chrome do aparelho,
mesmo protocolo (300 s, 2 fps, p50/p95, bateria/temperatura antes/depois
anotadas à mão). Página ainda **não** construída — só construir se a Rota A
falhar, para não manter duas frentes.

## Protocolo de leitura (qualquer rota)

- 5 min por modelo = aquecimento térmico inicial; se fps cair ao longo das
  amostras de 30 s, repetir com 15 min antes de concluir.
- Consumo = variação de % de bateria no período (não é wattímetro);
  comparar modelos só com mesma duração/brilho/rádios.
- Inferência pura com entrada sintética: câmera, pré/pós-processo e tracking
  entram depois, na rota real — orçamento de 500 ms/quadro é do conjunto.
- INT8 dinâmico pode ser mais lento que FP32 em alguns SoCs (dequantização);
  é exatamente o que a medição decide. Precisão do INT8 × FP32: PENDENTE
  validar no held-out da rota, nunca nas filas de curadoria.
