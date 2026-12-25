# Brazil Tech Mapeamentos Urbanos e Ambientais

Mapeamento urbano e ambiental por visão computacional: captura de imagens +
GPS em rota, detecção e geolocalização de árvores, frutíferas e problemas
urbanos, deduplicação/fusão entre passadas, mapa, relatórios e alertas.

## Estado atual (2026-12-25)

Não é mais só o esqueleto F0, e também não é produto pronto. O repositório
contém código e documentação de trabalho em validação:

- `taxonomy.yaml` e `src/` — catálogo com IDs estáveis, validação, dedup,
  guardas de produto e regras de posição/ausência.
- `app-captura/` — PWA instrumento de captura vídeo+GPS, com portão de
  pré-partida, WakeLock, fila separada vídeo Wi-Fi × registros e proteção
  contra apagar item sem conferência de tamanho+hash. **Ainda não validada
  no Redmi Note 15**; para terceiros, o plano vigente é dois aparelhos.
- `tools/` — scripts de diagnóstico, fusão, auditoria de caixas/vazamento e
  geração privada de kit de verificação de campo.
- `docs/` — decisões, contratos, auditorias e evidência datada. Número sem
  verdade de campo é candidato/estimativa, nunca ocorrência validada.
- Diagnóstico ao vivo existe como código de teste; servidor/API/banco
  geográfico de produção e app-produto **não** foram construídos.
- Pesos de modelo e dados brutos/held-out ficam fora do repo público.
  Held-out e vídeos de teste nunca entram em treino.

Primeiro aceite real registrado: vídeo da Rua Luiz Zanola contra verdade de
campo 13 ímpar / 14 par / 27 total expôs gabarito fixo nas antigas classes de
porte; porte virou atributo de recorte e `arvore` virou classe única de
detector em diagnóstico. Contagem em grupo segue não validada: o gargalo é
recall do detector em copa agrupada, não tracker/ObjectCounter.

## Regras do projeto

- **R-GOV** ([`docs/governanca_r_gov.md`](docs/governanca_r_gov.md)): nunca
  enviar e-mail nem preparar rascunho; nunca contato com terceiros em nome
  do contratante; nunca pagar, inserir cartão ou aceitar trial com cartão.
  Contato externo humano é ação exclusiva do contratante.
- **Estável × hipótese**
  ([`docs/governanca_estavel_hipoteses.md`](docs/governanca_estavel_hipoteses.md)):
  fato verificado fica no estável; hipótese comercial não é critério de
  aceitação nem ordem de execução.
- Custo zero: sem cartão, assinatura ou API paga.
- LGPD: material bruto privado; desfoque de rostos/placas antes de qualquer
  frame sair do privado; track bruto não é publicado.
- Detecção de material comprimido não vira ocorrência nem positivo de
  treino; toda detecção citada declara a resolução de origem.
- Presença em frame não é acurácia. Posição por trecho vem antes de
  qualquer contagem; denominadores distintos nunca são somados.

## Licença e fronteira

Código sob **AGPL-3.0**; o texto integral está em [`LICENSE`](LICENSE).
Pesos treinados e datasets brutos não estão publicados neste repositório.
Enquanto não houver distribuição de modelo nem serviço em rede, não há
oferta a licenciar; se houver, o código correspondente completo do
pipeline usado precisa acompanhar sob AGPL antes da oferta. Camadas de
dado de terceiros mantêm licenças próprias e ficam separadas: ver
[`datasets_registry.csv`](datasets_registry.csv) (canônico; cópia idêntica
em `docs/f0/`) e
[`docs/reuso_licenciado_registry.csv`](docs/reuso_licenciado_registry.csv).
Enterprise paga está fora. RF-DETR Apache-2.0 segue registrado como
detector trocável, sem `rfdetr[plus]`.

Pendências declaradas de proveniência: 6 JPGs de amostra em `docs/f1/`
sem origem/licença fechadas no registry — bloqueados para redistribuição
e para treino a partir deles até fechar ou remover.

## Desenvolvimento local

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
python3 -m compileall src tests tools
ruff check .
pytest -q
```

Extra de tracking fixa `ultralytics==8.4.250`. Ambiente local antigo em
8.4.241 não deve ser usado para comparação nova sem declarar a versão;
rodadas passadas mantêm a versão registrada nos seus relatórios.
