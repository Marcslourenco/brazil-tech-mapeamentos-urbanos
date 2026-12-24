# Evidência F1.2 (dataset v4) — verificação 21/12/2026

> ERRATA 24/12/2026: a manchete "10 de 13 no portão" e o mAP50 geral
> 0,774 estão VOID — as 5 classes de porte tinham gabarito fixo e
> métrica tautológica. Manchete republicada (5 de 8 classes de
> problema; média 0,665) em
> `docs/fechamento_auditoria_fusao_2026-12-24.md`. A tabela abaixo fica
> como histórico com o método.

VERIFICADO localmente em 21/12/2026 a partir de `resultados_f12.zip` e da
cópia extraída em `f1/resultados_f12/resultados_f12/`, contra o baseline em
`f1/resultados_baseline/resultados_baseline_f1/` (`metricas_por_classe.json`
dos dois pacotes). Treino já executado (2026-12-16, dataset v4, yolo11n 640,
87 épocas — `f1/relatorio_f12.md`); nenhum treino novo nesta verificação.
Pesos NÃO publicados neste repositório; só hashes.

**Geral mAP50: 0,761 → 0,774 (delta exato +0,0136); mAP50-95: 0,492 → 0,496.**

| classe | crítica | baseline mAP50 | F1.2 mAP50 | delta | portão | veredito |
|---|---|---:|---:|---:|---:|---|
| arbusto | não | 0,977 | 1,000 | +0,023 | 0,40 | ATINGIU |
| arvore_pequena | não | 0,988 | 1,000 | +0,012 | 0,40 | ATINGIU |
| arvore_media | não | 0,902 | 0,930 | +0,028 | 0,40 | ATINGIU |
| arvore_grande | não | 0,870 | 0,879 | +0,009 | 0,40 | ATINGIU |
| arvore_muito_grande | não | 0,880 | 0,931 | +0,051 | 0,40 | ATINGIU |
| arvore_caida | sim | 0,400 | 0,412 | +0,012 | 0,60 | ABAIXO DO PORTÃO |
| galhos_fios | não | 0,767 | 0,733 | −0,033 | 0,40 | ATINGIU |
| poste_caido | sim | 0,498 | 0,548 | +0,051 | 0,60 | ABAIXO DO PORTÃO |
| lixo_irregular | sim | 0,809 | 0,815 | +0,006 | 0,60 | ATINGIU |
| mato_alto | não | 0,670 | 0,659 | −0,011 | 0,40 | ATINGIU |
| entulho_construcao | não | 0,698 | 0,742 | +0,044 | 0,40 | ATINGIU |
| buraco_asfalto | sim | 0,879 | 0,896 | +0,017 | 0,60 | ATINGIU |
| fumaca_incendio | sim | 0,549 | 0,518 | −0,031 | 0,60 | ABAIXO DO PORTÃO |
| placa_danificada | não | PENDENTE | PENDENTE | — | 0,40 | fora do treino (305 aposentado, ramo rejeitado) |

Deltas calculados dos valores exatos do JSON antes do arredondamento
(podem diferir 0,001 dos deltas entre valores já arredondados).

Resumo: 10 de 13 classes treinadas no portão. Críticas abaixo do portão
0,60: arvore_caida 0,412; poste_caido 0,548; fumaca_incendio 0,518
(piorou vs baseline 0,549). Métrica de origem ≠ aceitação: held-out real
da rota de Jaú PENDENTE.

## Hashes SHA256 (recalculados 21/12/2026, conferem com `hashes.txt` interno e `manifesto_modelo_f12.json`)

- `best.pt`: `7ec9adfb687735fedae7bbcb3c7d03997b41799bbf741606ac108277b9d52df0`
- `best.onnx`: `b147b8ff5ef78e1dd46fec54139d547eea775800a3d262a88da3ba31941f8e49`
- `best.tflite`: `8f210c70612233e2a1c189e9b548746088470219f4a50c1cee909a6b60479f64`
- `resultados_f12.zip` (cópia principal `f1/`): `aaf4191026c7edbed1ddd463d0181d7cd9f6ac0c86b9c5f85bb77fd4e204743c` (34709303 bytes)
- `resultados_f12.zip` (cópia `f1/backup_resultados/`): `aaf4191026c7edbed1ddd463d0181d7cd9f6ac0c86b9c5f85bb77fd4e204743c` (34709303 bytes) — idêntica à principal

## Pendências declaradas

- Backup no Drive do projeto: PENDENTE humano (Drive desconectado desde
  17/12/2026); não contornado. Cópias locais acima são o registro atual.
- Held-out de Jaú (rota em vídeo): PENDENTE; sem ele não há aceitação.
