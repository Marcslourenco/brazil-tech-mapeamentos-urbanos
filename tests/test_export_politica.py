import pytest

from brazil_tech_mapeamentos.export_politica import (
    REFERENCIAS,
    agregar_faces,
    banda_ge3,
    relatorio_instrumento,
)
from brazil_tech_mapeamentos.schema_evento import RegistroEvento, export_csv


def test_banda_ge3():
    assert [banda_ge3(n) for n in (0, 2, 3, 4, 5)] == [False, False, True, True, True]
    with pytest.raises(ValueError):
        banda_ge3(-1)


def test_agregar_denominador_e_sem_dado():
    faces = [{"contagem_face": 0, "moradores": 10},
             {"contagem_face": 2, "moradores": 10},
             {"contagem_face": 3, "moradores": 20},
             {"contagem_face": 7, "moradores": 20},
             {"contagem_face": None, "moradores": 99}]
    a = agregar_faces(faces)
    assert a["denominador_faces_com_dado"] == 4
    assert a["denominador_moradores_com_dado"] == 60
    assert a["ge3"]["faces"] == 2 and a["ge3"]["pct_faces"] == 50.0
    assert a["ge3"]["pct_moradores"] == pytest.approx(66.67)
    assert a["sem_dado"]["faces"] == 1  # nunca banda 0
    assert "NÃO COMPARAR" in a["comparacao_nacional"]


def test_relatorio_sem_comparacao_nacional():
    a = agregar_faces([{"contagem_face": 3, "moradores": 5}])
    r = relatorio_instrumento(a)
    assert ">=3 (3-4 + >=5)" in r and "Não comparar" in r
    assert "INDÍCIO" in r and "divergente" in r
    assert REFERENCIAS["planau_baseline_pct"] is None


def test_export_csv_ge3():
    r = RegistroEvento(id_evento="e1", classe_id="arvore_media", lat=-22.3,
                       lon=-48.5, contagem_face=4)
    assert "banda_ibge_ge3" in export_csv([r])
    assert r.propriedades()["banda_ibge_ge3"] is True
