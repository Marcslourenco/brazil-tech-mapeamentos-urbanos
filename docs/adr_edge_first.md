# ADR — Arquitetura edge-first em três fases (20/12/2026)

Decisão de Marcos. Sem pesquisa de mercado. Nada simulado como real;
tempo real NÃO afirmado sem medição no aparelho (ver benchmark abaixo).

## Dois relógios, separados
- **Frescor do inventário:** tempo desde a última passada por face/trecho
  (horas a semanas). Sem passada recente = "dado envelhecido", nunca ausência.
- **Latência do alerta:** segundos a minutos entre detecção crítica e
  notificação. Só existe para classes críticas e só nas fases 2–3;
  no piloto (fase 1) alerta sai após a análise pós-rota, sem promessa de minutos.

## Fases
1. **Piloto:** vídeo + .gpx no aparelho → upload por Wi-Fi → análise fora do
   aparelho → vídeo descartado após extração de registros/keyframes.
   Vídeo nunca vai para hospedagem permanente.
2. **Produção:** triagem no aparelho; sobem SÓ registros (posição+classe+
   confiança+timestamp), quadros que mudaram/suspeitos e foto de evento.
   Vídeo bruto fica no aparelho e é podado localmente.
3. **Inferência completa no aparelho:** só se a medição no aparelho-alvo
   provar fps/latência/aquecimento/consumo aceitáveis a 2 fps. Sem esse
   número, fase 3 é HIPÓTESE, não plano prometido.

## Volume e custo residual (estimativa declarada, HIPÓTESE até medir na rota)
Premissas explícitas (módulo `edge_volume.py`, testado):
- Registro de detecção/evento em JSON compacto: ~0,5–2 KB.
- Foto de evento comprimida (recorte, desfoque LGPD): ~100–300 KB.
- Rota de 15 min a 2 fps = 1.800 quadros analisados; registros são por
  objeto/evento deduplicado, não por quadro.
- Exemplo com premissas médias (500 registros de 1 KB + 20 fotos de 200 KB):
  ~4,5 MB por rota na fase 2, contra centenas de MB do vídeo bruto.
- Poda de retenção: foto de evento retida só enquanto o evento estiver
  aberto + janela de auditoria declarada; depois, só o registro.
- **Custo residual honesto: não é zero.** Fase 2 exige plano de dados mínimo
  (ou sincronização só em Wi-Fi, com latência de alerta maior — troca
  declarada). Aparelho, combustível e tempo do operador já existem na rota;
  dados móveis, quando usados, são custo real a orçar, nunca "custo zero".

## Comparação mudou/não-mudou: registros, não pixels
- A comparação entre passadas é sobre REGISTROS (posição ao longo do eixo da
  via + classe + estado), não diff de pixels — iluminação/ângulo/tráfego
  mudam pixel sem mudar o objeto.
- "Sumiu numa passada" ≠ removido/resolvido: exige N passadas com cobertura
  (default 3, mesma regra da drenagem) antes de declarar remoção/resolução.
  Uma ausência é `nao_observado`, com oclusão reduzindo confiança.
  P4: o evento confirmado é `arvore_removida_sem_replantio` (406);
  `canteiro_calcada_vazio` (405) é só o estado da cova sem árvore
  (oportunidade de plantio), sem afirmar remoção.
- Formaliza o desenho já existente (backend/ciclo de vida, fusão B5
  piso/teto): contagem com intervalo, sem fila humana por árvore.

## Alertas no piloto
- Destinatários: o contratante e um contato municipal que valida.
- NÃO enviar direto a bombeiro/SAMU/Defesa Civil sem acordo formal.
- Rótulo obrigatório "detecção automática não confirmada", supressão de
  duplicata (geohash+classe+janela) e log auditável — já implementados.
- Confirmação em campo é da equipe do cliente no fluxo dela; o produto
  prioriza, não certifica.

## Protocolo da rota (simplificado)
- **Primeiro teste:** 15 min, ruas variadas, câmera para frente, 1080p30
  horizontal, sem áudio, loop desligado, .gpx antes/depois, teste de 30 s.
  SEM anotação durante a direção; anotação é pós-hoc na página de revisão.
- **Segundo teste:** ida e volta na mesma avenida (caso do canteiro_central
  à esquerda). Não misturar os dois objetivos no primeiro teste.
- A passada é held-out: nunca entra em treino.

## Repo público × privado
- Público: código, testes, docs, métricas agregadas, hashes.
- Privado (nunca no repo público): vídeos, pesos, dados brutos, banco,
  fotos identificáveis. Pesos só após resolver proveniência/licença.

## Benchmark proxy nesta VM (20/12/2026) — NÃO é o aparelho
Modelo: best.onnx da F1.2 (yolo11n, 13 classes, entrada FIXA 640×640,
10.675.190 bytes, SHA256 b147b8ff…e49), onnxruntime 1.32.0 CPU,
VM AMD EPYC 9D25 compartilhada (4 vCPU visíveis), entrada sintética,
3 warmups + 30 medições por configuração:
- 1 thread: média 77,3 ms/quadro, p50 76,9, p95 79,6 → ~12,9 fps de inferência pura.
- 2 threads: média 61,3 ms, p50 69,1, p95 81,5 (variância de VM compartilhada).
- 4 threads: média 102,9 ms, p95 175,1 (contenção; pior).
- Resolução reduzida (416/320): o export atual é fixo em 640 e REJEITA
  entrada menor — alternativa exige re-export dinâmico ou em 416, ainda
  não medido. Não afirmar ganho sem medir o re-export.
Limites: proxy de servidor x86, sem pré/pós-processamento de câmera, sem
tracking, sem aquecimento nem consumo (não mensuráveis nesta VM).
**Aparelho real (Redmi Note 15 do contratante): PENDENTE.** Antes de
prometer tempo real: medir no aparelho a 2 fps e resolução reduzida —
fps real sustentado, latência por quadro, aquecimento em 15 min e consumo
de bateria. Se não aguentar, testar 2 alternativas antes de declarar
bloqueio: (a) modelo menor/re-export 416 ou 320; (b) só triagem de
mudança no aparelho + análise na camada gratuita (fase 2 sem inferência
completa local).
Script reproduzível: `tools/benchmark_onnx.py` (pesos fora do repo).

## Envio: vídeo x registros (25/12/2026)

Número que decide, medido no original da câmera: vídeo 1080p a
~20,3 Mbps = **152 MB/min**; rota de 15 min = **2,3 GB**; 1 h =
**9,1 GB**. Registros (GPS 1 Hz + detecções + foto de evento)
≈ **5 MB/h**. Diferença ~1.800×.

Decisão: **vídeo só no Wi-Fi**, fica no aparelho até lá; **registros
podem ir por dados móveis a cada 1–2 min**. "Enviar a cada X minutos"
vale para registros, não para vídeo. Separação implementada na fila da
PWA de captura (`fila-video` x `fila-registros`, apagar só após
conferência tamanho+SHA-256). Na PWA, `videoBitsPerSecond` explícito de
16 Mbps ≈ 120 MB/min — a conclusão não muda. Instrumento de captura
funciona sem servidor; endpoint/API/banco geo seguem ausentes e não são
acoplados a ele. Detalhe: `docs/instrumento_captura_pwa_2026-12-25.md`.
