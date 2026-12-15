# Treino baseline F1 — passo a passo (Colab gratuito, alternativa Kaggle)

Objetivo: treinar o primeiro modelo do Brazil Tech (13 classes: 5 portes +
8 problemas urbanos (placa_danificada excluída do baseline, ver ADR-002)) no dataset unificado privado da F1 — 10.057 imagens
(7.873 treino / 2.184 validação), 12.428 instâncias.
Custo zero: só camada gratuita. Nada é publicado; o dataset continua privado.

## Antes de começar (uma vez)

1. ~~Compactar o dataset~~ **Feito em 2026-12-14:** `dataset_unificado_v3.1.zip`
   (730 MB, sem vazamento train/val: 328+51+17 imagens de validação removidas), com `data.yaml`, `images/` e `labels/`
   e **sem** `fissuras_seg/` (223 MB, segmentação, treino à parte).
   Conferido dentro do ZIP: 7.873 imagens de treino, 2.184 de validação,
   labels correspondentes, integridade OK.
   SHA256: `71b505ed6bef86f6d54002ccd9c5dacfb946a98df2a7cb27922d61c15648cdad`
2. Subir esse ZIP para o Google Drive da conta do projeto
   (braziltech.mapeamentos@gmail.com), na raiz do "Meu Drive".
   Alternativa Kaggle: criar um Dataset **privado** com o mesmo ZIP
   (kaggle.com → Datasets → New Dataset → marcar Private).

## Rodar no Colab

1. Abrir colab.research.google.com com a conta do projeto.
2. **Arquivo → Fazer upload de notebook** e enviar `treino_baseline.ipynb`.
3. **Ambiente de execução → Alterar o tipo de ambiente de execução → GPU
   T4** (gratuita) e salvar.
4. **Ambiente de execução → Executar tudo.** O notebook pede autorização
   para acessar o Drive (Passo 3, Opção A): autorize com a conta do projeto.
   Se o ZIP estiver no Kaggle, pule a célula da Opção A e use a Opção B.
5. Acompanhar de tempos em tempos. Não feche a aba por muitas horas sem
   interagir: o Colab gratuito desconecta sessões ociosas.
6. No fim, o navegador baixa `resultados_baseline_f1.zip` (pesos `best.pt`,
   exports ONNX/TFLite, métricas por classe, matriz de confusão, amostras
   anotadas e `hashes.txt`). Entregue esse ZIP para a análise local.

## Tempo estimado (honesto)

- Instalação + extração do dataset: 5–15 minutos.
- Treino: cada época ≈ 2–4 minutos em T4 com 7.873 imagens a 640 px.
  Até 100 épocas = **3–7 horas**, podendo parar antes (early stopping de
  20 épocas sem melhora). É estimativa, não promessa: depende da GPU
  entregue e do lote automático.
- Validação + amostras + exports: 10–30 minutos.

## Limites do free tier e riscos

- **Colab gratuito:** sessão máxima em torno de 12 horas, com desconexão
  por ociosidade e sem garantia de GPU T4 (pode vir GPU menor ou nenhuma
  em horário de pico; há cota de uso de GPU que pode bloquear por horas).
  Se a sessão cair, o notebook tem célula para **retomar do checkpoint**
  (`last.pt`) e célula de backup para o Drive — use o backup.
- **Kaggle gratuito:** 30 horas de GPU por semana, sessão de até 12 horas,
  GPU T4 x2 ou P100. Para este treino, o Kaggle tende a ser mais estável
  que o Colab. O mesmo notebook roda lá (Passo 3, Opção B; resultados na
  aba Output).
- Se nenhum dos dois entregar GPU: não pague nada — reporte; as
  alternativas são aguardar a cota renovar ou reduzir épocas/imagens do
  baseline, decisão do contratante.

## O que o resultado prova (e o que não prova)

O notebook mede mAP50 por classe na validação dos datasets de origem e
compara aos portões do projeto (≥ 0,60 nas críticas — arvore_caida,
poste_caido, fumaca_incendio, buraco_asfalto, lixo_irregular — e ≥ 0,40
nas demais). Ressalvas registradas: portes têm só 60 imagens/classe;
`poste_caido` vem de dataset de poste em geral (semântica de poste
caído a validar); `placa_danificada` foi excluída do baseline (caixas
full-frame) e aguarda re-anotação SAM; vazamento por recorte forte foi
medido em amostra de 300 pares (máximo 0,809, nenhum ≥ 0,85) — limite
declarado, não prova total. O portão oficial exige ainda held-out real de
ruas de Jaú, da captura de rota. Este é o baseline: ponto de partida
medido, não aceitação final.

## Depois do download

Rodar localmente (sem GPU):

```bash
python3 avaliar_resultados.py resultados_baseline_f1.zip
```

Gera `relatorio_treino.md` com cada classe contra o seu portão. Classe
sem métrica no pacote aparece como PENDENTE — nenhum número é inventado.
