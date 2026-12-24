"""Auditoria de distribuicao de bbox — portao de admissao de dataset.

Motivo (24/12/2026): as caixas dos 5 portes do treino F1.2 eram gabarito
fixo centrado por classe (centro 0,5/0,5 e w/h constantes; o tamanho da
caixa codificava a classe). mAP de origem ~1,0 era tautologia e o modelo
detectou 0/27 arvores na primeira rua real. Contar instancias nao basta:
antes de treinar, auditar area relativa, centro e unicidade por classe.

Regras de reprova (declaradas, nao silenciosas):
- caixa full-frame (w>=0,999 e h>=0,999) em classe de deteccao;
- uma unica geometria (cx,cy,w,h) repetida em >=90% das caixas da classe
  com n>=20: gabarito, nao anotacao;
- centro identico em >=90% das caixas com n>=20.
Area >0,8 nao reprova sozinha (close-up legitimo existe), mas e reportada.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class AuditoriaClasse:
    classe: int
    caixas: int
    area_mediana: float
    frac_area_maior_08: float
    frac_full_frame: float
    geometrias_unicas: int
    frac_geometria_dominante: float
    frac_centro_dominante: float
    reprovada: bool
    motivos: tuple[str, ...]


def auditar_labels(linhas_por_classe: dict[int, list[tuple[float, float, float, float]]]
                   ) -> list[AuditoriaClasse]:
    """linhas: classe -> [(cx, cy, w, h) normalizados]."""
    saida = []
    for classe in sorted(linhas_por_classe):
        caixas = linhas_por_classe[classe]
        n = len(caixas)
        if n == 0:
            saida.append(AuditoriaClasse(classe, 0, 0.0, 0.0, 0.0, 0, 0.0, 0.0,
                                         False, ()))
            continue
        areas = sorted(w * h for _, _, w, h in caixas)
        mediana = areas[n // 2] if n % 2 else (areas[n // 2 - 1] + areas[n // 2]) / 2
        geo = Counter((round(cx, 4), round(cy, 4), round(w, 4), round(h, 4))
                      for cx, cy, w, h in caixas)
        centros = Counter((round(cx, 4), round(cy, 4)) for cx, cy, _, _ in caixas)
        frac_geo = geo.most_common(1)[0][1] / n
        frac_centro = centros.most_common(1)[0][1] / n
        frac_full = sum(1 for _, _, w, h in caixas if w >= 0.999 and h >= 0.999) / n
        motivos = []
        if frac_full > 0:
            motivos.append(f"full-frame em {frac_full:.1%} das caixas")
        if n >= 20 and frac_geo >= 0.90:
            motivos.append(
                f"gabarito fixo: 1 geometria em {frac_geo:.1%} das caixas")
        if n >= 20 and frac_centro >= 0.90:
            motivos.append(f"centro fixo em {frac_centro:.1%} das caixas")
        saida.append(AuditoriaClasse(
            classe=classe, caixas=n, area_mediana=mediana,
            frac_area_maior_08=sum(1 for a in areas if a > 0.8) / n,
            frac_full_frame=frac_full, geometrias_unicas=len(geo),
            frac_geometria_dominante=frac_geo,
            frac_centro_dominante=frac_centro,
            reprovada=bool(motivos), motivos=tuple(motivos)))
    return saida


def _normalizar_caminho_split(caminho: str) -> str:
    c = caminho.strip().strip("'\"").replace("\\", "/").lower()
    while c.startswith("./"):
        c = c[2:]
    return c.rstrip("/")


def auditar_vazamento_split(data_yaml_texto: str,
                            hashes_train: set[str] | None = None,
                            hashes_val: set[str] | None = None,
                            ) -> tuple[str, ...]:
    """Portao anti-vazamento (24/12/2026): split declarado + hash.

    Reprova (retorna motivos) se:
    - `val` aponta para o mesmo caminho de `train` ou para caminho cujo
      ultimo componente e `train` (o ZIP dos portes tinha
      `val: images/train`: validacao era o proprio treino);
    - qualquer hash de imagem de val sobrepoe hash de train (vazamento
      por construcao, mesmo com caminhos distintos e nomes trocados).
    Sem hashes fornecidos, so o caminho declarado e auditado — quem chama
    declara isso; ausencia de hash nao e aprovacao de conteudo.
    """
    caminhos: dict[str, str] = {}
    for linha in data_yaml_texto.splitlines():
        linha = linha.split("#", 1)[0].strip()
        for chave in ("train", "val"):
            if linha.startswith(f"{chave}:"):
                caminhos[chave] = _normalizar_caminho_split(
                    linha.split(":", 1)[1])
    motivos = []
    train, val = caminhos.get("train"), caminhos.get("val")
    if val is None:
        motivos.append("data.yaml sem `val:` declarado")
    elif train is not None and val == train:
        motivos.append(f"val aponta para o treino: val={val} == train")
    elif val.rsplit("/", 1)[-1] == "train":
        motivos.append(f"val aponta para pasta de treino: val={val}")
    if hashes_train is not None and hashes_val is not None:
        sobrepostos = hashes_train & hashes_val
        if sobrepostos:
            motivos.append(
                f"vazamento por hash: {len(sobrepostos)} imagem(ns) de val "
                "identica(s) a train")
    return tuple(motivos)


def ler_labels_yolo(textos: list[str]) -> dict[int, list[tuple[float, float, float, float]]]:
    """Textos de arquivos label YOLO (classe cx cy w h) -> dict por classe."""
    por_classe: dict[int, list[tuple[float, float, float, float]]] = {}
    for texto in textos:
        for linha in texto.splitlines():
            toks = linha.split()
            if len(toks) < 5:
                continue
            classe = int(float(toks[0]))
            cx, cy, w, h = (float(t) for t in toks[1:5])
            por_classe.setdefault(classe, []).append((cx, cy, w, h))
    return por_classe
