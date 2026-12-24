# Vídeo avenida (Dudu Ferraz) 24/12/2026 — checagens 1–10

Material fora de treino; nenhum frame neste relatório (LGPD); R-GOV integral.

> **Correção do coletor (24/12/2026 18:11 BRT):** o vídeo analisado é a
> **subida da Av. Dudu Ferraz, sentido centro→bairro**, o mesmo enviado
> anteriormente; a queda do celular ocorreu nessa passada. A volta não
> foi enviada. Sem segunda passada: **sem fusão e sem contagem validada**.
> As seções históricas abaixo valem com esta correção.

## 0. O que realmente chegou (diverge do anunciado)

- **Drive: os 2 vídeos originais NÃO estão lá** (conferido 17:21–17:33 BRT;
  arquivo mais recente segue o da Luiz Zanola, 13:44). Upload não concluído
  ou não iniciado — PENDENTE do coletor.
- **1 vídeo anexado via WhatsApp**: 70.492.175 bytes, SHA-256
  `971abb07…6f21d`, **854×480, ~23,7 fps, 313,67 s, 1,80 Mbps, mp42, sem
  `creation_time`** = cópia recomprimida, NÃO o original. Não prova 1080p;
  é resolução MENOR que a Luiz Zanola (1024×576).
- **Logs anexados são novos**: mesmo track `20261224-132348` continuado —
  prefixo de 113 pontos idêntico ao log Luiz Zanola + 827 pontos novos
  (940 total). GPX SHA-256 `83838ad1…55da`, KML `2a706a63…2ecc`
  (anteriores: `be0ae437…`, `3cddb014…`); KML e GPX = mesmo log em 2 formatos, não somar.

## 1. Integridade

Vídeo anexado: moov presente (offset 48, faststart), mdat íntegro,
7.439 frames decodificados até o fim, sem truncamento — a recompressão
WhatsApp já remuxou; integridade do ORIGINAL (que desligou gravando)
segue NÃO VERIFICADA até ele chegar ao Drive. Log GPS: XML íntegro,
mas **parcial por construção**: termina 17:03:05 local a 38 km/h,
sem desaceleração = corte pela queda/desligamento.

## 2. Segmentação e sincronia

GPS local (UTC−3): 13:23–13:28 Luiz Zanola (antigo); lacuna 3 h;
16:28:50 fix breve; lacuna 17,5 min; 16:46–16:49 parado;
**16:50–16:55:50 subida ~2,69 km**; lacuna 176 s (retorno);
**16:58:46–17:03:05 volta ~1,68 km, cortada em movimento**.
Waypoints Inicio/Retorno/Fim 16:35:58/16:36:35/16:36:51 no mesmo ponto
— anteriores à retomada do track, não ancoram o vídeo.
Vídeo sem `creation_time`: **sincronia timestamp→lat/lon IMPOSSÍVEL**
nesta cópia; nenhum offset estimado. A hipótese inicial de que seria a
volta terminando ~17:03 foi **revogada pela correção do coletor em
24/12 18:11 BRT**: é a **subida, sentido centro→bairro**, e a queda
ocorreu nessa passada. Isso não cria sincronia nem autoriza casar o
vídeo com um trecho específico do log. Relógio aparelho × GPS: não
conferível sem metadado do original.

## 3. Regimes (queda)

Diff entre frames 2 fps: mediana 28,1; picos extremos de 290,9 s em
diante (máx 148,7 a 300,0 s). **Regime útil 0–~290 s; queda/inutilizável
~291–313,7 s** (céu/interior/volante), excluído das contagens. Nenhuma
calibração atravessa a queda; não há regime pós-queda aproveitável.

## 4. Configuração da via (evidência visual, frames privados)

Pista lateral única no quadro; **canteiro_central gramado largo à
ESQUERDA** com fileira de árvores; calçada e fachadas à direita. A outra
pista, se existe, não aparece — pista dupla NÃO confirmada pelo vídeo.
Largura do canteiro_central: medição PENDENTE (declarado 2–4 m, visual sugere
mais; não afirmar). Faixas beirada A/centro/B: indeterminado sem largura.
Lado das detecções v3 ≥0,25 pré-queda (terços do quadro): esquerda 510,
centro 230, direita 153 — concentração no canteiro_central, coerente.

