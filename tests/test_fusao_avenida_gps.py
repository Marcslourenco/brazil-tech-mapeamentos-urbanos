"""Testes da fusao avenida com estacao GPS (funcoes puras, sem dado privado)."""
import importlib.util
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "tools" / "fusao_avenida_gps_2026-12-25.py"
spec = importlib.util.spec_from_file_location("fusao_avenida", P)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def det(t, est, cx, lado, conf=0.5):
    return {"t": t, "estacao_m": est, "cx": cx, "lado": lado,
            "conf_f": conf, "trecho2": m.trecho(t)}


def test_haversine_e_trecho():
    assert 110_000 < m.haversine_m((0, 0), (1, 0)) < 112_000
    assert m.trecho(10) == "0-45s"
    assert m.trecho(100) == "45-185s"
    assert m.trecho(200) == "185-290.9s"


def test_centro_indeterminado_resolve_pelo_lateral():
    dets = [det(0, 0, 0.5, "centro"), det(0.5, 4, 0.3, "esquerda"),
            det(1.0, 8, 0.15, "esquerda")]
    tracks, _ = m.rastrear(dets, 12.0)
    assert len(tracks) == 1
    assert m.lado_resolvido(tracks[0]) == "esquerda"
    r = m.resumir(tracks, 0)
    assert r["total"]["piso"] == 1 and r["total"]["pontual"] == 1


def test_lados_opostos_nao_juntam_e_clusters():
    dets = [det(0, 0, 0.1, "esquerda"), det(0.5, 4, 0.9, "direita")]
    tracks, _ = m.rastrear(dets, 12.0)
    assert len(tracks) == 2
    rows = [det(0, 0, 0.1, "esquerda"), det(1, 10, 0.1, "esquerda"),
            det(2, 100, 0.1, "esquerda")]
    assert [len(c) for c in m.clusters(rows)] == [2, 1]
