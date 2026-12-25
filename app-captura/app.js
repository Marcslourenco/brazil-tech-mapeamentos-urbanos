"use strict";
/* Brazil Tech Captura — INSTRUMENTO de captura (não app-produto).
   Grava vídeo SEM áudio (LGPD) + trilha GPS. Filas separadas (25/12/2026):
   vídeo só sai em Wi-Fi; registros (GPX+manifesto, ~5 MB/h) podem ir por
   dados móveis a cada 1-2 min. Apagar da fila só após conferência de
   integridade (tamanho + SHA-256) — nunca por disparo de download.
   Portão de pré-partida recusa gravar até GPS/resolução/espaço/bateria
   confirmados. Validação em aparelho real: PENDENTE (dois aparelhos). */
const SYNC_URL = ""; // endpoint do backend (F3); vazio = download manual
const $ = (id) => document.getElementById(id);
let stream = null, recorder = null, chunks = [], track = [], watchId = null, startedAt = null;
let lastGps = null, diagTimer = null, diagEnviando = false, diagSeq = 0;
let fixesPrePartida = [], gpsIniciadoEm = null, videoIniciadoEm = null;
let portaoTimer = null, wakeLock = null, eventosVisibilidade = [];
let resolucaoReal = { largura: null, altura: null }, gravando = false;
const L = window.BTLogica;

if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");

