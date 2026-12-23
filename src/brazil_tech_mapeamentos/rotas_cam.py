"""Contrato rota -> painel: ``rotas_cam.json`` por ``id_face`` (23/12/2026).

Estável e independente de cidade. Regras inegociáveis:

- O que NÃO foi observado fica ``None`` (nulo), nunca zero. Zero é
  observação ("vi e não havia"); nulo é ausência de observação.
- NÃO sobrescreve a base IBGE 2022: as duas fontes aparecem lado a lado
  no painel, cada uma com sua data. Este arquivo carrega só a passada.
- Uma passada atualiza só o que a câmera realmente viu: campos fora do
  campo de visão / ocluídos / sem cobertura permanecem nulos.
- Faixa de árvores na mesma régua do IBGE Entorno ("0", "1-2", "3-4",
  ">=5"), para comparação lado a lado sem converter faixa em contagem.
  Contagem pontual, quando existir, vai em campo próprio com intervalo
  piso/teto (B5); nunca derivada da faixa.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field

FAIXAS_ARVORES = frozenset({"0", "1-2", "3-4", ">=5"})
PRESENCAS = frozenset({"presente", "ausente", "obstruida", "danificada"})


@dataclass
class FaceObservada:
    """Observação de uma face de quadra numa passada de câmera."""

    id_face: str
    data_passada: str  # ISO 8601 com fuso, ex. 2026-12-23T10:00:00-03:00
    faixa_arvores: str | None = None  # régua IBGE; None = não observado
    boca_lobo: str | None = None  # PRESENCAS; None = não observado
    calcada: str | None = None  # presente/ausente; None = não observado
    obstaculo_calcada: bool | None = None
    ocorrencias: list[dict] = field(default_factory=list)
    cobertura: str = "parcial"  # "completa" | "parcial"
    fonte: str = "camera_rota"

    def validar(self) -> None:
        if not self.id_face:
            raise ValueError("id_face obrigatório (chave de junção IBGE)")
        if "T" not in self.data_passada:
            raise ValueError("data_passada ISO 8601 com hora e fuso")
        if self.faixa_arvores is not None and self.faixa_arvores not in FAIXAS_ARVORES:
            raise ValueError(f"faixa_arvores fora da régua IBGE: {self.faixa_arvores}")
        for campo in ("boca_lobo", "calcada"):
            valor = getattr(self, campo)
            if valor is not None and valor not in PRESENCAS:
                raise ValueError(f"{campo} inválido: {valor}")
        if self.cobertura not in {"completa", "parcial"}:
            raise ValueError("cobertura: completa|parcial")


def gerar_rotas_cam(faces: list[FaceObservada], municipio_ibge: str) -> str:
    """Serializa o contrato. Nulos preservados; IBGE 2022 intocado."""
    for face in faces:
        face.validar()
    payload = {
        "contrato": "rotas_cam/v1",
        "municipio_ibge": municipio_ibge,
        "regra_nulo": "null = não observado; nunca zero",
        "base_ibge_2022": "não sobrescrita; exibida lado a lado com data",
        "faces": [asdict(f) for f in faces],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)
