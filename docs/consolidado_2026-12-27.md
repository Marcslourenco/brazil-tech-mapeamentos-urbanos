# Consolidado 27/12/2026 — verdade de campo, regras do contratante, material 26–27/12, histórico e próximo teste

Ordem de Marcos de 27/12/2026 14:11 BRT, executada no mesmo dia.
Decisão do contratante: captura segue com o **celular já instalado +
GPS logger, em modo avião**. MVP custo zero. Nenhuma compra, nenhum
cartão, nenhuma pesquisa de câmera, nenhuma hospedagem/infra nova —
adiados por decisão expressa, não propor. R-GOV integral; held-out e
vídeos fora de qualquer treino; LGPD antes de qualquer saída do
privado; nada publicado sem decisão expressa.

Classificação: VERIFICADO / INDÍCIO / HIPÓTESE / PENDENTE. Dado ausente
é PENDENTE, nunca estimativa silenciosa.

## A. Verdade de campo — 0/7 postes

- **VERIFICADO (campo, 25/12 tarde):** percurso visual do contratante
  nos 7 pontos da Av. Dudu Ferraz: **zero postes caídos**.
  0/7 → **precisão 0% da classe `poste_caido`** no primeiro teste de
  campo real. Todo alerta da classe teria sido falso.
- Método e limitação declarados: observação direta em percurso; janela
  de 0–50 m **não medida**. Para objeto grande e óbvio a observação do
  contratante prevalece; para objeto pequeno (buraco) a janela segue
  exigida (protocolo em E).
- `galhos_fios` (3) e buracos (5) **não verificados**: seguem
  CANDIDATOS, não refutados.
- "7 postes caídos" **PROIBIDO** em painel, relatório ou apresentação,
  agora com prova de campo.
- Hipótese "torre treliçada" **refutada para 6/7** (torres à esquerda,
  candidatos majoritariamente à direita): registrada como refutada,
  não apagada. O id 1 (estação 0, esquerda, caixa 5,1%) está onde há
  torre — **resíduo fechado em 27/12 14:16 BRT**: foto do contratante
  na parada 1 confirma torre de alta tensão treliçada **em pé**, em
  faixa gramada, com placa amarela. Id 1 é torre de transmissão, não
  poste de distribuição caído: hipótese torre vale para o id 1 e segue
  refutada para 6/7. Foto via WhatsApp, 960×1280, comprimida —
  resolução de origem declarada; não usar como positivo de treino;
  como negativo/confundidor, proveniência e limitação da compressão
  registradas. LGPD: foto privada, não publicar; fachadas visíveis,
  sem rosto/placa de veículo legível aparente — conferir antes de
  qualquer saída.

## B. Regras de domínio do contratante (declaração dele, não norma)

- Rua: postes de **um lado só**. Avenida: podem ter dos **dois**.
  Exceções existem (rotatória e outras condições).
- Dudu Ferraz **tem postes dos dois lados**; canteiro_central ~7 m de
  largura (**ESTIMATIVA VISUAL**, não medida, incerteza declarada); há
  poste **no canteiro_central** onde a rua continua do outro lado, para a
  fiação não vencer vão grande.
- **Paridade não é regra:** há postes no lado ímpar em algumas ruas. O
  prior de plausibilidade só vale onde o lado da fiação for
  **conhecido por via** (OSM ou observação), nunca inferido por
  par/ímpar. É sinal para priorizar revisão humana, **nunca supressão
  automática**.
- Poste em pé **não é mapeado/contado**. Só interessa caído ou com
  inclinação grave.
- Unidade da inclinação **PENDENTE** de confirmação dele: graus fora do
  prumo × porcentagem desvio/altura (20% ≈ 11,3°; 40–45% ≈
  21,8–24,2°). Não escolher por ele.
- `mato_alto`: **limiar de altura não existe no catálogo — PENDENTE**,
  pedir ao contratante e registrar; sem limiar, observação de campo e
  rótulo do modelo não são comparáveis.
- Poste de distribuição ≠ torre de transmissão: infraestruturas e
  riscos distintos (contato copa–condutor × vegetação na faixa pegando
  fogo). Não fundir as classes nem os riscos. Caso concreto fechado:
  id 1 = torre treliçada em pé (foto 27/12 14:16, ver A). Na foto, sob
  a torre há vegetação gramada, sem mato alto aparente no quadro —
  observação visual, não medida; largura oficial da faixa segue
  PENDENTE e risco indeterminado.

## C. Hipótese keystone e correção de protocolo

Correção registrada: a recomendação anterior de inclinar a câmera para
cima para caber a copa está **revogada**. Inclinar faz verticais
convergirem (keystone): poste em pé aparece torto, efeito maior na
borda do quadro; 6 dos 7 candidatos estão à direita e, com postes dos
dois lados confirmados, a distribuição não explica sozinha — a
hipótese voltou a ser viável. Protocolo vigente em
`folha_captura_2026-12-27.md`: **nivelar a lente**; copa truncada é
limitação declarada da passada; lente mais aberta tem trade-off
(distorce mais, piora a homografia) e só com teste declarado.

Consequência: inclinação real **não se mede em quadro único** sem
referência de prumo. A regra >20% / grave 40–45% **não é entregável
automaticamente hoje**. Entregável: candidato para revisão humana, com
a ressalva de perspectiva escrita.

Teste sem campo executado em 27/12: ver seção C-resultado ao fim deste
documento e relatório privado de método.

## D. Taxa × precisão e denominadores

- A ~30 m de espaçamento (estimativa do contratante), 2.519 m dão
  **~84 postes/lado, ~168 nos dois**, mais os do canteiro_central (contagem
  **PENDENTE**). 7 FP ≈ **4% dos postes** — não é todo poste.
- Mas **0/7 = 0% de precisão**: o denominador de alerta é **detecção**,
  não poste no mundo. As duas leituras coexistem e não se confundem.
- Luiz Zanola (186 m), regra de um lado só: **~6 postes** — corrige o
  denominador ~12 assumido antes.
- Se o contratante contar postes por lado nos 2 quarteirões/trecho,
  substituir estimativa por medida (pedido em "preciso de você").

## E. Negativos com causa e protocolo de busca

- O contratante vai fotografar o poste **em pé** nos 7 pontos: são os
  confundidores. Receber como **exemplos negativos** (imagens de fundo,
  sem caixa) e testar se o FP cai — zero anotação. Se não cair,
  considerar classe discriminadora `poste_em_pe` mascarada na
  inferência (mesmo padrão dos slots legados 0–4), com revisão humana
  e portões de bbox/anti-vazamento. **Nada entra em treino sem
  aprovação.** Estado: **PENDENTE do contratante** (fotos), sem cobrança
  além deste relatório.
