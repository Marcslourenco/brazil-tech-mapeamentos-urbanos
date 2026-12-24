# Brazil Tech Mapeamentos Urbanos e Ambientais

Mapeamento urbano e ambiental por visão computacional: captura de imagens + GPS
em rota (carro/caminhão), detecção e geolocalização de árvores, frutíferas e
problemas urbanos, deduplicação entre passadas, mapa interativo, dashboard,
relatórios por rua/bairro e alertas.

**Estado atual: Fase F0 (fundação).** Este repositório contém apenas o esqueleto
mínimo e honesto descrito abaixo. Nada além disso existe ainda — nenhum item
abaixo deve ser lido como funcionalidade pronta.

## O que existe hoje (F0)

- `taxonomy.yaml` — catálogo de classes (detector único `arvore` 106 +
  5 portes 101–105 como atributo de recorte, 18 frutíferas,
  11 problemas urbanos, saúde 401-403 + `canteiro_calcada_vazio` 405
  (estado da cova) + `arvore_removida_sem_replantio` 406 (evento, N=3
  passadas), 5 de drenagem, 6 classes reservadas), com IDs estáveis e
  validação automática.
- `src/brazil_tech_mapeamentos/taxonomy.py` — carrega e valida a taxonomia.
- `src/brazil_tech_mapeamentos/dedup.py` — chave de deduplicação
  geohash + classe + janela temporal, com geohash implementado e testado.
- `tests/` — testes de taxonomia e dedup (pytest).
- CI (GitHub Actions): `compileall` + `ruff` + `pytest` em push/PR.

## O que NÃO existe ainda

- App Android/PWA de captura (imagens + GPS em rota).
- Modelo de detecção/segmentação treinado; nenhum dataset incorporado.
- Mapa interativo, dashboard, relatórios CSV/Excel/PDF.
- Alertas WhatsApp/Telegram; cadastro colaborativo cidadão.
- Piloto em Jaú-SP.

Esses itens entram nas fases seguintes, com portões de evidência (teste real,
log e artefato — placeholder ou simulação não conta como pronto).

## Regras do projeto

- **R-GOV (cláusula permanente, [`docs/governanca_r_gov.md`](docs/governanca_r_gov.md)):**
  nunca enviar e-mail nem preparar rascunho; nunca contato com terceiros em
  nome do contratante; nunca pagar, inserir cartão ou aceitar trial com
  cartão; contato externo humano é ação exclusiva do contratante. Exceção
  delimitada: alertas ao próprio contratante nos canais autorizados.
- **Estável × hipótese ([`docs/governanca_estavel_hipoteses.md`](docs/governanca_estavel_hipoteses.md)):** fato verificado fica no estável; hipótese comercial em `docs/hipoteses/`, não vinculante, fora dos critérios de aceitação, não executar. Foco: o que a rota destrava.
- Custo zero: sem cartão, assinatura ou API paga.
- Licença AGPL-3.0; detector trocável (alternativa RF-DETR, Apache-2.0).
- LGPD: desfoque de rostos e placas, sem áudio, consentimento.
- Alertas críticos sempre com foto + confiança +
  "detecção automática não confirmada".

## Desenvolvimento local

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -e ".[dev]"
python3 -m compileall src tests
ruff check .
pytest -q
```
