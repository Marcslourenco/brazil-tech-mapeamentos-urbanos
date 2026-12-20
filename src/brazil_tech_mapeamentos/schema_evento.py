"""Schema de evento/inventário (ADENDO 3 C1/C2) — stdlib, sem pydantic.

O entregável é inventário + monitoramento contínuo: cada registro é uma
árvore/evento georreferenciado com tipo de mudança, cobertura (última
passada, precisão GPS) e códigos IBGE para export GeoJSON/CSV.

Campos dap_cm e volume_copa_m3 ficam NULOS até fase com LiDAR (F8);
altura/inclinação estimadas entram na F1.5 com incerteza e fila de revisão.
"""

from __future__ import annotations

import csv
import io
import json
from dataclasses import asdict, dataclass, field
from datetime import date, datetime

TIPOS_EVENTO = frozenset(
    {"novo", "caido", "removido", "podado", "resolvido", "persistente"}
)
BANDAS_IBGE = ("0", "1-2", "3-4", ">=5")
# Posicao da arvore/deteccao (20/12/2026). Dois denominadores, NUNCA
# misturados: so-calcada (comparavel ao censo Fatec UDP 01, que contou
# apenas calcadas: alvo 1.870 arvores / 34 por km / deficit 2.107 e
# SO-CALCADA, exclui canteiro) e calcada+canteiro_central (comparavel
# ao IBGE Entorno, face de quadra + canteiro central). praca e
# outra_area_publica ficam fora dos dois. Sem posicao = PENDENTE,
# nao entra em nenhum denominador.
POSICOES = frozenset(
    {"calcada", "canteiro_central", "praca", "outra_area_publica"})


def banda_ibge(contagem_face: int) -> str:
    """Faixa do indicador IBGE de entorno por face de quadra."""
    if contagem_face < 0:
        raise ValueError("contagem por face não pode ser negativa")
    if contagem_face == 0:
        return "0"
    if contagem_face <= 2:
        return "1-2"
    if contagem_face <= 4:
        return "3-4"
    return ">=5"


@dataclass
class RegistroEvento:
    """Uma árvore/evento do inventário com cobertura e códigos IBGE."""

    id_evento: str
    classe_id: str
    lat: float
    lon: float
    tipo_evento: str = "persistente"
    confianca: float | None = None
    # Estimativas F1.5 (com incerteza); nulas até calibração por escala local.
    altura_estimada_m: float | None = None
    altura_incerteza_m: float | None = None
    inclinacao_graus: float | None = None
    inclinacao_incerteza_graus: float | None = None
    # Nulos até fase com LiDAR (F8) — nunca preencher com estimativa silenciosa.
    dap_cm: float | None = None
    volume_copa_m3: float | None = None
    # Códigos IBGE / localização administrativa.
    cod_municipio_ibge: str | None = None
    setor_censitario: str | None = None
    face_quadra: str | None = None
    # Cobertura (freshness): quando a rua/face foi vista pela última vez.
    ultima_passada: str | None = None  # ISO 8601 (data ou datetime)
    gps_precisao_m: float | None = None
    contagem_face: int | None = None  # árvores na face, para banda_ibge
    posicao: str | None = None  # POSICOES; None = PENDENTE
    # Risco hídrico como contexto (ADENDO 5+6 Bloco 4.1): NULO sem fonte
    # oficial (mapa_oficial/registro_cidadao); nunca inferir risco.
    area_risco_inundacao: bool | None = None
    historico_alagamento: tuple[str, ...] = ()  # datas ISO
    fonte_do_dado: str | None = None
    data_fonte: str | None = None
    extras: dict = field(default_factory=dict)

    @property
    def banda(self) -> str | None:
        return None if self.contagem_face is None else banda_ibge(self.contagem_face)

    def idade_dado_dias(self, referencia: date | None = None) -> int | None:
        """Dias desde a última passada; None se nunca houve passada."""
        if not self.ultima_passada:
            return None
        passada = datetime.fromisoformat(self.ultima_passada).date()
        return ((referencia or date.today()) - passada).days

    def validar(self) -> None:
        if not self.id_evento or not self.classe_id:
            raise ValueError("id_evento e classe_id são obrigatórios")
        if not (-90 <= self.lat <= 90 and -180 <= self.lon <= 180):
            raise ValueError(f"coordenadas inválidas: {self.lat}, {self.lon}")
        if self.tipo_evento not in TIPOS_EVENTO:
            raise ValueError(f"tipo_evento desconhecido: {self.tipo_evento!r}")
        if self.confianca is not None and not (0 <= self.confianca <= 1):
            raise ValueError("confianca fora de 0–1")
        for nome in ("altura_incerteza_m", "inclinacao_incerteza_graus",
                     "gps_precisao_m"):
            valor = getattr(self, nome)
            if valor is not None and valor < 0:
                raise ValueError(f"{nome} não pode ser negativo")
        if self.cod_municipio_ibge is not None and not (
            self.cod_municipio_ibge.isdigit() and len(self.cod_municipio_ibge) == 7
        ):
            raise ValueError("cod_municipio_ibge deve ter 7 dígitos")
        if self.ultima_passada:
            datetime.fromisoformat(self.ultima_passada)  # valida ISO 8601
        if self.contagem_face is not None:
            banda_ibge(self.contagem_face)  # valida >= 0
        if self.posicao is not None and self.posicao not in POSICOES:
            raise ValueError(f"posicao desconhecida: {self.posicao!r}")
        if self.area_risco_inundacao is not None and not self.fonte_do_dado:
            raise ValueError("area_risco_inundacao exige fonte_do_dado")
        if self.fonte_do_dado is not None and self.fonte_do_dado not in (
                "mapa_oficial", "registro_cidadao"):
            raise ValueError(f"fonte_do_dado inválida: {self.fonte_do_dado!r}")
        for d in self.historico_alagamento:
            date.fromisoformat(d)
        if self.data_fonte:
            date.fromisoformat(self.data_fonte)

    def propriedades(self, referencia: date | None = None) -> dict:
        props = asdict(self)
        props.pop("extras", None)
        props["banda_ibge"] = self.banda
        props["banda_ibge_ge3"] = (None if self.contagem_face is None
                                   else self.contagem_face >= 3)
        props["idade_dado_dias"] = self.idade_dado_dias(referencia)
        props.update(self.extras)
        return props