- Protocolo de busca (verificado no código que gerou o CSV): coordenada
  e estação são a posição da **câmera**, não do objeto; objeto à frente
  a distância desconhecida e não recuperável do CSV. Não ver nada no
  ponto = **NÃO LOCALIZADO**, não "não há". Varrer 0–50 m à frente
  centro→bairro no lado indicado; caixas <1% (ids 9, 11, 12, 15)
  janela maior (80 m no kit), metros varridos declarados. Lado do
  quadro é relativo à subida; descendo inverte. "Não há" só com janela
  varrida e declarada.
- 15 candidatos = 11 aglomerados em 7 paradas, span 2.346 m; a pé
  paradas 1–3 (0–382 m), resto de carro parando fora da pista; buraco
  fotografado da calçada/canteiro_central, nunca entrar na pista.
- Kit de campo **já entregue em 25/12 e verificado em 27/12** (pasta
  privada `campo_avenida_2026-12-25/`): prancha de recortes dos 15
  (contexto dilatado, ID, segundo, lado, confiança, área, desfoque
  automático não garantido), folha preenchível (v1 na pasta; **v3 de
  26/12** com 15 blocos por ID e held-out por posição, copiada para a
  pasta do kit em 27/12), mapa offline com 15 pinos + track da janela
  útil, KML, CSV de retorno. Coordenadas das 7 paradas conferidas em
  26/12 (sinais negativos, ordem centro→bairro) com links de rota
  prontos. Atualizações do consolidado (0/7, nivelar, PARAR×PAUSAR,
  térmico, geotag, escala) estão na folha de captura de 27/12.

## F. Material 26–27/12 no Drive

Ver seção F-resultado ao fim e a correção de premissa de 27/12 17:20
ao fim deste documento, que prevalece. Protocolo fixado na folha de
27/12: GRAVAR inicia, PARAR encerra e fecha o arquivo; PAUSAR mantém o
mesmo arquivo e o nome antigo; conferir na aba "arquivo" log casando
com o início do vídeo antes de sair da rua; sair do logger por
Home/seletor, nunca Voltar.

## G. Captura com o celular — térmico, banda, geotag

- **Térmico:** 1º vídeo de 26/12 falhou em ~251 s; 2º durou ~652 s.
  Limite de hardware (1080p30 + GPS + tela + sol + carga), não defeito
  de software. Mitigações custo zero na folha: modo avião (GPS segue),
  não carregar gravando, suporte na saída do ar-condicionado, sem
  capinha, brilho mínimo, trechos de 3–5 min com pausa, suporte firme
  testado com a mão.
- **Banda:** 1080p30 a 20,3 Mbps = 152 MB/min; 15 min ≈ 2,3 GB; upload
  de 40 min ≈ 7,7 Mbps de subida. Correção: **cabo USB** (~25 MB/s em
  USB 2.0 → ~92 s; a 10 MB/s ~4 min), 25–30× mais rápido, custo zero.
- **ADR registrado:** vídeo bruto **nunca sobe por internet**; vai ao
  computador por cabo, processamento local, só resultado sobe ao Drive;
  registros (GPS + detecções + foto de evento) ~5 MB/h. **Proibido
  comprimir para caber** (compressão inventou detecção: mato_alto 8 na
  cópia × 1 no original).
- **Geotag de foto:** câmera nativa embute GPS no EXIF se localização
  da câmera + permissão ligadas; não vem por padrão. Prova no material:
  EXIF vazio nas 26 fotos do held-out Luiz Zanola × `location` presente
  no contêiner do vídeo original da avenida. Instrução na folha: ligar
  e conferir foto de teste (EXIF GPS+hora) antes do próximo held-out —
  elimina a ancoragem manual por fachada. Em vídeo, ponto único, não
  trilha: **logger segue necessário**.
- Mesmo aparelho = mesmo receptor GNSS; divergência de 24/12 foi
  relógio (~49 min) e cadência, não posição.

## H. Fogo e requisito de histórico

Material e teste da classe: seção H-resultado ao fim. Semântica
registrada: queima de descarte doméstico em terreno vazio limpo, **não**
vegetação em faixa de servidão; risco de propagação baixo por terreno
limpo (declaração do coletor); extintos na volta. `fumaca_incendio`
0,518 abaixo do portão e 0 na avenida: primeiras imagens reais de fogo
do projeto, uso como **teste/validação, nunca treino** (4 fotos não
consertam classe com 4.748 caixas). Tampa circular na pista nos dois
quadros: candidato à distinção `boca_lobo` 501 × `bueiro_tampa` 502,
classes inexistentes no detector — anotação futura.

Requisito de histórico implementado no schema/código com testes
(seção H-schema ao fim): evento resolvido nunca apagado; estado atual
(com idade do dado) × histórico de ocorrências (dia/semana/mês/ano);
agregação classe × período × unidade espacial (face/trecho/setor);
recorrência/hotspot N em T; transitórias confirmam com 1 observação +
revisão humana, persistentes com N passadas; `resolved_by` ∈
{extincao_natural, intervencao, desconhecido}; contagem de focos =
instâncias, não presença; severidade com escala declarada ou PENDENTE.

## I. Escala real

Homografia exige ≥4 pontos coplanares não colineares e escala real;
norma é prior (linha 0,30–0,40 m, vão 0,30–0,80 m; 0,35 erra
+16,7%/−12,5%; Res. CONTRAN 1.012/1.013/2024 efeito não verificado).
Pedido ao coletor na folha de 27/12, da calçada: trena em 2–3 listras
+ vão + nº de listras com foto; largura do canteiro_central/faixa gramada (os
~7 m são prior visual) e das calçadas; torre com foto + vegetação +
largura estimada da faixa (passos, método declarado). Largura oficial
da faixa de servidão segue **PENDENTE**; `avaliar_risco_faixa_servidao()`
continua indeterminado, nunca "risco confirmado". Sem medida, nenhum
erro de homografia é afirmado.

## J. Segundo held-out e ida e volta da avenida

Contrato de 25/12 vale, com acréscimos na folha de 27/12: trecho ~200 m
por esquinas nomeadas, sentido declarado, escolhido antes de olhar
detecção, preferir canteiro_central; sobreposição com aglomerados =
verificação dirigida sem taxa representativa e fora da calibração da
fusão. Contagem primeiro, vídeo depois; posições separadas sem somar;
grupos com indivíduos e separação; foto de grupos/ambíguos e de cada
problema; foto marcada held_out × extra; contar postes por lado.
Ida e volta da avenida inteira com log cobrindo as duas janelas = teste
de fusão entre passadas; reportar piso/pontual/teto por trecho e por
lado, com largura; sem verdade da avenida inteira, contagem é
**estimativa com intervalo, nunca inventário**.

## K. Jardim Santa Rosa — desenho amostral

