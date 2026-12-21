from brazil_tech_mapeamentos.ledger_area import AreaLedger, ganho_perda_ha


def test_indeterminada_nao_planta():
    a = AreaLedger(id="x", classe="area_verde", area_ha=1.0, ano=2025)
    assert a.validar() == []
    assert a.candidata_floresta_bolso() is False


def test_titularidade_sem_fonte_rejeitada():
    a = AreaLedger(
        id="x", classe="area_verde", area_ha=1.0, ano=2025,
        titularidade="publica_por_afetacao", destinacao="verde_lazer",
    )
    assert a.validar() != []
    assert a.candidata_floresta_bolso() is False


def test_verde_lazer_publica_candidata():
    a = AreaLedger(
        id="ipes-av1", classe="area_verde", area_ha=13.53, ano=2020,
        titularidade="publica_por_afetacao", destinacao="verde_lazer",
        fonte_documento="Decreto 7.833/2020",
    )
    assert a.validar() == []
    assert a.candidata_floresta_bolso() is True


def test_institucional_e_app_nao_candidatas():
    for dest in ("institucional", "APP"):
        a = AreaLedger(
            id="x", classe="area", area_ha=1.0, ano=2020,
            titularidade="publica_por_afetacao", destinacao=dest,
            fonte_documento="Decreto 7.884/2020",
        )
        assert a.candidata_floresta_bolso() is False


def test_ganho_perda():
    assert ganho_perda_ha({1985: 3166.3, 2025: 2610.0}, 1985, 2025) == -556.3
    assert ganho_perda_ha({1985: 1.0}, 1985, 2025) is None
