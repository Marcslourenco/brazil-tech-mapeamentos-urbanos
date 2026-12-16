# Relatório F1.2 — refinamento das classes críticas (2026-12-16)

Treino: dataset v4 (treino 12.817 imagens; validação 2.184 inalterada da v3.1),
yolo11n 640, mesma seed/hiperparâmetros do baseline, 87 épocas registradas.
Fonte: `metricas_por_classe.json` do pacote `resultados_f12.zip`
(avaliação via `treino/avaliar_resultados.py`).

**Geral: mAP50 0,761 → 0,774 (+0,013); mAP50-95 0,492 → 0,496.**

| classe | crítica | baseline | F1.2 | delta | portão | veredito |
|---|---|---:|---:|---:|---:|---|
| arbusto | não | 0,977 | 1,000 | +0,023 | 0,40 | ATINGIU |
| arvore_pequena | não | 0,988 | 1,000 | +0,012 | 0,40 | ATINGIU |
| arvore_media | não | 0,902 | 0,930 | +0,028 | 0,40 | ATINGIU |
| arvore_grande | não | 0,870 | 0,879 | +0,009 | 0,40 | ATINGIU |
| arvore_muito_grande | não | 0,880 | 0,931 | +0,051 | 0,40 | ATINGIU |
| arvore_caida | sim | 0,400 | 0,412 | +0,012 | 0,60 | ABAIXO DO PORTÃO |
| galhos_fios | não | 0,767 | 0,733 | −0,034 | 0,40 | ATINGIU |
| poste_caido | sim | 0,498 | 0,548 | +0,050 | 0,60 | ABAIXO DO PORTÃO |
| lixo_irregular | sim | 0,809 | 0,815 | +0,006 | 0,60 | ATINGIU |
| placa_danificada | não | PENDENTE | PENDENTE | — | 0,40 | PENDENTE (fora do treino; re-anotação SAM aguardando revisão) |
| mato_alto | não | 0,670 | 0,659 | −0,011 | 0,40 | ATINGIU |
| entulho_construcao | não | 0,698 | 0,742 | +0,044 | 0,60* | ATINGIU |
| buraco_asfalto | sim | 0,879 | 0,896 | +0,017 | 0,60 | ATINGIU |
| fumaca_incendio | sim | 0,549 | 0,518 | −0,031 | 0,60 | ABAIXO DO PORTÃO |

*entulho não é crítica; portão 0,40 — atingiu nos dois critérios.

**Resumo: 10 de 13 classes treinadas no portão; críticas abaixo: arvore_caida
(0,412), poste_caido (0,548), fumaca_incendio (0,518).**

Matriz de confusão: `confusion_matrix.svg` e `confusion_matrix_normalized.svg`
no pacote (evidência em docs/f1/). Amostras anotadas: `val_batch0-2_pred.jpg`
e 50 amostras de arvore_caida em `amostras/` (3 na evidência pública).

## Hashes SHA256 (conferidos contra hashes.txt interno)

- `best.pt`: `7ec9adfb687735fedae7bbcb3c7d03997b41799bbf741606ac108277b9d52df0`
- `best.onnx`: `b147b8ff5ef78e1dd46fec54139d547eea775800a3d262a88da3ba31941f8e49`
- `best.tflite`: `8f210c70612233e2a1c189e9b548746088470219f4a50c1cee909a6b60479f64`

Pesos e dataset não publicados; pacote privado no Drive do projeto.

## Ressalvas

- **Métricas de origem ≠ aceitação.** Validação é sobre os datasets de origem;
  o portão real é o held-out de Jaú (rota em vídeo), **PENDENTE**.
- **poste_caido:** só +214 instâncias novas reais (broken-pole/ghost04 eram em
  grande parte o mesmo acervo local); ganho de +0,050 sem promessa de portão.
  Positivos da rota são o caminho.
- **fumaca_incendio piorou** (−0,031) apesar de 3,0x instâncias. HIPÓTESE:
  deslocamento de domínio (D-Fire/externos com ângulos e rotulagem distintos da
  validação de origem) diluiu o sinal; não comprovado. Próximo passo sugerido:
  análise de erros na matriz e re-balanceamento, sem dado novo até o held-out.
- **arvore_caida** quase não moveu (+0,012) com 3,0x instâncias: HIPÓTESE de
  heterogeneidade de ângulo/rotulagem entre fontes; revisão de amostras e
  positivos de rua da rota pendentes.
- Classes já no portão não receberam dado novo, por desenho da F1.2; variações
  nelas são efeito colateral do retreino.
