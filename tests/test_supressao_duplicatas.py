"""Testes da supressão de duplicatas mesma classe (M6, 27/12/2026).

Sintéticos + fotos conhecidas do held-out Luiz Zanola usando as detecções v3
salvas (``f1/arvore_colapsada_v3/resultados/eval_depois_v3.csv``, fora do
repo, privado): uso só como teste/validação, nunca treino. Sem o arquivo
(ex.: CI), os testes das fotos são pulados com motivo declarado — os
sintéticos sempre rodam.
"""

from __future__ import annotations

import csv
import json
import pathlib

import pytest

from brazil_tech_mapeamentos.supressao_duplicatas import (
    DeteccaoCaixa,
    contencao,
    iou,
    suprimir_duplicatas,
)

ARVORE = 14  # classe colapsada do v3 diagnóstico


def caixa(conf: float, x0: float, y0: float, x1: float, y1: float, classe=ARVORE):
    return DeteccaoCaixa(classe, conf, x0, y0, x1, y1)


# --- sintéticos -----------------------------------------------------------


def test_duplicata_contida_e_suprimida_mantendo_maior_confianca():
    grande = caixa(0.70, 0.10, 0.10, 0.60, 0.90)
    dentro = caixa(0.40, 0.20, 0.20, 0.40, 0.60)  # inteira dentro da grande
    resultado = suprimir_duplicatas([dentro, grande])  # ordem invertida de propósito
    assert resultado.mantidas == (grande,)
    assert len(resultado.suprimidas) == 1
    suprimida = resultado.suprimidas[0]
    assert suprimida.deteccao == dentro
    assert suprimida.mantida == grande
    assert suprimida.contencao == pytest.approx(1.0)
    assert suprimida.motivo == "contencao"  # IoU baixo: é o caso que o NMS perde
    assert suprimida.iou < 0.50


def test_duplicata_tamanho_parecido_deslocada_e_suprimida_por_iou():
    a = caixa(0.80, 0.10, 0.10, 0.50, 0.90)
    b = caixa(0.60, 0.18, 0.10, 0.58, 0.90)  # IoU ~0,67
    resultado = suprimir_duplicatas([a, b])
    assert resultado.mantidas == (a,)
    assert resultado.suprimidas[0].motivo in ("iou", "contencao+iou")


def test_vizinhas_de_grupo_nao_sao_suprimidas():
    # Copas vizinhas que se sobrepõem parcialmente (contenção ~0,33): árvores
    # distintas de grupo NÃO podem colapsar.
    a = caixa(0.70, 0.00, 0.10, 0.45, 0.80)
    b = caixa(0.65, 0.30, 0.10, 0.75, 0.80)
    c = caixa(0.60, 0.60, 0.10, 1.00, 0.80)
    resultado = suprimir_duplicatas([a, b, c])
    assert resultado.mantidas == (a, b, c)
    assert resultado.suprimidas == ()


def test_classes_diferentes_nunca_se_suprimem():
    arvore = caixa(0.90, 0.10, 0.10, 0.60, 0.90, classe=ARVORE)
    galhos = caixa(0.80, 0.20, 0.20, 0.40, 0.60, classe=6)
    resultado = suprimir_duplicatas([arvore, galhos])
    assert len(resultado.mantidas) == 2
    assert resultado.suprimidas == ()


def test_limiar_e_parametrizavel_e_validado():
    grande = caixa(0.70, 0.10, 0.10, 0.60, 0.90)
    parcial = caixa(0.40, 0.45, 0.20, 0.75, 0.60)  # contenção = 0,50
    assert contencao(grande, parcial) == pytest.approx(0.50)
    assert len(suprimir_duplicatas([grande, parcial]).mantidas) == 2  # padrão 0,80
    # 0,49 e não 0,50: a contenção exata 0,50 pode cair abaixo por ponto flutuante.
    assert len(suprimir_duplicatas([grande, parcial], limiar_contencao=0.49).mantidas) == 1
    with pytest.raises(ValueError):
        suprimir_duplicatas([grande], limiar_contencao=0.0)
    with pytest.raises(ValueError):
        suprimir_duplicatas([grande], limiar_iou=1.5)


def test_medidas_e_caixa_degenerada():
    a = caixa(0.5, 0.0, 0.0, 0.5, 0.5)
    b = caixa(0.5, 0.25, 0.0, 0.75, 0.5)
    assert iou(a, b) == pytest.approx(1 / 3)
    assert contencao(a, b) == pytest.approx(0.5)
    assert iou(a, caixa(0.5, 0.6, 0.6, 0.9, 0.9)) == 0.0  # disjuntas
    with pytest.raises(ValueError):
        caixa(0.5, 0.5, 0.0, 0.5, 0.5)
    de_xywhn = DeteccaoCaixa.de_xywhn(ARVORE, 0.5, [0.5, 0.5, 0.4, 0.6])
    assert (de_xywhn.x_min, de_xywhn.y_max) == (pytest.approx(0.3), pytest.approx(0.8))


