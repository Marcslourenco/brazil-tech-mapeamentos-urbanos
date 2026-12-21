from datetime import datetime, timedelta, timezone
from pathlib import Path

from brazil_tech_mapeamentos.captura_video import FrameExtraido
from brazil_tech_mapeamentos.comparacao_dias import comparar_dias
from brazil_tech_mapeamentos.duplicate_filter import Deteccao
from brazil_tech_mapeamentos.pipeline_rota import CaixaDeteccao, processar_rota
from brazil_tech_mapeamentos.trilha_gps import PontoGPS, TrilhaGPS

INICIO = datetime(2026, 12, 15, 12, 0, 0, tzinfo=timezone.utc)


class DetectorStub:
    """Stub determinístico de teste — NÃO é modelo real."""

    rotulo = "stub-teste-rotulado"

    def detectar(self, frame: Path) -> list[CaixaDeteccao]:
        indice = int(frame.stem.split("_")[1])
        caixas = []
        if indice < 6:  # mesmo buraco em 6 frames seguidos
            caixas.append(CaixaDeteccao("buraco_asfalto", 0.9, 0.5, 0.7, 0.2, 0.1))
        if indice >= 8:  # lixo aparece depois
            caixas.append(CaixaDeteccao("lixo_irregular", 0.8, 0.3, 0.6, 0.15, 0.15))
        return caixas


def _frames(n: int) -> list[FrameExtraido]:
    return [
        FrameExtraido(Path(f"frame_{i:06d}.jpg"), i, i / 2.0) for i in range(n)
    ]


def _trilha() -> TrilhaGPS:
    return TrilhaGPS([
        PontoGPS(INICIO, -22.2965, -48.5579),
        PontoGPS(INICIO + timedelta(seconds=60), -22.2905, -48.5519),
    ])


def test_contagem_uma_vez_por_passada() -> None:
    resultado = processar_rota(_frames(12), _trilha(), INICIO, DetectorStub())
    assert resultado.deteccoes_brutas == 10
    assert resultado.objetos_contados == 2
    assert {e.classe_id for e in resultado.eventos} == {
        "buraco_asfalto", "lixo_irregular"
    }
    assert resultado.frames_sem_gps == 0


def test_dedup_entre_dias_com_historico() -> None:
    historico = [Deteccao(
        id="ontem-1", classe_id="buraco_asfalto",
        latitude=-22.2965, longitude=-48.5579,
        timestamp=INICIO - timedelta(days=1), confianca=0.85,
    )]
    resultado = processar_rota(
        _frames(12), _trilha(), INICIO, DetectorStub(), historico=historico
    )
    assert {e.classe_id for e in resultado.eventos} == {"lixo_irregular"}
    assert resultado.duplicados_entre_dias == 1


def test_comparacao_dias() -> None:
    def det(id_: str, classe: str, lat: float, lon: float, dia: int) -> Deteccao:
        return Deteccao(id_, classe, lat, lon,
                        INICIO + timedelta(days=dia), 0.9)

    ontem = [det("a", "buraco_asfalto", -22.2965, -48.5579, 0),
             det("b", "lixo_irregular", -22.2800, -48.5400, 0)]
    hoje = [det("a2", "buraco_asfalto", -22.2966, -48.5578, 1),
            det("c", "mato_alto", -22.2700, -48.5300, 1)]
    comp = comparar_dias(ontem, hoje)
    assert comp.resumo() == {"novos": 1, "persistentes": 1, "resolvidos": 1}
    assert comp.novos[0].classe_id == "mato_alto"
    assert comp.resolvidos[0].classe_id == "lixo_irregular"


class DetectorDoisMesmaClasse:
    """Dois objetos da mesma classe no mesmo frame (regressão dry-run C5:
    ids de detecção colidiam e o dedup levantava ValueError)."""

    rotulo = "stub-teste-rotulado"

    def detectar(self, frame: Path) -> list[CaixaDeteccao]:
        return [
            CaixaDeteccao("buraco_asfalto", 0.9, 0.3, 0.7, 0.2, 0.1),
            CaixaDeteccao("buraco_asfalto", 0.8, 0.8, 0.7, 0.2, 0.1),
        ]


def test_ids_unicos_dois_objetos_mesma_classe_mesmo_frame() -> None:
    resultado = processar_rota(_frames(6), _trilha(), INICIO,
                               DetectorDoisMesmaClasse())
    assert resultado.objetos_contados == 2
    assert len({e.id for e in resultado.eventos}) == len(resultado.eventos)