Coletor declara ~8 ruas (a confirmar). Não existe limite oficial de
bairro: a lista é **definida pelo coletor**, conferida na base, nunca
oficial. Vídeo de todas com logger vale para comparação rua a rua,
morfologias e cobertura; **não valida contagem** sem verdade de campo.
Luiz Zanola já é uma das 8, com 13/14/27. Falta contar **uma** rua de
morfologia diferente (preferir postes no lado ímpar ou sem canteiro_central):
duas verdades em morfologias distintas permitem calibrar e declarar
margem; as demais ficam estimativa com intervalo. Estratificar por
dificuldade (aberto × grupo denso), não aleatório simples.

## L. Estado da fusão e o que não valida

- Avenida: **110/149/202, largura 92** (62% do pontual), instável à
  porta de associação; não publicada como contagem; sem verdade desta
  avenida o intervalo **não é calibrável** — bloqueio declarado, não
  defeito do método.
- Luiz Zanola: **[19,30], pontual 21 × verdade 27, largura 11** (41%);
  não validada. (Intervalo com faixa central recuperada: 20/22/31
  registrado em 24/12; as duas leituras coexistem com método declarado,
  nenhuma é inventário.)
- **Proibido extrapolar** a razão detecções/árvore entre ruas.
- Tracker nativo e ObjectCounter testados: não acrescentam caixa, só
  confirmam subconjunto; previsão de recuperação pós-NMS **falhou**.
  Gargalo do grupo é **recall** em copa agrupada — dado anotado de
  grupo, de outras ruas. Fileira de ajustes de
  parâmetro/fps/linha/tolerância para grupo **encerrada**.
- Câmera não resolve contagem, posição por trecho, largura do intervalo
  nem verdade de campo. **Re-dirigida da Luiz Zanola com captura
  corrigida segue o teste de maior valor**: mesma rua, verdade 27,
  geometria corrigida (agora com lente nivelada), isola a variável de
  captura. Se aproximar de 27, gargalo era captura; se grupo continuar
  4 → 1–2, é recall e o próximo passo é dado de outras ruas.

## M. Pendências grátis que bloqueiam treino ou oferta

Verificado em 27/12 contra o repo local — **M1–M4 já fechados em
25/12**, sem refazer:

1. **LICENSE:** texto integral AGPL-3.0 presente (cabeçalho GNU
   Affero conferido); GitHub reconhece AGPL-3.0 desde 25/12. FECHADO.
2. **Registries:** raiz e `docs/f0/` **idênticos** (diff vazio em
   27/12); D-Fire CC0 1.0, RDD2022 CC BY 4.0, Sentinel-2 e Esri com
   URL+licença registrados. 6 JPGs de `docs/f1/` bloqueados por
   proveniência em `docs/f1/PROVENIENCIA_AMOSTRAS.md` (fechar ou
   remover antes de oferta). FECHADO como registro; proveniência dos
   6 JPGs segue PENDENTE por desenho.
3. **README:** reescrito em 25/12 ("Estado atual (2026-12-25)"), sem
   "Fase F0, só esqueleto". FECHADO.
4. **Ambiente:** extra `tracking` fixado `ultralytics==8.4.250` no
   `pyproject.toml`; venv local 8.4.241 com fronteira declarada em
   25/12 (rodadas antigas mantêm a versão dos relatórios; fotos 40×38
   podem ter efeito de versão; não reprocessar tudo). FECHADO.
5. **poste_caido dedup/full-frame + mAP sem full-frame:** seção
   M5-resultado ao fim.
6. **Duplicatas de árvore:** seção M6-resultado ao fim. A mensagem
   atual lista M como "fechar" e prevalece sobre o "depois do campo"
   de 25/12.

## N. Guardas e leituras que não mudam

- Alertas urgentes abaixo do portão: `arvore_caida` 0,412,
  `poste_caido` 0,548, `fumaca_incendio` 0,518 (regrediu vs baseline
  0,549). **Não prometer alerta** nelas. Precisão de campo de
  `poste_caido` agora é 0/7 (A).
- `galhos_fios` sob portão de semântica (2D nunca gera "tocando");
  `tipo_rede` é metadado e nunca rebaixa severidade — rede aérea
  compartilhada = risco elétrico potencial, não confirmado em campo.
- `mato_alto` candidato fraco/instável, agora também sem limiar de
  altura comparável (B, PENDENTE).
- Posição por trecho antes de qualquer contagem. Presença em frame ≠
  acurácia/recall. FP=0 nas classes-alvo é silêncio, não precisão.
- FN por desenho (boca_lobo 501, placa E1 310, frutíferas 202/211/212,
  poda/saúde) separado de FN por dado/limiar. Porte sem referência de
  escala = PENDENTE, nunca fração do quadro. Mata ciliar no ledger de
  área, denominadores nunca somados à via.
- Detecção de material comprimido não vira ocorrência; resolução de
  origem sempre declarada.
- O produto não emite laudo, não autoriza corte, não recomenda
  supressão. Luiz Zanola (13/14/27) e avenida não transferem verdade.
- LGPD: log bruto privado; derivado só janela da rota; localização do
  vídeo removida de derivados; interior pós-queda descartado;
  placas/rostos com desfoque antes de sair do privado; nenhum frame em
  relatório, só agregados.
- Nada publicado sem decisão expressa de Marcos. Nenhum
  e-mail/mensagem/formulário/pagamento/cartão. Nenhuma compra, pesquisa
  de câmera ou hospedagem nova.

<!-- RESULTADOS DAS FRENTES (preenchido na consolidação) -->

## C-resultado — teste keystone sem campo: NÃO CASA (HIPÓTESE refutada)

Executado em 27/12 com caixas de `auditoria_recortes.json` (sem
re-inferência), vídeo original 1080p privado, Hough próprio
Sobel+(φ,a) validado em sintético (+5,00°→+5,00°), esperado pinhole
φ=−atan(u/(f·cotθ+v)) com varredura pitch 0–15° × VFOV 45–60° (sinal
nunca muda). Nenhum frame publicado. Três evidências:

1. **Objeto errado (VERIFICADO, inspeção privada):** em 5/7 (ids 2, 3,
   7, 13, 14) não há fuste de poste dentro da caixa — há feixe de fios
   descendente em diagonal + árvore/fachada, com o poste próximo fora
   da caixa à direita. Ângulo de poste nesses 5: INCONCLUSIVO por
   ausência de objeto. Id 1 é perna de torre treliçada (φ=−6,75°,
   afunilamento por construção) — coerente com a foto da parada 1.
2. **Sinal oposto (VERIFICADO):** único poste real em caixa, id 10
   (cx=0,674): φ=+7,0/+8,0° nas duas bordas (topo para fora); keystone
   preveria −1,5° (pitch 5°) a −3,0° (pitch 10°), VFOV 50°. Postes de
   referência adjacentes: +5,75° (id 2), +2,0 a +6,5° (id 7), +5,75°
   (id 10), −1,75° (id 13). Roll do frame do id 10 ≈ +6,4° (MAD 0,93°)
   explica a maior parte — quadro inteiro inclinado, não keystone.
