# Inventário do repositório original — mapeamento-urbano-ia (ZIP da branch main)

Auditoria F0 (itens 1.1–1.3 da MISSAO.md) executada em 14/12/2026 sobre
`mapeamento-urbano-ia-main.zip` (2.667 bytes), baixado pelo contratante via
GitHub Code → Download ZIP. Método: listagem e leitura de texto apenas;
nenhum código do ZIP foi executado.

## O que há dentro

O ZIP contém **2 arquivos** (datas internas: 22/08/2025):

| Arquivo | Tamanho | Status | Decisão | Evidência |
|---|---|---|---|---|
| `README.md` | 284 bytes, 2 linhas | PLACEHOLDER (descrição aspiracional) | Descartar como código; serve só como registro de intenção | "# mapeamento-urbano-ia / Plataforma de Mapeamento Urbano com IA - Sistema inteligente para análise e monitoramento urbano utilizando visão computacional, processamento geoespacial e modelos YOLO treinados. Inclui APIs Flask, dashboards interativos e integração com Ultralytics HUB." — nenhuma das APIs, dashboards ou modelos citados existe no ZIP |
| `.gitignore` | 4.688 bytes, 207 linhas | REAL (mas genérico) | Adaptar se útil; o esqueleto novo já tem o próprio | Template padrão Python do GitHub (__pycache__, build/, .venv, Ruff, Cursor, Marimo); nenhum padrão específico do projeto |

Não há código-fonte, notebooks, datasets, pesos de modelo, testes, nem
qualquer diretório além da raiz.

## Defeitos históricos conhecidos — verificação

| Defeito | Resultado neste ZIP |
|---|---|
| Tokens "extquoteright" / aspas e f-strings corrompidas | AUSENTE — não há código Python no ZIP |
| Erro "Câmera cam001 não encontrada" em event_manager.py | AUSENTE — event_manager.py não existe no ZIP |
| Classificações aleatórias/simuladas em tree_classification | AUSENTE — tree_classification não existe no ZIP |
| Dados dummy apresentados como reais | AUSENTE no ZIP; o README descreve capacidades inexistentes no conteúdo, padrão compatível com o histórico de placeholder vendido como pronto |
| Chave Ultralytics antiga (ea56…12ab) | AUSENTE — busca por ea56/api_key/ultralytics só retornou a menção textual "Ultralytics HUB" no README; nenhuma credencial para purgar |

## Interpretação

HIPÓTESE (a confirmar): o código histórico do projeto nunca foi commitado
neste repositório, ou vive em outra branch, em outro repositório, ou só
localmente nos Downloads do contratante. A branch main, como baixada, é um
repositório vazio com README aspiracional — consistente com a falha
histórica nº 1 da MISSAO.md (placeholder contado como pronto).

## Decisão de reuso

Nada deste ZIP é reutilizável para o MVP além do registro de intenção.
Isso não bloqueia a missão: a F0 já produziu taxonomy.yaml, ADR-001 e
esqueleto com CI verde a partir da MISSAO.md, e a F1 prevê reconstruir
datasets e treinar do zero no Colab/Kaggle gratuitos se a recuperação
Ultralytics falhar.

## Pedido exato (se o contratante quiser fechar a auditoria histórica)

Um dos dois, nominalmente:
1. ZIP de outra branch do mapeamento-urbano-ia, se existir branch com código; ou
2. o ZIP/pasta local onde viveram event_manager.py e tree_classification.
Sem isso, a auditoria 1.1–1.3 fica concluída sobre o que existe: main vazia.
