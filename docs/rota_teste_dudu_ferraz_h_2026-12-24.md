# H — Rota teste Av. Dudu Ferraz (canteiro_central) — 24/12/2026

Registro da ordem de Marcos, item H. Executar **quando gravar** — este
documento não afirma que a rota foi feita. Ida e volta na mesma avenida,
canteiro_central de **2–4 m** de largura (medir e registrar a largura
real do trecho; 2–4 m é a faixa esperada, não medição).

## Protocolo corrigido (antes de sair e durante)

1. **Teste de 10 s em 1080p30 antes de sair** e conferir as propriedades
   do arquivo (resolução/fps reais). Se não for 1920×1080, ajustar e
   repetir — o HUD do PWA mostra a resolução real da trilha e avisa se
   abaixo de 1920×1080; o plano B (Open Camera) fixa 1920×1080 30 fps.
2. **Original sem recompressão:** enviar o arquivo original; nunca por
   app que recomprime (WhatsApp reduz resolução — o vídeo de 24/12
   chegou 1024×576). Loop desligado, áudio desligado (LGPD).
3. **Inclinação levemente para cima:** copas inteiras no quadro, mínimo
   de capô/painel. Copa truncada no topo não dispara detector treinado
   em árvore inteira.
4. **GPS antes e depois do vídeo:** iniciar a trilha GPS antes de gravar
   e parar depois; ao trocar de app, usar **Home, nunca Voltar** (Voltar
   pode encerrar a gravação da trilha). Conferir que a trilha tem pontos
   cobrindo todo o vídeo.
5. **Relógio conferido com a rede:** relógio do celular sincronizado
   (automático/rede) e anotar a hora de saída **com segundos, em
   Brasília (−03)** — sem fuso declarado, vídeo × GPX desloca 3 h.
6. Ida e volta pelo mesmo trecho, sem anotação dirigindo; qualquer
   contagem de referência é a pé, depois (ver abaixo).

## O que esta rota prova × o que não prova

**Prova** (se protocolo cumprido e arquivos íntegros):

- **Sincronia** vídeo × trilha GPS (mesmo relógio, cobertura antes/depois);
- **posição métrica** ao longo da via (estação por GPS, não proxy);
- **homografia**/geometria de captura com copas inteiras a 1080p;
- **sync do PWA** (gravação, fila offline, HUD, diagnóstico tethered
  se ligado — latência alvo 1–3 s, não tempo real estrito);
- atribuição de **face** e a **fusão do canteiro_central visto das duas
  beiradas** (ida e volta) casada por GPS: a mesma árvore vista dos dois
  sentidos é uma, não duas.

**Não prova contagem.** Sem verdade de campo do trecho, número de
detecções é contagem por frame/passada, não árvores únicas validadas.
A validação de contagem segue o **held-out Luiz Zanola (13 ímpar /
14 par / 27 total)**, que continua fora de qualquer treino.

- **Opcional:** contar a pé um trecho de ~100 m do canteiro_central (antes de
  olhar as detecções, para não viesar) cria um **2º held-out** de
  contagem para canteiro_central — **nunca treino**, igual ao Luiz
  Zanola. Sem essa contagem, o trecho não vira verdade de campo
  retroativamente.

## Canteiro_central estreito (2–4 m): regras de leitura

- **Largura medida é restrição, não detalhe:** registrar a largura real
  por trecho. Em 2–4 m, as duas beiradas estão a poucos metros: copas
  das duas fileiras se tocam/sobrepõem na imagem e tronco pode estar no
  centro — separar "árvore da beirada A" de "árvore da beirada B" pela
  imagem sozinha é frequentemente impossível.
- Modelo de faixas: **beirada A / centro / beirada B**, com a faixa
  atribuída por posição do tronco quando visível; copa sem tronco
  visível não ganha faixa por chute.
- **Nunca excluir automaticamente** detecção por estar fora da faixa
  esperada ou do lado "errado": em canteiro_central estreito, projeção e
  inclinação deslocam a copa; exclusão automática vira FN silencioso.
  Detecção fora do esperado vai para revisão, não para o lixo.
- **Intervalo largo onde não distinguir:** onde as fileiras não se
  separam, a contagem do trecho é intervalo piso/teto **largo e
  declarado** (fusão B5), nunca número pontual fingindo precisão. O
  denominador canteiro_central nunca se mistura com só-calçada.
- Ida × volta: a fusão das duas beiradas é por estação GPS + lado;
  divergência ida/volta entra no intervalo, não é resolvida escolhendo
  a passada maior.
