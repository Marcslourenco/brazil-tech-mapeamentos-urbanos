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
from datetime import date, datetime, timezone

from .guardas import CHAVES_PROIBIDAS_EXTRAS, GUARDAS_PRODUTO, ROTULO_GUARDAS

# Guardas do produto (24/12/2026): nao emite laudo, nao autoriza
# corte, nao recomenda supressao (guardas.py). Registro que afirme o
# contrario em extras e rejeitado em validar(); ROTULO_GUARDAS vai
# nos rotulos/exportacoes.
__all_guardas__ = (GUARDAS_PRODUTO, ROTULO_GUARDAS)

TIPOS_EVENTO = frozenset(
    {"novo", "caido", "removido", "podado", "resolvido", "persistente",
     "nao_observado", "arvore_removida_sem_replantio"}
)
# P4 (21/12/2026): dois conceitos antes fundidos num rotulo aposentado.
# canteiro_calcada_vazio (405) e ESTADO observavel numa passada: cova de
# calcada sem arvore, oportunidade de plantio; vai em classe_id, com
# posicao=calcada, e nao afirma que houve arvore/remocao.
# arvore_removida_sem_replantio (406) e EVENTO longitudinal: vai em
# tipo_evento (classe_id segue a arvore removida), confirmado so apos
# N passadas com cobertura sem a arvore e sem replantio. Default N=3,
# mesma regra ja usada na drenagem (MIN_PASSADAS_DEFAULT) e no ADR
# edge-first. Antes disso a ausencia e nao_observado: oclusao ou
# falha de deteccao numa passada nunca e remocao.
ESTADO_CANTEIRO_CALCADA_VAZIO = "canteiro_calcada_vazio"
EVENTO_ARVORE_REMOVIDA_SEM_REPLANTIO = "arvore_removida_sem_replantio"
MIN_PASSADAS_CONFIRMAR_REMOCAO = 3
# Rotulo fundido aposentado (codigo 404): rejeitar com migracao explicita,
# nunca aceitar silenciosamente nem reutilizar.
CLASSES_APOSENTADAS = frozenset({"cortada_sem_replantio"})
BANDAS_IBGE = ("0", "1-2", "3-4", ">=5")
# Vocabulario ADENDO 10 (21/12/2026): o termo isolado, sem sufixo, e
# PROIBIDO em codigo/docs principais. canteiro_calcada = area/cova de
# plantio na calcada (m2, atributo canteiro_calcada_m2; NAO e posicao:
# a arvore esta em posicao=calcada). canteiro_central = faixa entre
# pistas (posicao). Confundir os dois mistura conformidade legal
# (area minima) com denominador de contagem.
# Posicao da arvore/deteccao. Dois ledgers/denominadores, NUNCA
# misturados: ledger so-calcada (comparavel ao censo Fatec UDP 01:
# 1.870 arvores, deficit 2.107 vs ideal dos autores; denominador em
# METROS de calcada percorrida, PENDENTE de confirmacao; ano de campo
# 2017-18 NAO afirmado = PENDENTE) e ledger calcada+canteiro_central
# (comparavel ao IBGE Entorno, face de quadra + canteiro_central).
# praca/outra_area_publica fora dos dois. Sem posicao = PENDENTE.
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
    # Passadas com cobertura confirmando ausencia sem replantio (P4);
    # so o evento arvore_removida_sem_replantio o exige >= 3.
    passadas_confirmacao_remocao: int = 0
    # Area da cova na calcada (ADENDO 10); None = PENDENTE, nunca 0.
    canteiro_calcada_m2: float | None = None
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
        return ((referencia or datetime.now(tz=timezone.utc).date()) - passada).days

    def validar(self) -> None:
        if not self.id_evento or not self.classe_id:
            raise ValueError("id_evento e classe_id são obrigatórios")
        if not (-90 <= self.lat <= 90 and -180 <= self.lon <= 180):
            raise ValueError(f"coordenadas inválidas: {self.lat}, {self.lon}")
        if self.tipo_evento not in TIPOS_EVENTO:
            raise ValueError(f"tipo_evento desconhecido: {self.tipo_evento!r}")
        if self.classe_id in CLASSES_APOSENTADAS:
            raise ValueError(
                f"classe_id aposentada: {self.classe_id!r}; separar "
                "canteiro_calcada_vazio (estado, classe_id) de "
                "arvore_removida_sem_replantio (evento, tipo_evento)")
        if self.classe_id == EVENTO_ARVORE_REMOVIDA_SEM_REPLANTIO:
            raise ValueError(
                "arvore_removida_sem_replantio e evento, nao classe_id: "
                "usar em tipo_evento, mantendo a classe da arvore")
        if (isinstance(self.passadas_confirmacao_remocao, bool)
                or not isinstance(self.passadas_confirmacao_remocao, int)
                or self.passadas_confirmacao_remocao < 0):
            raise ValueError(
                "passadas_confirmacao_remocao deve ser inteiro >= 0")
        if (self.tipo_evento == EVENTO_ARVORE_REMOVIDA_SEM_REPLANTIO
                and self.passadas_confirmacao_remocao
                < MIN_PASSADAS_CONFIRMAR_REMOCAO):
            raise ValueError(
                "arvore_removida_sem_replantio exige "
                f">={MIN_PASSADAS_CONFIRMAR_REMOCAO} passadas com cobertura "
                "confirmando ausencia sem replantio; antes disso e "
                "nao_observado (oclusao != remocao)")
        if self.classe_id == ESTADO_CANTEIRO_CALCADA_VAZIO:
            if self.posicao != "calcada":
                raise ValueError(
                    "canteiro_calcada_vazio e cova na calcada: exige "
                    "posicao='calcada' (canteiro_central e outra coisa)")
            if self.tipo_evento == EVENTO_ARVORE_REMOVIDA_SEM_REPLANTIO:
                raise ValueError(
                    "canteiro_calcada_vazio (estado da cova) nao e o "
                    "evento arvore_removida_sem_replantio")
        if self.confianca is not None and not (0 <= self.confianca <= 1):
            raise ValueError("confianca fora de 0–1")
        for nome in ("altura_incerteza_m", "inclinacao_incerteza_graus",
                     "gps_precisao_m", "canteiro_calcada_m2"):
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
            raise ValueError(
                f"posicao desconhecida: {self.posicao!r}; use calcada "
                "(cova = canteiro_calcada_m2) ou canteiro_central")
        if self.area_risco_inundacao is not None and not self.fonte_do_dado:
            raise ValueError("area_risco_inundacao exige fonte_do_dado")
        if self.fonte_do_dado is not None and self.fonte_do_dado not in (
                "mapa_oficial", "registro_cidadao"):
            raise ValueError(f"fonte_do_dado inválida: {self.fonte_do_dado!r}")
        violacoes = [k for k in CHAVES_PROIBIDAS_EXTRAS
                     if self.extras.get(k)]
        if violacoes:
            raise ValueError(
                "guardas do produto: registro nao pode afirmar "
                f"{violacoes} — documenta, prioriza vistoria e mede "
                "antes/depois; laudo e ato de profissional habilitado")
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
        "passadas_confirmacao_remocao",
        "canteiro_calcada_m2",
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
    hoje = referencia or datetime.now(tz=timezone.utc).date()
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


