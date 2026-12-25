# Auditoria de reuso + testes baratos — 2026-12-25

Ordem: 1 e 2 primeiro, 3 e 4 depois, 5–7 registro. Sem fork, sem compra,
sem app de terceiros, sem contato. Held-out e vídeos fora de treino.
Nenhum frame publicado (LGPD); só agregados. Script reprodutível:
`tools/auditoria_reuso_tracker_2026-12-25.py`; números completos em
`docs/auditoria_reuso_tracker_2026-12-25.json`. Parâmetros de todas as
rodadas: modelo v3 diagnóstico (`arvore` índice 14, pesos privados),
conf ≥ 0,10, IoU NMS 0,45, imgsz 640; leitura principal em conf ≥ 0,25.

## 1. ObjectCounter: o que é, versão, uso, forks, licença

- VERIFICADO: `ObjectCounter` é solução oficial da Ultralytics
  (https://docs.ultralytics.com/guides/object-counting, acesso
  2026-12-25; registry local já registrava AGPL-3.0 em 2026-12-19).
  Não é ferramenta do Viet Nguyen.
- Versão: a instalada no venv do projeto (`f1/.venv-sam`) é **8.4.241**,
  não 8.4.250 — anterior ao 8.4.244 citado para a recuperação pós-NMS.
  Para este teste, 8.4.250 foi instalada isolada em `/tmp` (sem tocar o
  venv) e `from ultralytics.solutions import ObjectCounter` importa e
  executa nela (seção 3). Registro "8.4.250" do acervo não correspondia
  ao ambiente; corrigido aqui.
- Uso no nosso código: **nenhum**. `ObjectCounter(` só aparece neste
  teste; o resto é menção em doc/comentário (`pipeline_rota.py`,
  `docs/f0/`). A associação vigente é própria
  (`tools/tracking_fusao_v3.py` e derivados).
- Forks na conta Marcslourenco (API pública GitHub, 2026-12-25): 17
  repos, 4 forks — `jev-trader` (jarrodwatts), `jev-ultrafast`
  (browser-use), `mcp-comexstat` (luizzzvictor), `skills` (typesafe-ai).
  **Nenhum fork de ultralytics nem de vietnh1009.**
- Licença do repo: `LICENSE` declara AGPL-3.0, mas é **resumo com link**,
  não o texto integral; a API do GitHub classifica como
  `NOASSERTION/Other` (não reconhece). Código publicado: 215 arquivos,
  **nenhum peso** (`.pt`/`.onnx`) no repo — pesos seguem privados, o que
  é coerente com v3 diagnóstico/fork PENDENTE, mas significa que o
  "código correspondente completo" de um eventual serviço com modelo
  ainda não está publicado (seção 6).

## 2. Tracker nativo (8.4.250) no mesmo material — previsão NÃO confirmada

O tracker nativo é o padrão da 8.4.250 (`ultralytics-tracker.yaml`,
`tracker_type: ultralytics-tracker`); o código traz recuperação de
propostas suprimidas por vizinho/NMS e atualização de track por
detecção fraca. Mas o padrão nasce com `new_track_thresh=0,55` e
`track_low_thresh=0,10`: neste material a confiança típica do v3 fica
abaixo de 0,55 e quase nenhum track nasce. Testadas três leituras:
predict (NMS padrão), nativo padrão, nativo calibrado declarado
(`tools/ultralytics_tracker_calibrado.yaml`: new_track 0,25, low 0,05,
resto igual) e ByteTrack como referência.

Fotos held-out (22 únicas da via; foto isolada não é sequência — tracker
não confirma track em 1 frame, devolve 0; leitura válida é predict):
predict ≥0,25 = 38 detecções (rodada anterior na 8.4.241: 40 — diferença
de versão, declarada). Grupo de 4: nº 75 foto 1 = 2, foto 2 = 2 (≥0,10: 2
e 3); nº 40 = 1 (≥0,10: 7). Duplicatas conhecidas seguem: palmeira
nº 23 = 2, mamoeiro nº 45 = 2 em ≥0,25.

Luiz Zanola 2 fps, conf ≥0,25 (descida 85 frames / subida 76):

| modo | descida det | descida IDs ≥2 obs | subida det | subida IDs ≥2 obs | máx simult. |
|---|---|---|---|---|---|
| predict | 119 | — | 79 | — | 3 / 3 |
| nativo padrão | 0 | 0 | 3 | 1 | 0 / 1 |
| nativo calibrado | 26 | 3 | 18 | 3 | 2 / 2 |
| ByteTrack | 45 | 7 | 37 | 4 | 2 / 2 |

