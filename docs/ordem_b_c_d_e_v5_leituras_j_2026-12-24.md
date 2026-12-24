# I/J — Ordem de execução, v5 e leituras mantidas — 24/12/2026

Registro da ordem de Marcos, itens I e J. Este documento registra a
ordem e as leituras; não redefine o escopo de B–E nem afirma execução.

## I — Ordem

1. **B → C → D → E**, nessa sequência.
2. **G (diagnóstico ao vivo) em paralelo** — entregue em
   `docs/diagnostico_ao_vivo_g_2026-12-24.md` + código/testes; não fura
   a fila de B–E nem depende dela.
3. **H (rota Dudu Ferraz) quando gravar** — protocolo e limites em
   `docs/rota_teste_dudu_ferraz_h_2026-12-24.md`; depende de Marcos
   dirigir/gravar, não de código.
4. **v5 só depois** de B–E/G/H assentarem. Nada de v5 antecipado.

### v5 — condições registradas (não executar agora)

- Caixas **full-frame fora ou reanotadas** — full-frame em classe de
  detecção reprova no portão de `auditoria_bbox.py`.
- **Dedup de poste** antes de treinar (duplicata infla classe e vaza
  entre splits se a mesma imagem cair dos dois lados).
- **Proveniência** de cada fonte resolvida e registrada (licença + URL
  + data no registry) antes de entrar; fork sem proveniência não entra.
- **Modelo único, append:** índices existentes congelados; classe nova
  entra no fim. **Slots 0–4 legados** (portes, hoje atributo de recorte)
  ficam **mascarados/sem dado de treino novo** — não reutilizar, não
  reindexar (remover exigiria versão maior declarada).
- **`data.yaml` versionado, código ↔ índice, SHA pareado** aos pesos
  (manifesto): quem lê o peso sabe exatamente qual yaml e qual lista
  índice→código o geraram.
- **Critério de troca:** a v5 só substitui o vigente se, em **1 passada**
  de validação, **não perder problema** que o atual pega **e** melhorar
  sobre o F1.2 **sem voltar a 0 árvore** em rua real. Não cumprir =
  não troca, sem exceção por mAP de origem.

### v3 — estado registrado

- Diagnóstico **privado**: subset de 720/1.676 elegíveis, treino em
  imgsz 416 × teste em 640 — detalhe e manifesto em
  `docs/diagnostico_arvore_2026-12-24.md` e
  `docs/f1/manifesto_arvore_v3.json`.
- **Fork/proveniência PENDENTE**; **pesos não publicados**. Uso privado
  de diagnóstico até proveniência resolvida; nada de redistribuir.

## J — Leituras mantidas (não reinterpretar sem evidência nova)

- **Held-out e vídeo fora de treino.** Luiz Zanola e vídeo de rota são
  validação, nunca dado de treino — com ou sem aprovação posterior de
  curadoria.
- **FP = 0 é silêncio, não precisão.** Classe que nunca dispara não
  tem precisão medida; tem ausência de disparo.
- **FN por desenho ≠ FN por dado/limiar.** Boca de lobo (501), placa
  (310), frutíferas (202/211) e poda/saúde sem classe de detector são
  FN de desenho (o modelo não foi feito para ver); separar sempre de FN
  por dado ruim, limiar ou domínio ao ler qualquer tabela.
- **Porte sem escala = PENDENTE.** Nunca estimar porte por fração do
  quadro; porte é atributo de recorte com referência de escala.
- **Mata ciliar é ledger de área**, não contagem de via: não entra em
  denominador de rua/face nem vira "árvores contadas".
- **Estação sem GPS é proxy por tempo declarado** (tempo × velocidade
  declarada), nunca posição métrica; declarar o proxy onde o número
  aparecer.
- **IDF1 não computável sem GT.** Sem ground truth rotulado de tracks,
  IDF1/HOTA/ID-switch não existem como número — só em sintético
  rotulado ou quando houver GT real.
- **Espaçamento agrupado, nunca média solta.** Distância entre árvores
  se reporta agrupada (por face/trecho/faixa), não como média única que
  esconde agrupamento e vão.