def denominadores_posicao(registros: list[RegistroEvento], *,
                          metros_so_calcada: float | None = None,
                          metros_calcada_canteiro_central: float | None = None
                          ) -> dict:
    """Dois ledgers separados; nunca somar/misturar (ADENDO 10 B).

    Ledger 1 so-calcada: comparavel ao censo Fatec UDP 01 (1.870
    arvores; deficit 2.107 vs ideal dos autores; exclui
    canteiro_central). Ledger 2 calcada+canteiro_central: comparavel
    ao IBGE Entorno (face + canteiro_central). praca/
    outra_area_publica fora dos dois; sem posicao = PENDENTE.

    Denominador de densidade e sempre em METROS percorridos do
    respectivo ledger (declarar metros; km e so apresentacao
    derivada). Sem metros medidos/declarados: densidade PENDENTE,
    nunca estimada. Ano de campo do censo (2017-18 citado) =
    PENDENTE, nao afirmado.
    """
    for nome, m in (("metros_so_calcada", metros_so_calcada),
                    ("metros_calcada_canteiro_central",
                     metros_calcada_canteiro_central)):
        if m is not None and m <= 0:
            raise ValueError(f"{nome} deve ser > 0 ou None (PENDENTE)")
    cont = {p: 0 for p in sorted(POSICOES)}
    sem = 0
    for r in registros:
        r.validar()
        if r.posicao is None:
            sem += 1
        else:
            cont[r.posicao] += 1

    def _ledger(contagem, metros):
        return {
            "contagem": contagem,
            "denominador_metros": metros,
            "arvores_por_100m": (None if metros is None
                                 else contagem / metros * 100),
            "arvores_por_km": (None if metros is None
                               else contagem / metros * 1000),
            "densidade_status": "PENDENTE" if metros is None else "ok",
        }

    ledger1 = _ledger(cont["calcada"], metros_so_calcada)
    ledger2 = _ledger(cont["calcada"] + cont["canteiro_central"],
                      metros_calcada_canteiro_central)
    return {
        "por_posicao": cont,
        "sem_posicao_pendente": sem,
        "ledgers": {
            "ledger_so_calcada_fatec": ledger1,
            "ledger_calcada_canteiro_central_ibge": ledger2,
        },
        "denominador_so_calcada_fatec": cont["calcada"],
        "denominador_calcada_canteiro_central_ibge": (
            cont["calcada"] + cont["canteiro_central"]),
        "fora_dos_dois": cont["praca"] + cont["outra_area_publica"],
        "censo_fatec_ano_campo": "PENDENTE (2017-18 nao afirmado)",
        "regra": ("nunca misturar os dois ledgers; denominador em "
                  "metros por ledger; alvo Fatec 1870/deficit 2107 e "
                  "so-calcada, IBGE Entorno e "
                  "calcada+canteiro_central"),
    }


def classificar_ausencia_arvore(
        passadas_confirmacao: int, *, replantio_observado: bool = False,
        min_passadas: int = MIN_PASSADAS_CONFIRMAR_REMOCAO) -> str:
    """Deriva o rotulo de uma ausencia entre passadas (P4).

    Menos de ``min_passadas`` (default 3) passadas com cobertura sem a
    arvore = "nao_observado" (oclusao/falha nao e remocao). Com N
    passadas e sem replantio = evento
    "arvore_removida_sem_replantio". Replantio observado encerra a
    ausencia: o registro novo e da muda (tipo_evento="novo"), nao um
    evento de remocao sem replantio.
    """
    for nome, valor in (("passadas_confirmacao", passadas_confirmacao),
                        ("min_passadas", min_passadas)):
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError(f"{nome} deve ser inteiro")
    if passadas_confirmacao < 0 or min_passadas < 1:
        raise ValueError("passadas_confirmacao >= 0 e min_passadas >= 1")
    if replantio_observado:
        return "novo"
    if passadas_confirmacao >= min_passadas:
        return EVENTO_ARVORE_REMOVIDA_SEM_REPLANTIO
    return "nao_observado"
