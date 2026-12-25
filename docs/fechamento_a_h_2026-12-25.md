# Fechamento A–H — auditoria aceita, held-out distinto, kit de campo

Data: 2026-12-25. R-GOV integral; custo zero; held-out e vídeos fora de
treino; nenhum frame/track bruto publicado. Nada aqui fura a fila da Luiz
Zanola com captura corrigida, teste de maior valor.

## A. Reconhecimentos registrados

1. **Tracker/ObjectCounter encerrado neste regime.** A previsão de
   recuperação pós-NMS falhou: grupo nº 75 segue 2, nº 40 segue 1 em
   conf ≥0,25; tracker nativo padrão quase não cria track
   (`new_track_thresh=0,55` acima da confiança típica do v3); calibrado
   confirma subconjunto (26/119 descida, 18/79 subida), abaixo dos tracks
   manuais 17/13. Tracker só confirma, não acrescenta caixa. Gargalo do
   grupo é **recall do detector em copa agrupada**; destrava dado anotado
   de grupo de outras ruas, nunca da Luiz Zanola. Encerrada a fileira de
   ajustes de parâmetro/fps/linha/tolerância para grupo. ObjectCounter em
   duas linhas (1 descida, até 2 subida × 17/13 manuais) não substitui
   fusão: track morre antes de cruzar a 2 fps. Não adotar como contagem
   neste regime (2 fps, conf baixa, câmera móvel).
2. **Versão de ambiente fixada e fronteira declarada.**
   `pyproject.toml` extra `tracking` agora fixa `ultralytics==8.4.250`.
   O venv local `f1/.venv-sam` segue em **8.4.241** até ser recriado;
   nenhuma rodada nova deve usá-lo sem declarar a versão. Rodadas
   passadas mantêm a versão dos seus relatórios: F1.2/item F e vídeo
   Luiz Zanola/avenida em 8.4.241; auditoria de tracker/ObjectCounter em
   8.4.250 isolada. Comparação conhecida com possível efeito de versão:
   fotos held-out 40 detecções (8.4.241) × 38 (8.4.250). Não reprocessar
   tudo; comparações futuras ou usam 8.4.250 ou declaram a fronteira.
3. **Duplicatas são implementação nossa, depois do campo.** Viet sem
   código público de contador (code search autenticado 0, gists 0).
   Palmeira nº 23 = 2 caixas e mamoeiro nº 45 = 2–3 serão tratados por
   supressão IoU/contenção entre caixas da mesma classe, limiar
   declarado, testada contra as fotos conhecidas — candidato barato,
   não executado nesta ordem. Armadilha registrada: `Detectors` do Viet
   mistura submódulo YOLOv5 GPL-3.0 dentro de repo MIT; não copiar sem
   separar licenças.

## B. Held-out em trecho distinto; verificação separada

Decisão incorporada ao
`docs/contrato_segundo_heldout_avenida_2026-12-25.md`: held-out de
contagem em ~200 m definido por esquinas, escolhido antes de olhar
detecção (regime canteiro_central 45–185 s é estratificação legítima; seleção
por detecção enviesa e é circular para taxa). Verificação de candidatos
é registro separado, amostra guiada nas 7 paradas, sem taxa e fora da
calibração da fusão como amostra representativa. Caminhada única
sobreposta (~223–423 m) só como verificação dirigida declarada.
Contagem separada por posição, nunca somar; "0 observadas" ≠
"0 existentes"; vídeo curto do mesmo trecho depois; verdade não
transfere entre ruas.

## C. Protocolo de busca e segurança

Coordenada/estação = câmera, não objeto; distância não recuperável do
CSV. Janela 0–50 m à frente centro→bairro no lado indicado; caixas <1%
(ids 9, 11, 12, 15) com janela estendida para 80 m no kit e declaração
dos metros efetivamente varridos. "Não há" só com janela varrida e
declarada; antes, "não localizado". Lado relativo à subida; descendo
inverte. A pé só paradas 1–3 (0–382 m); resto de carro parando fora da
pista. Fotografar buraco da calçada/canteiro_central; não entrar na pista.

Paradas do kit: 1) ID 1, estação 0 m; 2) IDs 2–7, 223–300 m;
3) ID 8, 382 m; 4) ID 9, 936 m; 5) IDs 10–11, 1.122–1.130 m;
6) ID 12, 1.401 m; 7) IDs 13–15, 2.281–2.346 m. Span 2.346 m,
11 aglomerados, 15 detecções.

## D. Kit de campo entregue (privado)

Gerado por `tools/gerar_kit_campo_avenida.py` a partir do original
1920×1080, nos índices de frame exatos da rodada que produziu o CSV
(1 a cada 12 frames; seek por milissegundo em HEVC cai no frame vizinho
e JPEG muda a confiança — ambos evitados). Caixa recasada por
classe/confiança/área; desfoque automático de pessoas/veículos inteiros
(placas/rostos dentro deles) antes do recorte. Entrega privada ao
coletor em `your_files/brazil-tech/campo_avenida_2026-12-25/`:

- `prancha_recortes_1.png`, `prancha_recortes_2.png` e
  `prancha_recortes_candidatos.pdf` — 15 recortes com contexto dilatado,
  caixa marcada, ID, segundo, lado, confiança e área.
- `folha_campo_preenchivel.html` — uma página para celular: 7 paradas
  com coordenada copiável/link de mapa, janela a varrer e campos
  há / não localizado / não há, metros varridos, o que existe, foto,
  hora; respostas salvas no aparelho e exportáveis em JSON. Inclui os
  campos de medição de escala do item E.
- `mapa_candidatos_track.html` — mapa offline sem mapa-base externo:
  track GPS só da janela útil (291 pontos, 0–290,9 s), 15 pinos por ID,
  norte e barra de 200 m aproximada. Pino = câmera, não objeto.
