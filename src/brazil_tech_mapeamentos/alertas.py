"""Alertas críticos F5 — Telegram + WhatsApp Cloud API (preparação, sem envio real).

Desenho (decisões de Marcos, 2026-12-16/19):
- Telegram é o canal imediato; WhatsApp só no desenho gratuito (mensagens de
  serviço dentro da janela de 24 h aberta pelo check-in diário; sem templates
  pagos; fase municipal via WABA da prefeitura).
- Alerta crítico = foto + confiança + "detecção automática não confirmada".
- Tokens NUNCA em arquivo: só variáveis de ambiente injetadas a partir do
  cofre seguro (TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, WHATSAPP_TOKEN,
  WHATSAPP_PHONE_NUMBER_ID, WHATSAPP_DESTINO).
- Transporte injetável: testes usam mock; nenhum envio real sem tokens e sem
  chamada explícita a ``enviar`` com ``dry_run=False``.
- Supressão de duplicata: geohash + classe + janela (módulo dedup).
- Log auditável JSONL: um registro por tentativa, sem token e sem foto.
"""

from __future__ import annotations

import hashlib
import json
import os
import urllib.request
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from .dedup import chave_dedup

AVISO = "detecção automática não confirmada"
CLASSES_CRITICAS = frozenset(
    {"arvore_caida", "poste_caido", "fumaca_incendio", "buraco_asfalto", "lixo_irregular"}
)

# Transporte: (url, headers, corpo_bytes) -> (status_http, corpo_resposta)
Transporte = Callable[[str, dict, bytes], tuple[int, bytes]]


def transporte_urllib(url: str, headers: dict, corpo: bytes) -> tuple[int, bytes]:
    req = urllib.request.Request(url, data=corpo, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.status, resp.read()


@dataclass
class AlertaCritico:
    classe_id: str
    confianca: float
    lat: float
    lon: float
    foto_bytes: bytes | None = None
    foto_url: str | None = None
    endereco: str | None = None
    id_evento: str | None = None
    momento: datetime = field(default_factory=lambda: datetime.now(UTC))

    def validar(self) -> None:
        if not 0.0 <= self.confianca <= 1.0:
            raise ValueError("confiança fora de [0,1]")
        if not (-90 <= self.lat <= 90 and -180 <= self.lon <= 180):
            raise ValueError("lat/lon fora do intervalo")

    @property
    def chave(self) -> str:
        return chave_dedup(self.lat, self.lon, self.classe_id, self.momento.date())

    def texto(self) -> str:
        linhas = [
            f"⚠️ ALERTA CRÍTICO — {self.classe_id}",
            f"Confiança: {self.confianca:.0%}",
            f"Local: {self.lat:.6f}, {self.lon:.6f}"
            + (f" ({self.endereco})" if self.endereco else ""),
            (f"Mapa: https://www.openstreetmap.org/?mlat={self.lat}&mlon={self.lon}"
             f"#map=18/{self.lat}/{self.lon}"),
            f"Horário (UTC): {self.momento.isoformat()}",
            AVISO,
        ]
        return "\n".join(linhas)


class SupressorDuplicatas:
    """Suprime alerta repetido da mesma chave dentro da janela (persistível)."""

    def __init__(self, caminho_estado: str | Path | None = None):
        self.caminho = Path(caminho_estado) if caminho_estado else None
        self._vistas: dict[str, str] = {}
        if self.caminho and self.caminho.exists():
            self._vistas = json.loads(self.caminho.read_text(encoding="utf-8"))

    def ja_alertado(self, alerta: AlertaCritico) -> bool:
        return alerta.chave in self._vistas

    def registrar(self, alerta: AlertaCritico) -> None:
        self._vistas[alerta.chave] = alerta.momento.isoformat()
        if self.caminho:
            self.caminho.parent.mkdir(parents=True, exist_ok=True)
            self.caminho.write_text(json.dumps(self._vistas, indent=1), encoding="utf-8")


class LogAuditoria:
    """JSONL append-only; nunca grava token nem bytes da foto (só o hash)."""

    def __init__(self, caminho: str | Path):
        self.caminho = Path(caminho)

    def registrar(self, registro: dict) -> None:
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        with self.caminho.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(registro, ensure_ascii=False) + "\n")


def _multipart(campos: dict[str, str], arquivo: tuple[str, str, bytes] | None) -> tuple[bytes, str]:
    fronteira = f"----braziltech{uuid.uuid4().hex}"
    partes: list[bytes] = []
    for nome, valor in campos.items():
        partes.append(
            f"--{fronteira}\r\nContent-Disposition: form-data; name=\"{nome}\"\r\n\r\n"
            f"{valor}\r\n".encode()
        )
    if arquivo:
        nome, filename, dados = arquivo
        partes.append(
            f"--{fronteira}\r\nContent-Disposition: form-data; name=\"{nome}\"; "
            f'filename="{filename}"\r\nContent-Type: image/jpeg\r\n\r\n'.encode()
            + dados
            + b"\r\n"
        )
    partes.append(f"--{fronteira}--\r\n".encode())
    return b"".join(partes), f"multipart/form-data; boundary={fronteira}"


