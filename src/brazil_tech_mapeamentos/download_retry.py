"""Cliente de download com retry/backoff/cache.

Padrao de parametros reaproveitado de Marcslourenco/mcp-comexstat
(src/ComexstatClient.ts), licenca MIT, copyright (c) 2025 luizzzvictor,
verificado na API do GitHub em 19/12/2026: MAX_RETRIES=4,
RETRY_BASE_DELAY_MS=1000, MIN_REQUEST_INTERVAL_MS=500,
CACHE_TTL_MS=300000, Retry-After (segundos ou data HTTP) tem prioridade
sobre o backoff exponencial base * 2**tentativa. Implementacao Python
propria (sem copiar codigo TypeScript); proveniencia registrada em
docs/drenagem_risco_hidrico.md e no registry de externos.
"""
from __future__ import annotations

import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

MAX_RETRIES = 4
RETRY_BASE_DELAY_MS = 1000
MIN_REQUEST_INTERVAL_MS = 500
CACHE_TTL_MS = 300000
STATUS_RETRY = {408, 425, 429, 500, 502, 503, 504}


@dataclass
class Tentativa:
    numero: int
    status: int | None
    espera_ms: int
    retry_after: str | None = None
    erro: str | None = None


@dataclass
class ResultadoDownload:
    url: str
    status: int | None
    corpo: bytes
    tentativas: list[Tentativa] = field(default_factory=list)
    do_cache: bool = False

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.corpo).hexdigest()


def retry_after_ms(valor: str | None, agora: datetime | None = None) -> int | None:
    if not valor:
        return None
    try:
        return max(0, int(float(valor) * 1000))
    except ValueError:
        pass
    try:
        data = parsedate_to_datetime(valor)
    except (TypeError, ValueError):
        return None
    if data.tzinfo is None:
        data = data.replace(tzinfo=timezone.utc)
    agora = agora or datetime.now(timezone.utc)
    return max(0, int((data - agora).total_seconds() * 1000))


class ClienteDownload:
    """GET com intervalo minimo, cache em disco (TTL) e retry limitado.

    `abrir` e injetavel para teste: recebe (url, headers) e devolve
    (status, headers_dict, corpo_bytes) ou levanta URLError/OSError.
    """

    def __init__(self, cache_dir: str | None = None, abrir=None,
                 dormir=time.sleep, relogio=time.monotonic,
                 max_retries: int = MAX_RETRIES,
                 retry_base_delay_ms: int = RETRY_BASE_DELAY_MS,
                 min_request_interval_ms: int = MIN_REQUEST_INTERVAL_MS,
                 cache_ttl_ms: int = CACHE_TTL_MS,
                 max_wait_ms: int = 120000):
        self.cache_dir = cache_dir
        self.abrir = abrir or self._abrir_urllib
        self.dormir = dormir
        self.relogio = relogio
        self.max_retries = max_retries
        self.retry_base_delay_ms = retry_base_delay_ms
        self.min_request_interval_ms = min_request_interval_ms
        self.cache_ttl_ms = cache_ttl_ms
        # Teto de espera por tentativa: Retry-After maior que isto nao e
        # dormido; devolve o status com a espera declarada (bloqueio
        # temporal registrado, sem martelar o provedor).
        self.max_wait_ms = max_wait_ms
        self._ultima_requisicao: float | None = None

    @staticmethod
    def _abrir_urllib(url, headers):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.status, dict(r.headers.items()), r.read()
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers.items()) if e.headers else {}, e.read()

    def _cache_paths(self, url: str):
        chave = hashlib.sha256(url.encode()).hexdigest()
        return (os.path.join(self.cache_dir, chave + ".bin"),
                os.path.join(self.cache_dir, chave + ".json"))

    def _ler_cache(self, url: str) -> ResultadoDownload | None:
        if not self.cache_dir:
            return None
        binp, metap = self._cache_paths(url)
        try:
            with open(metap) as f:
                meta = json.load(f)
            idade_ms = (time.time() - meta["gravado_em"]) * 1000
            if idade_ms <= self.cache_ttl_ms and meta.get("status") == 200:
                with open(binp, "rb") as f:
                    corpo = f.read()
                return ResultadoDownload(url, 200, corpo, do_cache=True)
        except (OSError, ValueError, KeyError):
            return None
        return None

    def _gravar_cache(self, url: str, status: int, corpo: bytes) -> None:
        if not self.cache_dir or status != 200:
            return
        os.makedirs(self.cache_dir, exist_ok=True)
        binp, metap = self._cache_paths(url)
        with open(binp, "wb") as f:
            f.write(corpo)
        # URL nao gravada: pode conter credencial/assinatura em query.
        with open(metap, "w") as f:
            json.dump({"status": status, "gravado_em": time.time(),
                       "sha256": hashlib.sha256(corpo).hexdigest()}, f)

    def _respeitar_intervalo(self) -> None:
        if self._ultima_requisicao is None:
            return
        decorrido_ms = (self.relogio() - self._ultima_requisicao) * 1000
        falta_ms = self.min_request_interval_ms - decorrido_ms
        if falta_ms > 0:
            self.dormir(falta_ms / 1000)

    def get(self, url: str, headers: dict | None = None) -> ResultadoDownload:
        em_cache = self._ler_cache(url)
        if em_cache is not None:
            return em_cache
        headers = {"User-Agent": "brazil-tech-agent", **(headers or {})}
        tentativas: list[Tentativa] = []
        for numero in range(self.max_retries + 1):
            self._respeitar_intervalo()
            self._ultima_requisicao = self.relogio()
            try:
                status, resp_headers, corpo = self.abrir(url, headers)
                erro = None
            except (urllib.error.URLError, OSError, TimeoutError) as e:
                status, resp_headers, corpo, erro = None, {}, b"", repr(e)
            ra = next((v for k, v in resp_headers.items()
                       if k.lower() == "retry-after"), None)
            if status == 200:
                tentativas.append(Tentativa(numero, status, 0, ra))
                self._gravar_cache(url, status, corpo)
                return ResultadoDownload(url, status, corpo, tentativas)
            pode_retry = (status in STATUS_RETRY or status is None)
            if not pode_retry or numero == self.max_retries:
                tentativas.append(Tentativa(numero, status, 0, ra, erro))
                return ResultadoDownload(url, status, corpo, tentativas)
            espera = retry_after_ms(ra)
            if espera is None:
                espera = self.retry_base_delay_ms * (2 ** numero)
            tentativas.append(Tentativa(numero, status, espera, ra, erro))
            if espera > self.max_wait_ms:
                return ResultadoDownload(url, status, corpo, tentativas)
            self.dormir(espera / 1000)
        raise AssertionError("inalcancavel")
