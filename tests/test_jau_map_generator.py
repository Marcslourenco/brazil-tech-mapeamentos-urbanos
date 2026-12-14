import pytest

from brazil_tech_mapeamentos.jau_map_generator import (
    CENTRO_JAU,
    EventoMapa,
    gerar_mapa_html,
    salvar_mapa_html,
)

JAU_LAT, JAU_LON = CENTRO_JAU


def evento(id_="evt-1", **kw):
    base = {
        "id": id_,
        "classe_id": "buraco_asfalto",
        "latitude": JAU_LAT,
        "longitude": JAU_LON,
    }
    base.update(kw)
    return EventoMapa(**base)


def test_mapa_com_eventos_tem_leaflet_osm_e_sem_token():
    html = gerar_mapa_html(
        [evento(status="critico", confianca=0.87, titulo="Buraco na Av. Central")]
    )
    assert "leaflet@1.9.4" in html
    assert "tile.openstreetmap.org" in html
    assert "openstreetmap.org/copyright" in html  # atribuição OSM
    assert "mapbox" not in html.lower()
    assert "access_token" not in html
    assert "Buraco na Av. Central" in html
    assert "fitBounds" in html  # enquadra os eventos sem centro explícito
    assert "Nenhum evento" not in html


def test_mapa_vazio_sem_marcador_dummy():
    html = gerar_mapa_html([])
    assert "Nenhum evento para exibir." in html
    assert "const eventos = [];" in html
    assert str(CENTRO_JAU[0]) in html  # centrado em Jaú, sem marcador fictício
    assert "stop sign" not in html


def test_conteudo_malicioso_e_escapado():
    malicioso = evento(
        titulo='</script><script>alert("x")</script>',
        descricao="<img src=x onerror=alert(1)>",
        status='"><svg onload=alert(2)>',
    )
    html = gerar_mapa_html([malicioso], titulo="<b>Título</b>")
    # O fechamento de script do dado não pode aparecer literal no HTML.
    assert "</script><script>alert" not in html
    assert "\\u003c/script\\u003e" in html  # neutralizado no JSON
    assert "<img src=x" not in html  # < escapado como \u003c no JSON
    assert "&lt;b&gt;Título&lt;/b&gt;" in html  # título escapado
    assert '"><svg' not in html  # status escapado na legenda
    assert "textContent" in html  # popup sem innerHTML com dado do evento
    assert "innerHTML" not in html


def test_legenda_so_com_status_presentes():
    html = gerar_mapa_html(
        [evento("a", status="novo"), evento("b", status="resolvido"),
         evento("c", status="novo")]
    )
    assert html.count('class="legenda-item"') == 2
    assert ">novo<" in html
    assert ">resolvido<" in html
    assert ">critico<" not in html


def test_status_desconhecido_usa_cor_padrao_e_entra_na_legenda():
    html = gerar_mapa_html([evento(status="aguardando_peca")])
    assert ">aguardando_peca<" in html
    assert "#1565c0" in html


def test_centro_explicito_desliga_enquadramento():
    html = gerar_mapa_html([evento()], centro=(-22.30, -48.56), zoom=13)
    assert "setView([-22.3, -48.56], 13)" in html
    assert "if (false" in html


def test_salvar_mapa_cria_diretorios(tmp_path):
    destino = tmp_path / "sub" / "mapa.html"
    retorno = salvar_mapa_html([evento()], destino)
    assert retorno == destino
    conteudo = destino.read_text(encoding="utf-8")
    assert conteudo.startswith("<!DOCTYPE html>")
    assert "buraco_asfalto" in conteudo


def test_entradas_invalidas():
    with pytest.raises(ValueError):
        evento(latitude=91.0)
    with pytest.raises(ValueError):
        evento(confianca=-0.1)
    with pytest.raises(ValueError):
        evento(classe_id="")
    with pytest.raises(ValueError):
        evento(status="")
    with pytest.raises(ValueError):
        gerar_mapa_html([], centro=(200.0, 0.0))