function db() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open("bt-captura", 3);
    req.onupgradeneeded = () => {
      const d = req.result, tx = req.transaction;
      // Filas separadas: vídeo (só Wi-Fi) x registros (móvel ou Wi-Fi).
      if (!d.objectStoreNames.contains("fila-video"))
        d.createObjectStore("fila-video", { keyPath: "id" });
      if (!d.objectStoreNames.contains("fila-registros"))
        d.createObjectStore("fila-registros", { keyPath: "id" });
      if (!d.objectStoreNames.contains("fila-frames"))
        d.createObjectStore("fila-frames", { keyPath: "id" });
      // Migração da fila única antiga: separa sem apagar nada; hash é
      // calculado na primeira exibição/sync (estado pendente).
      if (d.objectStoreNames.contains("fila")) {
        const cursorReq = tx.objectStore("fila").openCursor();
        cursorReq.onsuccess = () => {
          const cursor = cursorReq.result;
          if (!cursor) return;
          const i = cursor.value;
          tx.objectStore("fila-video").put({ id: i.id, tipo: "video", canal: "wifi",
            arquivos: { video: { blob: i.video, nome: i.id + ".webm",
              tamanho: i.video ? i.video.size : null, sha256: null } },
            points: i.points, startedAt: i.startedAt, estado: "pendente" });
          tx.objectStore("fila-registros").put({ id: i.id, tipo: "registros",
            canal: "movel_ou_wifi",
            arquivos: { gpx: { blob: i.gpx, nome: i.id + ".gpx",
              tamanho: i.gpx ? i.gpx.size : null, sha256: null } },
            points: i.points, startedAt: i.startedAt, estado: "pendente" });
          cursor.continue();
        };
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}
async function sha256Hex(blob) {
  if (!blob || !window.crypto || !crypto.subtle) return null;
  const buf = await blob.arrayBuffer();
  const digest = await crypto.subtle.digest("SHA-256", buf);
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}
async function garantirHashes(item, store) {
  let mudou = false;
  for (const arq of Object.values(item.arquivos || {})) {
    if (arq.blob && arq.tamanho == null) { arq.tamanho = arq.blob.size; mudou = true; }
    if (arq.blob && !arq.sha256) { arq.sha256 = await sha256Hex(arq.blob); mudou = true; }
  }
  if (mudou) await filaPut(item, store);
  return item;
}
async function filaPut(item, store) {
  const d = await db();
  return new Promise((res, rej) => {
    const tx = d.transaction(store, "readwrite");
    tx.objectStore(store).put(item);
    tx.oncomplete = res; tx.onerror = () => rej(tx.error);
  });
}
async function filaAll(store) {
  const d = await db();
  return new Promise((res, rej) => {
    const req = d.transaction(store).objectStore(store).getAll();
    req.onsuccess = () => res(req.result); req.onerror = () => rej(req.error);
  });
}
async function filaDelete(id, store) {
  const d = await db();
  return new Promise((res, rej) => {
    const tx = d.transaction(store, "readwrite");
    tx.objectStore(store).delete(id);
    tx.oncomplete = res; tx.onerror = () => rej(tx.error);
  });
}

function toGpx(points, name) {
  const pts = points.map((p) =>
    `    <trkpt lat="${p.lat}" lon="${p.lon}"><time>${new Date(p.t).toISOString()}</time>` +
    (p.acc != null ? `<extensions><acc>${p.acc}</acc></extensions>` : "") + "</trkpt>").join("\n");
  return `<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="Brazil Tech Captura">\n` +
    `  <trk><name>${name}</name><trkseg>\n${pts}\n  </trkseg></trk>\n</gpx>\n`;
}

function escaparHtml(t) {
  return String(t).replace(/[&<>"']/g, (c) => (
    { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

async function refreshQueue() {
  for (const [store, elId] of [["fila-video", "queue-video"],
                               ["fila-registros", "queue-registros"]]) {
    const items = await filaAll(store);
    for (const i of items) await garantirHashes(i, store);
    $(elId).innerHTML = items.map((i) => {
      const arqs = Object.values(i.arquivos || {}).map((a) =>
        `${escaparHtml(a.nome)} (${((a.tamanho || 0) / 1048576).toFixed(2)} MB, ` +
        `SHA-256 ${a.sha256 ? escaparHtml(a.sha256.slice(0, 16)) + "…" : "PENDENTE"})`).join("; ");
      const confirmar = i.estado === "baixado_aguardando_conferencia"
        ? ` <button type="button" data-confirmar="${store}" data-id="${escaparHtml(i.id)}">` +
          "Confirmar conferência (tamanho+hash conferidos) e apagar da fila</button>"
        : "";
      return `<li>${escaparHtml(i.id)} — ${arqs}; ${i.points ?? "?"} pontos GPS; ` +
        `estado: ${escaparHtml(i.estado || "pendente")}${confirmar}</li>`;
    }).join("") || "<li>(vazia)</li>";
  }
}

document.addEventListener("click", async (e) => {
  const btn = e.target.closest("[data-confirmar]");
  if (!btn) return;
  const store = btn.dataset.confirmar, id = btn.dataset.id;
  const item = (await filaAll(store)).find((i) => i.id === id);
  if (!item) return;
  await garantirHashes(item, store);
  // Conferência do operador: ele só confirma após comparar tamanho e
  // SHA-256 do arquivo baixado com os exibidos na fila. Sem hash
  // registrado, não apaga (podeApagar exige os dois lados).
  const todosComHash = Object.values(item.arquivos || {})
    .every((a) => L.podeApagar(a, a));
  if (!todosComHash) {
    $("status").textContent = "Sem SHA-256 registrado: item mantido na fila.";
    return;
  }
  if (!confirm("Você conferiu tamanho e SHA-256 de cada arquivo baixado " +
               "contra os valores exibidos na fila? Só então apagar.")) return;
  await filaDelete(id, store);
  $("status").textContent = `Conferência confirmada; ${id} apagado da fila ${store}.`;
  refreshQueue();
});

async function pedirWakeLock() {
  if (!("wakeLock" in navigator)) {
    $("status").textContent = "WakeLock não suportado neste navegador: " +
      "manter tela acesa manualmente; perda de foco será marcada.";
    return;
  }
  try {
    wakeLock = await navigator.wakeLock.request("screen");
    wakeLock.addEventListener("release", () => { wakeLock = null; });
  } catch (err) {
    $("status").textContent = "WakeLock recusado (" + err.message +
      "): manter tela acesa manualmente; perda de foco será marcada.";
  }
}

document.addEventListener("visibilitychange", async () => {
  if (!gravando && !portaoTimer) return;
  const evento = { tipo: document.hidden ? "aba_oculta" : "aba_visivel",
                   t: Date.now(),
                   offsetVideoMs: videoIniciadoEm ? Date.now() - videoIniciadoEm : null };
  eventosVisibilidade.push(evento);
  if (document.hidden) {
    $("status").textContent = "ALERTA: aba perdeu foco durante a captura; " +
      "trecho marcado nos registros (nunca falha silenciosa).";
  } else {
    $("status").textContent = "Aba visível de novo; trecho de perda de foco " +
      "marcado nos registros.";
    if (gravando) await pedirWakeLock(); // WakeLock cai ao ocultar; repedir
  }
});

async function coletarEstadoPortao() {
  let espacoLivreBytes = null, bateriaNivel = null, bateriaCarregando = false;
  try {
    if (navigator.storage && navigator.storage.estimate) {
      const est = await navigator.storage.estimate();
      if (est.quota != null && est.usage != null) espacoLivreBytes = est.quota - est.usage;
    }
  } catch (e) { /* desconhecido = não confirmado no portão */ }
  try {
    if (navigator.getBattery) {
      const bat = await navigator.getBattery();
      bateriaNivel = bat.level; bateriaCarregando = bat.charging;
    }
  } catch (e) { /* desconhecido = não confirmado no portão */ }
  return { fixes: fixesPrePartida, agora: Date.now(),
           largura: resolucaoReal.largura, altura: resolucaoReal.altura,
           espacoLivreBytes, bateriaNivel, bateriaCarregando,
           gpsAtivo: watchId != null };
}

function mostrarPortao(resultado) {
  const rotulos = { gps: "GPS (precisão em metros; navegador não expõe " +
                          "satélites/SNR)",
                    resolucao: "Resolução real da trilha",
                    espaco: "Espaço livre", bateria: "Bateria" };
  $("portao").innerHTML = Object.entries(resultado.itens).map(([k, i]) =>
    `<li>${i.ok ? "OK" : "AGUARDANDO"} — ${rotulos[k]}: ${escaparHtml(i.detalhe)}</li>`
  ).join("");
  $("portao-titulo").textContent = resultado.ok
    ? "Portão de pré-partida: OK para sair — iniciando gravação."
    : "Portão de pré-partida: gravação RECUSADA até todos os itens OK.";
}

function encerrarCapturaSemSalvar(motivo) {
  if (portaoTimer) { clearInterval(portaoTimer); portaoTimer = null; }
  pararDiagnostico();
  if (watchId != null) { navigator.geolocation.clearWatch(watchId); watchId = null; }
  if (stream) stream.getTracks().forEach((t) => t.stop());
  if (wakeLock) { wakeLock.release().catch(() => {}); wakeLock = null; }
  gravando = false; recorder = null;
  $("btn-start").disabled = false; $("btn-stop").disabled = true;
  atualizarHudGps("parado", motivo);
  $("status").textContent = motivo;
}

async function iniciarGravacao() {
  if (portaoTimer) { clearInterval(portaoTimer); portaoTimer = null; }
  const mime = ["video/webm;codecs=vp9", "video/webm", "video/mp4"]
    .find((m) => window.MediaRecorder && MediaRecorder.isTypeSupported(m));
  const opcoes = { videoBitsPerSecond: L.LIMIARES.videoBitsPerSecond };
  if (mime) opcoes.mimeType = mime;
  recorder = new MediaRecorder(stream, opcoes);
  recorder.ondataavailable = (e) => { if (e.data.size) chunks.push(e.data); };
  videoIniciadoEm = Date.now();
  startedAt = videoIniciadoEm;
  recorder.start(5000);
  gravando = true;
  await pedirWakeLock();
  if ($("diag-ligado").checked) iniciarDiagnostico();
  const offset = L.calcularOffsetMs(gpsIniciadoEm, videoIniciadoEm);
  $("status").textContent = `Gravando rota (sem áudio) em ` +
    `${resolucaoReal.largura}x${resolucaoReal.altura} a ` +
    `${L.LIMIARES.videoBitsPerSecond / 1e6} Mbps; GPS começou ` +
    `${offset} ms antes do vídeo (offset gravado nos registros).`;
}

$("btn-start").onclick = async () => {
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      audio: false, // LGPD: sem áudio, sempre
      video: { facingMode: "environment",
               width: { exact: L.LIMIARES.larguraExigida },
               height: { exact: L.LIMIARES.alturaExigida },
               frameRate: { ideal: 30 } },
    });
  } catch (e) {
    // exact recusado = câmera não entrega 1080p aqui; não rebaixar em silêncio.
    $("status").textContent = "Câmera não entregou 1920x1080 exato (" +
      e.message + "). Gravação recusada; usar câmera+logger (dois aparelhos).";
    return;
  }
  $("preview").srcObject = stream;
  const cfg = stream.getVideoTracks()[0].getSettings();
  resolucaoReal = { largura: cfg.width || null, altura: cfg.height || null };
  const res = `${resolucaoReal.largura || "?"}x${resolucaoReal.altura || "?"}`;
  const abaixo1080 = resolucaoReal.largura !== 1920 || resolucaoReal.altura !== 1080;
  const hudRes = $("hud-resolucao");
  hudRes.textContent = abaixo1080
    ? `Resolução real da trilha: ${res} — ABAIXO de 1920x1080`
    : `Resolução real da trilha: ${res}`;
  hudRes.classList.toggle("alerta", abaixo1080);
  atualizarHudGps("sem fix", "portão de pré-partida aguardando fixes");
  chunks = []; track = []; fixesPrePartida = []; eventosVisibilidade = [];
  videoIniciadoEm = null; startedAt = null;
  gpsIniciadoEm = Date.now();
  watchId = navigator.geolocation.watchPosition(
    (pos) => {
      const ponto = { lat: pos.coords.latitude, lon: pos.coords.longitude,
                      acc: pos.coords.accuracy, t: pos.timestamp };
      track.push(ponto);
      fixesPrePartida.push({ t: pos.timestamp, acc: pos.coords.accuracy });
      lastGps = ponto;
      atualizarHudGps("gravando", `${track.length} pontos, ` +
        `±${Math.round(pos.coords.accuracy)} m`);
      $("gps").textContent = `GPS: ${pos.coords.latitude.toFixed(6)}, ` +
        `${pos.coords.longitude.toFixed(6)} (±${Math.round(pos.coords.accuracy)} m, ${track.length} pontos)`;
    },
    (err) => {
      $("gps").textContent = "GPS erro: " + err.message;
      atualizarHudGps("sem fix", err.message);
    },
    { enableHighAccuracy: true, maximumAge: 0 });
  $("btn-start").disabled = true; $("btn-stop").disabled = false;
  $("btn-stop").textContent = "Cancelar verificação / parar";
  $("status").textContent = "Verificando portão de pré-partida (GPS já " +
    "gravando; vídeo só começa com todos os itens OK)…";
  const avaliar = async () => {
    const resultado = L.avaliarPortao(await coletarEstadoPortao());
    mostrarPortao(resultado);
    if (resultado.ok && !gravando) await iniciarGravacao();
  };
  await avaliar();
  portaoTimer = setInterval(avaliar, 1000);
};

$("btn-stop").onclick = async () => {
  if (!gravando) { encerrarCapturaSemSalvar("Verificação cancelada; nada gravado."); return; }
  const done = new Promise((res) => { recorder.onstop = res; });
  recorder.stop(); await done;
  gravando = false;
  pararDiagnostico();
  atualizarHudGps("parado", `${track.length} pontos na trilha`);
  if (watchId != null) { navigator.geolocation.clearWatch(watchId); watchId = null; }
  stream.getTracks().forEach((t) => t.stop());
  if (wakeLock) { wakeLock.release().catch(() => {}); wakeLock = null; }
  const id = "rota-" + new Date(startedAt).toISOString().replace(/[:.]/g, "-");
  const ext = (recorder.mimeType || "").includes("mp4") ? ".mp4" : ".webm";
  const video = new Blob(chunks, { type: recorder.mimeType || "video/webm" });
  const gpx = new Blob([toGpx(track, id)], { type: "application/gpx+xml" });
  const manifesto = new Blob([JSON.stringify({
    id, tipo: "registros", gpsIniciadoEm, videoIniciadoEm,
    offsetGpsVideoMs: L.calcularOffsetMs(gpsIniciadoEm, videoIniciadoEm),
    baseDeTempo: "Date.now()/pos.timestamp do aparelho (mesma base)",
    resolucaoReal, videoBitsPerSecond: L.LIMIARES.videoBitsPerSecond,
    pontosGps: track.length, eventosVisibilidade,
    resolucaoOrigemDeteccoes: "declarar em toda detecção citada; " +
      "detecção de material comprimido nunca é ocorrência nem positivo de treino",
  }, null, 2)], { type: "application/json" });
  const itemVideo = { id, tipo: "video", canal: "wifi", estado: "pendente",
    points: track.length, startedAt,
    arquivos: { video: { blob: video, nome: id + ext,
                         tamanho: video.size, sha256: await sha256Hex(video) } } };
  const itemRegistros = { id, tipo: "registros", canal: "movel_ou_wifi",
    estado: "pendente", points: track.length, startedAt,
    arquivos: {
      gpx: { blob: gpx, nome: id + ".gpx", tamanho: gpx.size,
             sha256: await sha256Hex(gpx) },
      manifesto: { blob: manifesto, nome: id + "-manifesto.json",
                   tamanho: manifesto.size, sha256: await sha256Hex(manifesto) },
    } };
  await filaPut(itemVideo, "fila-video");
  await filaPut(itemRegistros, "fila-registros");
  $("btn-start").disabled = false; $("btn-stop").disabled = true;
  $("btn-stop").textContent = "Parar e salvar nas filas";
  $("status").textContent = `Salvo: vídeo na fila Wi-Fi e registros na fila ` +
    `móvel/Wi-Fi (${id}). Nada apagado sem conferência tamanho+hash.`;
  refreshQueue();
};

function download(blob, nome) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = nome; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}

async function sincronizar(store, tipoItem) {
  if (!navigator.onLine) {
    $("status").textContent = "Offline: filas mantidas no aparelho.";
    return;
  }
  const tipoConexao = navigator.connection ? navigator.connection.type : undefined;
  let permissao = L.canalPermitido(tipoItem, tipoConexao, false);
  if (!permissao.ok && tipoItem === "video" && tipoConexao !== "cellular") {
    const confirmado = confirm("Tipo de rede não exposto pelo navegador. " +
      "Confirme que está em Wi-Fi para enviar o VÍDEO (nunca por dados móveis).");
    permissao = L.canalPermitido(tipoItem, tipoConexao, confirmado);
  }
  if (!permissao.ok) { $("status").textContent = permissao.detalhe; return; }
  const items = await filaAll(store);
  if (!items.length) { $("status").textContent = `Fila ${store} vazia.`; return; }
  for (const item of items) {
    await garantirHashes(item, store);
    if (SYNC_URL) {
      const form = new FormData();
      form.append("tipo", tipoItem);
      form.append("id", item.id);
      for (const [chave, arq] of Object.entries(item.arquivos)) {
        form.append(chave, arq.blob, arq.nome);
        form.append(chave + "_sha256", arq.sha256 || "");
        form.append(chave + "_tamanho", String(arq.tamanho));
      }
      let r;
      try { r = await fetch(SYNC_URL, { method: "POST", body: form }); }
      catch (e) {
        $("status").textContent = `Sync falhou (${e.message}); fila mantida.`;
        return;
      }
      if (!r.ok) {
        $("status").textContent = `Sync falhou (${r.status}); fila mantida.`;
        return;
      }
      // Só apaga com ack de integridade por arquivo (tamanho+SHA-256).
      let ack = null;
      try { ack = await r.json(); } catch (e) { ack = null; }
      const conferido = ack && Object.entries(item.arquivos).every(([chave, arq]) =>
        L.podeApagar(arq, (ack.arquivos || {})[chave]));
      if (!conferido) {
        item.estado = "enviado_sem_ack_integridade";
        await filaPut(item, store);
        $("status").textContent = "Servidor respondeu sem ack tamanho+hash " +
          "por arquivo: item MANTIDO na fila (não apagar sem conferência).";
        refreshQueue();
        return;
      }
      await filaDelete(item.id, store);
    } else {
      // Sem endpoint: baixa e MANTÉM na fila até o operador conferir
      // tamanho+hash do arquivo baixado e confirmar na lista da fila.
      for (const arq of Object.values(item.arquivos)) download(arq.blob, arq.nome);
      item.estado = "baixado_aguardando_conferencia";
      await filaPut(item, store);
    }
  }
  $("status").textContent = SYNC_URL
    ? `Fila ${store} sincronizada com ack de integridade.`
    : `Download disparado (${store}); itens MANTIDOS até conferência ` +
      "tamanho+hash e confirmação na fila.";
  refreshQueue();
}

$("btn-sync-video").onclick = () => sincronizar("fila-video", "video");
$("btn-sync-registros").onclick = () => sincronizar("fila-registros", "registros");

// Registros (~5 MB/h) podem sair a cada 1-2 min por dados móveis quando
// houver endpoint; vídeo nunca entra nesse ciclo. Sem SYNC_URL, nada sai
// sozinho (download é ação do operador).
setInterval(() => {
  if (SYNC_URL && navigator.onLine && !gravando) sincronizar("fila-registros", "registros");
}, L.LIMIARES.intervaloRegistrosMs);


/* --- Modo diagnóstico ao vivo (G1/G2) -------------------------------------
   Transporte: HTTP POST de frame JPEG (reduzido só p/ diagnóstico; a
   gravação original não é tocada) ao backend LOCAL (hotspot/USB), alvo
   1 frame a cada 2 s (latência alvo 1-3 s, não tempo real estrito).
   Degradação declarada: rede caiu -> vídeo+GPS seguem gravando local,
   o frame entra na fila-frames do aparelho e o estado fica visível;
   "Processar fila de frames" envia ao parar. Nunca falha silenciosa. */
const DIAG_INTERVALO_MS = 2000;
const DIAG_TIMEOUT_MS = 2500;
const ROTULO_POSSIVEL_OMISSAO = "possível omissão — massa vegetal sem marcação";

function atualizarHudGps(estado, detalhe) {
  // estado: "gravando" | "parado" | "sem fix" — sempre visível no HUD.
  const el = $("hud-gps");
  el.textContent = `GPS: ${estado}${detalhe ? " (" + detalhe + ")" : ""}`;
  el.classList.toggle("sem-fix", estado === "sem fix");
}

function diagEstado(texto) { $("diag-estado").textContent = "Diagnóstico: " + texto; }

function capturarFrameDiagnostico() {
  const video = $("preview");
  if (!video.videoWidth) return null;
  const escala = Math.min(1, 1280 / video.videoWidth);
  const canvas = document.createElement("canvas");
  canvas.width = Math.round(video.videoWidth * escala);
  canvas.height = Math.round(video.videoHeight * escala);
  canvas.getContext("2d").drawImage(video, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL("image/jpeg", 0.7).split(",")[1];
}

function desenharHud(resultado) {
  const video = $("preview"), hud = $("hud");
  hud.width = video.clientWidth; hud.height = video.clientHeight;
  const ctx = hud.getContext("2d");
  ctx.clearRect(0, 0, hud.width, hud.height);
  ctx.lineWidth = 2; ctx.font = "600 14px system-ui, sans-serif";
  for (const c of resultado.caixas || []) {
    const x = c.x_min * hud.width, y = c.y_min * hud.height;
    const w = (c.x_max - c.x_min) * hud.width, h = (c.y_max - c.y_min) * hud.height;
    ctx.strokeStyle = "#35e08a"; ctx.setLineDash([]);
    ctx.strokeRect(x, y, w, h);
    const rotulo = `${c.classe} ${Math.round(c.confianca * 100)}%`;
    ctx.fillStyle = "rgba(0,0,0,.65)";
    ctx.fillRect(x, Math.max(0, y - 18), ctx.measureText(rotulo).width + 8, 18);
    ctx.fillStyle = "#eaf7f0"; ctx.fillText(rotulo, x + 4, Math.max(13, y - 5));
  }
  for (const s of resultado.sinais_omissao || []) {
    const x = s.x_min * hud.width, y = s.y_min * hud.height;
    const w = (s.x_max - s.x_min) * hud.width, h = (s.y_max - s.y_min) * hud.height;
    ctx.strokeStyle = "#ffb02e"; ctx.setLineDash([6, 4]);
    ctx.strokeRect(x, y, w, h);
    const rotulo = `${ROTULO_POSSIVEL_OMISSAO} (${Math.round(s.area_relativa * 100)}% do quadro)`;
    ctx.fillStyle = "rgba(0,0,0,.65)";
    ctx.fillRect(x, Math.min(hud.height - 18, y + h), ctx.measureText(rotulo).width + 8, 18);
    ctx.fillStyle = "#ffd58a";
    ctx.fillText(rotulo, x + 4, Math.min(hud.height - 5, y + h + 13));
  }
  ctx.setLineDash([]);
  const cont = resultado.contadores || {};
  $("contador-esquerda").textContent = cont.esquerda ?? 0;
  $("contador-direita").textContent = cont.direita ?? 0;
}

function bipPassageiro() {
  // Opcional e só do passageiro (flag na UI); sinal em si vai p/ fila de revisão.
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const osc = ctx.createOscillator(), ganho = ctx.createGain();
    osc.frequency.value = 880; ganho.gain.value = 0.08;
    osc.connect(ganho).connect(ctx.destination);
    osc.start(); osc.stop(ctx.currentTime + 0.15);
  } catch (e) { /* sem áudio: o sinal continua na fila de revisão */ }
}

async function enviarFrameDiagnostico(item) {
  const controle = new AbortController();
  const limite = setTimeout(() => controle.abort(), DIAG_TIMEOUT_MS);
  const inicio = performance.now();
  try {
    const r = await fetch($("diag-url").value.trim(), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(item),
      signal: controle.signal,
    });
    if (!r.ok) throw new Error("backend respondeu " + r.status);
    const resultado = await r.json();
    return { resultado, latenciaMs: Math.round(performance.now() - inicio) };
  } finally { clearTimeout(limite); }
}

