"""Drenagem como camada de infraestrutura + risco hídrico como contexto.

ADENDO 5+6 Blocos 3/4 + ADENDO 7 itens 2/3. Três camadas:
(a) dispositivo visível (boca_lobo 501 entrada na guia != bueiro_tampa
    502 tampa/poço de visita; 503 sarjeta, 504 água parada, 505 erosão
    reservados; 907-911 anulados) — detectável,
    fora do baseline atual, treino só no ciclo seguinte;
(b) estado/espaçamento/ausência — derivados, nunca classe nova;
(c) rede subterrânea — NÃO detectável por câmera; só cadastro oficial,
    senão o achado é "cadastro ausente", nunca inferência.

Risco: area_risco/histórico NULOS sem fonte oficial. risco_obstrucao é
derivação. Alagamento (901) segue reservado: não treinar, sem modelo
hidrológico, sem previsão de cota/vazão, sem mancha de inundação.
"""

from __future__ import annotations

import csv
import io
import itertools
import math
from dataclasses import dataclass, field
from datetime import date, datetime

CLASSES_DISPOSITIVO = frozenset({"boca_lobo", "bueiro_tampa", "sarjeta_canaleta"})
CLASSES_DRENAGEM = CLASSES_DISPOSITIVO | {"agua_parada", "erosao_solo"}
MIN_PASSADAS_DEFAULT = 3  # ADENDO 7: ausência só com >=N passadas c/ cobertura
FATOR_OCLUSAO = 0.5  # oclusão reduz confiança (fator declarado, calibrar na rota)
ESTADOS = frozenset({"livre", "obstruida", "soterrada", "danificada", "indeterminado"})
CLASSES_OBSTRUCAO_PROXIMA = frozenset(
    {"lixo_irregular", "entulho_construcao", "mato_alto"}
)
FONTES_RISCO = frozenset({"mapa_oficial", "registro_cidadao"})
ROTULO_NAO_CONFIRMADA = "detecção automática não confirmada"


@dataclass
class Dispositivo:
    """Dispositivo visível detectado (camada a). Estado é atributo."""

    id_dispositivo: str
    classe_id: str
    lat: float
    lon: float
    estado: str = "indeterminado"
    confianca: float | None = None
    foto_ref: str | None = None
    data_deteccao: str | None = None  # ISO 8601
    rua: str | None = None
    trecho_id: str | None = None
    face_quadra: str | None = None
    revisado_humano: bool = False
    n_passadas: int = 1
    ocluido: bool = False

    @property
    def confianca_ajustada(self) -> float | None:
        """Oclusão reduz confiança; nunca binário, nunca inventa confiança."""
        if self.confianca is None:
            return None
        return round(self.confianca * (FATOR_OCLUSAO if self.ocluido else 1.0), 4)

    def validar(self) -> None:
        if self.classe_id not in CLASSES_DRENAGEM:
            raise ValueError(f"classe de dispositivo inválida: {self.classe_id!r}")
        if self.estado not in ESTADOS:
            raise ValueError(f"estado inválido: {self.estado!r}")
        if not (-90 <= self.lat <= 90 and -180 <= self.lon <= 180):
            raise ValueError("coordenadas inválidas")
        if self.confianca is not None and not (0 <= self.confianca <= 1):
            raise ValueError("confianca fora de 0–1")
        if self.data_deteccao:
            datetime.fromisoformat(self.data_deteccao)
        if self.n_passadas < 0:
            raise ValueError("n_passadas não pode ser negativo")