def export_geojson(registros: list[RegistroEvento],
                   referencia: date | None = None) -> str:
    features = []
    for r in registros:
        r.validar()
        features.append({
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [r.lon, r.lat]},
            "properties": r.propriedades(referencia),
        })
    return json.dumps(
        {"type": "FeatureCollection", "features": features},
        ensure_ascii=False, indent=2,
    )


def export_csv(registros: list[RegistroEvento],
               referencia: date | None = None) -> str:
    saida = io.StringIO()
    campos = [
        "id_evento", "classe_id", "lat", "lon", "tipo_evento", "confianca",
        "altura_estimada_m", "altura_incerteza_m", "inclinacao_graus",
        "inclinacao_incerteza_graus", "dap_cm", "volume_copa_m3",
        "cod_municipio_ibge", "setor_censitario", "face_quadra",
        "ultima_passada", "gps_precisao_m", "contagem_face", "posicao",
        "banda_ibge",
        "banda_ibge_ge3",
        "idade_dado_dias", "area_risco_inundacao",
        "historico_alagamento", "fonte_do_dado", "data_fonte",
    ]
    escritor = csv.DictWriter(saida, fieldnames=campos, extrasaction="ignore")
    escritor.writeheader()
    for r in registros:
        r.validar()
        escritor.writerow(r.propriedades(referencia))
    return saida.getvalue()


def classificar_freshness(faces: list[dict], limiar_dias: int = 90,
                          referencia: date | None = None) -> list[dict]:
    """Classifica ruas/faces como atual/envelhecido pela última passada.

    Face sem passada recente é "dado envelhecido" — nunca ausência de
    árvore (ADENDO 3 C1). Cada face: dict com ao menos ultima_passada
    (ISO ou None); devolve cópias com idade_dado_dias e freshness.
    """
    hoje = referencia or date.today()
    resultado = []
    for face in faces:
        item = dict(face)
        passada = item.get("ultima_passada")
        if not passada:
            item["idade_dado_dias"] = None
            item["freshness"] = "envelhecido"
        else:
            idade = (hoje - datetime.fromisoformat(passada).date()).days
            item["idade_dado_dias"] = idade
            item["freshness"] = "atual" if idade <= limiar_dias else "envelhecido"
        resultado.append(item)
    return resultado


def denominadores_posicao(registros: list[RegistroEvento]) -> dict:
    """Dois denominadores separados; nunca somar/misturar.

    so_calcada: comparavel ao censo Fatec UDP 01 (1.870/34 km/2.107,
    so calcada, exclui canteiro). calcada_canteiro: comparavel ao IBGE
    Entorno (face + canteiro central). praca/outra_area_publica fora
    dos dois; sem posicao = PENDENTE fora dos dois.
    """
    cont = {p: 0 for p in sorted(POSICOES)}
    sem = 0
    for r in registros:
        r.validar()
        if r.posicao is None:
            sem += 1
        else:
            cont[r.posicao] += 1
    return {
        "por_posicao": cont,
        "sem_posicao_pendente": sem,
        "denominador_so_calcada_fatec": cont["calcada"],
        "denominador_calcada_canteiro_ibge": (
            cont["calcada"] + cont["canteiro_central"]),
        "fora_dos_dois": cont["praca"] + cont["outra_area_publica"],
        "regra": ("nunca misturar: alvo Fatec 1870/34km/2107 e "
                  "so-calcada; IBGE Entorno e calcada+canteiro"),
    }