class ClienteTelegram:
    def __init__(self, token: str, chat_id: str, transporte: Transporte = transporte_urllib):
        if not token or not chat_id:
            raise ValueError("TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID ausentes (cofre/env)")
        self._token, self.chat_id, self.transporte = token, chat_id, transporte

    @classmethod
    def do_ambiente(cls, transporte: Transporte = transporte_urllib) -> ClienteTelegram:
        return cls(os.environ.get("TELEGRAM_BOT_TOKEN", ""),
                   os.environ.get("TELEGRAM_CHAT_ID", ""), transporte)

    def enviar(self, alerta: AlertaCritico) -> dict:
        if alerta.foto_bytes:
            corpo, ctype = _multipart(
                {"chat_id": self.chat_id, "caption": alerta.texto()},
                ("photo", "alerta.jpg", alerta.foto_bytes),
            )
            url = f"https://api.telegram.org/bot{self._token}/sendPhoto"
        else:
            corpo = json.dumps({"chat_id": self.chat_id, "text": alerta.texto()}).encode()
            ctype = "application/json"
            url = f"https://api.telegram.org/bot{self._token}/sendMessage"
        status, resposta = self.transporte(url, {"Content-Type": ctype}, corpo)
        return {"canal": "telegram", "status_http": status,
                "ok": status == 200, "resposta": resposta[:500].decode("utf-8", "replace")}


class ClienteWhatsApp:
    """WhatsApp Cloud API (Meta). Mensagem de serviço na janela de 24 h.

    Foto exige URL pública ou media_id previamente enviado; sem foto_url,
    envia texto. Número de teste da Meta só entrega para destinatários
    cadastrados na lista do app (até 5) — ver guia F5.
    """

    def __init__(self, token: str, phone_number_id: str, destino: str,
                 transporte: Transporte = transporte_urllib, versao_api: str = "v21.0"):
        if not token or not phone_number_id or not destino:
            raise ValueError("WHATSAPP_TOKEN/PHONE_NUMBER_ID/DESTINO ausentes (cofre/env)")
        self._token = token
        self.phone_number_id, self.destino = phone_number_id, destino
        self.transporte, self.versao_api = transporte, versao_api

    @classmethod
    def do_ambiente(cls, transporte: Transporte = transporte_urllib) -> ClienteWhatsApp:
        return cls(os.environ.get("WHATSAPP_TOKEN", ""),
                   os.environ.get("WHATSAPP_PHONE_NUMBER_ID", ""),
                   os.environ.get("WHATSAPP_DESTINO", ""), transporte)

    def enviar(self, alerta: AlertaCritico) -> dict:
        base = {"messaging_product": "whatsapp", "to": self.destino}
        if alerta.foto_url:
            payload = {**base, "type": "image",
                       "image": {"link": alerta.foto_url, "caption": alerta.texto()}}
        else:
            payload = {**base, "type": "text", "text": {"body": alerta.texto()}}
        url = (f"https://graph.facebook.com/{self.versao_api}/"
               f"{self.phone_number_id}/messages")
        headers = {"Content-Type": "application/json",
                   "Authorization": f"Bearer {self._token}"}
        status, resposta = self.transporte(url, headers, json.dumps(payload).encode())
        return {"canal": "whatsapp", "status_http": status,
                "ok": status in (200, 201),
                "resposta": resposta[:500].decode("utf-8", "replace")}


def despachar(alerta: AlertaCritico, clientes: list, supressor: SupressorDuplicatas,
              log: LogAuditoria, *, dry_run: bool = True) -> dict:
    """Ponto único: valida, suprime duplicata, envia (ou simula) e audita."""
    alerta.validar()
    registro = {
        "momento_utc": datetime.now(UTC).isoformat(),
        "id_evento": alerta.id_evento,
        "classe_id": alerta.classe_id,
        "confianca": alerta.confianca,
        "lat": alerta.lat, "lon": alerta.lon,
        "chave_dedup": alerta.chave,
        "foto_sha256": (hashlib.sha256(alerta.foto_bytes).hexdigest()
                        if alerta.foto_bytes else None),
        "dry_run": dry_run,
    }
    if supressor.ja_alertado(alerta):
        registro["resultado"] = "suprimido_duplicata"
        log.registrar(registro)
        return registro
    if dry_run:
        registro["resultado"] = "simulado_dry_run"
        registro["texto"] = alerta.texto()
        log.registrar(registro)
        return registro
    resultados = []
    for cliente in clientes:
        try:
            resultados.append(cliente.enviar(alerta))
        except Exception as exc:  # noqa: BLE001 - canal fora não derruba o outro
            resultados.append({"canal": type(cliente).__name__, "ok": False,
                               "erro": f"{type(exc).__name__}: {exc}"})
    registro["canais"] = resultados
    registro["resultado"] = "enviado" if any(r.get("ok") for r in resultados) else "falhou"
    if registro["resultado"] == "enviado":
        supressor.registrar(alerta)
    log.registrar(registro)
    return registro
