"""Linha B2B concessionárias — métrica copa-fio da classe galhos_fios.

Produto: proximidade/severidade copa-fio por trecho de rede, para triagem
de poda pela distribuidora. NÃO é medição de clearance normativo nem prova
de contato.

PORTÃO DE SEMÂNTICA (obrigatório antes de qualquer alerta/claim utility):
imagem monocular 2D não distingue profundidade — galho à frente ou atrás
do fio projeta igual a galho tocando o fio. Portanto:

- ``clearance_m`` = distância mínima APARENTE no plano da imagem,
  convertida por escala local (homografia do plano do solo ou escala
  informada), com incerteza declarada. Copa e fio estão acima do solo:
  a escala do solo é aproximação e a incerteza cresce com a altura —
  por isso ``incerteza_relativa_escala`` é parâmetro explícito, nunca 0
  silencioso em uso real.
- Sobreposição 2D gera ``contato_aparente_nao_confirmado``, NUNCA
  "tocando". O termo "tocando/contato confirmado" só existe com revisão
  humana registrada (``revisao_humana_confirmada=True`` + revisor).
- ``autorizar_claim_utility`` bloqueia alerta/claim externo sem revisão
  humana; triagem interna pode usar severidade sem esse portão.
- Limiares de severidade padrão são HIPÓTESE operacional de triagem,
  não norma da distribuidora/ABNT; calibrar com positivos brasileiros
  da rota real (PENDENTE — rota adiada por chuva) e com a norma que a
  concessionária adotar, registrada antes de qualquer claim.

Validação atual: SINTÉTICA rotulada. Positivos reais: PENDENTE da rota.
"""

from __future__ import annotations

import csv
import io
import itertools
import json
import math
from dataclasses import asdict, dataclass, field

from .homografia import HomografiaBEV, Ponto

# Estados semânticos permitidos (nunca "tocando" sem revisão humana).
SEM_CONTATO_APARENTE = "sem_contato_aparente"
PROXIMIDADE = "proximidade"
CONTATO_APARENTE = "contato_aparente_nao_confirmado"
CONTATO_CONFIRMADO_HUMANO = "contato_confirmado_revisao_humana"
INDETERMINADO = "indeterminado"

SEVERIDADES = ("baixa", "media", "alta", "critica_aparente", "indeterminada")
_ORDEM_SEVERIDADE = {s: i for i, s in enumerate(SEVERIDADES)}


@dataclass(frozen=True)
class LimiaresSeveridade:
    """Limiares de triagem em metros de clearance aparente (HIPÓTESE).

    Defaults operacionais, sem base normativa declarada: servem para
    ordenar fila de revisão/poda. Substituir pela norma da distribuidora
    (com fonte registrada) antes de claim externo.
    """

    critica_m: float = 0.30   # <= : sobreposição/quase contato aparente
    alta_m: float = 1.00
    media_m: float = 2.00     # > media: baixa

    def validar(self) -> None:
        if not (0 <= self.critica_m < self.alta_m < self.media_m):
            raise ValueError("limiares devem ser crescentes e >= 0")


@dataclass
class ObservacaoCopaFio:
    """Uma observação galhos_fios num frame, com geometria em pixels."""

    id_observacao: str
    trecho_id: str  # trecho de rede/rua/face para export à distribuidora
    lat: float
    lon: float
    copa_poligono_px: list[Ponto]  # contorno da copa (>= 3 pontos)
    fio_polilinha_px: list[Ponto]  # traçado do fio (>= 2 pontos)
    confianca: float | None = None
    rua: str | None = None
    bairro: str | None = None
    face_quadra: str | None = None
    instante: str | None = None  # ISO 8601
    rotulo_dado: str = "sintetico"  # "sintetico" | "real" — nunca omitir
    revisao_humana_confirmada: bool = False
    revisor: str | None = None
    extras: dict = field(default_factory=dict)

    def validar(self) -> None:
        if not self.id_observacao or not self.trecho_id:
            raise ValueError("id_observacao e trecho_id são obrigatórios")
        if len(self.copa_poligono_px) < 3:
            raise ValueError("copa_poligono_px exige >= 3 pontos")
        if len(self.fio_polilinha_px) < 2:
            raise ValueError("fio_polilinha_px exige >= 2 pontos")
        if not (-90 <= self.lat <= 90 and -180 <= self.lon <= 180):
            raise ValueError(f"coordenadas inválidas: {self.lat}, {self.lon}")
        if self.confianca is not None and not (0 <= self.confianca <= 1):
            raise ValueError("confianca fora de 0–1")
        if self.rotulo_dado not in ("sintetico", "real"):
            raise ValueError("rotulo_dado deve ser 'sintetico' ou 'real'")
        if self.revisao_humana_confirmada and not self.revisor:
            raise ValueError("revisão humana confirmada exige revisor nomeado")