3. **Pitch medido contrário (INDÍCIO):** regressão robusta φ×u, 15
   frames, 144 linhas longas: slope +1,32°/1000 px, roll +0,20°, MAD
   2,14° → pitch implícito −1,2 a −1,7° (leve para baixo), não para
   cima. RANSAC de ponto de fuga testado e rejeitado (9/174 inliers).

Todas as caixas truncadas no topo (y1≈0–15 px); ids 2–3 e 13–14 são
pares da mesma cena (7 detecções, 5 cenas). **HIPÓTESE alternativa
sustentada, não provada:** disparo no feixe de fios diagonal
convergindo ao poste fora da caixa + truncamento + proximidade à
direita (explica 6/7 à direita sem keystone); roll transitório no
id 10. Provar exigiria exemplos negativos anotados e/ou reteste com
lente nivelada e roll controlado — decisão de Marcos. O protocolo
nivelar-a-lente segue vigente por decisão dele, agora sem a
justificativa keystone: a causa provável é o feixe de fios, e o
entregável segue candidato para revisão humana com ressalva.

## F-resultado — material 26/12: vídeos íntegros; log atualizado não está no Drive

Baixados privados (tamanhos idênticos aos do Drive): os 2 vídeos, GPX,
KML e o ZIP do incêndio, em pasta privada fora do repo.

- **Log: o arquivo do celular É o do Drive (correção 27/12 17:20).**
  O coletor leu no aparelho 940 pontos / 3:39:17 / 5,52 km / 3
  anotações — exatamente o arquivo do Drive, tudo em 24/12
  (16:23:48Z–20:03:05Z), 3 waypoints fora das janelas de 26/12; KML =
  mesmo log. Não é versão parcial: é o mesmo arquivo; "(3)" é
  duplicata de nome, não versão nova. **Não pedir reenvio.** Nas duas
  janelas de 26/12: 0 pontos, cobertura 0% — sincronia impossível com
  esse log, sem offset. Ação pendente do coletor: abrir a aba
  "arquivo" do logger e reportar se existe qualquer entrada com data
  26/12 ou posterior, ou outro trajeto além do 1; se não houver,
  declarar que a gravação de 26/12 não ocorreu ou não foi salva e os
  dois vídeos ficam sem sincronia, sem estimativa nem alinhamento por
  deslocamento.
- **Vídeos (VERIFICADO, ffprobe):** ambos HEVC 1920×1080, moov
  presente no fim, soma de boxes exata, **sem truncamento** apesar do
  escurecimento/desligamento relatados — o aparelho fechou a gravação.
  1º: 251,618 s, 639.905.047 bytes, fps médio 23,77 (2 gaps >0,1 s),
  SHA-256 `f3c5d9cb…c0671`. 2º: 652,145 s, 1.652.571.064 bytes, fps
  médio 22,17 (184 gaps >0,1 s, máximo 0,375 s — INDÍCIO de estresse
  térmico), SHA-256 `f7a47b14…fd00`. 251,6+652,1 = 903,8 s ≈ 15:04,
  coerente com o relato. `creation_time` é fechamento (18:23:37Z /
  20:06:21Z), 4,4 s e 2,9 s após início-do-nome+duração: hora interna
  confiável como âncora de fim nos dois; janelas declaradas
  consistentes. Location embutida presente nos dois (não transcrita;
  nenhum derivado gerado).

## H-resultado — incêndio: teste F1.2, 3 de 4 fotos detectam, 1 FN real

4 fotos 1280×960 origem WhatsApp (resolução de origem declarada), EXIF
ausente (sem hora/GPS). F1.2 `best.pt` (SHA confere), imgsz 640, conf
0,10, como **teste, nunca treino**: **3 de 4 fotos com
`fumaca_incendio` ≥0,25** (0,370; 0,604/0,374; 0,278); **foto (2) FN
real** — chama/fumaça visíveis, zero detecção nem a 0,10; nenhuma
outra classe ≥0,10; foco ao fundo perdido em (2)/(3). Semântica:
queima de descarte, fora do domínio típico da classe; coerente com
mAP50 0,518 abaixo do portão — **não prometer alerta**. Tampa circular
visível nas 4 fotos: candidato 501 × 502 registrado, FN por desenho,
desambiguação PENDENTE (campo/escala).

## H-schema — histórico implementado com testes

Módulo novo `src/brazil_tech_mapeamentos/historico_ocorrencias.py`
(schema/backend existentes intactos; ponte `ocorrencia_de_registro()`),
doc em `docs/historico_ocorrencias_2026-12-27.md`. Ocorrência imutável,
funções puras, nenhuma remove ocorrência; resolvida sai do estado atual
(com idade do dado) e permanece em agregação/recorrência; agregação
classe × dia/semana ISO/mês/ano × face/trecho/setor com ocorrências e
instâncias separados (2 focos = 2), balde PENDENTE sem unidade;
hotspot ≥N em T dias (defaults N=3/T=30 **HIPÓTESE/config**);
transitórias = {`fumaca_incendio`} confirma com 1 observação + revisão,
fora da lista = persistente por padrão declarado (N=3 passadas, config);
`resolved_by` obrigatório ao resolver, default declarado `desconhecido`,
inválido rejeitado; severidade ordinal baixa<media<alta<critica como
estrutura config, **`LIMIARES_SEVERIDADE = None`** — nenhum limiar
inventado, PENDENTE de Marcos; instante exige fuso explícito.
Testes: 9 novos; conjunto histórico+schema+backend+ausência 25 passed;
ruff limpo nos arquivos novos.

## M5-resultado — dedup/full-frame e AP sem full-frame

- Manifesto de dedup **completo (VERIFICADO)**: 1.040 linhas, todas
  train, 396 keepers; nada apagado — remoção efetiva só no dataset v5,
  com aprovação (nível 1 direto, nível 2 após revisão visual).
- Registro de full-frame por arquivo faltava → criado
  `docs/full_frame_manifesto_2026-12-27.csv` (1.051 caixas, critério
  w≥0,999 e h≥0,999, leitura integral dos labels). Os 4 FF de
  `poste_caido` são todos train, 2 fontes × (original+augflip); 3 já
  removíveis no dedup, mas **o keeper do cluster 50 é o próprio
  arquivo full-frame** — dedup sozinho não elimina o FF; remoção/
  reanotação explícita registrada para o v5.
- Entulho/lixo sem FF já fechado em 24/12 e conferido contra labels
  (entulho val 248 GT/16 FF; lixo 517/4; controle reproduziu o
  publicado ao dígito): entulho **0,721** (portão 0,40), lixo **0,812**
  (portão crítico 0,60) — seguem no portão; **"5 de 8" segue**, média
  0,662 (recalculada 0,6625). Segue **parcialmente inflado** (INDÍCIO):
  treino contaminado (FF no train: entulho 62, lixo 6, caída 17,
  poste 4) e caixas área>0,8 restantes no val sem FF (entulho
  74/232 = 31,9%; lixo 64/513 = 12,5%).
