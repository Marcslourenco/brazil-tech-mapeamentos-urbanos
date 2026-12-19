# Brazil Tech Captura — PWA F2 (esqueleto instalável)

Grava **vídeo sem áudio** (LGPD) + **trilha GPS (.gpx)** em rota, salva em
**fila offline (IndexedDB)** no aparelho e sincroniza depois, preferindo
Wi-Fi. Sem `SYNC_URL` configurada, o sync baixa vídeo + .gpx para envio
manual — nada sai do aparelho sem ação do operador.

**Estado honesto:** esqueleto instalável pronto; validação de captura real
(qualidade, GPS, duração) espera a rota real em Jaú. Nada aqui simula captura.

## Instalar (Android/Chrome)

1. Sirva esta pasta por HTTPS (ex.: GitHub Pages do repo, ou
   `python3 -m http.server` atrás de túnel HTTPS). PWA exige HTTPS ou localhost.
2. Abra `index.html` no Chrome do celular → menu ⋮ → **Instalar app** /
   **Adicionar à tela inicial**.
3. Permita câmera e localização. Fixe o aparelho no para-brisa, horizontal.
4. **Iniciar rota** → dirija 15–25 min → **Parar e salvar na fila**.
5. Em Wi-Fi: **Sincronizar fila** (upload ao backend quando `SYNC_URL`
   existir; até lá, download dos arquivos para envio manual).

iPhone/Safari: Compartilhar → Adicionar à Tela de Início (MediaRecorder
suportado nas versões recentes; conferir na rota).

## Plano B (sem PWA)

- **Open Camera** (Android, gratuito): vídeo 1080p30 horizontal, áudio
  desligado, loop desligado.
- **GPS Logger** (gratuito): trilha .gpx com precisão alta, iniciar antes
  e parar depois do vídeo.
- **Syncthing** (gratuito): sincroniza a pasta de vídeos/.gpx por Wi-Fi
  para o computador, sem nuvem de terceiro.
- Enviar os originais sem edição; a passada é held-out, nunca treino.

## Arquivos

`index.html`, `app.js`, `styles.css`, `manifest.webmanifest`, `sw.js`
(shell offline; vídeos nunca vão ao cache), `icon.svg`.