@dataclass(frozen=True)
class MedidaCopaFio:
    id_observacao: str
    trecho_id: str
    clearance_aparente_m: float | None  # None = sem escala (PENDENTE)
    incerteza_m: float | None
    distancia_px: float
    escala_m_por_px: float | None
    sobreposicao_2d: bool
    estado_semantico: str
    severidade: str
    claim_utility_autorizado: bool
    motivo_portao: str
    rotulo_dado: str


def _dist_ponto_segmento(p: Ponto, a: Ponto, b: Ponto) -> tuple[float, Ponto]:
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    comp2 = dx * dx + dy * dy
    t = 0.0 if comp2 == 0 else max(
        0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / comp2))
    proj = (ax + t * dx, ay + t * dy)
    return math.hypot(p[0] - proj[0], p[1] - proj[1]), proj


def _segmentos(pontos: list[Ponto], fechar: bool) -> list[tuple[Ponto, Ponto]]:
    segs = list(itertools.pairwise(pontos))
    if fechar and len(pontos) > 2:
        segs.append((pontos[-1], pontos[0]))
    return segs


def _cruzam(a: Ponto, b: Ponto, c: Ponto, d: Ponto) -> bool:
    def orient(p: Ponto, q: Ponto, r: Ponto) -> float:
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    o1, o2, o3, o4 = (orient(a, b, c), orient(a, b, d),
                      orient(c, d, a), orient(c, d, b))
    return (o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0)


def _ponto_no_poligono(p: Ponto, poligono: list[Ponto]) -> bool:
    dentro = False
    for a, b in _segmentos(poligono, fechar=True):
        if (a[1] > p[1]) != (b[1] > p[1]):
            x = a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if p[0] < x:
                dentro = not dentro
    return dentro


def distancia_minima_px(copa: list[Ponto],
                        fio: list[Ponto]) -> tuple[float, bool, Ponto]:
    """Distância mínima copa↔fio em px, sobreposição 2D e ponto médio.

    Sobreposição = fio cruza a borda da copa ou passa dentro dela.
    Distância 0 com sobreposição é fato 2D, não contato físico.
    """
    sobreposicao = any(_ponto_no_poligono(p, copa) for p in fio) or any(
        _cruzam(a, b, c, d)
        for a, b in _segmentos(copa, fechar=True)
        for c, d in _segmentos(fio, fechar=False))
    melhor = (math.inf, copa[0], fio[0])
    for vertice in copa:
        for a, b in _segmentos(fio, fechar=False):
            dist, proj = _dist_ponto_segmento(vertice, a, b)
            if dist < melhor[0]:
                melhor = (dist, vertice, proj)
    for vertice in fio:
        for a, b in _segmentos(copa, fechar=True):
            dist, proj = _dist_ponto_segmento(vertice, a, b)
            if dist < melhor[0]:
                melhor = (dist, proj, vertice)
    dist, p_copa, p_fio = melhor
    if sobreposicao:
        dist = 0.0
    meio = ((p_copa[0] + p_fio[0]) / 2.0, (p_copa[1] + p_fio[1]) / 2.0)
    return dist, sobreposicao, meio


