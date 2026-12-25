"use strict";
/* Lógica pura do instrumento de captura (testável em Node, sem DOM).
   Consertos de 25/12/2026: portão de pré-partida, separação de filas
   vídeo (só Wi-Fi) x registros (móvel ou Wi-Fi) e regra de apagar só
   após conferência de integridade (tamanho + hash). */
const BTLogica = (() => {
  const LIMIARES = {
    precisaoGpsMaxM: 8,
    janelaGpsMs: 10000,
    fixesGpsMin: 5,
    larguraExigida: 1920,
    alturaExigida: 1080,
    // 15 min a 16 Mbps = 1,8 GB; exigir folga declarada antes de sair.
    espacoMinBytes: 2000000000,
    bateriaMin: 0.30,
    videoBitsPerSecond: 16000000,
    intervaloRegistrosMs: 90000, // registros a cada 1-2 min; vídeo nunca
  };

  /* GPS estável: >=5 fixes, todos com precisão <=8 m, cobrindo >=10 s,
     e o fix mais recente não pode estar velho (>5 s) na avaliação. */
  function avaliarGps(fixes, agora) {
    const bons = (fixes || []).filter((f) => f && f.acc != null && f.acc <= LIMIARES.precisaoGpsMaxM);
    if (!fixes || fixes.length < LIMIARES.fixesGpsMin) {
      return { ok: false, detalhe: `${(fixes || []).length}/${LIMIARES.fixesGpsMin} fixes` };
    }
    const ultimo = fixes[fixes.length - 1];
    if (ultimo.acc == null || ultimo.acc > LIMIARES.precisaoGpsMaxM) {
      return { ok: false, detalhe: `precisão atual ±${Math.round(ultimo.acc || 999)} m > ${LIMIARES.precisaoGpsMaxM} m` };
    }
    if (agora - ultimo.t > 5000) {
      return { ok: false, detalhe: "último fix velho (>5 s); aguardando fix novo" };
    }
    // Janela contínua de fixes bons terminando no último fix.
    let inicioJanela = ultimo.t, n = 0;
    for (let i = fixes.length - 1; i >= 0; i--) {
      const f = fixes[i];
      if (f.acc == null || f.acc > LIMIARES.precisaoGpsMaxM) break;
      inicioJanela = f.t; n++;
    }
    const janelaMs = ultimo.t - inicioJanela;
    if (n < LIMIARES.fixesGpsMin || janelaMs < LIMIARES.janelaGpsMs) {
      return { ok: false,
        detalhe: `estabilizando: ${n} fixes bons em ${(janelaMs / 1000).toFixed(1)} s ` +
          `(exige >=${LIMIARES.fixesGpsMin} em >=${LIMIARES.janelaGpsMs / 1000} s, ±<=${LIMIARES.precisaoGpsMaxM} m)` };
    }
    return { ok: true,
      detalhe: `${n} fixes bons em ${(janelaMs / 1000).toFixed(1)} s, ` +
        `precisão atual ±${Math.round(ultimo.acc)} m (bons no total: ${bons.length})` };
  }

  /* Portão "OK para sair". Cada item com estado; desconhecido = não
     confirmado = recusa (nunca presumir). O navegador NÃO expõe contagem
     de satélites/SNR: o critério de GPS é precisão em metros. */
  function avaliarPortao(entrada) {
    const e = entrada || {};
    const itens = {};
    itens.gps = e.gpsAtivo
      ? avaliarGps(e.fixes, e.agora)
      : { ok: false, detalhe: "gravação de GPS não ativa" };
    itens.resolucao = (e.largura === LIMIARES.larguraExigida && e.altura === LIMIARES.alturaExigida)
      ? { ok: true, detalhe: `trilha real ${e.largura}x${e.altura}` }
      : { ok: false, detalhe: `trilha real ${e.largura || "?"}x${e.altura || "?"}; exige ` +
          `${LIMIARES.larguraExigida}x${LIMIARES.alturaExigida} confirmado` };
    itens.espaco = (e.espacoLivreBytes != null && e.espacoLivreBytes >= LIMIARES.espacoMinBytes)
      ? { ok: true, detalhe: `${(e.espacoLivreBytes / 1e9).toFixed(1)} GB livres estimados` }
      : { ok: false, detalhe: e.espacoLivreBytes == null
          ? "espaço livre não exposto pelo navegador; não confirmado"
          : `${(e.espacoLivreBytes / 1e9).toFixed(1)} GB livres < ` +
            `${(LIMIARES.espacoMinBytes / 1e9).toFixed(1)} GB exigidos` };
    itens.bateria = (e.bateriaNivel != null &&
        (e.bateriaNivel >= LIMIARES.bateriaMin || e.bateriaCarregando))
      ? { ok: true, detalhe: `${Math.round(e.bateriaNivel * 100)}%` +
          (e.bateriaCarregando ? " (carregando)" : "") }
      : { ok: false, detalhe: e.bateriaNivel == null
          ? "bateria não exposta pelo navegador; não confirmada"
          : `${Math.round(e.bateriaNivel * 100)}% < ${Math.round(LIMIARES.bateriaMin * 100)}%` };
    return { ok: Object.values(itens).every((i) => i.ok), itens };
  }

  /* Vídeo (~152 MB/min no original da câmera; 120 MB/min a 16 Mbps na
     PWA) só em Wi-Fi. Registros (~5 MB/h) podem ir por dados móveis.
     Tipo de conexão desconhecido exige confirmação explícita de Wi-Fi
     para vídeo; celular nunca libera vídeo. */
  function canalPermitido(tipoItem, tipoConexao, wifiConfirmadoPeloOperador) {
    if (tipoItem === "registros") return { ok: true, detalhe: "registros: móvel ou Wi-Fi" };
    if (tipoItem !== "video") return { ok: false, detalhe: `tipo desconhecido: ${tipoItem}` };
    if (tipoConexao === "wifi" || tipoConexao === "ethernet") {
      return { ok: true, detalhe: "vídeo em Wi-Fi" };
    }
    if (tipoConexao === "cellular") {
      return { ok: false, detalhe: "vídeo NÃO sai por dados móveis; aguardar Wi-Fi" };
    }
    return wifiConfirmadoPeloOperador
      ? { ok: true, detalhe: "tipo de rede não exposto; operador confirmou Wi-Fi" }
      : { ok: false, detalhe: "tipo de rede não exposto; confirmar Wi-Fi antes do vídeo" };
  }

  /* Apagar da fila SÓ com conferência de integridade: tamanho e SHA-256
     confirmados (ack do servidor ou conferência do operador sobre o
     arquivo baixado) iguais aos registrados. Disparo de download, HTTP
     200 sem ack de hash ou hash ausente nunca apagam. */
  function podeApagar(esperado, confirmado) {
    if (!esperado || !confirmado) return false;
    if (!esperado.sha256 || !confirmado.sha256) return false;
    return esperado.tamanho === confirmado.tamanho &&
      String(esperado.sha256).toLowerCase() === String(confirmado.sha256).toLowerCase();
  }

  function calcularOffsetMs(gpsIniciadoEm, videoIniciadoEm) {
    if (gpsIniciadoEm == null || videoIniciadoEm == null) return null;
    return videoIniciadoEm - gpsIniciadoEm;
  }

  function tamanhoVideoBytes(minutos, bitsPerSecond) {
    return Math.round(minutos * 60 * (bitsPerSecond || LIMIARES.videoBitsPerSecond) / 8);
  }

  return { LIMIARES, avaliarGps, avaliarPortao, canalPermitido, podeApagar,
           calcularOffsetMs, tamanhoVideoBytes };
})();

if (typeof module !== "undefined" && module.exports) module.exports = BTLogica;
if (typeof window !== "undefined") window.BTLogica = BTLogica;
