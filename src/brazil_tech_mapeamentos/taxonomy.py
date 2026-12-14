"""Carregamento e validação da taxonomia de classes (taxonomy.yaml).

A taxonomia é a fonte única dos IDs de classe usados por detecção, dedup,
mapa e relatórios. IDs são estáveis: um ID aposentado nunca é reutilizado.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

CATEGORIAS_ESPERADAS: dict[str, int] = {
    "porte": 5,
    "frutifera": 17,
    "problema_urbano": 9,
    "saude": 4,
    "reservado": 6,
}


@dataclass(frozen=True)
class Classe:
    id: str
    categoria: str
    nome: str
    descricao: str = ""
    segmentacao: bool = False
    alerta_critico: bool = False


@dataclass(frozen=True)
class Taxonomia:
    version: int
    classes: tuple[Classe, ...]

    def por_id(self, classe_id: str) -> Classe:
        for classe in self.classes:
            if classe.id == classe_id:
                return classe
        raise KeyError(f"classe desconhecida: {classe_id!r}")

    def por_categoria(self, categoria: str) -> tuple[Classe, ...]:
        return tuple(c for c in self.classes if c.categoria == categoria)

    def ids(self) -> frozenset[str]:
        return frozenset(c.id for c in self.classes)


def validar(dados: dict) -> Taxonomia:
    """Valida o dicionário bruto do YAML e devolve a Taxonomia. Erro = ValueError."""
    if not isinstance(dados, dict):
        raise TypeError("taxonomy.yaml: raiz deve ser um mapeamento")
    version = dados.get("version")
    if not isinstance(version, int) or version < 1:
        raise ValueError("taxonomy.yaml: 'version' deve ser inteiro >= 1")
    brutas = dados.get("classes")
    if not isinstance(brutas, list) or not brutas:
        raise ValueError("taxonomy.yaml: 'classes' deve ser lista não vazia")

    classes: list[Classe] = []
    vistos: set[str] = set()
    contagem: dict[str, int] = {}
    for item in brutas:
        if not isinstance(item, dict):
            raise TypeError(f"taxonomy.yaml: classe inválida: {item!r}")
        classe_id = item.get("id")
        categoria = item.get("categoria")
        nome = item.get("nome")
        if not classe_id or not isinstance(classe_id, str):
            raise ValueError(f"taxonomy.yaml: classe sem id válido: {item!r}")
        if classe_id in vistos:
            raise ValueError(f"taxonomy.yaml: id duplicado: {classe_id!r}")
        if categoria not in CATEGORIAS_ESPERADAS:
            raise ValueError(
                f"taxonomy.yaml: categoria desconhecida em {classe_id!r}: {categoria!r}"
            )
        if not nome or not isinstance(nome, str):
            raise ValueError(f"taxonomy.yaml: classe sem nome: {classe_id!r}")
        vistos.add(classe_id)
        contagem[categoria] = contagem.get(categoria, 0) + 1
        classes.append(
            Classe(
                id=classe_id,
                categoria=categoria,
                nome=nome,
                descricao=str(item.get("descricao", "")),
                segmentacao=bool(item.get("segmentacao", False)),
                alerta_critico=bool(item.get("alerta_critico", False)),
            )
        )

    for categoria, esperado in CATEGORIAS_ESPERADAS.items():
        obtido = contagem.get(categoria, 0)
        if obtido != esperado:
            raise ValueError(
                f"taxonomy.yaml: categoria {categoria!r} tem {obtido} classes, "
                f"esperado {esperado}"
            )
    return Taxonomia(version=version, classes=tuple(classes))


def carregar(caminho: str | Path) -> Taxonomia:
    """Lê taxonomy.yaml do disco e valida."""
    texto = Path(caminho).read_text(encoding="utf-8")
    return validar(yaml.safe_load(texto))
