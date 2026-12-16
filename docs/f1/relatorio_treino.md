# Relatorio de treino — baseline F1 Brazil Tech

Fonte: `metricas_por_classe.json` do pacote de resultados do notebook `treino_baseline.ipynb`. Validacao sobre os datasets de origem; portao oficial exige tambem held-out real de ruas de Jau (captura de rota).

**Geral:** mAP50 = 0.761 | mAP50-95 = 0.492

| classe | critica | mAP50 | mAP50-95 | portao | veredito |
|---|---|---|---|---|---|
| arbusto | nao | 0.977 | 0.580 | 0.40 | ATINGIU |
| arvore_pequena | nao | 0.988 | 0.669 | 0.40 | ATINGIU |
| arvore_media | nao | 0.902 | 0.563 | 0.40 | ATINGIU |
| arvore_grande | nao | 0.870 | 0.760 | 0.40 | ATINGIU |
| arvore_muito_grande | nao | 0.880 | 0.766 | 0.40 | ATINGIU |
| arvore_caida | sim | 0.400 | 0.179 | 0.60 | ABAIXO DO PORTAO |
| galhos_fios | nao | 0.767 | 0.341 | 0.40 | ATINGIU |
| poste_caido | sim | 0.498 | 0.254 | 0.60 | ABAIXO DO PORTAO |
| lixo_irregular | sim | 0.809 | 0.498 | 0.60 | ATINGIU |
| placa_danificada | nao | PENDENTE | PENDENTE | 0.40 | PENDENTE (sem metrica no pacote) |
| mato_alto | nao | 0.670 | 0.313 | 0.40 | ATINGIU |
| entulho_construcao | nao | 0.698 | 0.522 | 0.40 | ATINGIU |
| buraco_asfalto | sim | 0.879 | 0.650 | 0.60 | ATINGIU |
| fumaca_incendio | sim | 0.549 | 0.295 | 0.60 | ABAIXO DO PORTAO |

**Resumo:** 10 classes atingiram o portao, 3 abaixo, 1 pendentes.

Epocas registradas em results.csv: 94; mAP50 final do treino: 0.75655.

Matriz de confusao: presente no pacote (`confusion_matrix.png`).

## Hashes (SHA256) dos artefatos no pacote

- `best.pt`: `8d769d8fba1c42a0dcb2226fa63a4d757b2d4250f9e34b137b08906d51fda658`
- `best.onnx`: `05f78c04d482c62185300c1d093a7f008a3e75f7cc6a421cec2322c7e89acadf`

Ressalvas do baseline: portes com 60 imagens/classe; `poste_caido` de dataset de poste em geral; `placa_danificada` com caixas de imagem inteira. Meta gradual por classe, sem promessa de acuracia sem evidencia em held-out real.
