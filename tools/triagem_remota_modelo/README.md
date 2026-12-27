# Modelo de triagem remota (casca Qwen)

Modelo reutilizável para avaliações e checagens visuais de aglomerados de
detecção: um aglomerado por vez, imagem do recorte com a caixa já marcada,
veredito `sim` / `nao` / `duvida`, campo `O_QUE_E` (o que existe no lugar,
converte falso positivo em exemplo negativo com causa) e `obs`.
Progresso em `localStorage` no aparelho; exportação CSV/JSON local;
nenhum envio externo (só link de mapa sob clique).

Origem: casca gerada pelo Qwen em 27/12/2026 para os 45 aglomerados dos
vídeos de 26/12, com imagens ligadas por aglomerado pelo Muse.
Correções registradas: slot único de imagem por aglomerado (início/meio/fim
colapsavam) e variável `posteN` indefinida que quebrava a renderização.

## Contrato de dados

CSV com colunas: `aglomerado_id, classe, video, segundo_inicio, segundo_fim,
rep_segundo, lado, conf, area_fracao, n_deteccoes, estacao_camera_m,
lat_camera, lon_camera` (+ retorno `veredito_sim_nao_duvida, O_QUE_E, obs`).
Coordenada é a posição da **câmera**, objeto à frente a distância desconhecida.

Imagens em pasta: `<aglomerado_id>_(inicio|meio|fim|unico).png`, recorte com
contexto e caixa marcada. Aglomerado com 3 frames mostra botões
início/meio/fim; padrão abre no meio.

## Uso

```sh
# arquivo único, imagens embutidas WebP q82 máx. 1600 px (declarar recompressão)
python3 gerar_triagem.py --csv retorno.csv --png kit/png \
  --saida triagem.html --modo embutido --prio id-destaque-1,id-destaque-2

# PNG nativo: salvar o HTML ao lado da pasta png/
python3 gerar_triagem.py --csv retorno.csv --png kit/png \
  --saida kit/triagem.html --modo relativo
```

O gerador aborta se imagens e CSV divergirem (sem imagem ou órfã).

## Limites

- Triagem valida **ocorrência**, não conta indivíduo; não substitui
  contagem de held-out, trena/escala nem confirmação de contato copa–fio.
- Política por classe está na casca (poste/árvore caída: imagem decide;
  fumaça transitória: só imagem valida; galhos: nunca confirma contato 2D).
- Chips de `O_QUE_E` e política cobrem `poste_caido`, `fumaca_incendio`,
  `arvore_caida`, `galhos_fios`, `buraco_asfalto`; classe nova exige
  acrescentar chips/política no template.
- Template sem dados nem imagens embutidos; kit gerado é privado (LGPD),
  não publicar sem decisão expressa.