@dataclass
class ContextoRisco:
    """Contexto por face/trecho (Bloco 4.1). Nulo até fonte oficial."""

    face_quadra: str | None = None
    trecho_id: str | None = None
    area_risco_inundacao: bool | None = None
    historico_alagamento: tuple[str, ...] = ()  # datas ISO
    fonte_do_dado: str | None = None  # mapa_oficial | registro_cidadao
    data_fonte: str | None = None

    def validar(self) -> None:
        if self.area_risco_inundacao is not None and not self.fonte_do_dado:
            raise ValueError("area_risco exige fonte_do_dado (nunca inferir)")
        if self.fonte_do_dado is not None and self.fonte_do_dado not in FONTES_RISCO:
            raise ValueError(f"fonte_do_dado inválida: {self.fonte_do_dado!r}")
        for d in self.historico_alagamento:
            date.fromisoformat(d)
        if self.data_fonte:
            date.fromisoformat(self.data_fonte)


@dataclass
class CadastroRedeSubterranea:
    """Camada (c): só cadastro oficial; ausência é achado, não inferência."""

    fonte: str | None = None  # prefeitura | SAEMJA | Aguas de Jau | ...
    data_fonte: str | None = None
    trechos: tuple[dict, ...] = field(default_factory=tuple)

    @property
    def status(self) -> str:
        return "cadastro_oficial" if self.fonte else "cadastro ausente"


