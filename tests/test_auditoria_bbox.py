"""Portao bbox: gabarito fixo de porte (24/12/2026) tem de reprovar."""
from brazil_tech_mapeamentos.auditoria_bbox import (
    auditar_labels,
    auditar_vazamento_split,
    ler_labels_yolo,
)


def test_gabarito_fixo_centrado_reprova():
    # Reproduz o defeito real: 60 caixas identicas por classe.
    linhas = {1: [(0.5, 0.5, 0.4, 0.5)] * 60}
    (a,) = auditar_labels(linhas)
    assert a.reprovada
    assert a.geometrias_unicas == 1
    assert a.frac_geometria_dominante == 1.0
    assert any("gabarito" in m for m in a.motivos)


def test_full_frame_reprova():
    (a,) = auditar_labels({9: [(0.5, 0.5, 1.0, 1.0)] * 30})
    assert a.reprovada and a.frac_full_frame == 1.0


def test_caixas_reais_variadas_aprovam():
    caixas = [(0.1 + 0.02 * i, 0.3 + 0.01 * i, 0.2 + 0.005 * i, 0.4)
              for i in range(40)]
    (a,) = auditar_labels({14: caixas})
    assert not a.reprovada
    assert a.geometrias_unicas == 40


def test_ler_labels_yolo():
    por_classe = ler_labels_yolo(["14 0.5 0.5 0.4 0.6\n5 0.1 0.2 0.3 0.3\n"])
    assert por_classe[14] == [(0.5, 0.5, 0.4, 0.6)]
    assert por_classe[5] == [(0.1, 0.2, 0.3, 0.3)]


def test_val_apontando_para_train_reprova():
    # Defeito real do ZIP dos portes: val: images/train.
    yaml = "train: images/train\nval: images/train\nnc: 5\n"
    motivos = auditar_vazamento_split(yaml)
    assert motivos and any("treino" in m for m in motivos)


def test_val_em_pasta_train_com_outro_prefixo_reprova():
    yaml = "train: dataset/images/train\nval: outro/images/train\n"
    assert auditar_vazamento_split(yaml)


def test_sobreposicao_de_hash_train_val_reprova():
    yaml = "train: images/train\nval: images/val\n"
    motivos = auditar_vazamento_split(yaml, {"a", "b"}, {"b", "c"})
    assert motivos and any("hash" in m for m in motivos)


def test_split_limpo_aprova():
    yaml = "train: images/train\nval: images/val\n"
    assert auditar_vazamento_split(yaml, {"a"}, {"b"}) == ()
