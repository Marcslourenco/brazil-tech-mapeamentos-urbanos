# Relatorio de vazamento train/val — fechamento (v3.1, 2026-12-15)

## Julgamento visual da faixa 0,90–0,95 (21 pares)
Pranchas lado a lado (val x treino) geradas e inspecionadas par a par.

**Removidas — mesma cena (17):**
- poste_caido (10): IMG_8582, IMG_8663, POSTEEEEEES-CAIDOS-3, IMG_8529,
  Poste-caido-4, 316, IMG_8601, 345, IMG_8620, IMG_8480 — mesmo evento,
  quadros quase idênticos aos de treino.
- buraco_asfalto (1): G0027233 — quadro sequencial de dashcam (G0027231).
- fumaca_incendio (6): Img_506 (mesma lareira), NoiseWEBFire1090,
  WEBFire1090, MirrorWEBFire1090 (mesmo incêndio residencial),
  MirrorWEBSmoke2275 (mesma cena espelhada), Img_490 (mesmo close de folhas).

**Mantidas — fotos distintas (4):**
- fumaca_incendio WEBFire1460 (incêndio florestal) x prédio em chamas.
- fumaca_incendio new_fire_fire-596 (bombeiro/árvore) x campo com fumaça.
- mato_alto avenida-mato-alto-84 x entulho rotacionado.
- fumaca_incendio NoiseWEBFire1427 (bombeiro noturno) x campo com fumaça.

## v3.1 gerada
- Arquivo: dataset_unificado_v3.1.zip (privado, nao publicado)
- SHA256: 71b505ed6bef86f6d54002ccd9c5dacfb946a98df2a7cb27922d61c15648cdad
- Treino 7.873 imagens / 9.589 instancias; val 2.184 / 2.839;
  total 10.057 imagens / 12.428 instancias. Integridade do ZIP OK.
- Historico: v1 (2.580 val) e v2 (2.252) nao devem ser usadas nem subidas;
  v3 (2.201) substituida pela v3.1 antes do treino.

## Vazamento por recorte forte — medicao em amostra
Metodo: amostra aleatoria de 300 imagens de val da v3.1 (seed 20261215),
cada uma contra seu candidato de treino mais proximo. Template = crop
central 50% da val (32x32); busca por correlacao normalizada em janelas
deslizantes do treino (96x96, passo 8), 4 variantes (original, espelhado,
rot90, espelhado+rot90).
Resultado: maximo 0,809; p95 0,723; mediana 0,441; nenhum par >= 0,85.
Limite medido: na amostra, sem evidencia de vazamento por recorte forte
acima de 0,85. Nao e prova para os 2.184 pares nem para recortes fora do
centro/escala testada; nao bloqueia o treino.
