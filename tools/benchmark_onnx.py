#!/usr/bin/env python3
"""Benchmark de inferência ONNX (proxy). Pesos ficam fora do repo público.

Uso: python3 tools/benchmark_onnx.py /caminho/best.onnx [--threads 1] [--n 30]
Mede só inferência pura com entrada sintética; não mede câmera, tracking,
aquecimento nem consumo. Resultado em VM/servidor NÃO prova tempo real em
aparelho — ver docs/adr_edge_first.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time

import numpy as np
import onnxruntime as ort


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("modelo")
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--n", type=int, default=30)
    args = ap.parse_args()

    with open(args.modelo, "rb") as fh:
        dados = fh.read()
    so = ort.SessionOptions()
    so.intra_op_num_threads = args.threads
    so.inter_op_num_threads = 1
    sessao = ort.InferenceSession(
        args.modelo, so, providers=["CPUExecutionProvider"]
    )
    entrada = sessao.get_inputs()[0]
    forma = [d if isinstance(d, int) else 1 for d in entrada.shape]
    x = np.random.RandomState(0).rand(*forma).astype(np.float32)
    for _ in range(3):
        sessao.run(None, {entrada.name: x})
    tempos = []
    for _ in range(args.n):
        t0 = time.perf_counter()
        sessao.run(None, {entrada.name: x})
        tempos.append((time.perf_counter() - t0) * 1000)
    arr = np.array(tempos)
    print(json.dumps({
        "modelo_bytes": os.path.getsize(args.modelo),
        "sha256": hashlib.sha256(dados).hexdigest(),
        "entrada": entrada.shape,
        "threads": args.threads,
        "n": args.n,
        "media_ms": round(float(arr.mean()), 1),
        "p50_ms": round(float(np.median(arr)), 1),
        "p95_ms": round(float(np.percentile(arr, 95)), 1),
        "fps_media": round(1000 / float(arr.mean()), 2),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
