#!/usr/bin/env python3
"""Benchmark no aparelho — Redmi Note 15 (medição real, nunca simulada).

Mede inferência ONNX sustentada no alvo de 2 fps em resolução reduzida
(320/416), latência p50/p95, aquecimento (zonas térmicas/bateria) e consumo
(bateria % e, se o aparelho expuser, corrente). Rodar NO aparelho (Termux)
ou em qualquer máquina só para conferir sintaxe — resultado fora do Redmi
NÃO prova tempo real no aparelho (docs/adr_edge_first.md).

Uso no aparelho:
  python3 benchmark_redmi_note15.py best_f12_320_int8dyn.onnx --duracao 300
  python3 benchmark_redmi_note15.py best_f12_416.onnx --duracao 300 --threads 4

Saída: JSON em stdout e em benchmark_<modelo>_<data>.json ao lado do script.
Critério declarado: fps sustentado >= 2,0 com p95 de latência <= 500 ms.
Pré/pós-processamento de câmera/tracking NÃO estão incluídos — medir à parte
na rota real; este script isola a inferência.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import subprocess
import time
from datetime import datetime, timezone

import numpy as np


def ler(caminho: str) -> str | None:
    try:
        with open(caminho) as fh:
            return fh.read().strip()
    except OSError:
        return None


def termicas() -> dict:
    """Temperaturas expostas pelo kernel (Android/Linux); vazio se bloqueado."""
    out = {}
    base = "/sys/class/thermal"
    if os.path.isdir(base):
        for nome in sorted(os.listdir(base)):
            if nome.startswith("thermal_zone"):
                tipo = ler(f"{base}/{nome}/type") or nome
                bruto = ler(f"{base}/{nome}/temp")
                if bruto:
                    try:
                        valor = float(bruto)
                        out[tipo] = round(valor / 1000 if valor > 200 else valor, 1)
                    except ValueError:
                        pass
    return out


def bateria() -> dict:
    """termux-battery-status (Termux:API) ou /sys/class/power_supply."""
    try:
        saida = subprocess.run(
            ["termux-battery-status"], capture_output=True, text=True, timeout=10
        )
        if saida.returncode == 0:
            dados = json.loads(saida.stdout)
            return {
                "percentual": dados.get("percentage"),
                "temperatura_c": dados.get("temperature"),
                "status": dados.get("status"),
                "fonte": "termux-battery-status",
            }
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        pass
    nivel = ler("/sys/class/power_supply/battery/capacity")
    temp = ler("/sys/class/power_supply/battery/temp")
    corrente = ler("/sys/class/power_supply/battery/current_now")
    return {
        "percentual": int(nivel) if nivel and nivel.isdigit() else None,
        "temperatura_c": round(int(temp) / 10, 1) if temp and temp.lstrip("-").isdigit() else None,
        "corrente_ua": int(corrente) if corrente and corrente.lstrip("-").isdigit() else None,
        "fonte": "/sys/class/power_supply" if nivel else "indisponivel",
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("modelo", help="arquivo .onnx (privado, fora do repo público)")
    ap.add_argument("--duracao", type=float, default=300, help="segundos de medição sustentada (padrão 300)")
    ap.add_argument("--fps-alvo", type=float, default=2.0)
    ap.add_argument("--threads", type=int, default=2)
    args = ap.parse_args()

    import onnxruntime as ort  # import tardio: --help funciona sem o pacote

    with open(args.modelo, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    opcoes = ort.SessionOptions()
    opcoes.intra_op_num_threads = args.threads
    opcoes.inter_op_num_threads = 1
    sessao = ort.InferenceSession(args.modelo, opcoes, providers=["CPUExecutionProvider"])
    entrada = sessao.get_inputs()[0]
    forma = [d if isinstance(d, int) else 1 for d in entrada.shape]
    x = np.random.RandomState(0).rand(*forma).astype(np.float32)

    for _ in range(5):  # aquecimento do runtime, fora da medição
        sessao.run(None, {entrada.name: x})

    inicio_bateria, inicio_termicas = bateria(), termicas()
    periodo = 1.0 / args.fps_alvo
    latencias_ms: list[float] = []
    amostras_termicas = []
    t_inicio = time.perf_counter()
    proximo = t_inicio
    proxima_amostra = t_inicio
    while time.perf_counter() - t_inicio < args.duracao:
        agora = time.perf_counter()
        if agora < proximo:
            time.sleep(min(proximo - agora, 0.05))
            continue
        t0 = time.perf_counter()
        sessao.run(None, {entrada.name: x})
        latencias_ms.append((time.perf_counter() - t0) * 1000)
        proximo += periodo
        if proximo < time.perf_counter() - periodo:  # atrasou >1 quadro: ressincroniza e conta no fps real
            proximo = time.perf_counter()
        if time.perf_counter() >= proxima_amostra:
            amostras_termicas.append(
                {"t_s": round(time.perf_counter() - t_inicio, 1), "termicas_c": termicas(), "bateria": bateria()}
            )
            proxima_amostra += 30

    decorrido = time.perf_counter() - t_inicio
    arr = np.array(latencias_ms)
    resultado = {
        "medido_em": datetime.now(timezone.utc).isoformat(),
        "aparelho_declarado": "PENDENTE_CONFIRMAR_REDMI_NOTE_15",
        "plataforma": platform.platform(),
        "modelo": os.path.basename(args.modelo),
        "modelo_sha256": sha,
        "modelo_bytes": os.path.getsize(args.modelo),
        "entrada": entrada.shape,
        "threads": args.threads,
        "fps_alvo": args.fps_alvo,
        "duracao_s": round(decorrido, 1),
        "quadros": len(latencias_ms),
        "fps_sustentado": round(len(latencias_ms) / decorrido, 3),
        "latencia_ms": {
            "media": round(float(arr.mean()), 1),
            "p50": round(float(np.median(arr)), 1),
            "p95": round(float(np.percentile(arr, 95)), 1),
            "max": round(float(arr.max()), 1),
        },
        "criterio_2fps": bool(len(latencias_ms) / decorrido >= args.fps_alvo and np.percentile(arr, 95) <= 500),
        "bateria_inicio": inicio_bateria,
        "bateria_fim": bateria(),
        "termicas_inicio_c": inicio_termicas,
        "amostras_30s": amostras_termicas,
        "limites": "inferência pura com entrada sintética; sem câmera, pré/pós-processo nem tracking; consumo = variação de bateria no período, não wattímetro",
    }
    nome = f"benchmark_{os.path.splitext(os.path.basename(args.modelo))[0]}_{datetime.now():%Y%m%d_%H%M%S}.json"
    with open(nome, "w") as fh:
        json.dump(resultado, fh, ensure_ascii=False, indent=1)
    print(json.dumps(resultado, ensure_ascii=False, indent=1))
    print(f"# salvo em {nome}")


if __name__ == "__main__":
    main()
