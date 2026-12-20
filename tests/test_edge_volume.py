import pytest

from brazil_tech_mapeamentos.edge_volume import estimar_volume


def test_exemplo_do_adr():
    est = estimar_volume(500, 20)
    assert est.bytes_total == 4_500_000
    assert est.mb_total == 4.5


def test_zero_registros():
    assert estimar_volume(0, 0).bytes_total == 0


def test_negativo_rejeitado():
    with pytest.raises(ValueError):
        estimar_volume(-1, 0)