def _dist_m(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(math.radians, (*a, *b))
    h = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6_371_000 * math.asin(math.sqrt(h))


def espacamento(dispositivos: list[Dispositivo],
                referencia: dict | None = None) -> list[dict]:
    """Espaçamento OBSERVADO (descritivo) entre bocas de lobo do trecho.

    ADENDO 7: sem referência declarada (norma/manual/local) não há
    limiar nem déficit — deficit="PENDENTE". Não inventar limiar.
    referencia, se houver: {"fonte": str, "espacamento_max_m": float}.
    """
    dispositivos = [d for d in dispositivos if d.classe_id == "boca_lobo"]
    por_trecho: dict[str, list[Dispositivo]] = {}
    for d in dispositivos:
        d.validar()
        por_trecho.setdefault(d.trecho_id or "", []).append(d)
    saida = []
    for trecho, itens in sorted(por_trecho.items()):
        ordenados = sorted(itens, key=lambda d: (d.lon, d.lat))
        for anterior, atual in itertools.pairwise(ordenados):
            saida.append({
                "trecho_id": trecho or None,
                "de": anterior.id_dispositivo,
                "para": atual.id_dispositivo,
                "distancia_m": round(
                    _dist_m((anterior.lat, anterior.lon), (atual.lat, atual.lon)), 1),
                "rotulo": "espacamento_observado",
                "referencia": referencia,
                "deficit": ("PENDENTE" if not referencia else
                            "acima_da_referencia" if referencia.get(
                                "espacamento_max_m") is not None and _dist_m(
                                (anterior.lat, anterior.lon),
                                (atual.lat, atual.lon)) > referencia["espacamento_max_m"]
                            else "dentro_da_referencia"),
            })
    return saida


def deficit_microdrenagem(trechos: list[dict],
                          dispositivos: list[Dispositivo],
                          min_passadas: int = MIN_PASSADAS_DEFAULT,
                          referencia: dict | None = None) -> list[dict]:
    """Ausência observada por trecho; déficit só com referência declarada.

    ADENDO 7: exige >=min_passadas (default 3) passadas com cobertura
    (trecho["n_passadas"]); ultima_passada sozinha = 1 passada, cobertura
    insuficiente. Sem referência (norma/manual/local), status é
    "ausencia_observada" e deficit="PENDENTE" — nunca limiar inventado.
    Déficit não é prova de descumprimento.
    """
    com_dispositivo = {d.trecho_id for d in dispositivos if d.trecho_id}
    saida = []
    for t in trechos:
        n = t.get("n_passadas", 1 if t.get("ultima_passada") else 0)
        if n < min_passadas:
            status, deficit = "cobertura_insuficiente", "PENDENTE"
        elif t.get("trecho_id") in com_dispositivo:
            status, deficit = "com_dispositivo", "nao_aplicavel"
        elif referencia:
            status, deficit = "deficit_dispositivo", "declarado_com_referencia"
        else:
            status, deficit = "ausencia_observada", "PENDENTE"
        saida.append({**t, "n_passadas": n, "status_microdrenagem": status,
                      "deficit": deficit, "referencia_deficit": referencia})
    return saida


def risco_obstrucao_drenagem(dispositivo: Dispositivo,
                             deteccoes_proximas: list[dict],
                             contexto: ContextoRisco | None = None,
                             raio_m: float = 15.0) -> dict:
    """Derivação Bloco 4.2 — não é classe, não treina alagamento.

    deteccoes_proximas: dicts classe_id/lat/lon (lixo/entulho/mato).
    Sem fonte oficial, area_risco entra como None (desconhecido),
    nunca como False inferido.
    """
    dispositivo.validar()
    if contexto is not None:
        contexto.validar()
    proximas = [
        d for d in deteccoes_proximas
        if d.get("classe_id") in CLASSES_OBSTRUCAO_PROXIMA
        and _dist_m((dispositivo.lat, dispositivo.lon),
                    (float(d["lat"]), float(d["lon"]))) <= raio_m
    ]
    area_risco = contexto.area_risco_inundacao if contexto else None
    fatores = []
    if dispositivo.estado in {"obstruida", "soterrada", "danificada"}:
        fatores.append(f"estado_{dispositivo.estado}")
    if proximas:
        fatores.append(f"{len(proximas)}_deteccao_obstrucao_proxima")
    if area_risco is True:
        fatores.append("area_risco_oficial")
    nivel = ("alto" if len(fatores) >= 2 else
             "medio" if fatores else "baixo")
    return {
        "id_dispositivo": dispositivo.id_dispositivo,
        "risco_obstrucao_drenagem": nivel,
        "fatores": fatores,
        "area_risco_inundacao": area_risco,  # None = sem fonte, não é "não"
        "rotulo": ROTULO_NAO_CONFIRMADA,
    }


def relatorio_defesa_civil(dispositivos: list[Dispositivo],
                           trechos: list[dict],
                           contextos: list[ContextoRisco] | None = None,
                           cadastro: CadastroRedeSubterranea | None = None,
                           deteccoes_proximas: list[dict] | None = None,
                           data_relatorio: str | None = None) -> str:
    """Template 1 página (Bloco 3.4): três seções separadas.

    Obstrução (limpeza) x déficit de dispositivo (obra) x área de risco
    oficial (contexto). Nunca déficit como prova de descumprimento de TAC.
    """
    contextos = contextos or []
    cadastro = cadastro or CadastroRedeSubterranea()
    linhas = [
        "# Drenagem — relatório Defesa Civil (1 página)",
        (f"Data: {data_relatorio or 'PENDENTE'} · {ROTULO_NAO_CONFIRMADA} · "
         "foto/GPS/data por item; revisão humana antes de ação."),
        "",
        "## 1. Obstrução — acionável pela limpeza (priorizado)",
        "| rua/trecho | classe | estado | GPS | data | foto | risco derivado |",
        "|---|---|---|---|---|---|---|",
    ]
    ctx_por_face = {c.face_quadra: c for c in contextos if c.face_quadra}
    obstrucoes = [d for d in dispositivos
                  if d.estado in {"obstruida", "soterrada", "danificada"}]
    for d in sorted(obstrucoes, key=lambda x: (x.rua or "", x.trecho_id or "")):
        risco = risco_obstrucao_drenagem(
            d, deteccoes_proximas or [], ctx_por_face.get(d.face_quadra))
        linhas.append(
            f"| {d.rua or d.trecho_id or 'PENDENTE'} | {d.classe_id} | {d.estado} "
            f"| {d.lat:.6f},{d.lon:.6f} | {d.data_deteccao or 'PENDENTE'} "
            f"| {d.foto_ref or 'PENDENTE'} | {risco['risco_obstrucao_drenagem']} |")
    if not obstrucoes:
        linhas.append(
            "| — | sem obstrução detectada na passada | — | — | — | — | — |")
    linhas += ["", "## 2. Ausência observada / déficit — obra (não é prova de descumprimento)",
               ("Déficit PENDENTE sem referência declarada (norma/manual/local); "
                "ausência só com >=3 passadas com cobertura."),
               "| trecho/rua | status | passadas |", "|---|---|---|"]
    for t in deficit_microdrenagem(trechos, dispositivos):
        if t["status_microdrenagem"] in {"deficit_dispositivo", "ausencia_observada"}:
            linhas.append(f"| {t.get('rua') or t.get('trecho_id')} "
                          f"| {t['status_microdrenagem']} (deficit={t['deficit']}) "
                          f"| {t['n_passadas']} |")
    linhas += ["", "## 3. Área de risco oficial — contexto (fonte declarada)"]
    com_fonte = [c for c in contextos if c.fonte_do_dado]
    if com_fonte:
        for c in com_fonte:
            c.validar()
            linhas.append(
                f"- face {c.face_quadra or c.trecho_id}: risco={c.area_risco_inundacao} "
                f"fonte={c.fonte_do_dado} data_fonte={c.data_fonte} "
                f"histórico={list(c.historico_alagamento)}")
    else:
        linhas.append("- PENDENTE: sem mapa oficial/registro cidadão ingerido; "
                      "risco não inferido.")
    linhas += ["", f"Rede subterrânea: {cadastro.status}"
               + (f" (fonte {cadastro.fonte}, {cadastro.data_fonte})"
                  if cadastro.fonte else " — cadastro oficial não localizado/ingerido.")]
    return "\n".join(linhas) + "\n"


# --- CEMADEN (Bloco 4.4) -------------------------------------------------
# Fonte pública verificada em 19/12/2026: Mapa Interativo
# (mapainterativo.cemaden.gov.br) — download mensal por UF/município atrás
# de confirmação de segurança (captcha) e, p/ PCD Acqua/hidrológicas,
# nome+e-mail com link por e-mail. Sem API pública documentada localizada;
# não contornar captcha. Ingestão = arquivo baixado por humano (ação
# humana) lido por ler_serie_cemaden_csv; cruzamento por timestamp/face.

def ler_serie_cemaden_csv(texto: str) -> list[dict]:
    """Lê CSV de precipitação já baixado (humano) do Mapa Interativo.

    Aceita colunas flexíveis (estacao/codigo, datahora/timestamp UTC,
    precipitacao_mm/chuva_mm). Sem inventar: linha inválida = erro.
    """
    leitor = csv.DictReader(io.StringIO(texto))
    if not leitor.fieldnames:
        raise ValueError("CSV CEMADEN sem cabeçalho")
    campos = {c.strip().lower(): c for c in leitor.fieldnames}

    def col(*nomes: str) -> str:
        for n in nomes:
            if n in campos:
                return campos[n]
        raise ValueError(f"CSV CEMADEN sem coluna {nomes}")

    c_est = col("estacao", "codigo_estacao", "cod_estacao", "nome_estacao")
    c_ts = col("datahora", "timestamp", "data_hora", "datetime")
    c_mm = col("precipitacao_mm", "chuva_mm", "precipitacao", "chuva")
    serie = []
    for linha in leitor:
        ts = datetime.fromisoformat(linha[c_ts].strip().replace("Z", "+00:00"))
        serie.append({"estacao": linha[c_est].strip(),
                      "timestamp_utc": ts.isoformat(),
                      "precipitacao_mm": float(linha[c_mm])})
    return sorted(serie, key=lambda r: r["timestamp_utc"])


def acumulado_janela(serie: list[dict], inicio: str, fim: str,
                     estacao: str | None = None) -> float:
    """Soma mm em [inicio, fim] ISO — cruza obstrução x chuva medida."""
    ini, f = datetime.fromisoformat(inicio), datetime.fromisoformat(fim)
    return round(sum(
        r["precipitacao_mm"] for r in serie
        if ini <= datetime.fromisoformat(r["timestamp_utc"]) <= f
        and (estacao is None or r["estacao"] == estacao)), 2)
