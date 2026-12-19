"""Testes sintéticos F5 — transporte mock, nenhum envio real, tokens fictícios."""

import json

import pytest

from brazil_tech_mapeamentos.alertas import (
    AVISO,
    AlertaCritico,
    ClienteTelegram,
    ClienteWhatsApp,
    LogAuditoria,
    SupressorDuplicatas,
    despachar,
)


class TransporteMock:
    def __init__(self, status=200):
        self.status = status
        self.chamadas = []

    def __call__(self, url, _headers, corpo):
        self.chamadas.append((url, _headers, corpo))
        return self.status, b'{"ok":true}'


def alerta(**kw):
    base = {"classe_id": "arvore_caida", "confianca": 0.87, "lat": -22.2937,
            "lon": -48.5579, "foto_bytes": b"\xff\xd8jpeg-sintetico",
            "id_evento": "evt-sintetico-1"}
    return AlertaCritico(**{**base, **kw})


def test_texto_critico_tem_confianca_e_aviso():
    texto = alerta().texto()
    assert "87%" in texto and AVISO in texto and "arvore_caida" in texto


def test_telegram_foto_multipart_sem_token_no_corpo():
    mock = TransporteMock()
    cliente = ClienteTelegram("TOKEN-FICTICIO", "123", mock)
    resultado = cliente.enviar(alerta())
    url, _headers, corpo = mock.chamadas[0]
    assert resultado["ok"] and url.endswith("/sendPhoto")
    assert b"jpeg-sintetico" in corpo and AVISO.encode() in corpo
    assert b"TOKEN-FICTICIO" not in corpo  # token só na URL da API, nunca no log/corpo


def test_whatsapp_texto_e_foto_url():
    mock = TransporteMock()
    cliente = ClienteWhatsApp("TOKEN-FICTICIO", "999", "5514900000000", mock)
    cliente.enviar(alerta(foto_bytes=None))
    payload = json.loads(mock.chamadas[0][2])
    assert payload["type"] == "text" and AVISO in payload["text"]["body"]
    cliente.enviar(alerta(foto_url="https://exemplo.invalid/foto.jpg"))
    payload = json.loads(mock.chamadas[1][2])
    assert payload["type"] == "image" and "87%" in payload["image"]["caption"]


def test_sem_tokens_recusa(monkeypatch):
    for var in ("TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "WHATSAPP_TOKEN",
                "WHATSAPP_PHONE_NUMBER_ID", "WHATSAPP_DESTINO"):
        monkeypatch.delenv(var, raising=False)
    with pytest.raises(ValueError):
        ClienteTelegram.do_ambiente()
    with pytest.raises(ValueError):
        ClienteWhatsApp.do_ambiente()


def test_dry_run_nao_envia_e_audita(tmp_path):
    mock = TransporteMock()
    log = LogAuditoria(tmp_path / "auditoria.jsonl")
    registro = despachar(alerta(), [ClienteTelegram("T", "1", mock)],
                         SupressorDuplicatas(), log, dry_run=True)
    assert registro["resultado"] == "simulado_dry_run" and mock.chamadas == []
    linhas = (tmp_path / "auditoria.jsonl").read_text().strip().splitlines()
    assert json.loads(linhas[0])["foto_sha256"]  # hash, nunca a foto/token


def test_supressao_duplicata_e_persistencia(tmp_path):
    mock = TransporteMock()
    log = LogAuditoria(tmp_path / "auditoria.jsonl")
    supressor = SupressorDuplicatas(tmp_path / "estado.json")
    cliente = ClienteTelegram("T", "1", mock)
    r1 = despachar(alerta(), [cliente], supressor, log, dry_run=False)
    r2 = despachar(alerta(), [cliente], supressor, log, dry_run=False)
    assert r1["resultado"] == "enviado" and r2["resultado"] == "suprimido_duplicata"
    assert len(mock.chamadas) == 1
    # estado recarregado do disco continua suprimindo
    r3 = despachar(alerta(), [cliente], SupressorDuplicatas(tmp_path / "estado.json"),
                   log, dry_run=False)
    assert r3["resultado"] == "suprimido_duplicata"


def test_falha_de_um_canal_nao_derruba_outro(tmp_path):
    def transporte_quebrado(url, _headers, corpo):
        raise ConnectionError("sintético")

    log = LogAuditoria(tmp_path / "auditoria.jsonl")
    registro = despachar(
        alerta(),
        [ClienteTelegram("T", "1", transporte_quebrado),
         ClienteWhatsApp("T", "9", "5514900000000", TransporteMock())],
        SupressorDuplicatas(), log, dry_run=False)
    assert registro["resultado"] == "enviado" and len(registro["canais"]) == 2
