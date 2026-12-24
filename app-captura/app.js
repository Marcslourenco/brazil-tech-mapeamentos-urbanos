"use strict";
/* Brazil Tech Captura (F2 esqueleto instalável).
   Grava vídeo SEM áudio (LGPD) + trilha GPS; salva vídeo+.gpx na fila offline
   (IndexedDB); sync manual/preferindo Wi-Fi. Validação de captura real
   depende da rota em Jaú — nada aqui simula captura. */
const SYNC_URL = ""; // endpoint do backend (F3); vazio = download manual
const $ = (id) => document.getElementById(id);
let stream = null, recorder = null, chunks = [], track = [], watchId = null, startedAt = null;
let lastGps = null, diagTimer = null, diagEnviando = false, diagSeq = 0;

if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");

function db() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open("bt-captura", 2);
    req.onupgradeneeded = () => {
      const d = req.result;
      if (!d.objectStoreNames.contains("fila")) d.createObjectStore("fila", { keyPath: "id" });
      // Frames do diagnostico que nao chegaram ao backend local (rede caiu):
      // ficam no aparelho e sao processados ao parar, nunca descartados em silencio.
      if (!d.objectStoreNames.contains("fila-frames"))
        d.createObjectStore("fila-frames", { keyPath: "id" });
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}
async function filaPut(item, store = "fila") {
  const d = await db();
  return new Promise((res, rej) => {
    const tx = d.transaction(store, "readwrite");
    tx.objectStore(store).put(item);
    tx.oncomplete = res; tx.onerror = () => rej(tx.error);
  });
}
async function filaAll(store = "fila") {
  const d = await db();
  return new Promise((res, rej) => {
    const req = d.transaction(store).objectStore(store).getAll();
    req.onsuccess = () => res(req.result); req.onerror = () => rej(req.error);
  });
}
async function filaDelete(id, store = "fila") {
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

async function refreshQueue() {
  const items = await filaAll();
  $("queue").innerHTML = items.map((i) =>
    `<li>${i.id} — vídeo ${(i.video.size / 1048576).toFixed(1)} MB, ${i.points} pontos GPS</li>`).join("")
    || "<li>(vazia)</li>";
}

$("btn-start").onclick = async () => {
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      audio: false, // LGPD: sem áudio, sempre
      video: { facingMode: "environment", width: { ideal: 1920 }, height: { ideal: 1080 },
               frameRate: { ideal: 30 } },
    });
  } catch (e) { $("status").textContent = "Câmera indisponível: " + e.message; return; }
  $("preview").srcObject = stream;
  const cfg = stream.getVideoTracks()[0].getSettings();
  const res = `${cfg.width || "?"}x${cfg.height || "?"}`;
  // 24/12/2026: video chegou 1024x576 (pedido 1080p) e copas truncadas.
  // Conferir a resolucao REAL da trilha, nao a pedida; avisar na tela.
  const abaixo1080 = (cfg.width || 0) < 1920 || (cfg.height || 0) < 1080;
  const hudRes = $("hud-resolucao");
  hudRes.textContent = abaixo1080
    ? `Resolução real da trilha: ${res} — ABAIXO de 1920x1080`
    : `Resolução real da trilha: ${res}`;
  hudRes.classList.toggle("alerta", abaixo1080);
  atualizarHudGps("sem fix", "aguardando primeiro ponto");
  chunks = []; track = []; startedAt = Date.now();
  watchId = navigator.geolocation.watchPosition(
    (pos) => {
      track.push({ lat: pos.coords.latitude, lon: pos.coords.longitude,
                   acc: pos.coords.accuracy, t: pos.timestamp });
      lastGps = { lat: pos.coords.latitude, lon: pos.coords.longitude,
                  acc: pos.coords.accuracy, t: pos.timestamp };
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
  const mime = ["video/webm;codecs=vp9", "video/webm", "video/mp4"]
    .find((m) => window.MediaRecorder && MediaRecorder.isTypeSupported(m));
  recorder = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined);
  recorder.ondataavailable = (e) => { if (e.data.size) chunks.push(e.data); };
  recorder.start(5000);
  $("btn-start").disabled = true; $("btn-stop").disabled = false;
  if ($("diag-ligado").checked) iniciarDiagnostico();
  $("status").textContent = abaixo1080
    ? `ATENCAO: camera em ${res}, abaixo de 1920x1080. Pare, ajuste ` +
      "para 1080p30 e incline levemente para cima (copas inteiras)."
    : `Gravando rota (sem áudio) em ${res}…`;
};

$("btn-stop").onclick = async () => {
  if (!recorder) return;
  const done = new Promise((res) => { recorder.onstop = res; });
  recorder.stop(); await done;
  pararDiagnostico();
  atualizarHudGps("parado", `${track.length} pontos na trilha`);
  if (watchId != null) navigator.geolocation.clearWatch(watchId);
  stream.getTracks().forEach((t) => t.stop());
  const id = "rota-" + new Date(startedAt).toISOString().replace(/[:.]/g, "-");
  const video = new Blob(chunks, { type: recorder.mimeType || "video/webm" });
  const gpx = new Blob([toGpx(track, id)], { type: "application/gpx+xml" });
  await filaPut({ id, video, gpx, points: track.length, startedAt, synced: false });
  $("btn-start").disabled = false; $("btn-stop").disabled = true;
  $("status").textContent = `Salvo na fila offline: ${id}`;
  refreshQueue();
};

function download(blob, name) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob); a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}

$("btn-sync").onclick = async () => {
  const conn = navigator.connection;
  const wifi = !conn || conn.type === "wifi" || conn.type === undefined;
  if (!navigator.onLine) { $("status").textContent = "Offline: fila mantida no aparelho."; return; }
  if (!wifi && !confirm("Rede móvel detectada. Enviar mesmo assim?")) return;
  for (const item of await filaAll()) {
    if (SYNC_URL) {
      const form = new FormData();
      form.append("video", item.video, item.id + ".webm");
      form.append("gpx", item.gpx, item.id + ".gpx");
      const r = await fetch(SYNC_URL, { method: "POST", body: form });
      if (!r.ok) { $("status").textContent = `Sync falhou (${r.status}); fila mantida.`; return; }
    } else {
      download(item.video, item.id + ".webm");
      download(item.gpx, item.id + ".gpx");
    }
    await filaDelete(item.id);
  }
  $("status").textContent = "Fila sincronizada.";
  refreshQueue();
};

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
