# Brazil Tech Captura — instrumento de captura (PWA instalável)

Grava **vídeo sem áudio** (LGPD) + **trilha GPS (.gpx)** em rota, com
**portão de pré-partida** (GPS ≤8 m estável ≥10 s com ≥5 fixes, trilha
real 1920×1080, espaço ≥2,0 GB, bateria ≥30% ou carregando — item
desconhecido recusa; o navegador não expõe satélites/SNR, o critério é
precisão em metros). WakeLock durante a gravação; perda de foco é
marcada nos registros, nunca silenciosa. `videoBitsPerSecond` explícito:
16 Mbps (~120 MB/min). Offset GPS×vídeo gravado no manifesto.

**Filas separadas:** vídeo (`fila-video`) **só sai em Wi-Fi** e fica no
aparelho até lá; registros (`fila-registros`: GPX + manifesto, ~5 MB/h)
podem ir por dados móveis a cada 1–2 min quando houver endpoint. Sem
`SYNC_URL`, o envio baixa os arquivos e **mantém** o item na fila:
apagar só após conferir tamanho + SHA-256 do baixado contra os exibidos
e confirmar. Com endpoint, apagar só com ack de integridade por arquivo.
Nunca apagar por disparo de download.

**Estado honesto:** instrumento de captura, **não app-produto** (decisão
25/12/2026, sem servidor/publicação). Validação em aparelho real
(Redmi Note 15, 5 min: aquecimento, bateria, taxa de GPS, tela apagada,
resolução real, sem sinal) **PENDENTE**; enquanto não passar, terceiros
usam **dois aparelhos**. Nada aqui simula captura. Detalhe:
`docs/instrumento_captura_pwa_2026-12-25.md`.

## Instalar (Android/Chrome)

1. Sirva esta pasta por HTTPS (ex.: GitHub Pages do repo, ou
   `python3 -m http.server` atrás de túnel HTTPS). PWA exige HTTPS ou localhost.
2. Abra `index.html` no Chrome do celular → menu ⋮ → **Instalar app** /
   **Adicionar à tela inicial**.
3. Permita câmera e localização. Fixe o aparelho no para-brisa, horizontal.
4. **Verificar portão e iniciar rota** → a gravação só começa com o
   portão todo OK (GPS já gravando desde a verificação; offset gravado).
   Incline o aparelho **levemente para cima** / use lente mais aberta:
   copas inteiras no quadro, mínimo de capô/painel. Suporte firme.
   Teste da PWA é separado (2 min), não numa passada que importa.
5. **Parar e salvar nas filas.** Registros podem sair por dados móveis;
   vídeo só em Wi-Fi (**Enviar vídeo (só Wi-Fi)**). Sem endpoint, confira
   tamanho + SHA-256 dos arquivos baixados e confirme na fila para apagar.

iPhone/Safari: Compartilhar → Adicionar à Tela de Início (MediaRecorder
suportado nas versões recentes; conferir na rota).

## Modo diagnóstico ao vivo (G, tethered)

HUD sobre o vídeo: caixas+classe+confiança, contador por lado, resolução
REAL da trilha (aviso se <1920×1080) e estado do GPS
(gravando/parado/sem fix) sempre visíveis. Com *Ligar diagnóstico*, o PWA
envia 1 frame/2 s ao backend **local** (notebook no hotspot do celular ou
USB; URL no campo da tela, padrão `http://127.0.0.1:8765/frame`) e desenha
a resposta — latência alvo 1–3 s, não tempo real estrito nem produção no
aparelho (benchmark Redmi Note 15 PENDENTE). **Rede caiu:** vídeo+GPS
seguem gravando local, frames vão para a fila do aparelho e o estado fica
visível; ao parar, *Processar fila de frames* envia ao backend local.
Sinal "possível omissão — massa vegetal sem marcação" vai para a fila de
revisão do backend, nunca como instrução ao motorista; bip ao passageiro
é opcional e desligado por padrão. Como subir o backend e os limites:
`docs/diagnostico_ao_vivo_g_2026-12-24.md`.

## Plano vigente e plano B (dois aparelhos)

Próxima saída: **câmera + logger** com a folha de captura corrigida
(`docs/folha_captura_2026-12-25.md`), incluindo conferir o log na aba
"arquivo" antes de sair da rua. Para terceiros, enquanto a PWA não
passar no teste de aparelho: **dois aparelhos** (um filma, outro loga).
Não buscar app de terceiros novo sem decisão expressa do contratante
(marca d'água, assinatura, termos). Ferramentas já citadas antes neste
projeto, só como referência histórica: Open Camera, GPS Logger e
Syncthing — nenhuma é requisito do instrumento. Enviar originais sem
edição e sem recompressão (WhatsApp/Telegram proibidos para o arquivo);
a passada é held-out, nunca treino. Detecção de material comprimido
nunca é ocorrência nem positivo de treino; declarar resolução de origem.

## Arquivos

`index.html`, `logica.js` (lógica pura testável), `app.js`, `styles.css`, `manifest.webmanifest`, `sw.js`
(shell offline; vídeos nunca vão ao cache), `icon.svg`.
