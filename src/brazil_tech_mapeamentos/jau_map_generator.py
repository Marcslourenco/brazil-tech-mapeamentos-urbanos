"""Geração de mapa Leaflet (HTML estático) de eventos georreferenciados.

Origem: desenho do ``jau_map_generator.py`` antigo do Drive (mapa de Jaú-SP
com marcadores, legenda e título), arquivo corrompido por truncamento —
nada dele foi importado ou executado. Diferenças deliberadas desta versão:

- **Sem token embutido**: só tiles do OpenStreetMap (o antigo carregava
  camadas Mapbox com token no código — purgar, nunca republicar).
- **Sem dados dummy nem pontos de referência fixos**: o mapa mostra
  exatamente os eventos recebidos; lista vazia gera mapa vazio com aviso,
  centrado em Jaú-SP. Os "landmarks" do antigo tinham coordenadas não
  verificadas e foram omitidos.
- **Sem folium/geopandas/pandas**: HTML + Leaflet via CDN gerados com a
  biblioteca padrão, para o MVP não carregar dependência pesada só para
  desenhar marcadores.
- **Conteúdo escapado**: textos vão para o HTML com ``html.escape`` e para
  o JavaScript como JSON (com ``</`` neutralizado); o popup é montado com
  ``textContent``, nunca ``innerHTML`` com dado do evento.

Uso típico::

    html = gerar_mapa_html(eventos, titulo="Rota de 14/12/2026")
    salvar_mapa_html(eventos, "mapa.html")
"""

from __future__ import annotations

import html
import json
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

from brazil_tech_mapeamentos.dedup import geohash_encode

# Centro de Jaú-SP (referência do código antigo), usado só como enquadramento
# inicial quando não há eventos ou centro explícito — não é um marcador.
CENTRO_JAU: tuple[float, float] = (-22.2967, -48.5592)
ZOOM_PADRAO = 15

_LEAFLET_CSS = "https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
_LEAFLET_JS = "https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"
_TILES_OSM = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
_ATRIBUICAO_OSM = (
    '&copy; <a href="https://www.openstreetmap.org/copyright">'
    "OpenStreetMap</a> contributors"
)

# Cores por status conhecido; status novo cai na cor padrão e entra na
# legenda mesmo assim (status é texto livre do pipeline, não enum fechado).
CORES_STATUS: dict[str, str] = {
    "novo": "#d32f2f",
    "critico": "#b71c1c",
    "confirmado": "#ef6c00",
    "em_analise": "#f9a825",
    "resolvido": "#2e7d32",
    "descartado": "#757575",
}
_COR_PADRAO = "#1565c0"


@dataclass(frozen=True)
class EventoMapa:
    """Evento georreferenciado a exibir no mapa."""

    id: str
    classe_id: str
    latitude: float
    longitude: float
    status: str = "novo"
    confianca: float | None = None
    titulo: str = ""
    descricao: str = ""

    def __post_init__(self) -> None:
        if not self.id:
            raise ValueError("id vazio")
        if not self.classe_id:
            raise ValueError("classe_id vazio")
        if not self.status:
            raise ValueError("status vazio")
        # Reaproveita a validação de intervalo do dedup (levanta ValueError).
        geohash_encode(self.latitude, self.longitude, precisao=1)
        if self.confianca is not None and not 0.0 <= self.confianca <= 1.0:
            raise ValueError(f"confianca fora de [0, 1]: {self.confianca}")

    @property
    def cor(self) -> str:
        return CORES_STATUS.get(self.status, _COR_PADRAO)

    def _para_json(self) -> dict[str, object]:
        return {
            "id": self.id,
            "classe_id": self.classe_id,
            "lat": self.latitude,
            "lon": self.longitude,
            "status": self.status,
            "confianca": self.confianca,
            "titulo": self.titulo,
            "descricao": self.descricao,
            "cor": self.cor,
        }


