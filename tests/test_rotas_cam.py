import json

import pytest

from brazil_tech_mapeamentos.rotas_cam import FaceObservada, gerar_rotas_cam


def test_nulo_nao_vira_zero():
    face = FaceObservada(id_face="1", data_passada="2026-12-23T10:00:00-03:00")
    dados = json.loads(gerar_rotas_cam([face], "3525300"))
    assert dados["faces"][0]["faixa_arvores"] is None
    assert dados["faces"][0]["boca_lobo"] is None


def test_faixa_fora_da_regua_ibge_rejeitada():
    face = FaceObservada(
        id_face="1", data_passada="2026-12-23T10:00:00-03:00", faixa_arvores="7"
    )
    with pytest.raises(ValueError):
        gerar_rotas_cam([face], "3525300")
