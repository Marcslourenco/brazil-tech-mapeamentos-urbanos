"""Carregamento e validação da taxonomia canônica de classes (taxonomy.yaml).

Fonte: MISSAO.md seção 2. Formato canônico: ``versao``, ``grupos`` (cada um
com ``classes`` de id/codigo/nome/tarefa/alerta) e ``reservados`` (IDs de
expansão, fora do treino no MVP). IDs e códigos são estáveis: nunca
reutilizar um id/código para outra classe.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

GRUPOS_ESPERADOS: dict[str, int] = {
    "arvores_urbanas": 6,  # 106 arvore detector + 101-105 porte atributo
    "frutiferas": 18,  # 17 originais + abacateiro 218 (alvo MVP=7)
    "problemas_urbanos": 11,
    "saude_arvore": 5,  # 401-403 + 405 estado + 406 evento (404 aposentado)
    "drenagem_infraestrutura": 5,
}
RESERVADOS_ESPERADOS = 6
CODIGOS_ANULADOS = frozenset(range(907, 912))  # ADENDO 7: proposta anulada
# 305 placa_danificada (20/12); 404 rotulo fundido estado+evento
# (P4 21/12). Aposentado nunca reutilizar.
CODIGOS_APOSENTADOS = frozenset({305, 404})
IDS_APOSENTADOS = frozenset({"placa_danificada", "cortada_sem_replantio"})
TAREFAS_VALIDAS = frozenset(
    {"deteccao", "segmentacao", "classificacao_recorte", "evento_derivado"})
# P4: estado observavel (405) != evento longitudinal (406). Evento derivado
# nao e detectavel num recorte/frame: exige N passadas (schema_evento).
NATUREZAS_VALIDAS = frozenset({"estado_observavel", "evento"})
ALERTAS_VALIDOS = frozenset({"critico", "normal", "nenhum"})
ESCOPOS_MVP_VALIDOS = frozenset({"alvo", "oportunista"})
FRUTIFERAS_ALVO_MVP = frozenset({"amoreira", "goiabeira", "mamoeiro", "mangueira", "pitangueira", "roma", "abacateiro"})


@dataclass(frozen=True)
class Classe:
    id: str
    codigo: int
    nome: str
    grupo: str
    tarefa: str = ""
    alerta: str = "nenhum"
    observacao: str = ""
    altura_faixa_min_m: float | None = None
    altura_faixa_max_m: float | None = None
    escopo_mvp: str = ""
    nome_cientifico: str = ""
    familia: str = ""
    origem: str = ""
    porte_tipico: str = ""
    natureza: str = ""  # estado_observavel | evento | "" (classe comum)

    @property
    def categoria(self) -> str:
        """Alias de grupo, compatível com a API anterior."""
        return self.grupo

    @property
    def segmentacao(self) -> bool:
        return self.tarefa == "segmentacao"

    @property
    def alerta_critico(self) -> bool:
        return self.alerta == "critico"


@dataclass(frozen=True)
class Taxonomia:
    versao: int
    classes: tuple[Classe, ...]
    reservados: tuple[Classe, ...] = ()

    @property
    def version(self) -> int:
        return self.versao

    def por_id(self, classe_id: str) -> Classe:
        for classe in self.classes + self.reservados:
            if classe.id == classe_id:
                return classe
        raise KeyError(f"classe desconhecida: {classe_id!r}")

    def por_codigo(self, codigo: int) -> Classe:
        for classe in self.classes + self.reservados:
            if classe.codigo == codigo:
                return classe
        raise KeyError(f"código desconhecido: {codigo!r}")

    def por_grupo(self, grupo: str) -> tuple[Classe, ...]:
        if grupo == "reservados":
            return self.reservados
        return tuple(c for c in self.classes if c.grupo == grupo)

    def por_categoria(self, categoria: str) -> tuple[Classe, ...]:
        return self.por_grupo(categoria)

    def ids(self) -> frozenset[str]:
        return frozenset(c.id for c in self.classes + self.reservados)


def _classe(item: object, grupo: str, ids: set[str], codigos: set[int]) -> Classe:
    if not isinstance(item, dict):
        raise TypeError(f"taxonomy.yaml: classe inválida: {item!r}")
    classe_id = item.get("id")
    codigo = item.get("codigo")
    nome = item.get("nome")
    if not classe_id or not isinstance(classe_id, str):
        raise ValueError(f"taxonomy.yaml: classe sem id válido: {item!r}")
    if classe_id in ids:
        raise ValueError(f"taxonomy.yaml: id duplicado: {classe_id!r}")
    if not isinstance(codigo, int) or isinstance(codigo, bool):
        raise TypeError(f"taxonomy.yaml: classe sem código válido: {item!r}")
    if codigo in CODIGOS_ANULADOS:
        raise ValueError(f"taxonomy.yaml: código anulado (ADENDO 7): {codigo!r}")
    if codigo in CODIGOS_APOSENTADOS or classe_id in IDS_APOSENTADOS:
        raise ValueError(f"taxonomy.yaml: id/código aposentado: {classe_id!r}/{codigo!r}")
    if codigo in codigos:
        raise ValueError(f"taxonomy.yaml: código duplicado: {codigo!r}")
    if not nome or not isinstance(nome, str):
        raise ValueError(f"taxonomy.yaml: classe sem nome: {classe_id!r}")
    tarefa = str(item.get("tarefa", ""))
    alerta = str(item.get("alerta", "nenhum"))
    if grupo != "reservados":
        if tarefa not in TAREFAS_VALIDAS:
            raise ValueError(
                f"taxonomy.yaml: tarefa desconhecida em {classe_id!r}: {tarefa!r}"
            )
        if alerta not in ALERTAS_VALIDOS:
            raise ValueError(
                f"taxonomy.yaml: alerta desconhecido em {classe_id!r}: {alerta!r}"
            )
    natureza = str(item.get("natureza", ""))
    if natureza and natureza not in NATUREZAS_VALIDAS:
        raise ValueError(
            f"taxonomy.yaml: natureza desconhecida em {classe_id!r}: "
            f"{natureza!r}")
    if (tarefa == "evento_derivado") != (natureza == "evento"):
        raise ValueError(
            f"taxonomy.yaml: {classe_id!r}: tarefa evento_derivado exige "
            "natureza=evento (e vice-versa); estado observavel nao e evento")
    escopo_mvp = str(item.get("escopo_mvp", ""))
    if grupo == "frutiferas":
        if escopo_mvp not in ESCOPOS_MVP_VALIDOS:
            raise ValueError(f"taxonomy.yaml: escopo_mvp invalido em {classe_id!r}")
        if escopo_mvp == "alvo" and classe_id not in FRUTIFERAS_ALVO_MVP:
            raise ValueError(f"taxonomy.yaml: frutifera alvo fora das 7: {classe_id!r}")
        if escopo_mvp == "alvo" and not all(item.get(k) for k in ("nome_cientifico", "familia", "origem")):
            raise ValueError(f"taxonomy.yaml: alvo sem metadado cientifico/familia/origem: {classe_id!r}")
    ids.add(classe_id)
    codigos.add(codigo)
    faixa = item.get("altura_faixa_m")
    faixa_min = faixa_max = None
    if grupo == "arvores_urbanas" and classe_id != "arvore" and not isinstance(faixa, dict):
        raise ValueError(f"taxonomy.yaml: porte sem altura_faixa_m: {classe_id!r}")
    if faixa is not None:
        if not isinstance(faixa, dict):
            raise TypeError(f"taxonomy.yaml: altura_faixa_m inválida: {classe_id!r}")
        faixa_min, faixa_max = faixa.get("min"), faixa.get("max")
        for valor in (faixa_min, faixa_max):
            if valor is not None and not isinstance(valor, (int, float)):
                raise TypeError(
                    f"taxonomy.yaml: altura_faixa_m não numérica: {classe_id!r}"
                )
        if faixa_min is not None and faixa_max is not None and faixa_min > faixa_max:
            raise ValueError(f"taxonomy.yaml: altura_faixa_m invertida: {classe_id!r}")
    return Classe(
        id=classe_id,
        codigo=codigo,
        nome=nome,
        grupo=grupo,
        tarefa=tarefa,
        alerta=alerta,
        observacao=str(item.get("observacao", "")),
        altura_faixa_min_m=faixa_min,
        altura_faixa_max_m=faixa_max,
        escopo_mvp=escopo_mvp,
        nome_cientifico=str(item.get("nome_cientifico", "")),
        familia=str(item.get("familia", "")),
        origem=str(item.get("origem", "")),
        porte_tipico=str(item.get("porte_tipico", "")),
        natureza=natureza,
    )


def validar(dados: dict) -> Taxonomia:
    """Valida o dicionário bruto do YAML canônico. Erro = ValueError/TypeError."""
    if not isinstance(dados, dict):
        raise TypeError("taxonomy.yaml: raiz deve ser um mapeamento")
    versao = dados.get("versao")
    if not isinstance(versao, int) or isinstance(versao, bool) or versao < 1:
        raise ValueError("taxonomy.yaml: 'versao' deve ser inteiro >= 1")
    grupos = dados.get("grupos")
    if not isinstance(grupos, dict) or not grupos:
        raise ValueError("taxonomy.yaml: 'grupos' deve ser mapeamento não vazio")
    for grupo in grupos:
        if grupo not in GRUPOS_ESPERADOS:
            raise ValueError(f"taxonomy.yaml: grupo desconhecido: {grupo!r}")

    ids: set[str] = set()
    codigos: set[int] = set()
    classes: list[Classe] = []
    for grupo, esperado in GRUPOS_ESPERADOS.items():
        bloco = grupos.get(grupo)
        brutas = bloco.get("classes") if isinstance(bloco, dict) else None
        if not isinstance(brutas, list):
            raise TypeError(f"taxonomy.yaml: grupo {grupo!r} sem lista 'classes'")
        if len(brutas) != esperado:
            raise ValueError(
                f"taxonomy.yaml: grupo {grupo!r} tem {len(brutas)} classes, "
                f"esperado {esperado}"
            )
        classes.extend(_classe(item, grupo, ids, codigos) for item in brutas)

    brutos_reservados = dados.get("reservados")
    if not isinstance(brutos_reservados, list):
        raise TypeError("taxonomy.yaml: 'reservados' deve ser lista")
    if len(brutos_reservados) != RESERVADOS_ESPERADOS:
        raise ValueError(
            f"taxonomy.yaml: 'reservados' tem {len(brutos_reservados)} classes, "
            f"esperado {RESERVADOS_ESPERADOS}"
        )
    reservados = tuple(
        _classe(item, "reservados", ids, codigos) for item in brutos_reservados
    )
    return Taxonomia(versao=versao, classes=tuple(classes), reservados=reservados)


def carregar(caminho: str | Path) -> Taxonomia:
    """Lê taxonomy.yaml do disco e valida."""
    texto = Path(caminho).read_text(encoding="utf-8")
    return validar(yaml.safe_load(texto))