Janelas de grupo estimadas (HIPÓTESE de posição, fachada não lida):
máximo simultâneo na metade do grupo em ≥0,25 — nº 75 descida: predict
1, calibrado 1, ByteTrack 1; nº 40 descida: predict 2, calibrado 0,
ByteTrack 1; subida nº 75: 1/1/1; nº 40: 1/1/1. **Nenhum modo devolve
mais caixas no grupo que o predict.** A previsão falsificável falhou:
a subcontagem do grupo não era supressão por NMS recuperável pelo
tracker; é recall do detector em copa agrupada, como já concluído.
Tracker, aqui, só filtra: reporta subconjunto confirmado das detecções
(26/119 e 18/79 no calibrado), bem abaixo dos tracks manuais 17/13 —
a 2 fps e com câmera móvel, a associação nativa perde o que a nossa
associação com estação-proxy mantém. IDF1/ID-switch seguem NÃO
computáveis sem identidade ground-truth.

Avenida original 1920×1080 (575 frames, passo 12, até 290,9 s;
resolução de origem declarada; presença ≠ acurácia, sem verdade de
campo): predict ≥0,25 = 1.046 detecções, máx 7 simultâneas (trechos
0–45/45–185/185–290,9: 222/463/361); nativo padrão = 13 detecções,
5 IDs; nativo calibrado = 225 detecções, 32 IDs (26 com ≥2 obs), máx 2
simultâneas. Mesmo padrão: tracker não acrescenta caixa, só confirma
subconjunto. Custo CPU nesta VM: predict 43 s, nativo 59 s, calibrado
49 s para os 575 frames amostrados (decode fora).

Conclusão do item 2: não adotar tracker nativo/ObjectCounter como
contagem neste regime (2 fps, conf baixa, câmera móvel). Se um dia
houver captura a fps alto e modelo com confiança maior, retestar — a
recuperação pós-NMS existe no código, mas não teve o que recuperar aqui.

## 3. ObjectCounter duas linhas — segunda opinião discorda por fraqueza

Linhas verticais esq/dir, classes=[14], conf 0,25, tracker nativo
calibrado (com o padrão, 0 em tudo), varredura x = 0,20/0,80,
0,25/0,75, 0,30/0,70; ByteTrack em 0,25/0,75 como sensibilidade.
Cruzamentos totais: descida 1 / 1 / 1 (ByteTrack 0); subida 2 / 0 / 0
(ByteTrack 0). Referência: tracks manuais descida 17, subida 13;
verdade de campo 27. A divergência não localiza erro nosso: localiza a
fraqueza do rastreio a 2 fps (track morre antes de cruzar a linha).
Ressalvas mantidas: canteiro_central pode não cruzar nenhuma linha;
oclusão no cruzamento perde; troca de ID cruza duas vezes; posição da
linha é parâmetro (perto do centro o lado é ambíguo, perto da borda a
árvore sai antes de cruzar). Não substitui fusão entre passadas.

## 4. Viet Nguyen (vietnh1009): sem código de contador para reusar

API pública GitHub, 2026-12-25: 37 repos públicos, nenhum de object
counting/contador; os de visão são antigos (Detectors, SSD-pytorch,
Yolo-v2-pytorch, MIT). Nenhum repo/gist público do contador localizado
(busca de código exige autenticação: PENDENTE formal, mas a listagem de
repos não mostra candidato). Logo: **nada para fork/reuso com
atribuição**; o pós-processamento descrito no post (suavização, filtro
de FP, remoção de duplicatas) não está publicado por ele que se tenha
localizado. Se for atacar duplicata (palmeira 2, mamoeiro 2–3), é
implementação nossa: supressão por IoU/contenção entre caixas da mesma
classe com limiar declarado, testada contra as fotos conhecidas —
registrado como candidato, não executado nesta ordem.
Limite de transferência mantido: esteira = câmera fixa, objetos
separados, escala constante, luz controlada; rua = câmera móvel,
grupo <1 m, oclusão. Métrica dele não transfere.

## 5. Referência de escala normativa — prior, não escala

Fontes acessadas 2026-12-25. Nenhuma dimensão normativa serve como
escala pontual de homografia: são faixas/mínimos/recomendados; a norma
limita o intervalo, não prova a medida executada.

- Faixa de travessia (MBST Vol. IV, Anexo IV da Res. CONTRAN 973/2022,
  item 5.4; texto lido em espelho não-oficial, anexo oficial em
  gov.br/infraestrutura): FTP-1 zebrada, linha 0,30–0,40 m, espaçamento
  0,30–0,80 m, extensão mínima 3,00 m/recomendada 4,00 m. Assumir linha
  0,35 m erra +16,7%/−12,5% nos extremos; extensão é a pior referência.
  Ressalva: Anexo IV alterado pelas Res. 1.012/1.013/2024 — efeito
  sobre FTP/faixa NÃO verificado; não afirmar valores inalterados.
- Faixa de rolamento (MBST Vol. IV, item 4.2.2): recomendada mínima
  3,00 m adjacente à guia / 2,70 m demais, desejável 3,50 m; condição
  especial admite 2,50–4,00 m. Ponto médio adjacente erra ~±8% no
  intervalo normal, +30%/−18,8% no especial. Melhor prior dos três,
  ainda prior. Faixa de estacionamento não dimensionada aí: PENDENTE.
