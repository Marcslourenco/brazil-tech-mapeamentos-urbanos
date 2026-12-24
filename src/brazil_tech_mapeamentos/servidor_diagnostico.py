"""Backend LOCAL do modo diagnóstico (G1): HTTP da stdlib, sem dependência pesada.

Escolha declarada: HTTP simples (POST /frame, JSON com JPEG em base64)
em vez de WebSocket — testável com urllib, sem biblioteca nova, e a
latência alvo do diagnóstico é 1-3 s (não tempo real estrito). Topologias
previstas, ambas locais e custo zero:

- Hotspot do celular + notebook na mesma rede: rode com
  `--host 0.0.0.0` e aponte o PWA para `http://IP_DO_NOTEBOOK:8765/frame`.
- USB tethering: idem, pelo IP da interface USB.

Limites honestos: sem autenticação e sem TLS — só rede local do operador,
nunca expor à internet. Frame é processado em memória e descartado; a
fila de revisão (JSONL) guarda só metadados. LGPD: nada sai da rede
local; rostos/placas seguem exigindo desfoque antes de qualquer
publicação, fora deste servidor.

Degradação: se este servidor cair, o PWA continua gravando vídeo+GPS
local e enfileira os frames de diagnóstico no aparelho para processar
ao parar — estado visível na UI, nunca falha silenciosa (ver app-captura).
"""

from __future__ import annotations

import argparse
import base64
import io
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np

from .diagnostico_ao_vivo import (
    DetectorFakeSintetico,
    DetectorUltralytics,
    FilaRevisao,
    ProcessadorDiagnostico,
)

PORTA_PADRAO = 8765
MAX_CORPO_BYTES = 8 * 1024 * 1024  # frame JPEG de diagnóstico, não vídeo


def decodificar_frame(corpo: dict) -> np.ndarray:
    """JSON do PWA -> array RGB uint8 HxWx3.

    Aceita `imagem_jpeg_base64` (caminho real do PWA, decodificado com
    Pillow) ou `rgb_base64` + largura/altura (sintético de teste,
    rotulado pelo chamador). Qualquer outra forma é erro declarado.
    """
    if corpo.get("imagem_jpeg_base64"):
        from PIL import Image

        dados = base64.b64decode(corpo["imagem_jpeg_base64"], validate=True)
        imagem = Image.open(io.BytesIO(dados)).convert("RGB")
        return np.asarray(imagem, dtype=np.uint8)
    if corpo.get("rgb_base64"):
        largura, altura = int(corpo["largura"]), int(corpo["altura"])
        dados = base64.b64decode(corpo["rgb_base64"], validate=True)
        if len(dados) != largura * altura * 3:
            raise ValueError("rgb_base64 com tamanho incompativel com largura/altura")
        return np.frombuffer(dados, dtype=np.uint8).reshape(altura, largura, 3).copy()
    raise ValueError("corpo sem imagem_jpeg_base64 nem rgb_base64")


def criar_servidor(processador: ProcessadorDiagnostico, host: str = "127.0.0.1",
                   porta: int = PORTA_PADRAO) -> ThreadingHTTPServer:
    class Manipulador(BaseHTTPRequestHandler):
        def _responder(self, status: int, payload: dict) -> None:
            dados = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(dados)))
            # PWA roda em outra origem local (hotspot/file): CORS só p/ rede local.
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()
            self.wfile.write(dados)

        def do_OPTIONS(self) -> None:  # preflight do fetch do PWA
            self._responder(204, {})

        def do_GET(self) -> None:
            if self.path == "/saude":
                self._responder(200, {
                    "ok": True,
                    "modo": "diagnostico_tethered",
                    "detector": processador.detector.rotulo,
                    "aviso": "backend local de diagnostico; latencia alvo "
                             "1-3 s; nao e producao edge",
                })
            else:
                self._responder(404, {"erro": f"rota desconhecida: {self.path}"})

        def do_POST(self) -> None:
            if self.path != "/frame":
                self._responder(404, {"erro": f"rota desconhecida: {self.path}"})
                return
            tamanho = int(self.headers.get("Content-Length") or 0)
            if tamanho <= 0 or tamanho > MAX_CORPO_BYTES:
                self._responder(413, {"erro": "corpo vazio ou acima do limite"})
                return
            try:
                corpo = json.loads(self.rfile.read(tamanho).decode("utf-8"))
                frame = decodificar_frame(corpo)
                resultado = processador.processar(
                    frame,
                    frame_id=str(corpo.get("frame_id") or ""),
                    gps=corpo.get("gps") if isinstance(corpo.get("gps"), dict) else None,
                )
            except (ValueError, KeyError, json.JSONDecodeError) as exc:
                self._responder(400, {"erro": f"frame invalido: {exc}"})
                return
            self._responder(200, resultado)

        def log_message(self, formato, *args) -> None:  # sem log de frame/LGPD
            pass

    return ThreadingHTTPServer((host, porta), Manipulador)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Backend local do diagnostico ao vivo (G1). Sem pesos e "
                    "sem --detector-fake-sintetico, nao sobe: fake nunca e "
                    "fallback silencioso.")
    parser.add_argument("--host", default="127.0.0.1",
                        help="0.0.0.0 p/ hotspot/USB na rede local do operador")
    parser.add_argument("--porta", type=int, default=PORTA_PADRAO)
    parser.add_argument("--pesos", type=Path, default=None,
                        help="pesos locais do detector (privados, fora do repo)")
    parser.add_argument("--detector-fake-sintetico", action="store_true",
                        help="so p/ testar transporte/HUD; rotulado em toda saida")
    parser.add_argument("--fila-revisao", type=Path,
                        default=Path("fila_revisao_diagnostico.jsonl"))
    parser.add_argument("--bip-passageiro", action="store_true",
                        help="flag opcional: sinal pede bip ao passageiro")
    args = parser.parse_args(argv)
    if args.detector_fake_sintetico:
        detector = DetectorFakeSintetico()
    elif args.pesos is not None:
        detector = DetectorUltralytics(args.pesos)
    else:
        parser.error("informe --pesos ou --detector-fake-sintetico (rotulado)")
    processador = ProcessadorDiagnostico(
        detector=detector,
        fila=FilaRevisao(args.fila_revisao),
        bip_passageiro=args.bip_passageiro,
    )
    servidor = criar_servidor(processador, host=args.host, porta=args.porta)
    print(f"diagnostico local em http://{args.host}:{args.porta} "
          f"(detector: {detector.rotulo}); Ctrl+C para parar")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
