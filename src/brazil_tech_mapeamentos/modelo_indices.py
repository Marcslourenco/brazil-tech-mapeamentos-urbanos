"""ID de catalogo != indice de treino. Manifesto pareado data.yaml x pesos.

Regra (20/12/2026): todo modelo publicado carrega manifesto com a lista
ordenada indice->id de catalogo, o SHA256 do data.yaml usado no treino e os
SHA256 de best.pt/exports. Remapear indice existente para outro id, reutilizar
indice de classe aposentada (305 placa_danificada) ou inserir classe no meio
da lista e PROIBIDO sem nova versao maior declarada do manifesto: classe nova
de detector entra no FIM (append). Classes classificacao_recorte (saude
401-403, canteiro_calcada_vazio 405, placa 311/312) NUNCA sao classes do
detector; vivem em classificador de recorte proprio, com indices locais
declarados a parte. arvore_removida_sem_replantio (406, evento_derivado)
tambem nunca e classe de detector nem de recorte: e evento longitudinal
confirmado em N=3 passadas (P4). O rotulo fundido antigo (404) esta
aposentado; o manifesto historico F1.2 nao e reescrito.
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
# V3 (24/12/2026): porte NAO e classe de detector (atributo de recorte).
# Indices 0-4 ficam como slots legados congelados SEM dado de treino novo
# (append nunca reindex; remover exigiria versao maior declarada e quebraria
# pareamento com pesos antigos). Detector de arvore = "arvore" (106) no
# indice 14, append apos placa_sinalizacao (310) no 13.
INDICES_DETECTOR_V3: tuple[str, ...] = INDICES_PROXIMO_MODELO + ("arvore",)
INDICES_LEGADO_SEM_TREINO: tuple[str, ...] = INDICES_MODELO_ATUAL[:5]
INDICES_PORTE_RECORTE: tuple[str, ...] = INDICES_LEGADO_SEM_TREINO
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


def validar_indices(indices: tuple[str, ...], tax: Taxonomia,
                    legado_sem_treino: tuple[str, ...] = ()) -> None:
    if len(set(indices)) != len(indices):
        raise ValueError("indices duplicados")
    # Slots legados 0-4 (porte, hoje atributo) so sao tolerados nas
    # posicoes congeladas do modelo historico; porte em qualquer outra
    # posicao continua rejeitado.
    if indices[:5] == INDICES_LEGADO_SEM_TREINO:
        legado_sem_treino = tuple(dict.fromkeys(
            legado_sem_treino + INDICES_LEGADO_SEM_TREINO))
    for classe_id in indices:
        if classe_id in IDS_APOSENTADOS:
            raise ValueError(f"classe aposentada no detector: {classe_id}")
        classe = tax.por_id(classe_id)
        if classe.codigo in CODIGOS_APOSENTADOS:
            raise ValueError(f"codigo aposentado no detector: {classe.codigo}")
        if (classe.tarefa == "classificacao_recorte"
                and classe_id not in legado_sem_treino):
            raise ValueError(
                f"{classe_id} e classificacao_recorte, nunca classe de detector"
            )
        if classe.tarefa == "evento_derivado":
            raise ValueError(
                f"{classe_id} e evento_derivado longitudinal, "
                "nunca classe de detector"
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


def mapa_codigo_indice(indices: tuple[str, ...], tax: Taxonomia,
                       legado_sem_treino: tuple[str, ...] = ()) -> dict[int, int]:
    """Mapa indice de treino -> codigo de catalogo (ex.: 13 -> 310)."""
    validar_indices(indices, tax, legado_sem_treino)
    return {i: tax.por_id(c).codigo for i, c in enumerate(indices)}


def gerar_data_yaml(indices: tuple[str, ...], tax: Taxonomia,
                    versao: int,
                    legado_sem_treino: tuple[str, ...] = ()) -> str:
    """data.yaml versionado COM o mapa codigo<->indice gravado no arquivo.

    Alem de `names` (indice: id), grava `mapa_codigo_catalogo`
    (indice: codigo) e `mapa_id_catalogo` (codigo: id). Nao e so a lista:
    quem le o YAML ve 13: 310 sem consultar outro arquivo. O data.yaml
    do modelo atual (F1.2, hash pareado no manifesto) NAO e reescrito.
    """
    mapa = mapa_codigo_indice(indices, tax, legado_sem_treino)
    linhas = [
        f"# data.yaml versionado v{versao} — mapa codigo<->indice embutido",
        "# ID de catalogo != indice de treino; remapeamento silencioso proibido",
        "path: .", "train: images/train", "val: images/val",
        f"nc: {len(indices)}", "names:",
    ]
    linhas += [f"  {i}: {c}  # codigo {mapa[i]}" for i, c in enumerate(indices)]
    linhas.append("mapa_codigo_catalogo:  # indice_treino: codigo_catalogo")
    linhas += [f"  {i}: {mapa[i]}" for i in range(len(indices))]
    linhas.append("mapa_id_catalogo:  # codigo_catalogo: id")
    linhas += [f"  {mapa[i]}: {c}" for i, c in enumerate(indices)]
    return "\n".join(linhas) + "\n"
