# G — Modo diagnóstico ao vivo (tethered) — 24/12/2026

Ordem de Marcos, item G. Código nosso, custo zero, sem app de terceiro,
sem contato externo, LGPD. Implementado sobre o PWA e os módulos
existentes, sem reescrever o que funcionava.

## Distinção que governa o item

- **Diagnóstico (este item):** celular captura, backend **local**
  (notebook no hotspot do celular ou USB tethering) detecta e devolve
  caixas ao HUD. Latência alvo **1–3 s** — não é tempo real estrito.
  Serve para ver, na rua, o que o detector enxerga e o que ele omite.
- **Produção edge:** inferência no aparelho. Depende do benchmark do
  Redmi Note 15 (**PENDENTE**, não medido). Nada deste item promete
  desempenho no aparelho, fps ou latência de produção.

## G1 — Transporte e degradação declarada

- Escolha: **HTTP simples** (`POST /frame`, JSON com JPEG base64) com a
  stdlib do Python — sem dependência pesada, testável com `urllib`.
  WebSocket não traz ganho a 1 frame/2 s.
- PWA envia 1 frame a cada 2 s (reduzido a no máx. 1280 px de largura
  **só para diagnóstico**; a gravação original não é tocada), timeout
  2,5 s. Backend responde caixas + contadores + sinais + eventos.