def medir(obs: ObservacaoCopaFio,
          bev: HomografiaBEV | None = None,
          escala_m_por_px: float | None = None,
          incerteza_relativa_escala: float = 0.25,
          erro_pixel_px: float = 3.0,
          limiares: LimiaresSeveridade | None = None,
          confianca_minima: float = 0.50) -> MedidaCopaFio:
    """Mede clearance aparente + severidade, aplicando o portão semântico.

    Escala: ``escala_m_por_px`` explícita ou escala local da homografia no
    ponto médio copa-fio. Sem nenhuma: clearance None (PENDENTE) e estado
    indeterminado — nunca estimar em silêncio.
    """
    obs.validar()
    limiares = limiares or LimiaresSeveridade()
    limiares.validar()
    if incerteza_relativa_escala < 0 or erro_pixel_px < 0:
        raise ValueError("incertezas não podem ser negativas")
    dist_px, sobreposicao, meio = distancia_minima_px(
        obs.copa_poligono_px, obs.fio_polilinha_px)

    escala = escala_m_por_px
    if escala is None and bev is not None:
        escala = bev.escala_local_m_por_px(meio)
    if escala is not None and escala <= 0:
        raise ValueError("escala_m_por_px deve ser positiva")

    if escala is None:
        clearance = incerteza = None
    else:
        clearance = dist_px * escala
        incerteza = math.hypot(clearance * incerteza_relativa_escala,
                               erro_pixel_px * escala)

    baixa_confianca = (obs.confianca is not None
                       and obs.confianca < confianca_minima)
    if clearance is None or baixa_confianca:
        estado, severidade = INDETERMINADO, "indeterminada"
    elif obs.revisao_humana_confirmada and (
            sobreposicao or clearance <= limiares.critica_m):
        estado, severidade = CONTATO_CONFIRMADO_HUMANO, "critica_aparente"
    elif sobreposicao or clearance - incerteza <= limiares.critica_m:
        # Intervalo toca a faixa crítica: contato aparente, não confirmado.
        estado, severidade = CONTATO_APARENTE, "critica_aparente"
    elif clearance <= limiares.media_m:
        estado = PROXIMIDADE
        severidade = "alta" if clearance <= limiares.alta_m else "media"
    else:
        estado, severidade = SEM_CONTATO_APARENTE, "baixa"

    autorizado, motivo = autorizar_claim_utility(obs, estado)
    return MedidaCopaFio(
        id_observacao=obs.id_observacao, trecho_id=obs.trecho_id,
        clearance_aparente_m=None if clearance is None else round(clearance, 3),
        incerteza_m=None if incerteza is None else round(incerteza, 3),
        distancia_px=round(dist_px, 2),
        escala_m_por_px=None if escala is None else round(escala, 6),
        sobreposicao_2d=sobreposicao, estado_semantico=estado,
        severidade=severidade, claim_utility_autorizado=autorizado,
        motivo_portao=motivo, rotulo_dado=obs.rotulo_dado)


def autorizar_claim_utility(obs: ObservacaoCopaFio,
                            estado_semantico: str) -> tuple[bool, str]:
    """Portão: alerta/claim à concessionária exige revisão humana.

    Sem revisão, o máximo permitido é triagem interna e export rotulado
    como aparente/não confirmado. Dado sintético nunca gera claim.
    """
    if obs.rotulo_dado != "real":
        return False, "dado sintético: claim utility proibido"
    if estado_semantico == INDETERMINADO:
        return False, "indeterminado (sem escala ou baixa confiança)"
    if not obs.revisao_humana_confirmada:
        return False, ("sem revisão humana: 2D não prova contato; "
                       "só triagem/export aparente")
    return True, f"revisão humana registrada ({obs.revisor})"


