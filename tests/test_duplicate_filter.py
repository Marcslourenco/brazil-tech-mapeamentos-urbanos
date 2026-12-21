from datetime import datetime, timedelta, timezone

import pytest

from brazil_tech_mapeamentos.duplicate_filter import (
    ConfigFiltro,
    Deteccao,
    chave_evento,
    distancia_m,
    filtrar_duplicados,
)

# Jaú-SP, referência aproximada do centro.
JAU_LAT, JAU_LON = -22.2967, -48.5592
T0 = datetime(2026, 12, 14, 8, 0, tzinfo=timezone.utc)


def det(id_, classe="buraco_asfalto", dlat=0.0, dlon=0.0, quando=T0, **kw):
    return Deteccao(
        id=id_,
        classe_id=classe,
        latitude=JAU_LAT + dlat,
        longitude=JAU_LON + dlon,
        timestamp=quando,
        **kw,
    )


def test_mesmo_local_e_classe_no_dia_seguinte_e_duplicado():
    # ~3 m ao norte, 25 h depois: estouraria a janela antiga de 24 h,
    # mas o dedup do MVP é entre dias (padrão 168 h).
    a = det("a")
    b = det("b", dlat=0.000027, quando=T0 + timedelta(hours=25))
    resultado = filtrar_duplicados([b, a])  # ordem de entrada não importa
    assert [d.id for d in resultado.unicos] == ["a"]
    assert len(resultado.duplicados) == 1
    dup = resultado.duplicados[0]
    assert dup.deteccao.id == "b"
    assert dup.duplicado_de == "a"
    assert dup.motivo == "proximidade"
    assert dup.distancia_m == pytest.approx(3.0, abs=0.5)
    assert dup.delta_tempo_s == 25 * 3600


def test_classe_diferente_no_mesmo_local_nao_e_duplicado():
    resultado = filtrar_duplicados([det("a"), det("b", classe="mato_alto")])
    assert len(resultado.unicos) == 2
    assert resultado.duplicados == ()


def test_longe_ou_fora_da_janela_nao_e_duplicado():
    longe = det("longe", dlat=0.001)  # ~111 m
    tarde = det("tarde", quando=T0 + timedelta(days=30))
    resultado = filtrar_duplicados([det("a"), longe, tarde])
    assert {d.id for d in resultado.unicos} == {"a", "longe", "tarde"}
    assert resultado.duplicados == ()


def test_parametros_antigos_5m_24h_sao_configuraveis():
    config = ConfigFiltro(distancia_max_m=5, janela_horas=24)
    a = det("a")
    b = det("b", dlat=0.000027, quando=T0 + timedelta(hours=25))
    assert len(filtrar_duplicados([a, b], config).unicos) == 2
    c = det("c", dlat=0.000027, quando=T0 + timedelta(hours=23))
    assert len(filtrar_duplicados([a, c], config).duplicados) == 1


def test_hash_de_conteudo_duplica_mesmo_longe_e_tarde():
    a = det("a", hash_conteudo="abc123")
    b = det("b", dlat=0.05, quando=T0 + timedelta(days=90), hash_conteudo="abc123")
    resultado = filtrar_duplicados([a, b])
    assert [d.id for d in resultado.unicos] == ["a"]
    assert resultado.duplicados[0].motivo == "hash_conteudo"


def test_hash_igual_classe_diferente_nao_duplica():
    a = det("a", hash_conteudo="abc123")
    b = det("b", classe="mato_alto", hash_conteudo="abc123")
    assert len(filtrar_duplicados([a, b]).unicos) == 2


def test_hash_pode_ser_desligado_e_vazio_e_ignorado():
    a = det("a", hash_conteudo="abc123")
    b = det("b", dlat=0.05, hash_conteudo="abc123")
    config = ConfigFiltro(usar_hash_conteudo=False)
    assert len(filtrar_duplicados([a, b], config).unicos) == 2
    c = det("c", hash_conteudo="")
    d = det("d", dlat=0.05, hash_conteudo="")
    assert len(filtrar_duplicados([c, d]).unicos) == 2


def test_cadeia_nao_funde_vizinhos_em_serie():
    # b duplica de a (~8 m); c está a ~16 m de a (fora do limiar) e só
    # perto de b, que é duplicado e não vira representante: c é único.
    a = det("a")
    b = det("b", dlat=0.000072, quando=T0 + timedelta(hours=1))
    c = det("c", dlat=0.000144, quando=T0 + timedelta(hours=2))
    resultado = filtrar_duplicados([a, b, c])
    assert [d.id for d in resultado.unicos] == ["a", "c"]
    assert [d.deteccao.id for d in resultado.duplicados] == ["b"]


def test_limiar_grande_continua_correto_sem_balde():
    config = ConfigFiltro(distancia_max_m=2000)
    a = det("a")
    b = det("b", dlat=0.01)  # ~1,1 km, outra célula de geohash 6
    resultado = filtrar_duplicados([a, b], config)
    assert len(resultado.duplicados) == 1


def test_distancia_conhecida_e_resumo():
    a, b = det("a"), det("b", dlat=0.001)
    assert distancia_m(a, b) == pytest.approx(111.2, abs=1.0)
    assert distancia_m(a, a) == 0.0
    resultado = filtrar_duplicados([det("x"), det("y")])
    assert resultado.resumo() == {
        "total": 2,
        "unicos": 1,
        "duplicados": 1,
        "percentual_duplicados": 50.0,
    }
    assert filtrar_duplicados([]).resumo()["percentual_duplicados"] == 0.0


def test_chave_evento_integra_com_dedup():
    chave = chave_evento(det("a"))
    geohash, classe, janela = chave.split(":")
    assert len(geohash) == 7
    assert classe == "buraco_asfalto"
    assert janela.isdigit()


def test_timestamp_naive_e_tratado_como_utc():
    a = det("a", quando=datetime(2026, 12, 14, 8, 0))  # noqa: DTZ001
    b = det("b", quando=T0 + timedelta(hours=1))  # aware
    assert len(filtrar_duplicados([a, b]).duplicados) == 1


def test_entradas_invalidas():
    with pytest.raises(ValueError):
        det("a", dlat=200.0)  # latitude fora do intervalo
    with pytest.raises(ValueError):
        det("a", confianca=1.5)
    with pytest.raises(ValueError):
        det("")
    with pytest.raises(ValueError, match="id repetido"):
        filtrar_duplicados([det("a"), det("a", dlat=0.01)])
    with pytest.raises(ValueError):
        ConfigFiltro(distancia_max_m=-1)
    with pytest.raises(ValueError):
        ConfigFiltro(janela_horas=-1)