- `arvore_caida`/`poste_caido`: val com **0 FF** (265 e 831 GT) → AP
  sem FF idêntico por construção: **0,412 e 0,548**, abaixo do portão
  0,60. FF dessas classes é só de treino.

## M6-resultado — supressão de duplicatas implementada e testada

`src/brazil_tech_mapeamentos/supressao_duplicatas.py` (implementação
própria; pipeline de contagem/fusão intacto): mesma classe, mantém
maior confiança, suprime se contenção (interseção/área da menor)
≥ **0,80** ou IoU ≥ **0,50**, parametrizáveis, suprimidas registradas
com motivo/medidas. Limiar 0,80 justificado nas detecções v3 salvas:
duplicatas contenção 0,930–1,000; vizinhas de grupo ≤0,632 (nº 75) e
≤0,202 (nº 40); calibração em mais ruas PENDENTE. Fotos conhecidas
(held-out só como teste): mamoeiro nº 45 **3→2** (≥0,25) e 4→2
(≥0,10); palmeira nº 23 **2→2** em ≥0,25 — caixas disjuntas, geometria
não suprime, limite declarado (5→4 em ≥0,10); grupos nº 75 e nº 40
**não colapsam**. Testes: 7 sintéticos + 3 das fotos, todos passando;
ruff limpo. Fechamento em `docs/m5_m6_fechamento_2026-12-27.md`.

## Correção de premissa e fechamentos — 27/12/2026 17:20 BRT

Ordem de Marcos de 27/12 17:20. Esta seção prevalece sobre leituras
anteriores dos vídeos de 26/12 neste documento.

### 1. Vídeos de 26/12: vias distintas, cobertura parcial

- **Declaração do contratante:** o 2º vídeo (652,145 s) é a volta do
  clube por caminho **diferente** da ida. São vias distintas: **não há
  fusão entre passadas nestes dois vídeos — impossível por desenho**,
  não apenas "não executado". Não tratá-los como par ida-e-volta.
- O aparelho desligou em ~10 min e alguns segundos no 2º vídeo:
  cobertura **parcial** — o conteúdo termina onde a gravação parou,
  não onde o trajeto terminou.
- **Integridade ≠ completude:** integridade do arquivo VERIFICADA
  (moov presente, soma de boxes exata, sem truncamento);
  completude do trajeto parcial, por relato. Não afirmar cobertura do
  trajeto inteiro.
- O que foi feito até 27/12 14:11: verificação de integridade e
  metadados e tentativa de sincronia. O modelo **não** havia sido
  rodado neles; a rodada é o item 3 desta ordem (resultado abaixo).
- Entregaram: 1080p real confirmado; moov presente sem truncamento
  apesar do desligamento; `creation_time` confiável como âncora de
  fim; gaps de frame como estresse térmico medido (184 no 2º × 2 no
  1º); `location` embutida presente.
- Não entregaram: detecção, contagem, posição por quadro, atribuição
  de face; e fusão, impossível entre estes dois.

### 2. Log: mesmo arquivo, sem reenvio

Registrado em F-resultado (corrigido): celular = Drive, 940 pontos /
3:39:17 / 5,52 km / 3 anotações, tudo 24/12, 0 pontos nas janelas de
26/12; "(3)" é duplicata de nome. Não pedir reenvio do mesmo arquivo.
Pendente do coletor: abrir a aba "arquivo" do logger e reportar se
existe qualquer entrada 26/12 ou posterior, ou outro trajeto além do
1. Se não houver: gravação de 26/12 não ocorreu ou não foi salva;
vídeos sem sincronia, sem offset, sem estimativa, sem alinhamento por
deslocamento. Folha reforçada: PARAR no fim de cada saída (PAUSAR
mantém arquivo e nome antigos) + conferir na aba "arquivo" que o
horário do log casa com o início do vídeo antes de sair da rua.

Recheque exaustivo do Drive conectado, 27/12 17:34 BRT, após o
contratante afirmar que o log "estava no drive conforme informado
anteriormente": buscas por nome contendo `20261224`, `132348`,
`.gpx`, `.kml`, `(3)`, `20261226`, `20261227`; por mimeType GPX; por
criados/modificados após 26/12; e lixeira com nome contendo `2026`.
Resultado: existe **um único GPX e um único KML** nesta conta — o par
`20261224-132348` (134.173 / 39.934 bytes, modificado 25/12 11:09
BRT), sem `(3)`; criados após 26/12 só os dois vídeos e o ZIP do
incêndio; lixeira sem log. Não se afirma erro do contratante: pode
ser outra conta ou pasta não conectada aqui (só uma conta Google fica
conectada ao Drive). Pedido exato: o nome da pasta/conta onde ele viu
o arquivo, ou a conferência da aba "arquivo" do logger. Sem reenvio
do mesmo arquivo.

### 5. Fotos, keystone refutada e escala

- Id 1 = torre de transmissão treliçada em pé: candidato fechado.
- Parada 2 = poste de distribuição em pé com luminária, no
  canteiro_central/faixa gramada: confundidor/exemplo negativo, com
  aprovação pendente. Correspondência fina foto×id da parada 2 segue
  PENDENTE da declaração do coletor; não atribuir a id específico.
- A faixa de pedestre em primeiro plano dessa foto é a referência de
  escala: pedido de trena da calçada mantido, sem entrar na pista
  (largura de 2–3 listras + vão + nº total de listras, foto pegando
  várias).
- Keystone **refutada** no teste sem campo: a hipótese era do agente;
  causa provável é feixe de fios em diagonal convergindo a poste fora
  da caixa + truncamento no topo + roll transitório (pitch medido
  levemente para baixo, não para cima). Nivelar a lente segue vigente
  por geometria geral e homografia, não pela justificativa keystone.
  Os negativos que interessam agora são **fios em diagonal perto de
  poste**, não só poste em pé.

### 6. Contagem — estado sem rodeio

Causas que não eram do detector já eliminadas: gabarito fixo dos
portes, tracker nativo, ObjectCounter, tolerância de fusão,
duplicatas. O que sobrou é **recall em copa agrupada** (nº 75: 4→2;
nº 40: 4→1). Não há mais parâmetro a ajustar — fileira encerrada por
evidência. O que resolve: (a) re-dirigida da Luiz Zanola com captura
corrigida (lente nivelada, 1080p conferido, GPS antes/depois), que
decide captura × recall e depende do coletor; (b) se for recall,
dado anotado de grupo de outras ruas — nunca da Luiz Zanola — com
revisão humana e portões. Rodar os vídeos de 26/12 não substitui
nenhum dos dois.

