"""ID de catalogo != indice de treino. Manifesto pareado data.yaml x pesos.

Regra (20/12/2026): todo modelo publicado carrega manifesto com a lista
ordenada indice->id de catalogo, o SHA256 do data.yaml usado no treino e os
SHA256 de best.pt/exports. Remapear indice existente para outro id, reutilizar
indice de classe aposentada (305 placa_danificada) ou inserir classe no meio
da lista e PROIBIDO sem nova versao maior declarada do manifesto: classe nova
de detector entra no FIM (append). Classes classificacao_recorte (saude
401-404, placa 311/312) NUNCA sao classes do detector; vivem em classificador
de recorte proprio, com indices locais declarados a parte.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass

from .taxonomy import CODIGOS_APOSENTADOS, IDS_APOSENTADOS, Taxonomia

# Modelo atual: F1.2 v4 (best.pt 7ec9adfb...), 13 classes. O data.yaml
# original tinha 14 (placa_danificada no indice 9); o notebook excluiu o 9 e
# remapeou 10-13 para 9-12 ANTES do treino. Esse remapeamento historico fica
# congelado e declarado aqui; nenhum remapeamento novo e silencioso.
INDICES_MODELO_ATUAL: tuple[str, ...] = (
    "arbusto", "arvore_pequena", "arvore_media", "arvore_grande",
    "arvore_muito_grande", "arvore_caida", "galhos_fios", "poste_caido",
    "lixo_irregular", "mato_alto", "entulho_construcao", "buraco_asfalto",
    "fumaca_incendio",
)
# Proximo detector: append de placa_sinalizacao (310) no indice 13.
# 311/312 nao entram: sao classificacao_recorte (E2), placa_integra e o
# hard negative do E2, nao classe de detector.
INDICES_PROXIMO_MODELO: tuple[str, ...] = INDICES_MODELO_ATUAL + ("placa_sinalizacao",)
INDICES_E2_RECORTE: tuple[str, ...] = ("placa_dano", "placa_integra")


@dataclass(frozen=True)
class ManifestoModelo:
    versao: int
    indices_detector: tuple[str, ...]
    sha256_data_yaml: str
    sha256_pesos: dict[str, str]
    indices_recorte: dict[str, tuple[str, ...]]

    def para_json(self) -> str:
        return json.dumps(
            {
                "versao": self.versao,
                "indices_detector": list(self.indices_detector),
                "sha256_data_yaml": self.sha256_data_yaml,
                "sha256_pesos": self.sha256_pesos,
                "indices_recorte": {k: list(v) for k, v in self.indices_recorte.items()},
            },
            indent=1, sort_keys=True,
        )


def sha256_bytes(dados: bytes) -> str:
    return hashlib.sha256(dados).hexdigest()


def validar_indices(indices: tuple[str, ...], tax: Taxonomia) -> None:
    if len(set(indices)) != len(indices):
        raise ValueError("indices duplicados")
    for classe_id in indices:
        if classe_id in IDS_APOSENTADOS:
            raise ValueError(f"classe aposentada no detector: {classe_id}")
        classe = tax.por_id(classe_id)
        if classe.codigo in CODIGOS_APOSENTADOS:
            raise ValueError(f"codigo aposentado no detector: {classe.codigo}")
        if classe.tarefa == "classificacao_recorte":
            raise ValueError(
                f"{classe_id} e classificacao_recorte, nunca classe de detector"
            )
        if classe.grupo == "reservados":
            raise ValueError(f"{classe_id} e reservado, fora do detector")


def validar_evolucao(anterior: tuple[str, ...], novo: tuple[str, ...]) -> None:
    """So append e permitido; remapear/inserir/remover exige versao maior."""
    if novo[: len(anterior)] != anterior:
        raise ValueError(
            "remapeamento silencioso proibido: indices existentes mudaram; "
            "classe nova entra no fim ou declara-se nova versao maior"
        )
