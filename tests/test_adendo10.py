"""ADENDO 10 A+B — vocabulário, Lei 3.830, 4 réguas/ledgers."""
import re
from pathlib import Path

import pytest

from brazil_tech_mapeamentos.conformidade import (
    CONFIG_JAU,
    HISTORICO_PLANO_DIRETOR_JAU,
    avaliar_conformidade,
    avaliar_especie_proibida,
)
from brazil_tech_mapeamentos.schema_evento import (
    RegistroEvento,
    denominadores_posicao,
)

RAIZ = Path(__file__).resolve().parents[1]
TERMO = "cante" + "iro"  # isolado, sem sufixo: proibido


# P4: rotulo fundido aposentado. So pode aparecer onde e nomeado como
# aposentado/rejeitado (registro em taxonomy.py, rejeicao em
# schema_evento.py, testes) ou no manifesto historico F1.2 pareado com
# pesos (docs/f1/manifesto_modelo_f12.json, nao reescrito). Fora disso,
# estado e evento usam os ids separados.
ROTULO_APOSENTADO = "cortada_sem" + "_replantio"
OCORRENCIAS_JUSTIFICADAS = {
    "src/brazil_tech_mapeamentos/taxonomy.py",
    "src/brazil_tech_mapeamentos/schema_evento.py",
    "docs/f1/manifesto_modelo_f12.json",
}


def test_vocabulario_sem_termo_isolado_nos_artefatos_principais():
    padrao = re.compile(rf"\b{TERMO}s?\b(?!_calcada|_central)")
    # Grafia fundida antiga: id aposentado ou "canteiro_calcada vazio"
    # (com espaco) no lugar do estado canteiro_calcada_vazio.
    padrao_fundido = re.compile(
        rf"{ROTULO_APOSENTADO}|canteiro_calcada vazio")
    alvos = [RAIZ / "README.md", RAIZ / "taxonomy.yaml"]
    for pasta, exts in (("src", "*.py"), ("docs", "*.md"),
                        ("docs", "*.csv"), ("docs", "*.json"),
                        ("tests", "*.py")):
        alvos += sorted((RAIZ / pasta).rglob(exts))
    ofensas = []
    for arq in alvos:
        rel = str(arq.relative_to(RAIZ))
        for n, linha in enumerate(
                arq.read_text(encoding="utf-8").splitlines(), 1):
            if padrao.search(linha):
                ofensas.append(f"{rel}:{n}:{linha.strip()}")
            if (padrao_fundido.search(linha)
                    and rel not in OCORRENCIAS_JUSTIFICADAS
                    and not rel.startswith("tests/")):
                ofensas.append(f"{rel}:{n}:{linha.strip()}")
    assert ofensas == []


def test_p4_vocabulario_estado_vs_evento_no_doc():
    doc = (RAIZ / "docs/adendo10_a_b_vocabulario_reguas.md").read_text()
    for trecho in ("canteiro_calcada_vazio", "estado observável",
                   "oportunidade de plantio",
                   "arvore_removida_sem_replantio",
                   "evento longitudinal", "N=3", "nao_observado",
                   "oclusão", "404"):
        assert trecho in doc, trecho


def test_conformidade_jau_valores_verificados():
    assert CONFIG_JAU.canteiro_calcada_min_m2 == 0.25
    assert CONFIG_JAU.tronco_unico_altura_preferencial_m == 2.00
    assert CONFIG_JAU.verificacao_fonte == "VERIFICADO_2026-12-21"
    assert "art. 7" in CONFIG_JAU.dever_inventario
    r = avaliar_conformidade(CONFIG_JAU, tronco_unico_altura_m=2.1,
                             canteiro_calcada_m2=0.20)
    assert r["tronco_unico_altura"]["status"] == "atende_preferencial"
    assert r["canteiro_calcada"]["status"] == "abaixo_do_limiar"
    # Abaixo do preferencial nao e ilegalidade; sem medicao PENDENTE.
    r2 = avaliar_conformidade(CONFIG_JAU, tronco_unico_altura_m=1.5)
    assert r2["tronco_unico_altura"]["status"] == "abaixo_do_preferencial"
    assert r2["canteiro_calcada"]["status"] == "PENDENTE"


def test_proibidas_art19_e_leitura_vias_pendente():
    for especie in ("tulipa_africana", "leucena"):
        assert avaliar_especie_proibida(
            CONFIG_JAU, especie, "calcada")["status"] == "proibida_art19"
        assert avaliar_especie_proibida(
            CONFIG_JAU, especie, "area_particular_urbana"
        )["status"] == "proibida_art19"
        assert avaliar_especie_proibida(
            CONFIG_JAU, especie, "canteiro_central")["status"].startswith(
            "PENDENTE_leitura_art19")
    assert "inconstitucional" in HISTORICO_PLANO_DIRETOR_JAU["LC_578_2020"]
    assert "LC_277_2006" in HISTORICO_PLANO_DIRETOR_JAU
    assert "LC_389_2010" in HISTORICO_PLANO_DIRETOR_JAU


def _reg(posicao, i, **kw):
    return RegistroEvento(id_evento=i, classe_id="arvore_media",
                          lat=-22.29, lon=-48.55, posicao=posicao, **kw)


def test_dois_ledgers_denominador_em_metros():
    regs = [_reg("calcada", "1", canteiro_calcada_m2=0.3),
            _reg("calcada", "2"), _reg("canteiro_central", "3"),
            _reg("praca", "4"), _reg(None, "5")]
    d = denominadores_posicao(regs, metros_so_calcada=200,
                              metros_calcada_canteiro_central=300)
    l1 = d["ledgers"]["ledger_so_calcada_fatec"]
    l2 = d["ledgers"]["ledger_calcada_canteiro_central_ibge"]
    assert (l1["contagem"], l1["denominador_metros"]) == (2, 200)
    assert l1["arvores_por_100m"] == 1.0 and l1["arvores_por_km"] == 10.0
    assert (l2["contagem"], l2["denominador_metros"]) == (3, 300)
    assert d["fora_dos_dois"] == 1 and d["sem_posicao_pendente"] == 1
    assert "PENDENTE" in d["censo_fatec_ano_campo"]
    # Sem metros: densidade PENDENTE, nunca estimada.
    d2 = denominadores_posicao(regs)
    ledger = d2["ledgers"]["ledger_so_calcada_fatec"]
    assert ledger["densidade_status"] == "PENDENTE"
    assert ledger["arvores_por_km"] is None
    with pytest.raises(ValueError):
        denominadores_posicao(regs, metros_so_calcada=0)
    # Termo isolado nao e posicao; area negativa rejeitada.
    with pytest.raises(ValueError, match="canteiro_central"):
        _reg(TERMO, "9").validar()
    with pytest.raises(ValueError):
        _reg("calcada", "9", canteiro_calcada_m2=-1).validar()


def test_doc_quatro_reguas_e_proibicao_ndvi():
    doc = (RAIZ / "docs/adendo10_a_b_vocabulario_reguas.md").read_text()
    for trecho in ("4 réguas", "Presença IBGE", "Fatec UDP 01",
                   "Lei 3.830", "NDVI", "Proibido", "Ribeirão",
                   "dois ledgers", "metros", "2017-18", "PENDENTE",
                   "0,25 m²", "2,00 m", "tulipa-africana", "leucena",
                   "inconstitucional", "LC 277/2006", "LC 389/2010",
                   "LC 578/2020"):
        assert trecho in doc, trecho
