# Avenida Dudu Ferraz — fusão intra-passada com GPS real + candidatos (25/12/2026)

R-GOV integral; custo zero; held-out e vídeos fora de treino; nenhum frame
neste relatório. **Nenhum número abaixo é contagem da avenida**: posição por
trecho não resolvida e não há verdade de campo nesta via. Intervalos são
tracks estimados do detector, não árvores contadas. Não publicar.

## 1. Fusão com estação em metros reais — método novo, não comparável

Mudança de método declarada: na Luiz Zanola a estação era proxy de tempo
normalizado (sem GPS); aqui a estação é **distância acumulada em metros**
ao longo do track GPS 1 Hz (291 pontos, lacuna máx. 1 s, janela
19:50:10Z–19:55:00,9Z, início com incerteza de ~2 s), interpolada no
instante de cada frame amostrado (~2 fps). Resultado **não** é comparável
ao [19,30] da Luiz Zanola: outro experimento, outra velocidade
(31,2 km/h × ~16 km/h), outra morfologia. Proibido extrapolar razão
detecções/árvore entre as vias; nenhuma regra de três foi usada.

Passada única: fusão aqui é **intra-passada** (associar detecções do v3,
conf ≥0,25, original 1920×1080, em tracks). Correções aplicadas:
porta de estação relativa à escala local (avanço permitido =
max(porta, 2,5× passo mediano do track), teto 25 m); faixa central como
lado **indeterminado** (não descartada; track resolve o lado pelas
detecções laterais, centro puro fica indeterminado); lateral não junta a
track de lado oposto. Não aplicadas, declarado: confirmação de singleton
entre passadas (não há segunda passada) e casamento por contexto do
entorno (o CSV de detecções não guarda recorte/bbox completo — fica para
a descida, com extração própria).

Definições do intervalo: piso = tracks com ≥3 detecções e lado resolvido;
pontual = tracks com ≥2 detecções; teto = todos os tracks + associações
ambíguas (segundo candidato quase empatado). Script:
`tools/fusao_avenida_gps_2026-12-25.py`.

Porta principal 12 m — piso/pontual/teto (largura), por trecho × lado:

| trecho | esquerda | direita | indeterminado |
|---|---|---|---|
| 0–45 s | 19/22/23 (4) | 7/8/9 (2) | 0/6/6 (6) |
| 45–185 s | 33/36/38 (5) | 15/20/26 (11) | 0/7/8 (8) |
| 185–290,9 s | 24/28/33 (9) | 12/14/16 (4) | 0/8/10 (10) |
| total | — | — | **110/149/202 (92)** |

Sensibilidade à porta de estação: pontual 153 (8 m), 149 (12 m),
125 (18 m); piso 112/110/95. **A associação é instável**: apertar ou
afrouxar a porta muda o pontual em ~20%. Largura 92 é dominada pelo piso
estrito e por 33 associações ambíguas. Leitura honesta: com passada
única a 31,2 km/h e amostragem de 2 fps, track intra-passada **não**
fecha contagem nem intervalo estreito. O que destrava é a descida
(segunda passada, fusão entre passadas com estação real) e o segundo
held-out a pé (item 4). Estimativa não validada; posição não resolvida;
nada somado como "árvore de via".

## 2. Candidatos para verificação dirigida — publicação travada

CSV privado do coletor (15 linhas, com coordenada GPS interpolada,
segundo, estação, confiança, área da caixa, lado, trecho, resolução de
origem 1920×1080): `verificacao_campo_avenida_2026-12-25.csv`, fora do
repo público. Conteúdo: 7 detecções `poste_caido`, 3 `galhos_fios`,
5 `buraco_asfalto` de maior confiança. Todos rotulados candidato, nunca
ocorrência. **Proibido publicar "7 postes caídos"** em painel, relatório
ou apresentação até verificação em campo: classe abaixo do portão
(0,548), instável entre resoluções (7 original × 2 cópia), treino com
22% de geometrias duplicadas e 4 full-frame.