### 3. Modelo rodado nos dois vídeos — resultado

Motivo registrado: sem GPS/verdade vale para não validar contagem,
não para não medir falso positivo. v3 `arvore` (índice 14, SHA
`780893c1…2e94`) + F1.2 (0–12, SHA `7ec9adfb…9d52df0`), frames a
2 fps (ida 503, volta 1.304), imgsz 640, conf ≥0,10 coletado,
≥0,25 reportado, ultralytics 8.4.241. Origem 1920×1080. Sem GPS:
segundo do vídeo, lado do quadro — não coordenada nem lado da via.
Presença em frame ≠ contagem de objetos; nada vira ocorrência;
triagem por recorte é evidência de segunda ordem.

Detecções ≥0,25 (≥0,10 entre parênteses), presença ≥0,25:

- Ida: `poste_caido` 36 (63), 35 frames, 6,96%, conf máx 0,698;
  `fumaca_incendio` 6 (15), 1,19%; `buraco_asfalto` 11 (47);
  `galhos_fios` 0 (3); `arvore` v3 739 (1.783), 80,7% dos frames.
- Volta: `poste_caido` 138 (249), 116 frames, 8,90%, conf máx 0,768;
  `fumaca_incendio` 9 (13), 0,69%; `arvore_caida` 3 (15), 0,23%;
  `buraco_asfalto` 12 (58); `galhos_fios` 0 (11); `arvore` v3 2.535
  (5.802), 91,7% dos frames.

Aglomerados das classes reprovadas (mesmo vídeo+classe, gap ≤3 s,
representante = maior conf), 45 no total, representantes analisados
visualmente nos recortes privados:

- `poste_caido`: 37 aglomerados (14 ida + 23 volta). **33/37 com
  fuste de poste em pé dentro da caixa** — poste em pé detectado como
  caído. 4/37 sem fuste: treliça de torre, parede/cerca com torre ao
  fundo, fachada/portão, marquise/tubo horizontal (conf 0,718).
  **0/37 feixe de fios diagonal convergindo a poste fora da caixa: o
  padrão da avenida (5/7) não se repetiu; aqui domina o inverso.**
  9/37 com topo truncado. Nenhum poste caído real visível nos 37
  representantes. Aglomerados grandes (n=59, 24, 15) são o mesmo
  poste em pé em trecho lento: detecção não é contagem de postes.
  Precisão com n maior: 0/37 aglomerados confirmados no
  representante — leitura de triagem, mais fraca que campo; ambíguos
  exigiriam campo. Negativos com causa em volume: poste em pé com
  fiação, torre, fachada — candidatos a negativo, só com aprovação,
  revisão e portões.
- `fumaca_incendio`: 7 aglomerados, 7/7 sem fumaça visível (reflexo
  no para-brisa; placa amarela de sinalização).
- `arvore_caida`: 1 aglomerado, sem árvore caída (palmeiras/arbustos
  em pé).

Prancha privada de triagem (45 representantes, contexto dilatado,
desfoque automático conferido em parte das páginas — não é garantia;
conferir antes de qualquer compartilhamento):
`your_files/brazil-tech/triagem_videos_2026-12-26/`. CSVs e resumo em
pasta privada `material_2026-12-26_27/inferencia_2026-12-27/`.

### 4. Térmico — distribuição dos gaps e duração útil

Correção: fps nominal **24**, não 30 (delta esperado 0,0417 s; gap
>0,1 s = ≥2 frames ausentes; frame único perdido, delta 0,083 s,
fica abaixo do limiar e é a maior parte da perda).

- Volta (652,1 s): 184 gaps >0,1 s, máx 0,375 s aos 181,0 s;
  por terço **128/55/1**; 183/184 antes de 360 s; pior janela
  60–120 s a 18,43 fps; de 360 s ao fim, 23,72–23,97 fps por 60 s —
  o fim do vídeo longo é o trecho mais limpo dele. ~1.189 frames
  ausentes vs 24 fps.
- Ida (251,6 s): 2 gaps, só nos últimos ~9 s (1º aos 245,6 s);
  23,83–24,00 fps até 240 s; janela final a 20,81 fps.

**Duração útil segura NÃO fixada (INDICATIVO, n=2):** os dados
contradizem degradação progressiva dentro da gravação — no longo os
gaps concentram no início e somem no fim; estado/condições no início
pesaram mais que duração acumulada. Trechos de 3–5 min seguem na
folha como precaução, nem validados nem refutados; cortar curto não
garante trecho limpo. Qualidade se mede no arquivo pós-captura
(fps/gaps por trecho, marcar trechos degradados). Para fixar número:
repetições mesma rota/horário, início frio × quente declarado,
temperatura/bateria registradas — PENDENTE.

Detecções × gaps (janelas de 60 s, ≥0,25): na volta, janelas
degradadas (≥5 gaps, 6 janelas) têm `poste_caido` 0,033/frame e
`arvore` 1,94/frame; janelas limpas (0 gaps, 4) têm 0,129/frame e
1,83/frame. FP de poste maior no trecho limpo — explicado pelo
aglomerado do mesmo poste em pé em trecho lento (540–652 s), não
pela ausência de gaps. Confounds declarados: vias diferentes, sol,
velocidade, trânsito, cena. INDICATIVO apenas; sem verdade de campo
e sem GPS, nada vira contagem nem ocorrência.

## CORREÇÃO 27/12/2026 18:40 BRT — o contratante estava certo sobre o log

As seções F-resultado e "2. Log: mesmo arquivo, sem reenvio" acima estão
**erradas** e ficam registradas como histórico do erro, não apagadas.
Marcos enviou `20261224-132348__3.gpx/.kml`: é **versão estendida** do log.
A cópia no Drive era antiga (940 pts, só 24/12); "(3)" não era duplicata
de nome. A afirmação "sincronia impossível" cai.

Auditoria VERIFICADA do arquivo recebido (log bruto privado, trajeto
pessoal 24–26/12; derivado só das janelas dos vídeos):

- GPX 295.040 bytes, SHA-256 `88355a0b…3972`; KML 85.726 bytes,
  SHA-256 `1a7857b7…7449`. Mesmo log: KML tem 2.082 coordenadas =
  2.078 pontos de trilha + 4 waypoints; coordenadas coincidem.
- 2.078 trkpt, 1 segmento, 2026-12-24T16:23:48Z a 2026-12-26T20:06:42Z.
  Por dia (UTC e BRT): 24/12 = 940 pts; 26/12 = 1.138 pts. Cadência 1 Hz
  (2.066 intervalos de 1 s, 5 de 2 s); pausas longas entre saídas, maior
  24/12 20:03:05Z → 26/12 18:17:16Z (PAUSAR entre dias, mesmo arquivo).