async function cicloDiagnostico() {
  if (diagEnviando) return; // frame anterior ainda em voo: pula, sem empilhar
  const imagem = capturarFrameDiagnostico();
  if (!imagem) { diagEstado("aguardando vídeo da câmera…"); return; }
  const item = {
    id: "diag-" + (++diagSeq) + "-" + Date.now(),
    frame_id: "diag-" + diagSeq,
    imagem_jpeg_base64: imagem,
    gps: lastGps,
    capturado_em: new Date().toISOString(),
  };
  diagEnviando = true;
  try {
    const { resultado, latenciaMs } = await enviarFrameDiagnostico(item);
    desenharHud(resultado);
    const sinais = (resultado.sinais_omissao || []).length;
    const perdidos = (resultado.eventos_track_perdido || []).length;
    diagEstado(`conectado ao backend local (${resultado.detector}); ` +
      `latência ${latenciaMs} ms; ${sinais} sinal(is) de possível omissão ` +
      `p/ fila de revisão; ${perdidos} track(s) perdido(s) por oclusão.`);
    if (sinais && $("diag-bip").checked) bipPassageiro();
  } catch (e) {
    // Degradação declarada: gravação local continua; frame vai p/ fila.
    await filaPut(item, "fila-frames");
    const pendentes = (await filaAll("fila-frames")).length;
    diagEstado(`REDE CAIU (${e.message}) — gravando local (vídeo+GPS); ` +
      `${pendentes} frame(s) na fila do aparelho p/ processar ao parar.`);
  } finally { diagEnviando = false; }
}