- `candidatos_track_janela_util.kml` — mesmos pinos + track recortado.
  Track bruto completo não sai do privado.
- `retorno_campo_avenida_2026-12-25.csv` — retorno por ID/parada com
  classificação, metros varridos, o que existe, foto, hora e proposta
  de exemplo negativo.
- `auditoria_recortes.json` — casamento caixa×CSV, desfoques aplicados,
  paradas e contagem do track. Desfoque automático não é garantia:
  conferir a prancha antes de compartilhar com qualquer pessoa.

Leitura visual da prancha não classifica candidato: alguns recortes já
sugerem objeto íntegro/faixa/tampa, mas quem fecha é o campo com janela
declarada. Até lá, proibido publicar "7 postes caídos".

## E. Escala

Pedido incorporado à folha de captura e à folha preenchível: da
calçada, medir com trena uma faixa de pedestre (largura total e
espaçamento de 2–3 listras na borda), largura da faixa
gramada/canteiro_central e das calçadas, com referência e incerteza.
Homografia exige >=4 pontos coplanares no plano da pista e escala real;
norma é prior (linha 0,30–0,40 m; assumir 0,35 erra +16,7%/−12,5%;
efeito das Res. CONTRAN 1.012/1.013/2024 não verificado). Sem medida,
homografia PENDENTE, sem erro inventado. O ~50×50 cm dos nº 23/25 é
indício em plano diferente (calçada × pista).

## F. Licença e documentação

1. `LICENSE`: resumo com link substituído pelo **texto integral da
   AGPL-3.0** (corpo oficial via GitHub Licenses API, `AGPL-3.0`,
   34.523 caracteres), para reconhecimento e conformidade formal.
2. Registries unificados: `datasets_registry.csv` da raiz e
   `docs/f0/datasets_registry.csv` agora são **idênticos** (mesmo
   schema, mesmas linhas, coluna de data de verificação). Divergências
   fechadas com fonte primária em 2026-12-25:
   - D-Fire: **CC0 1.0** no `LICENSE` do repo oficial GAIA. DbCL era
     confusão com outro dataset Kaggle. Ressalva mantida: imagens
     `PublicDataset` seguem os termos dos provedores originais; citar
     o artigo.
   - RDD2022: **CC BY 4.0** no depósito figshare oficial; código
     sekilab é MIT separado. CC BY-SA aparece em redistribuições/cards
     derivados, não no depósito oficial.
   - Sentinel-2: acesso livre/pleno/aberto sob lei da UE, com
     atribuição "Contains modified Copernicus Sentinel data [ano]"
     quando adaptado (legal notice oficial).
   - Esri World Imagery: termos de mapa estático com atribuição
     obrigatória; **não** é licença aberta de redistribuição de
     tiles/dataset; monetização/revenda e outros usos exigem permissão.
   - 6 JPGs de amostra em `docs/f1/`: proveniência **não fechada** —
     registradas no registry como bloqueadas para redistribuição e
     para treino a partir delas, com commit de entrada. Fechar
     projeto+licença ou remover antes de qualquer oferta. Ver
     `docs/f1/PROVENIENCIA_AMOSTRAS.md`.
   `docs/reuso_licenciado_registry.csv` ganhou Sentinel-2, Esri,
   SAM 2 (candidato) e YOLO26 (candidato) com URL+data.
3. README reescrito: não diz mais "Fase F0, só esqueleto"; descreve
   PWA instrumento não validada em campo, tools/docs, diagnóstico,
   ausência de servidor/app-produto, pesos fora do repo e pendências.
4. Fronteira AGPL declarada no README e aqui: código público sob
   AGPL-3.0, nenhum peso publicado, datasets brutos privados. Enquanto
   não houver distribuição de modelo nem serviço em rede, não há oferta
   a licenciar; se houver, código correspondente completo do pipeline
   usado acompanha sob AGPL **antes** da oferta — hoje parte vive fora
   do repo. Manter AGPL integral é o caminho custo zero; RF-DETR
   Apache fica como detector trocável. Enterprise paga fora; nenhuma
   compra nem contato.

## G. Ao receber o resultado de campo

Preencher o CSV de retorno e classificar cada aglomerado como
confirmado / refutado / não localizado (janela declarada), com "o que
existe". Refutado com "o que existe" vira **proposta** de exemplo
negativo para `poste_caido` (classe reprovada 0,548; 2.448 geometrias
únicas em 3.153 = 22% duplicado; 4 full-frame), com revisão humana e
portões de bbox + anti-vazamento. Nada entra em treino sem aprovação;
held-out nunca entra. Tabela esperado×detectado do contrato é
preenchida por posição e por grupo quando o vídeo curto chegar.

## H. Leituras mantidas

`poste_caido` 0,548 e `fumaca_incendio` 0,518 abaixo do portão: não
prometer alerta. "7 postes caídos" proibido até verdade de campo.
`galhos_fios` sob portão de semântica (2D nunca "tocando"). `mato_alto`
candidato fraco/instável (1 original × 8 cópia). Posição por trecho
antes de contagem; servidão com largura PENDENTE = indeterminado.
Presença ≠ acurácia. FN por desenho separado de FN por dado/limiar.
Porte sem escala = PENDENTE. Mata ciliar no ledger de área.
Detecção de comprimido não vira ocorrência; resolução de origem
declarada. Fusão da avenida 110/149/202, largura 92, instável: não
publicada como contagem e não calibrável sem verdade de campo — é o
bloqueio, não defeito do método. YOLO26 NMS-free e SAM 2 seguem
candidatos sem executar; SAM 3 adiado; YOLOvX não adotar.