def agregar_por_trecho(observacoes: list[ObservacaoCopaFio],
                       medidas: list[MedidaCopaFio]) -> list[dict]:
    """Agrega por trecho de rede: contagens, pior severidade, menor clearance."""
    por_id = {o.id_observacao: o for o in observacoes}
    trechos: dict[str, dict] = {}
    for m in medidas:
        obs = por_id[m.id_observacao]
        t = trechos.setdefault(m.trecho_id, {
            "trecho_id": m.trecho_id, "rua": obs.rua, "bairro": obs.bairro,
            "face_quadra": obs.face_quadra, "n_observacoes": 0,
            "n_contato_aparente": 0, "n_proximidade": 0,
            "n_sem_contato_aparente": 0, "n_indeterminado": 0,
            "n_claim_autorizado": 0, "menor_clearance_aparente_m": None,
            "pior_severidade": "baixa", "rotulo_dado": m.rotulo_dado,
            "semantica": ("clearance aparente 2D; contato só com "
                          "revisão humana"),
            "_lat": [], "_lon": [],
        })
        t["n_observacoes"] += 1
        t["_lat"].append(obs.lat)
        t["_lon"].append(obs.lon)
        if m.estado_semantico in (CONTATO_APARENTE, CONTATO_CONFIRMADO_HUMANO):
            t["n_contato_aparente"] += 1
        elif m.estado_semantico == PROXIMIDADE:
            t["n_proximidade"] += 1
        elif m.estado_semantico == SEM_CONTATO_APARENTE:
            t["n_sem_contato_aparente"] += 1
        else:
            t["n_indeterminado"] += 1
        t["n_claim_autorizado"] += int(m.claim_utility_autorizado)
        if m.clearance_aparente_m is not None and (
                t["menor_clearance_aparente_m"] is None
                or m.clearance_aparente_m < t["menor_clearance_aparente_m"]):
            t["menor_clearance_aparente_m"] = m.clearance_aparente_m
        if (_ORDEM_SEVERIDADE[m.severidade]
                > _ORDEM_SEVERIDADE[t["pior_severidade"]]):
            t["pior_severidade"] = m.severidade
        if m.rotulo_dado != t["rotulo_dado"]:
            t["rotulo_dado"] = "misto"
    resultado = []
    for t in trechos.values():
        t["lat_centroide"] = round(sum(t.pop("_lat")) / t["n_observacoes"], 7)
        t["lon_centroide"] = round(sum(t.pop("_lon")) / t["n_observacoes"], 7)
        resultado.append(t)
    return sorted(resultado, key=lambda t: t["trecho_id"])


_CAMPOS_TRECHO = [
    "trecho_id", "rua", "bairro", "face_quadra", "lat_centroide",
    "lon_centroide", "n_observacoes", "n_contato_aparente", "n_proximidade",
    "n_sem_contato_aparente", "n_indeterminado", "n_claim_autorizado",
    "menor_clearance_aparente_m", "pior_severidade", "rotulo_dado",
    "semantica",
]


def export_trechos_csv(trechos: list[dict]) -> str:
    saida = io.StringIO()
    escritor = csv.DictWriter(saida, fieldnames=_CAMPOS_TRECHO,
                              extrasaction="ignore")
    escritor.writeheader()
    escritor.writerows(trechos)
    return saida.getvalue()


def export_trechos_geojson(trechos: list[dict],
                           geometrias: dict[str, list[Ponto]] | None = None
                           ) -> str:
    """GeoJSON por trecho; LineString se geometria (lon,lat) for dada."""
    features = []
    for t in trechos:
        linha = (geometrias or {}).get(t["trecho_id"])
        geometria = (
            {"type": "LineString",
             "coordinates": [[lon, lat] for lon, lat in linha]}
            if linha and len(linha) >= 2 else
            {"type": "Point",
             "coordinates": [t["lon_centroide"], t["lat_centroide"]]})
        props = {k: t.get(k) for k in _CAMPOS_TRECHO}
        features.append({"type": "Feature", "geometry": geometria,
                         "properties": props})
    return json.dumps({"type": "FeatureCollection", "features": features},
                      ensure_ascii=False, indent=2)


def medida_dict(m: MedidaCopaFio) -> dict:
    return asdict(m)