- **Rede caiu → degradação declarada, nunca falha silenciosa:** vídeo e
  GPS seguem gravando local; o frame entra na fila `fila-frames`
  (IndexedDB do aparelho); o estado fica visível na UI ("REDE CAIU —
  gravando local; N frame(s) na fila…"). Ao parar, o botão *Processar
  fila de frames* envia os pendentes ao backend local; se ele continuar
  inacessível, a fila é mantida e o estado diz isso.
- Backend: `src/brazil_tech_mapeamentos/servidor_diagnostico.py`.
  Frame processado em memória e descartado; a fila de revisão (JSONL)
  guarda só metadados. **Sem autenticação e sem TLS: só rede local do
  operador, nunca expor à internet.**
- Detector plugável (`diagnostico_ao_vivo.Detector`): adaptador
  Ultralytics com import tardio e pesos locais privados, ou detector
  fake **sintético e rotulado** (`fake-sintetico (NAO e deteccao real)`
  em toda saída e no HUD) só para provar transporte/HUD. Sem pesos e
  sem a flag explícita do fake, o servidor **não sobe** — fake nunca é
  fallback silencioso. Detector real exige ultralytics/torch no
  notebook: **não verificado neste ambiente** (sem torch aqui).

```bash
pip install -e ".[diagnostico]"   # numpy + pillow, custo zero
PYTHONPATH=src python3 -m brazil_tech_mapeamentos.servidor_diagnostico \
  --host 0.0.0.0 --pesos /caminho/privado/best.pt
# teste de transporte/HUD sem modelo (rotulado):
PYTHONPATH=src python3 -m brazil_tech_mapeamentos.servidor_diagnostico \
  --host 0.0.0.0 --detector-fake-sintetico
```

No PWA, campo *URL do backend local* = `http://IP_DO_NOTEBOOK:8765/frame`
(IP do hotspot ou da interface USB), marcar *Ligar diagnóstico* e iniciar
a rota. `GET /saude` confirma backend e detector em uso.

## G2 — HUD

Sobre o vídeo, sempre visíveis:

- caixas + classe + confiança (%);
- contador de árvores por lado (esquerda/direita do quadro);
- **resolução REAL da trilha** (não a pedida), com aviso destacado se
  abaixo de 1920×1080 — lição do vídeo 1024×576 de 24/12;
- **estado do GPS**: `gravando` / `parado` / `sem fix`, com pontos e
  precisão quando há fix;
- estado do diagnóstico (conectado + detector + latência medida, ou
  rede caída + tamanho da fila local).

## G3 — Sinalizador de possível omissão (3 camadas)

Rótulo exato obrigatório em código, HUD e fila:
**"possível omissão — massa vegetal sem marcação"**, sempre com área
relativa e posição. Proibido "árvore perdida" como fato: massa vegetal
sem caixa pode ser arbusto, grama, mata de fundo ou árvore. O sinal vai
para a **fila de revisão** (JSONL local, append-only), nunca como
instrução ao motorista. Bip é opcional, do passageiro, via flag
(desligado por padrão nos dois lados: UI e backend).

1. **Verde ExG/HSV** (`sinais_verde`, implementado de verdade em
   numpy): ExG = 2G−R−B + matiz verde + saturação, restrito à faixa de
   calçada declarada por quem chama; componente conexo com área ≥
   limiar (padrão 2% do quadro) e cobertura por caixa de árvore ≤ 50%
   sinaliza. Área estimada por amostragem com passo declarado.
2. **Proxy MobileSAM grande/vertical** (`sinais_proxy_segmentacao`):
   interface/gancho + regra de decisão (área, altura, verticalidade,
   IoU com caixa) testada com máscaras sintéticas rotuladas. Os pesos
   `f1/mobile_sam.pt` existem fora do repo, mas **não há torch neste
   ambiente** (VERIFICADO 24/12): o gancho declara indisponibilidade e
   nunca finge saída. Camada só roda onde houver torch + integração.
3. **Segundo modelo em desacordo** (`sinais_segundo_modelo`): caixa de
   árvore do secundário (conf. baixa 0,10–0,25, ou de aceite) sem caixa
   primária sobreposta (IoU) sinaliza. Regra testada com detecções
   sintéticas; YOLOE entra pela mesma interface quando plugado.

Limiares são **ponto de partida não calibrado** — calibração contra
held-out é PENDENTE; sinal é fila de revisão, não métrica. Camada sem
plug-in é declarada ausente em `camadas_ativas`, nunca simulada.

## G4 — Track perdido por oclusão + comparação entre passadas

Track que desaparece por ≥5 frames com a última caixa **inteira dentro
do quadro** vira evento separado **"track perdido por oclusão"**
(`MonitorTracks`, uma vez por track, vai à fila de revisão). Caixa
encostando na borda = saiu do quadro, sem evento. Reaparecer antes do
limiar cancela. Não é omissão nem remoção.

`comparacao_dias.py` registra o uso longitudinal: "havia árvore nesta
estação e hoje não há" **só existe da 2ª passada** sobre a mesma
estação (posição ao longo do eixo da via/face); ausência numa passada é
`nao_observado`, e remoção confirmada exige N=3 passadas. Sem passada
anterior, nenhum histórico é inventado. Sem GPS, estação é proxy por
tempo declarado, nunca posição métrica.

## G5 — Curadoria acelerada

Fluxo: ver a caixa/sinal no HUD e na fila de revisão → corrigir na hora
(`confirmado` / `corrigido` / `descartado`, nova linha no JSONL,
histórico preservado) → admissão a treino só com **todos** os portões
(`avaliar_admissao_treino`): estado confirmado/corrigido, **aprovação
humana explícita**, origem fora de held-out (held-out nunca entra, com
ou sem aprovação) e os portões de `auditoria_bbox.py` — distribuição de
bbox (full-frame/gabarito/centro fixo) e anti-vazamento (val≠train,
hashes). Sem labels/data.yaml para auditar, a admissão é recusada:
ausência de evidência não aprova.

## Testes

`tests/test_diagnostico_ao_vivo.py` — sintéticos rotulados: máscara
verde, as 3 regras, track perdido, fila JSONL, portões de curadoria,
processador com fake, adaptador com stub, servidor HTTP real em porta
efêmera (RGB sintético + JPEG do caminho do PWA + erros declarados) e
HUD/degradação do PWA (estático). Não provam detecção real nem
calibração: isso segue held-out Luiz Zanola (13/14/27) + rota com GPS.
