"""Ledger de ÁREA (ADENDO 11) — hectares, nunca indivíduos.

Dois ledgers, denominadores nunca somados: árvore de via/praça = indivíduos
(rota); mata ciliar/remanescente/área verde = hectares + % copa (pixel).
Titularidade/destinação só com documento; PROIBIDO inferir por imagem.
"""

from dataclasses import dataclass

TITULARIDADES = {"publica_por_afetacao", "privada", "indeterminada"}
DESTINACOES = {"verde_lazer", "institucional", "APP", "indeterminada"}


@dataclass
class AreaLedger:
    id: str
    classe: str
    area_ha: float | None
    ano: int | None
    titularidade: str = "indeterminada"
    destinacao: str = "indeterminada"
    fonte_documento: str = "PENDENTE"
    url_fonte: str = "PENDENTE"
    data_fonte: str = "PENDENTE"
    incerteza: str = "PENDENTE"
    metodo: str = "PENDENTE"

    def validar(self) -> list[str]:
        erros = []
        if self.titularidade not in TITULARIDADES:
            erros.append(f"titularidade inválida: {self.titularidade}")
        if self.destinacao not in DESTINACOES:
            erros.append(f"destinacao inválida: {self.destinacao}")
        if self.titularidade != "indeterminada" and self.fonte_documento == "PENDENTE":
            erros.append("titularidade afirmada sem fonte_documento")
        if self.destinacao != "indeterminada" and self.fonte_documento == "PENDENTE":
            erros.append("destinacao afirmada sem fonte_documento")
        if self.area_ha is not None and self.area_ha < 0:
            erros.append("area_ha negativa")
        return erros

    def candidata_floresta_bolso(self) -> bool:
        """Só verde_lazer pública por afetação. Institucional/APP/indeterminada: não."""
        return (
            self.titularidade == "publica_por_afetacao"
            and self.destinacao == "verde_lazer"
            and self.fonte_documento != "PENDENTE"
        )


def ganho_perda_ha(serie: dict[int, float], ano_a: int, ano_b: int) -> float | None:
    if ano_a not in serie or ano_b not in serie:
        return None
    return round(serie[ano_b] - serie[ano_a], 2)