## 5. Modelos e custo

v3 `arvore` (SHA `780893c1…2e94`) + F1.2 (best.pt SHA `7ec9adfb…2df0`,
portes VOID não usados). 620 frames a 2 fps: v3 60,2 s CPU, F1.2 59,2 s
→ **~11,5 s de CPU por minuto de vídeo por modelo** nesta VM.
F1.2 ≥0,25: buraco_asfalto 25, mato_alto 8, poste_caido 4,
fumaca_incendio 2 — sem verdade de campo, são candidatos, não ocorrências
confirmadas (poste/fumaça abaixo do portão, não prometer alerta).
FN por DESENHO: boca_lobo 501, placa E1 310, frutíferas 202/211,
poda/saúde — sem detector, separados de FN por dado/limiar.

## 6. Experimento de geometria (indicativo, não controlado)

Captura melhorou no enquadramento (copa inteira, capô mínimo) mas a
cópia é 480p — variável resolução NÃO isolada. v3 ≥0,25 pré-queda:
870 detecções, 504/582 frames com detecção (86,6%), 1,49 det/frame.
Luiz Zanola v3: descida 119 det, 71/85 frames (83,5%), 1,40/frame;
subida 79, 54/76 (71%), 1,04/frame. Ruas com densidades distintas
(canteiro_central contínuo × calçada): comparação indicativa apenas.
Detecções/100 m: NÃO calculado — distância do trecho filmado é
incerta sem sincronia. Grupo: máximo 7 simultâneas ≥0,25 (copa contínua
do canteiro_central); sem verdade de grupo nesta avenida, separação não validada.
FPS usado: 2 fps uniforme; 10–15 fps seletivo não rodado (sem grupo
de referência para medir ganho).

## 7. Fusão

NÃO executada: só chegou 1 passada (recomprimida) e sem sincronia GPS.
Correções D ativas no código (tolerância apertada, singleton entre
passadas, faixa central indeterminada, contexto) não têm o que fundir.
Nenhum piso/pontual/teto desta avenida — seria número sem base.

## 8. O que NÃO valida

Contagem (sem verdade de campo; 13/14/27 é Luiz Zanola, não transfere);
IDF1/ID-switch (sem identidade GT); cobertura geral; atribuição de face
(sem sincronia). Marco de GPS sincronizado NÃO atingido neste material:
log existe e cobre subida/volta, mas o vídeo recebido não tem relógio.
Homografia: PENDENTE (sem referência de escala nem sincronia).

## 9. LGPD

Frames só no armazenamento privado; relatório só com agregados.
Placas/rostos exigiriam desfoque antes de qualquer saída.

## 10. Próximo teste de maior valor (registrado)

Re-dirigir Luiz Zanola com captura corrigida (1080p conferido em teste
de 10 s, inclinação para cima, GPS antes/depois, âncoras INICIO/RETORNO/
FIM, parado 10 s nas pontas, suporte firme) — isola a variável captura
contra a verdade 27. E subir ao Drive o ORIGINAL da subida sem
recompressão e a volta, ainda não enviada: sem eles, itens 1/2/6/7/8
seguem parciais. FP=0 seria silêncio, não precisão; porte sem escala =
PENDENTE; mata ciliar no ledger de área; held-out e vídeos fora de treino.

## Correção de premissa (17:34 BRT, substitui a anterior)

É **passada única** (~313 s, queda dentro dela); a segunda passada
**não foi enviada** — não é upload pendente no Drive. Sem fusão entre
passadas, sem piso/pontual/teto, sem IDF1. Corte de uso: **~290 s**
(movimento abrupto desde 290,9 s; interior/céu ~296–313,7 s descartado,
LGPD). Resolução real do caminho de envio: 854×480 (WhatsApp recomprime;
original não recebido).