function iniciarDiagnostico() {
  if (diagTimer) return;
  diagEstado("ligado; enviando frame a cada 2 s ao backend local…");
  cicloDiagnostico();
  diagTimer = setInterval(cicloDiagnostico, DIAG_INTERVALO_MS);
}

async function pararDiagnostico() {
  if (diagTimer) { clearInterval(diagTimer); diagTimer = null; }
  const pendentes = (await filaAll("fila-frames")).length;
  diagEstado(pendentes
    ? `parado; ${pendentes} frame(s) na fila do aparelho — ` +
      "use “Processar fila de frames” com o backend local no ar."
    : "parado; fila de frames vazia.");
}

$("diag-ligado").onchange = (e) => {
  if (e.target.checked && recorder && recorder.state === "recording") iniciarDiagnostico();
  else if (!e.target.checked) pararDiagnostico();
};

$("btn-diag-fila").onclick = async () => {
  const itens = await filaAll("fila-frames");
  if (!itens.length) { diagEstado("fila de frames vazia; nada a processar."); return; }
  let feitos = 0;
  for (const item of itens) {
    try {
      const { resultado } = await enviarFrameDiagnostico(item);
      desenharHud(resultado);
      await filaDelete(item.id, "fila-frames");
      feitos++;
      diagEstado(`processando fila ao parar: ${feitos}/${itens.length} frame(s)…`);
    } catch (e) {
      diagEstado(`backend local inacessível (${e.message}); ` +
        `${itens.length - feitos} frame(s) mantidos na fila do aparelho.`);
      return;
    }
  }
  diagEstado(`fila processada: ${feitos} frame(s) enviados ao backend local; ` +
    "sinais estão na fila de revisão dele.");
};


refreshQueue();