def test_vazio_e_ordem_de_entrada_preservada_nas_mantidas():
    assert suprimir_duplicatas([]).mantidas == ()
    a = caixa(0.30, 0.00, 0.00, 0.20, 0.50)
    b = caixa(0.90, 0.50, 0.00, 0.70, 0.50)
    assert suprimir_duplicatas([a, b]).mantidas == (a, b)


# --- fotos conhecidas (detecções v3 salvas, held-out privado) --------------

_CSV_V3 = (
    pathlib.Path(__file__).resolve().parents[2]
    / "f1/arvore_colapsada_v3/resultados/eval_depois_v3.csv"
)


def _deteccoes_foto(arquivo: str, piso_conf: float) -> list[DeteccaoCaixa]:
    with _CSV_V3.open(newline="", encoding="utf-8") as fh:
        for linha in csv.DictReader(fh):
            if linha["arquivo"] == arquivo:
                return [
                    DeteccaoCaixa.de_xywhn(d["cls"], d["conf"], d["xywhn"])
                    for d in json.loads(linha["deteccoes_json"])
                    if d["conf"] >= piso_conf
                ]
    raise AssertionError(f"foto não encontrada no CSV v3: {arquivo}")


pytestmark_fotos = pytest.mark.skipif(
    not _CSV_V3.exists(),
    reason="detecções v3 salvas ausentes (arquivo privado fora do repo); "
    "teste das fotos PENDENTE neste ambiente",
)


@pytestmark_fotos
def test_foto_mamoeiro_45_duplicata_contida_suprimida():
    # nº 45: 3 detecções >= 0,25; a de conf 0,260 está 99,8% contida na de
    # 0,296. Sobram 2 (a principal + a caixa da direita, região distinta —
    # supressão geométrica não decide se é outra árvore/fundo).
    resultado = suprimir_duplicatas(_deteccoes_foto("03_45_mamoeiro.jpg", 0.25))
    assert len(resultado.mantidas) == 2
    assert len(resultado.suprimidas) == 1
    assert resultado.suprimidas[0].contencao == pytest.approx(0.998, abs=0.01)
    # Com piso 0,10 entra também a caixa de 0,225, 100% contida na principal.
    resultado_010 = suprimir_duplicatas(_deteccoes_foto("03_45_mamoeiro.jpg", 0.10))
    assert len(resultado_010.mantidas) == 2
    assert len(resultado_010.suprimidas) == 2


@pytestmark_fotos
def test_foto_palmeira_23_duplicata_disjunta_nao_e_suprimida():
    # Limite declarado: >= 0,25 as 2 caixas da palmeira nº 23 são disjuntas
    # (contenção 0) — geometria não suprime; segue 2. Com piso 0,10, a caixa
    # de conf 0,105 está 93% contida na de 0,448 e é suprimida (5 -> 4).
    resultado = suprimir_duplicatas(_deteccoes_foto("01_23_palmeira.jpg", 0.25))
    assert len(resultado.mantidas) == 2
    assert resultado.suprimidas == ()
    resultado_010 = suprimir_duplicatas(_deteccoes_foto("01_23_palmeira.jpg", 0.10))
    assert len(resultado_010.mantidas) == 4
    assert len(resultado_010.suprimidas) == 1
    assert resultado_010.suprimidas[0].contencao == pytest.approx(0.930, abs=0.01)


@pytestmark_fotos
def test_fotos_grupo_75_e_40_nao_colapsam():
    # Grupo de 4 árvores: nenhuma caixa de vizinha pode ser suprimida.
    for arquivo in ("06_07_75_quatro_arvores_1.jpg", "06_07_75_quatro_arvores_2.jpg"):
        for piso in (0.25, 0.10):
            deteccoes = _deteccoes_foto(arquivo, piso)
            resultado = suprimir_duplicatas(deteccoes)
            assert len(resultado.mantidas) == len(deteccoes), (arquivo, piso)
            assert resultado.suprimidas == ()
    for piso, esperado in ((0.25, 1), (0.10, 7)):
        resultado = suprimir_duplicatas(_deteccoes_foto("02_40_quatro_arvores.jpg", piso))
        assert len(resultado.mantidas) == esperado
        assert resultado.suprimidas == ()