Classificação de trechos por tempo de vídeo (amostragem visual privada
a cada 15 s; **sem posição** — sincronia impossível, contagem por trecho
PENDENTE, nada somado como árvore de via):
- ~15–30 s: torres de transmissão ao fundo à esquerda — faixa de
  servidão **indeterminada, largura PENDENTE** de fonte oficial;
  vegetação na faixa não classificada sem geometria da faixa.
- ~120 s: fileira de palmeiras à direita (calçada) — morfologia distinta
  de copa; detecção v3 ali não validada como contagem.
- ~60–210 s: copas grandes contínuas no canteiro_central à esquerda (incl.
  mangueiras prováveis — espécie NÃO confirmada por frame 480p;
  frutífera segue FN por desenho, ID 212 sem detector).
- Canteiro_central gramado com mato alto ao longo do percurso: F1.2 mato_alto
  8 detecções ≥0,25 são positivos candidatos coerentes com o visual,
  sem verdade de campo.
- Placas de trânsito visíveis em cruzamentos: E1 (310) FN por desenho;
  anotação futura só com revisão humana e portões de bbox/vazamento.

Comparação com Luiz Zanola segue apenas indicativa de morfologia/
enquadramento (copa inteira × truncada; canteiro_central contínuo × calçada),
não de resolução nem de contagem. Próximo: Luiz Zanola corrigida
(verdade 27) + segunda passada da avenida em original, suporte firme.

## Arquivo do Drive "subindo avenida dudu.mp4" (conferido 24/12 18:00–18:05 BRT)

- Localizado no Drive: `subindo avenida dudu.mp4`, 70.480.750 bytes,
  SHA-256 `05ca6ce3…97c3`, MD5 confere com o Drive, upload criado
  17:42:17 BRT, tamanho/MD5 estáveis em 6 checagens (18:01–18:03 BRT).
  Nenhum outro arquivo novo apareceu no Drive nesse intervalo; se há
  outro upload em curso, ele não estava visível até 18:03 — PENDENTE.
- Integridade: moov presente (offset 48), 7.439 frames, 313,64 s de
  vídeo / 313,67 s de contêiner, sem truncamento. **Resolução real
  854×480, ~23,7 fps, 1,80 Mbps, sem `creation_time`** — NÃO é 1080p;
  o caminho de envio/gravação entregou 480p de novo.
- **É a MESMA passada da cópia WhatsApp já analisada, não uma segunda:**
  mesma duração ao milissegundo, mesmos 7.439 frames, mesma queda
  (~291 s) e mesmo interior descartado; SSIM médio 0,940 / PSNR 32,4 dB
  entre os dois arquivos (diferença = recompressão, 11.425 bytes).
  Nome "subindo" não cria passada nova: **sem fusão, sem contagem nova**
  — valem as detecções e ressalvas acima para este conteúdo.
- Direção **confirmada pelo coletor em 24/12 18:11 BRT**: é o mesmo
  vídeo enviado anteriormente, gravado na **subida da avenida, sentido
  centro→bairro**. A queda do celular ocorreu **nessa passada de
  subida**. A segunda passada, a volta, **não foi enviada**; portanto
  segue sem fusão entre passadas e sem contagem nova.
- Sincronia GPS: **IMPOSSÍVEL** também neste arquivo — sem
  `creation_time`; mtime do aparelho 16:26:15 BRT não casa com os
  trechos do log (subida 16:50–16:55:50; volta 16:58:46–17:03:05) e
  nenhum offset foi estimado. Posição métrica, homografia e face
  automática seguem PENDENTES/IMPOSSÍVEIS neste material.
- LGPD: nenhum frame publicado; folhas de contato usadas na comparação
  foram apagadas após a conferência. Vídeo fora de treino.
- Para fechar: subir o ORIGINAL da volta (a passada que falta) e, se
  possível, conferir propriedades 1920×1080 no arquivo já no Drive —
  este chegou 854×480. A correção de direção não valida contagem:
  continua sem verdade de campo nesta avenida.