def _json_seguro(dados: object) -> str:
    """JSON para embutir em <script> sem fechar a tag nem quebrar a string."""
    texto = json.dumps(dados, ensure_ascii=False)
    return (
        texto.replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _legenda_html(eventos: Sequence[EventoMapa]) -> str:
    """Legenda só com os status presentes, na ordem de primeira aparição."""
    vistos: dict[str, str] = {}
    for evento in eventos:
        vistos.setdefault(evento.status, evento.cor)
    if not vistos:
        return ""
    itens = "".join(
        '<div class="legenda-item">'
        f'<span class="legenda-cor" style="background:{html.escape(cor, quote=True)}">'
        f"</span>{html.escape(status)}</div>"
        for status, cor in vistos.items()
    )
    return f'<div class="legenda"><strong>Status</strong>{itens}</div>'


def gerar_mapa_html(
    eventos: Iterable[EventoMapa],
    titulo: str = "Mapeamento Urbano — Jaú-SP",
    centro: tuple[float, float] | None = None,
    zoom: int = ZOOM_PADRAO,
) -> str:
    """Devolve o HTML completo do mapa Leaflet com os eventos dados.

    Com eventos e sem ``centro`` explícito, o mapa enquadra todos os
    marcadores (``fitBounds``). Sem eventos, centra em Jaú-SP e mostra o
    aviso de mapa vazio — nenhum marcador fictício é criado.
    """
    lista = list(eventos)
    if centro is not None:
        geohash_encode(centro[0], centro[1], precisao=1)  # valida intervalo
    centro_mapa = centro or CENTRO_JAU
    enquadrar = bool(lista) and centro is None

    aviso = (
        '<div class="aviso">Nenhum evento para exibir.</div>' if not lista else ""
    )
    dados_json = _json_seguro([evento._para_json() for evento in lista])
    titulo_esc = html.escape(titulo)

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo_esc}</title>
<link rel="stylesheet" href="{_LEAFLET_CSS}">
<style>
  html, body {{ margin: 0; height: 100%; font-family: sans-serif; }}
  #mapa {{ height: 100%; }}
  .titulo {{ position: absolute; top: 10px; left: 50px; z-index: 1000;
    background: rgba(255,255,255,.9); padding: 6px 12px; border-radius: 5px;
    font-size: 16px; font-weight: bold; }}
  .legenda {{ position: absolute; bottom: 24px; right: 10px; z-index: 1000;
    background: rgba(255,255,255,.9); padding: 8px 10px; border-radius: 5px;
    font-size: 12px; }}
  .legenda-item {{ display: flex; align-items: center; margin-top: 4px; }}
  .legenda-cor {{ width: 14px; height: 14px; border-radius: 50%;
    margin-right: 6px; display: inline-block; }}
  .aviso {{ position: absolute; top: 56px; left: 50px; z-index: 1000;
    background: rgba(255,255,255,.9); padding: 6px 12px; border-radius: 5px;
    font-size: 14px; }}
</style>
</head>
<body>
<div class="titulo">{titulo_esc}</div>
{aviso}
{_legenda_html(lista)}
<div id="mapa"></div>
<script src="{_LEAFLET_JS}"></script>
<script>
"use strict";
const eventos = {dados_json};
const mapa = L.map("mapa").setView([{centro_mapa[0]!r}, {centro_mapa[1]!r}], {int(zoom)});
L.tileLayer("{_TILES_OSM}", {{
  maxZoom: 19,
  attribution: '{_ATRIBUICAO_OSM}'
}}).addTo(mapa);

function linha(rotulo, valor) {{
  const div = document.createElement("div");
  const forte = document.createElement("strong");
  forte.textContent = rotulo + ": ";
  div.appendChild(forte);
  div.appendChild(document.createTextNode(valor));
  return div;
}}

const pontos = [];
for (const evento of eventos) {{
  const popup = document.createElement("div");
  const cabecalho = document.createElement("strong");
  cabecalho.textContent = evento.titulo || evento.classe_id;
  popup.appendChild(cabecalho);
  popup.appendChild(linha("ID", evento.id));
  popup.appendChild(linha("Classe", evento.classe_id));
  popup.appendChild(linha("Status", evento.status));
  if (evento.confianca !== null) {{
    popup.appendChild(linha("Confiança", Math.round(evento.confianca * 100) + "%"));
  }}
  if (evento.descricao) {{
    popup.appendChild(linha("Descrição", evento.descricao));
  }}
  popup.appendChild(linha("Coordenadas",
    evento.lat.toFixed(6) + ", " + evento.lon.toFixed(6)));
  L.circleMarker([evento.lat, evento.lon], {{
    radius: 8, color: evento.cor, fillColor: evento.cor, fillOpacity: 0.7
  }}).addTo(mapa).bindPopup(popup);
  pontos.push([evento.lat, evento.lon]);
}}
if ({str(enquadrar).lower()} && pontos.length > 0) {{
  mapa.fitBounds(pontos, {{ padding: [30, 30] }});
}}
</script>
</body>
</html>
"""


def salvar_mapa_html(
    eventos: Iterable[EventoMapa],
    caminho: str | Path,
    titulo: str = "Mapeamento Urbano — Jaú-SP",
    centro: tuple[float, float] | None = None,
    zoom: int = ZOOM_PADRAO,
) -> Path:
    """Gera o mapa e grava em ``caminho`` (cria diretórios). Devolve o Path."""
    destino = Path(caminho)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        gerar_mapa_html(eventos, titulo=titulo, centro=centro, zoom=zoom),
        encoding="utf-8",
    )
    return destino
