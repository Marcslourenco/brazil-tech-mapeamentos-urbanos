"use strict";
/* Brazil Tech Captura (F2 esqueleto instalável).
   Grava vídeo SEM áudio (LGPD) + trilha GPS; salva vídeo+.gpx na fila offline
   (IndexedDB); sync manual/preferindo Wi-Fi. Validação de captura real
   depende da rota em Jaú — nada aqui simula captura. */
const SYNC_URL = ""; // endpoint do backend (F3); vazio = download manual
const $ = (id) => document.getElementById(id);
let stream = null, recorder = null, chunks = [], track = [], watchId = null, startedAt = null;

if ("serviceWorker" in navigator) navigator.serviceWorker.register("sw.js");

function db() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open("bt-captura", 1);
    req.onupgradeneeded = () => req.result.createObjectStore("fila", { keyPath: "id" });
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}
async function filaPut(item) {
  const d = await db();
  return new Promise((res, rej) => {
    const tx = d.transaction("fila", "readwrite");
    tx.objectStore("fila").put(item);
    tx.oncomplete = res; tx.onerror = () => rej(tx.error);
  });
}
async function filaAll() {
  const d = await db();
  return new Promise((res, rej) => {
    const req = d.transaction("fila").objectStore("fila").getAll();
    req.onsuccess = () => res(req.result); req.onerror = () => rej(req.error);
  });
}
async function filaDelete(id) {
  const d = await db();
  return new Promise((res, rej) => {
    const tx = d.transaction("fila", "readwrite");
    tx.objectStore("fila").delete(id);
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
  chunks = []; track = []; startedAt = Date.now();
  watchId = navigator.geolocation.watchPosition(
    (pos) => {
      track.push({ lat: pos.coords.latitude, lon: pos.coords.longitude,
                   acc: pos.coords.accuracy, t: pos.timestamp });
      $("gps").textContent = `GPS: ${pos.coords.latitude.toFixed(6)}, ` +
        `${pos.coords.longitude.toFixed(6)} (±${Math.round(pos.coords.accuracy)} m, ${track.length} pontos)`;
    },
    (err) => { $("gps").textContent = "GPS erro: " + err.message; },
    { enableHighAccuracy: true, maximumAge: 0 });
  const mime = ["video/webm;codecs=vp9", "video/webm", "video/mp4"]
    .find((m) => window.MediaRecorder && MediaRecorder.isTypeSupported(m));
  recorder = new MediaRecorder(stream, mime ? { mimeType: mime } : undefined);
  recorder.ondataavailable = (e) => { if (e.data.size) chunks.push(e.data); };
  recorder.start(5000);
  $("btn-start").disabled = true; $("btn-stop").disabled = false;
  $("status").textContent = abaixo1080
    ? `ATENCAO: camera em ${res}, abaixo de 1920x1080. Pare, ajuste ` +
      "para 1080p30 e incline levemente para cima (copas inteiras)."
    : `Gravando rota (sem áudio) em ${res}…`;
};

$("btn-stop").onclick = async () => {
  if (!recorder) return;
  const done = new Promise((res) => { recorder.onstop = res; });
  recorder.stop(); await done;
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

refreshQueue();
