"""Mapeamento do schema ao banco relacional de Silva Filho et al. 2002.

VERIFICADO em 19/12/2026 no SciELO (Revista Árvore 26(5):629-642):
https://www.scielo.br/j/rarv/a/KtDyJNtBmFLkfPCxjGjfhPR/?lang=pt
Ficha em cinco partes: I Localização/Identificação (rua, nº imóvel,
bairro, nome da árvore, largura rua/calçada); II Dimensões (altura geral,
altura 1ª ramificação, diâmetro copa, PAP); III Biologia (estado geral
ótimo/bom/regular/péssimo/morta, equilíbrio, fitossanidade+intensidade,
local de ataque, injúrias); IV Entorno/Interferências (posição na
calçada, tráfego, paisagem, fiação/posteamento/iluminação/sinalização/
muro: atual/potencial/ausente); V Definição de ações (poda/reparos/
substituição/canteiro_calcada + qualidade). Relacional: espécie x indivíduo
separados; Iir (valor espécie/condição/localização/biométrico) e índice
de riqueza de espécies (d) por bairro/cidade; fotos digitais.

Divergências nossas (registradas, não escondidas): unidade publicada é
setor/distrito IBGE e face oficial (bairro só aproximação não oficial);
medição é por visão com confiança/incerteza e cobertura (passadas),
não ficha manual; saúde é classificador de recorte (401-403, mais
canteiro_calcada_vazio 405, estado da cova; o evento 406 de remoção
sem replantio é longitudinal N=3, não recorte), não a
escala ótimo..morta; PAP vira dap_cm nulo até LiDAR; Iir/valoração e
ações de manejo ficam fora do MVP (sem preço inventado); diversidade
nossa = Shannon+riqueza declarados, não o índice (d) deles.
"""

# campo nosso -> (parte Silva Filho, campo/equivalente, divergência)
MAPEAMENTO = {
    "id_evento": ("I", "identificação do indivíduo", "chave nossa, georreferenciada"),
    "classe_id": ("I/III", "nome da árvore / espécie",
                  "17 frutíferas + portes; espécie além disso PENDENTE"),
    "lat/lon": ("I", "rua + nº imóvel + bairro",
                "GPS + setor/face IBGE; bairro aproximação não oficial"),
    "altura_estimada_m": ("II", "altura geral", "estimativa monocular com incerteza (F1.5)"),
    "dap_cm": ("II", "PAP/DAP", "nulo até LiDAR; não estimar silenciosamente"),
    "volume_copa_m3": ("II", "diâmetro da copa", "nulo até LiDAR; copa 2D não é volume"),
    "saude_arvore": ("III", "estado geral/fitossanidade",
                     "401-403 por recorte + 405 estado da cova; 406 evento, não ótimo..morta"),
    "galhos_fios": ("IV", "fiação atual/potencial",
                    "classe detectada + clearance aparente, não contato afirmado"),
    "tipo_evento": ("V", "ações (poda/substituição)",
                    "ciclo de vida observado, sem recomendação de manejo no MVP"),
    "confianca/ultima_passada": ("—", "sem equivalente",
                                 "cobertura/freshness da visão; acréscimo nosso"),
    "banda_ibge": ("—", "sem equivalente", "indicador Entorno por face; acréscimo nosso"),
    "iir_valoracao": ("fórmulas", "Iir",
                      "FORA do MVP; não implementar sem método/preço verificados"),
}