- Waypoints: Inicio 24/12 19:35:58Z, Retorno 19:36:35Z, Fim 19:36:51Z e
  a 4ª anotação **Inicio 26/12 18:16:54Z (15:16:54 BRT)**, 2 min 27 s
  antes do início do vídeo de ida — âncora de saída, fora das duas
  janelas de vídeo. Waypoint não é início de gravação.

Sincronia dos vídeos de 26/12 (janelas por nome do arquivo + duração;
`creation_time` = fechamento, âncora de fim; nenhum offset aplicado):

- **Ida** 18:19:21–18:23:32,6Z (251,6 s): 252 pts, 1,00 Hz, maior lacuna
  1 s, distância 2.027 m, velocidade média 29,0 km/h (mediana inst. 30,3).
  GPS cobre a janela inteira, com ponto 1 s antes e 1 s depois.
- **Volta** 19:55:26–20:06:18,1Z (652,1 s, cobertura parcial do trajeto):
  650 pts, 1,00 Hz, maior lacuna 2 s, distância 4.884 m, média 27,0 km/h
  (mediana inst. 29,7). Idem, ponto 1 s antes e depois; log segue até
  20:06:42Z, 24 s após o fim do vídeo.
- Previsão anterior ("2º com GPS, 1º sem") **refutada**: os dois têm GPS
  contínuo. Relógios concordam dentro de ~1 s nas bordas das janelas;
  nenhum deslocamento medido nem aplicado.

Leitura por posição (sem reinferir; CSVs de inferência reaproveitados):
os 45 aglomerados das classes reprovadas ganharam estação (m desde o
início da janela) e coordenada da **câmera** no segundo representativo,
interpolada do track 1 Hz, em arquivo privado
`triagem_videos_2026-12-26/candidatos_com_posicao_2026-12-27.csv`
(poste_caido 37, fumaca_incendio 7, arvore_caida 1). Objeto estava à
frente a distância desconhecida; triagem segue evidência de segunda
ordem, nada vira ocorrência nem treino.

Lição registrada: PARAR continua regra — PAUSAR gerou arquivo multi-dia
difícil de achar e cópia antiga no Drive com o mesmo nome-base. Após
upload, conferir **tamanho e data** do arquivo no Drive, não só o nome.

## Correção aceita, erro do contratante e fechamentos — 27/12/2026 18:57 BRT

Ordem de Marcos de 27/12 18:57. Prevalece sobre leituras anteriores.

### 1. As duas correções, com histórico datado

- Arquivo enviado: 2.078 pontos (940 de 24/12 + 1.138 de 26/12); cópia
  no Drive antiga (940, só 24/12). "Mesmo arquivo" e "sincronia
  impossível" estavam errados — os dois vídeos têm GPS contínuo: ida
  252 pontos, lacuna máx 1 s, 2.027 m; volta 650 pontos, lacuna máx
  2 s, 4.884 m; relógios concordam em ~1 s, sem offset.
- **Erro do contratante, declarado por ele:** usou a leitura do celular
  (940 pontos / 3:39:17 / 5,52 km / 3 anotações) como estado atual do
  arquivo e concluiu por aritmética que 26/12 não fora gravado. A
  leitura era anterior à saída de 26/12; a aritmética valia para o
  arquivo errado. Registrado sem apagar a correção do agente.
- **Lição fixada na folha:** conferir o CONTEÚDO do arquivo (nº de
  pontos, data do último ponto, tamanho), não a tela de resumo do app
  nem o nome no Drive. Após upload, conferir tamanho E DATA. PARAR ×
  PAUSAR segue regra.
- Divergência menor **confirmada (VERIFICADO, leitura do GPX em
  27/12):** 1.139 timestamps em 26/12 = 1.138 trackpoints + 1 waypoint
  (a 4ª anotação "Inicio", 18:16:54Z). Aritmética geral confere:
  940+1.138=2.078; 252+650=902 pontos nas janelas dos vídeos, 236
  pontos de 26/12 fora delas.

### 2. O que a sincronia destrava — executado sem reinferir

Posição por quadro por interpolação entre pontos de 1 s, sem atravessar
lacuna maior que a máxima declarada de cada janela (ida 1 s, volta
2 s). Atribuição por proximidade ao segmento de face da base local
2022 (`3525300_faces_de_logradouros_2022.json`, 13.550 feições; a base
local só tem `CD_SETOR` — **`id_face` segue PENDENTE**, reporta-se
segmento/feição, não ID oficial). Mesmo método da avenida (mediana
3,1 m, 51 segmentos lá).

- **Ida** (252 pts, 2.027 m): distância ao segmento de face mediana
  **2,65 m**, p90 4,36 m, máxima 6,36 m, **100% até 15 m**, **38
  feições de face distintas** tocadas.
- **Volta** (650 pts, 4.884 m, cobertura parcial): mediana **1,92 m**,
  p90 5,99 m, máxima 8,92 m, **100% até 15 m**, **128 feições de face
  distintas** tocadas.
- Cobertura mensurável: 38 + 128 feições tocadas nos dois trechos
  dirigidos — primeiro avanço fora da avenida; trecho dirigido, **não**
  cobertura geral da cidade (9.084 faces oficiais; denominadores
  distintos, não somar sem `id_face`).
- Detecções v3 `arvore` ≥0,25 já existentes, com estação em metros
  (não proxy de tempo), por trecho de 500 m e lado do quadro
  (detecção ≠ árvore única; centro = lado indeterminado):
  ida 739 (1 sem posição na borda da janela): 0–500 m 166
  (esq 78/centro 57/dir 31); 500–1.000 m 148 (62/31/55);
  1.000–1.500 m 139 (62/20/57); 1.500–2.000 m 277 (78/118/81);
  2.000 m+ 8. Volta 2.535 (4 sem posição na borda): por 500 m
  394/229/299/136/201/250/187/270/259/306 detecções, lados
  esq 832/centro 1.025/dir 674 no total.
- Limite que não muda: posição não cria verdade. Sem verdade de campo
  destas vias, contagem segue **NÃO validada**; presença 80,7% ida /
  91,7% volta é presença, não acurácia nem recall. Homografia segue
  PENDENTE sem escala no plano da pista; pedido de trena da calçada
  continua. Fusão ida×volta segue **impossível por desenho** (vias
  distintas); só ida-e-volta da mesma via testa fusão.

### 3. Quarta anotação, contenção de partida, fps