- Canteiro 0,50×0,50 m (Lei 3.830/2003 Jaú, art. 6º, f): já verificado
  localmente como área mínima 0,25 m²; texto primário online não
  recuperado nesta busca (URL do dispositivo PENDENTE). Sendo mínimo,
  executado pode ser maior; baseline curto amplifica erro de pixel e
  está em plano diferente (calçada × pista). Checagem local, não âncora
  única; homografia exige ≥4 pontos coplanares não colineares.

Uso legítimo: prior com incerteza declarada e plausibilidade. Escala
fina exige medir em campo ao menos uma referência no plano da pista.
Homografia segue PENDENTE sem escala, sem erro inventado. O ~50×50 cm
estimado sem trena nos nº 23/25 é indício, não medida.

## 6. Licença — estado real e o que falta (sem compra/contato)

- Repo declara AGPL-3.0 em `LICENSE` resumido com link; GitHub não
  reconhece (NOASSERTION). Falta: texto integral da AGPL-3.0 no repo
  para reconhecimento e conformidade formal de distribuição.
- Código: 215 arquivos publicados; pesos nenhum. Enquanto pesos v3/F1.2
  forem privados e não houver serviço em rede, não há distribuição a
  licenciar; se um dia houver oferta como serviço (seção 13) ou
  distribuição do modelo treinado a partir de base AGPL, o código
  correspondente completo (incl. pipeline de treino/inferência usado)
  precisa acompanhar sob AGPL — hoje parte vive fora do repo
  (scripts em pastas privadas, datasets privados por LGPD/proveniência).
  Declarar essa fronteira antes de qualquer oferta é o item pendente,
  não uma compra. Enterprise é paga: fora, por R-GOV e custo zero.
- Camadas de dado com licença própria seguem separadas e registradas
  (registry de reuso; ex. MapBiomas tratado como CC-BY-SA por cautela,
  camada derivada separada, com atribuição, sem relicenciar; OSM ODbL;
  IBGE/ANA com fonte+data). Nada disso é coberto pela AGPL do código.
- Decisão do contratante registrada como pendente dele: manter AGPL
  integral (código correspondente público) é o caminho custo zero
  compatível com Ultralytics; alternativa RF-DETR Apache já registrada
  para detector trocável.

## 7. Candidatos registrados, sem executar

- YOLO26 NMS-free: opcional (cabeça one-to-one, `nms=False`); padrão
  one-to-many com NMS é mais preciso (+0,6–0,8 mAP COCO). Alegação
  oficial de CPU −37% é YOLO26n × YOLO11n em servidor 8 núcleos ONNX —
  não é benchmark Redmi; tempo real no aparelho segue PENDENTE de
  medição própria. Licença AGPL/Enterprise: mesmo regime atual.
  Fontes: docs.ultralytics.com/models/yolo26 e /guides/end2end-detection
  (2026-12-25). Candidato a benchmark, não adoção.
- SAM-assisted annotation: SAM 2 (Meta) código/pesos Apache 2.0,
  segmentação promptável, uso declarado em anotação — candidato limpo
  para pré-anotação das classes sem detector (boca_lobo 501, placa
  E1 310, frutíferas, poda), sempre com revisão humana e portões de
  bbox/anti-vazamento. SAM 3 segue adiado (SAM License customizada,
  não Apache). Fontes: ai.meta.com/blog/segment-anything-2,
  github.com/facebookresearch/sam2 e /sam3 (2026-12-25).
- YOLOvX de terceiro: NÃO adotar (nuvem, termos, LGPD). Só confirma
  que captura→sync→anotação→retreino é padrão de mercado.

## Leituras mantidas

FP=0 é silêncio, não precisão. FN por desenho separado de FN por
dado/limiar. Porte sem escala = PENDENTE. Presença ≠ acurácia.
Detecção de material comprimido não vira ocorrência; resolução de
origem declarada (Luiz 1024×576, fotos 1280×960, avenida 1920×1080).
Nada aqui fura a fila: Luiz Zanola com captura corrigida segue o teste
de maior valor.

## Adendo de auditoria GitHub (mesma data)

- Code search autenticado em `user:vietnh1009`: `counting`,
  `ObjectCounter`, `object_count` e `smoothing` = 0 resultados; gists
  públicos = 0. Pós-processamento localizado nos repos dele é só NMS
  (Yolo-v2-pytorch/SSD-pytorch, MIT); `Detectors` mistura submódulo
  YOLOv5 GPL-3.0 dentro de repo MIT — não copiar sem separar.
- `pyproject.toml` já declara extra opcional
  `tracking = ["ultralytics>=8.4.244"]`, embora o venv local esteja em
  8.4.241: ambiente atrás do declarado.
- README remoto ainda descreve "Fase F0, só esqueleto", contradito pela
  tree (app-captura, tools, docs): defasagem documental a corrigir.
- Pendências de licença/atribuição encontradas: 6 JPGs de amostra em
  `docs/f1/` sem proveniência registrada; Sentinel-2/Esri sem licença
  no registry; `datasets_registry.csv` da raiz diverge do de
  `docs/f0/` (D-Fire DbCL×CC0, RDD2022 CC BY×CC BY-SA). Fechar com
  URL+data antes de treinar/redistribuir.
