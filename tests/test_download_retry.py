import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from brazil_tech_mapeamentos.download_retry import (  # noqa: E402
    ClienteDownload, retry_after_ms)


def cliente(respostas, esperas, **kw):
    fila = list(respostas)

    def abrir(url, headers):
        return fila.pop(0)
    return ClienteDownload(abrir=abrir, dormir=esperas.append,
                           min_request_interval_ms=0, **kw)


def test_retry_after_tem_prioridade_sobre_backoff():
    esperas = []
    c = cliente([(429, {"Retry-After": "2"}, b""), (200, {}, b"ok")], esperas)
    r = c.get("https://exemplo.invalid/x")
    assert r.status == 200 and r.corpo == b"ok"
    assert esperas == [2.0]
    assert r.tentativas[0].espera_ms == 2000


def test_backoff_exponencial_sem_retry_after():
    esperas = []
    c = cliente([(503, {}, b""), (503, {}, b""), (200, {}, b"ok")], esperas)
    assert c.get("https://exemplo.invalid/x").status == 200
    assert esperas == [1.0, 2.0]


def test_esgota_max_retries_e_devolve_429():
    esperas = []
    c = cliente([(429, {}, b"")] * 5, esperas)
    r = c.get("https://exemplo.invalid/x")
    assert r.status == 429 and len(r.tentativas) == 5


def test_status_sem_retry_nao_repete():
    esperas = []
    c = cliente([(404, {}, b"nao")], esperas)
    r = c.get("https://exemplo.invalid/x")
    assert r.status == 404 and len(r.tentativas) == 1 and esperas == []


def test_cache_ttl_evita_segunda_requisicao(tmp_path):
    esperas = []
    c = cliente([(200, {}, b"dados")], esperas, cache_dir=str(tmp_path))
    assert c.get("https://exemplo.invalid/x").do_cache is False
    r2 = c.get("https://exemplo.invalid/x")
    assert r2.do_cache is True and r2.corpo == b"dados"


def test_retry_after_data_http():
    ms = retry_after_ms("Sat, 19 Dec 2026 22:00:10 GMT")
    assert ms is None or ms >= 0
    assert retry_after_ms("3") == 3000
    assert retry_after_ms(None) is None
    assert retry_after_ms("lixo") is None