"Inicio" 26/12 15:16:54 BRT, 2 min 27 s antes do vídeo de ida: GPS já
estabilizado → ida com 2 gaps >0,1 s. Volta retomada após pausa, sem
espera conhecida → 184 gaps, concentrados no 1º terço (128/55/1), fim
limpo. **INDÍCIO** a favor de contenção de partida (fix + encoder
iniciando juntos), não comparação controlada (vias, duração e
temperatura diferentes). As outras 3 anotações são de 24/12, fora das
janelas: não são âncoras destes vídeos. Folha atualizada: esperar o
fix estabilizar antes de iniciar o vídeo, não apenas ligar o GPS
antes; se os gaps caírem na próxima saída, hipótese confirmada.
Hipótese de degradação térmica progressiva **refutada** (gaps no
início). Fato de aparelho: fps nominal **24**, não 30 — folha corrigida
para conferir o fps real entregue; a 24 fps e ~16 km/h o intervalo é
~0,18 m, folgado para separar 1 m: o gargalo é a amostragem a 2 fps,
não a captura. Duração útil segura **não fixada** (n=2, morte em
251 s × sobrevivência em 652 s): 3–5 min como precaução, testar com
as mitigações na próxima saída.

### 4. poste_caido — dois modos de falha

Avenida 24/12: 5/7 sem fuste (feixe de fios diagonal a poste fora da
caixa), 1/7 poste real. Vídeos 26/12: **33/37 poste em pé dentro da
caixa** chamado de caído, 4/37 sem fuste, 0/37 feixe de fios. A
hipótese do feixe explica a avenida e **não generaliza**: modo local,
não causa estrutural. O modo dominante é discriminação de classe
errada — coerente com mAP 0,548 + 22% de geometrias duplicadas + 4
full-frame. Consequências: (a) negativos que importam são **postes em
pé em volume**, não só os 7 pontos; (b) **nivelar a lente não conserta
isso** — com o poste dentro da caixa, nivelar não muda a decisão da
classe; não vender nivelamento como correção do FP (nivelar segue por
geometria geral/homografia); (c) classe discriminadora `poste_em_pe`
mascarada na inferência ganha prioridade sobre imagens de fundo;
testar fundo primeiro (grátis), depois discriminadora, sempre com
revisão humana e portões de bbox/anti-vazamento. **Precisão
consolidada: 0/44** (7 avenida + 37 destes), nenhum confirmado.
Método: observação direta em percurso do coletor, janela não medida —
o mesmo aceito no 0/7 para objeto grande e óbvio; triagem por recorte
complementar, segunda ordem. "Poste caído" segue proibido como
ocorrência/alerta.

### 5. fumaca_incendio — erra nos dois sentidos

7/7 FP nos vídeos com confundidores nomeados: reflexo no para-brisa e
placa amarela de sinalização. Somado às 4 fotos de fogo real (3
detectadas ≥0,25, 1 FN real), a classe precisa de **negativos de placa
amarela e reflexo**, não de mais fogo — plano de dado registrado, com
revisão humana e portões. Não prometer alerta. Tampa circular nas 4
fotos segue candidata à distinção 501 × 502.

### 6. Triagem dirigida — duas paradas

Dados conferidos contra `candidatos_com_posicao_2026-12-27.csv` em
27/12: conferem com a ordem. Cartão privado entregue ao contratante
(`triagem_dirigida_2026-12-27.md`, pasta privada da triagem).

- (a) `volta-arvore_caida-01`: 224–225 s, 3 detecções em ~1 s, conf
  0,6616, caixa 14,14%, esquerda, estação 1.484,2 m, câmera
  -22.298718,-48.568664, texto "Parque do Rio Jaú" no recorte. A
  ~27 km/h, ~1 s ≈ 7,5 m: objeto pontual e próximo. O coletor afirmou
  sobre poste, não sobre árvore. Caixa grande + confiança alta +
  parque arborizado = maior chance de real entre os 45; classe crítica
  reprovada (0,412). Se real, primeiro positivo de campo da classe;
  se não, negativo com causa.
- (b) `volta-poste_caido-22`: 593–621 s, 59 detecções em 28 s, conf
  0,7683, centro, estação 4.618,5 m, câmera -22.282712,-48.549235. A
  ~27 km/h, 28 s ≈ 210 m: não é um poste, é trecho com postes em
  série. Verificar o trecho, não um ponto; esperado "vários em pé,
  nenhum caído".
- Protocolo: coordenada é da câmera, objeto à frente a distância
  desconhecida; varrer a janela à frente no sentido do vídeo, no lado
  indicado, declarando metros varridos; "não há" só com janela
  varrida. Registrar há / não há / não localizado, com foto e hora.

### 7. Mantido

Vias distintas, fusão impossível por desenho nestes vídeos; cobertura
parcial; integridade ≠ completude; desfoque automático não é garantia;
FN por desenho separado de FN por dado/limiar; porte sem escala =
PENDENTE; mata ciliar no ledger de área, denominadores nunca somados
à via; detecção de comprimido nunca é ocorrência nem positivo de
treino, resolução de origem sempre declarada; verdade de uma rua não
transfere para outra. **Re-dirigida da Luiz Zanola com captura
corrigida (lente nivelada, 1080p conferido, GPS antes/depois com fix
estabilizado) segue o teste de maior valor**, não substituída por nada
disto.

### 8. Mudança de fluxo 27/12 18:59 — triagem remota primeiro

Substitui o pedido de ida às 2 paradas do item 6: triagem remota
primeiro, campo só onde a imagem não decide. Kit privado entregue:
45 aglomerados, 73 PNGs de recorte em resolução nativa do frame 1080p
com caixa marcada e contexto ~2,5x (n>=3: início/meio/fim; n<3: frame
único, contexto mais largo), CSV de retorno pré-preenchido com
veredito sim/nao/duvida, O_QUE_E e obs vazios, ZIP privado local
(Drive privado ou cabo; não publicar; recortes sem desfoque nesta
geração, conferir antes de compartilhar — dado do contratante).
Prancha PDF segue índice, PNG é evidência. As 2 paradas viram destaques
de triagem remota no kit, não pedido de campo agora.

Política por classe: `poste_caido`/`arvore_caida` a imagem decide o
binário, campo só na dúvida; `buraco_asfalto` refuta o óbvio, raso pode
exigir campo; `galhos_fios` refuta ou fica indeterminada, nunca
confirma contato em 2D; `fumaca_incendio` transitória, triagem remota
é a única validação possível (persistente pode ir a campo);
`mato_alto` presença sim, altura não sem limiar/escala. Volume:
agrupar por cena/aglomerado, priorizar classes reprovadas, amostrar as
demais declarando critério — neste kit foram só as reprovadas (45).

Protocolo ao receber o retorno: registrar veredito por aglomerado sem
fundir métodos; precisão 0/44 decomposta por linha (7 campo direto
avenida + 37 triagem por recorte dos vídeos, segunda ordem) e
recalculada por classe com o método de cada linha declarado; dúvida
vira lista curta de campo com coordenada da câmera e protocolo de
busca; negativos com causa só entram em treino com aprovação, revisão
humana e portões. Não substitui contagem held-out, trena/escala nem
contato copa-fio indeterminado; Luiz Zanola segue maior valor.
