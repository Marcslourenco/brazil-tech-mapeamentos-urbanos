"""Backend F3: ciclo de vida, dedup, freshness e geocodificação offline (stub).

Geocodificação reversa offline: desenho com extratos OSM/Geofabrik (ODbL) +
malhas IBGE; aqui só interface testável com índice em memória (sintético),
sem baixar GBs. Sem passada = "dado envelhecido", nunca ausência.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from .dedup import chave_dedup
from .schema_evento import RegistroEvento, export_csv, export_geojson

TRANSICOES = {"novo": {"persistente", "podado", "caido", "removido"},
              "persistente": {"persistente", "podado", "caido", "removido", "resolvido"},
              "podado": {"persistente", "caido", "removido"},
              "caido": {"removido", "resolvido"}, "removido": set(), "resolvido": {"novo"}}

def transicao_valida(de: str, para: str) -> bool:
    return para in TRANSICOES.get(de, set())

def freshness(ultima_passada: str | None, referencia: date, limite_dias: int = 30) -> str:
    if not ultima_passada:
        return "dado envelhecido (sem passada registrada)"
    idade = (referencia - date.fromisoformat(ultima_passada[:10])).days
    return "atual" if idade <= limite_dias else f"dado envelhecido ({idade} dias)"

@dataclass
class IndiceOffline:
    """Stub de geocodificação reversa: polígonos sintéticos em memória.
    Produção: extratos Geofabrik (ruas/bairros) + malha IBGE (setor/face),
    carregados localmente; mesma interface."""
    areas: list = field(default_factory=list)  # (nome, bairro, cod_ibge, setor, bbox)
    def reversa(self, lat: float, lon: float) -> dict | None:
        for nome, bairro, cod, setor, (la0, la1, lo0, lo1) in self.areas:
            if la0 <= lat <= la1 and lo0 <= lon <= lo1:
                return {"rua": nome, "bairro": bairro, "cod_municipio_ibge": cod,
                        "setor_censitario": setor, "fonte": "offline-sintetico"}
        return None

@dataclass
class Inventario:
    registros: dict = field(default_factory=dict)
    def ingerir(self, r: RegistroEvento, dia: date) -> str:
        """Dedup geohash+classe+janela; retorna 'novo' ou 'duplicado'."""
        r.validar()
        chave = chave_dedup(r.lat, r.lon, r.classe_id, dia)
        if chave in self.registros:
            return "duplicado"
        self.registros[chave] = r
        return "novo"
    def aplicar_transicao(self, chave: str, novo_tipo: str) -> None:
        atual = self.registros[chave].tipo_evento
        if not transicao_valida(atual, novo_tipo):
            raise ValueError(f"transição inválida {atual} -> {novo_tipo}")
        self.registros[chave].tipo_evento = novo_tipo
    def exportar(self, referencia: date) -> tuple[str, str]:
        regs = list(self.registros.values())
        return export_geojson(regs, referencia), export_csv(regs, referencia)