Agrupamento espacial (raio 15 m de estação): os 7 `poste_caido` são
**5 aglomerados** (tamanhos 1,2,1,1,2 — pares em frames consecutivos a
35,4/35,9 s e 260,1/260,6 s); estações ≈0, 223, 300, 1.122 e 2.281 m.
Trechos: 4 em 0–45 s, 1 em 45–185 s, 2 em 185–290,9 s. Lados: 6 direita,
1 esquerda (a de estação 0, carro ainda parado nos primeiros ~13 s —
ponto de verificação é o início da rota, precisão menor). Os 3
`galhos_fios` são **1 aglomerado** (37,9–39,0 s, estação ≈248 m, centro,
conf 0,27–0,41): candidato sob portão de semântica, nunca "tocando".
Distância mínima entre aglomerado de poste e o de galhos: ≈20 m de
estação — próximos no mesmo trecho 0–45 s, sem sobreposição exata.

HIPÓTESE a testar em campo, não afirmação: confusão com torre de
transmissão treliçada, luminária com painel solar ou poste em ângulo no
trecho 0–45 s. Contra a hipótese simples "tudo é torre": 6 das 7
detecções estão à **direita** do quadro, e as torres/faixa de servidão
estão à esquerda; só a detecção de estação 0 é esquerda. Agrupamento no
trecho das torres existe (4/7), mas o lado não casa — verificar ponto a
ponto com foto. `poste_caido` 7 e `fumaca_incendio` 0 seguem abaixo do
portão: não prometer alerta.

## 3. Posição por trecho — denominador não resolvido

Marcos visuais (frames privados conferidos, nenhum publicado):

- 0–45 s: esquerda faixa gramada com fileira de palmeiras e torres de
  transmissão ao fundo → **faixa_servidao × faixa_lateral indeterminada**;
  direita calçada de bloquete e fachada comercial, quase sem árvore →
  calcada. Luminária com painel solar visível no início (relevante para
  a hipótese do item 2).
- 45–185 s: esquerda faixa gramada larga contínua com árvores →
  **canteiro_central × faixa_lateral indeterminado**; direita
  calcada/fachadas. Nos frames conferidos só aparece **uma pista**
  (a do carro); a outra pista, se existe, fica atrás da faixa gramada e
  das copas — **pista dupla não confirmada nem negada** pelo quadro.
- 185–290,9 s: esquerda faixa gramada com copas grandes contínuas
  (mangueiras prováveis, espécie não confirmada) → canteiro_central ×
  faixa_lateral indeterminado; direita calcada/paisagismo comercial.

Largura da faixa gramada: **PENDENTE**. Imagem disponível com escala é
10 m/pixel (Sentinel-2/WorldCover) — insuficiente para largura de
poucos metros; medir nela seria inventar precisão. Sem largura, faixas
beirada A/centro/B seguem indeterminadas e
`avaliar_risco_faixa_servidao()` devolve indeterminado (largura oficial
da servidão também PENDENTE). Confirmação vem da observação de campo do
coletor no segundo held-out: pista dupla ou não, largura medida com
trena ou referência declarada, onde fica a outra pista. Só calçada é o
que o IBGE conta por face; servidão, faixa e paisagismo não somam.

## 4. Segundo held-out — contrato pronto

Contrato de entrada e tabela esperado×detectado por posição em
`docs/contrato_segundo_heldout_avenida_2026-12-25.md`. Resumo: trecho
~200 m definido por esquinas, contagem separada por posição
(calcada_lado_A / calcada_lado_B / canteiro_central_ou_faixa / faixa_servidao),
indivíduos por grupo anotados, problemas com foto, os 5 aglomerados de
poste verificados (há/não há, com foto), ausência como "0 observadas".
Nunca somar posições; vídeo do mesmo trecho é insumo de teste, fora de
treino; held-out nunca treina.

## 5. Leituras mantidas

% de quadros com detecção é **presença** (89,6% no original), não
acurácia/recall. `mato_alto` da cópia (8) não confirmado no original
(1) = candidato fraco; compressão fabrica detecção e toda detecção
citada declara resolução de origem. FN por desenho (boca_lobo 501,
placa E1 310, frutíferas, poda/saúde) separado de FN por dado/limiar.
`id_face` PENDENTE (ID ausente na base local); homografia PENDENTE sem
escala. Luiz Zanola segue impossível de sincronizar. LGPD: nenhum frame
fora do privado; CSV de verificação é do coletor, não publicar.
