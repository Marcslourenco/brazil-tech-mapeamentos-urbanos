# Folha de captura — 27/12/2026 (substitui a de 25/12)

Decisão do contratante: captura com o **celular já instalado + GPS
logger, em modo avião**. MVP custo zero. Nenhuma compra, nenhum cartão,
nenhuma câmera nova, nenhuma hospedagem/infra nova — assuntos adiados
por decisão expressa, não propor.

Vale para: re-dirigida da Luiz Zanola (verdade 13 ímpar / 14 par / 27),
ida e volta da Av. Dudu Ferraz, segundo held-out da avenida e ruas do
Jardim Santa Rosa. Verdade de uma rua não transfere para outra.
Held-out e vídeos fora de qualquer treino.

## Correção de protocolo: NIVELAR a lente (não inclinar para cima)

A recomendação anterior de inclinar para caber a copa está **revogada**
(27/12): inclinar faz verticais convergirem (keystone) — poste em pé
aparece torto, mais na borda do quadro; 6 dos 7 falsos `poste_caido`
da avenida estavam à direita e o campo confirmou 0/7.

- [ ] Lente **nivelada**. Se a copa truncar no topo, registrar como
      limitação declarada da passada — não inclinar para compensar.
- [ ] Lente mais aberta só se testada e declarada: cabe mais copa, mas
      distorce mais e piora a homografia (trade-off registrado).
- [ ] Inclinação real de poste não se mede em quadro único sem
      referência de prumo: o entregável é candidato para revisão
      humana, com a ressalva de perspectiva escrita.

## Térmico (limite de hardware; duração útil segura NÃO fixada)

Análise dos gaps de 26/12 (27/12): fps nominal 24, não 30. Vídeo
longo (652 s): 184 gaps >0,1 s concentrados no início (128/55/1 por
terço; 183 antes de 360 s), fim limpo a ~23,7–24,0 fps. Vídeo curto
(252 s): 2 gaps, só nos últimos ~9 s. Não há degradação progressiva
consistente: **nenhuma duração útil segura é fixada com n=2**; trechos
de 3–5 min seguem como precaução, nem validada nem refutada. Cortar
curto não garante trecho limpo (o longo já nasce degradado); a
qualidade se mede no arquivo pós-captura (fps/gaps por trecho).
1080p + GPS + tela + sol + carga aquece. Mitigações de custo zero:

- [ ] **Modo avião** ligado (o GPS segue funcionando).
- [ ] **Não carregar** enquanto grava.
- [ ] Suporte na saída do ar-condicionado, sem capinha, brilho mínimo.
- [ ] Trechos de 3–5 min com pausa para esfriar.
- [ ] Suporte firme testado com a mão antes de andar.

## Logger: GRAVAR / PARAR — PAUSAR mantém o arquivo antigo

PAUSAR mantém o mesmo trajeto e o nome ancorado no início original.
Caso 26/12: o log do celular é o mesmo do Drive (940 pontos, tudo
24/12); "(3)" é duplicata de nome, não versão nova — não reenviar o
mesmo arquivo. Conferir na aba "arquivo" se existe qualquer entrada
com data da saída ou outro trajeto; se não houver, a gravação não
ocorreu ou não foi salva e o vídeo fica sem sincronia.

- [ ] **GRAVAR** inicia; **PARAR** encerra e fecha o arquivo. Usar
      PARAR no fim de cada saída.
- [ ] GPS ligado antes do vídeo e desligado depois; **esperar o fix
      estabilizar antes de iniciar o vídeo**, não apenas ligar o GPS
      antes (INDÍCIO 27/12: anotação 2 min 27 s antes da ida → 2 gaps;
      volta sem espera → 184 gaps no início; contenção de partida).
      Sair do logger por Home/seletor de apps, nunca pelo Voltar.
- [ ] Âncoras INICIO / RETORNO / FIM, carro parado 10 s em cada uma.
      Anotação (waypoint) não é início/fim de gravação.
- [ ] **Antes de sair da rua:** na aba "arquivo" do logger, conferir
      que existe log cujo horário casa com o início do vídeo.
- [ ] Conferir o relógio do aparelho contra a hora da rede.
- [ ] Teste de 10 s conferido nas propriedades: 1920×1080 e **fps real
      entregue** (fato de aparelho 27/12: fps nominal é **24**, não 30;
      a 24 fps e ~16 km/h o intervalo é ~0,18 m — o gargalo é a
      amostragem a 2 fps da análise, não a captura).

Mesmo aparelho = mesmo receptor GNSS para câmera e logger: não há duas
coordenadas competindo. O que divergiu no material de 24/12 foi
relógio (~49 min) e cadência, não posição.

## Geotag de foto (ligar antes do próximo held-out)

- [ ] Ligar a localização da câmera nativa + permissão do app (não vem
      por padrão: EXIF vazio nas 26 fotos do held-out Luiz Zanola,
      enquanto o vídeo original tinha `location` no contêiner).
- [ ] Foto de teste conferida: EXIF com GPS + hora. Isso elimina a
      ancoragem manual por número de fachada.
- [ ] Em vídeo a câmera grava ponto único, não trilha por segundo:
      o logger segue necessário para vídeo.

## Envio: cabo USB, vídeo bruto nunca sobe por internet

1080p30 medido a 20,3 Mbps = 152 MB/min; 15 min ≈ 2,3 GB. Upload de
40 min ≈ 7,7 Mbps de subida — não é defeito de app.

- [ ] **Cabo USB para o computador** (~25 MB/s em USB 2.0 → ~92 s;
      mesmo a 10 MB/s, ~4 min; 25–30× mais rápido, custo zero).
- [ ] Processamento local; só **resultado** sobe ao Drive. Registros
      (GPS + detecções + foto de evento) ~5 MB/h.
- [ ] **Proibido comprimir para caber**: compressão já inventou
      detecção (mato_alto 8 na cópia × 1 no original). Detecção de
      material comprimido nunca é ocorrência nem positivo de treino;
      declarar sempre a resolução de origem.
- [ ] Nunca via WhatsApp/Telegram (cópia de 24/12 chegou 854×480 sem
      `creation_time`). Sem Google Photos com economia de armazenamento.
- [ ] Conferir resolução/tamanho do que subiu; só apagar do celular
      após conferir. Avisar o nome exato do arquivo.

## Escala real (da calçada, sem entrar na pista)

Homografia exige ≥4 pontos coplanares não colineares e escala real;
norma é prior (linha de travessia 0,30–0,40 m, vão 0,30–0,80 m;
assumir 0,35 erra +16,7%/−12,5%; efeito das Res. CONTRAN
1.012/1.013/2024 não verificado).

- [ ] Uma faixa de pedestre: trena na largura de 2–3 listras + vão
      entre elas + nº total de listras, com foto pegando várias listras.
- [ ] Largura da faixa gramada/canteiro_central (os ~7 m da Dudu
      Ferraz são estimativa visual, não medida) e das calçadas dos
      dois lados, com referência e incerteza declaradas.
- [ ] Torre de transmissão: foto + vegetação embaixo + largura
      estimada da faixa de servidão (passos, método declarado).
      Largura oficial PENDENTE; risco segue indeterminado.
- [ ] O ~50×50 cm dos nº 23/25 da Luiz Zanola é indício visual, não
      medida, e está em outro plano (calçada × pista).

## Verificação de candidatos em campo (protocolo de busca)

Coordenada/estação = posição da **câmera**, não do objeto; o objeto
estava à frente, a distância desconhecida e não recuperável do CSV.

- [ ] Chegar ao ponto e não ver nada = **NÃO LOCALIZADO**, não "não há".
- [ ] Varrer 0–50 m à frente no sentido centro→bairro, no lado
      indicado; caixas <1% do quadro (ids 9, 11, 12, 15) exigem janela
      maior (80 m no kit), declarando quantos metros foram varridos.
- [ ] Lado do quadro é relativo à subida; descendo, inverte.
- [ ] "Não há" só com janela varrida e declarada. Para objeto grande e
      óbvio (poste caído), a observação direta em percurso prevalece
      mesmo sem janela medida — foi assim o 0/7 de 25/12. Para objeto
      pequeno (buraco), a janela segue exigida.
- [ ] 15 candidatos = 11 aglomerados em 7 paradas, span 2.346 m. A pé
      só paradas 1–3 (0–382 m); resto de carro, parando fora da pista.
      Buraco: fotografar da calçada/canteiro_central, nunca entrar na pista.
- [ ] Fotografar o poste **em pé** nos 7 pontos: são os confundidores,
      exemplos negativos com causa (imagens de fundo, sem caixa),
      aguardando envio do contratante. Nada entra em treino sem
      aprovação, revisão humana e portões. Negativos de maior interesse
      após a refutação da keystone: **fios em diagonal perto de poste**
      (feixe convergindo ao poste), não só poste em pé. Atualização
      27/12 18:57: nos vídeos de 26/12 o modo dominante foi **poste em
      pé dentro da caixa** chamado de caído (33/37; feixe 0/37 — modo
      local da avenida). Negativos que importam: **postes em pé em
      volume**. Nivelar a lente **não** conserta esse FP; nivelar segue
      por geometria geral/homografia.

## Segundo held-out e contagens (contrato de 25/12 + acréscimos)

- [ ] Trecho ~200 m por esquinas nomeadas, sentido declarado,
      escolhido **antes** de olhar detecção; preferir canteiro_central.
      Se sobrepor aglomerados de candidatos = verificação dirigida,
      sem taxa representativa e fora da calibração da fusão.
- [ ] Contagem primeiro, vídeo do mesmo trecho depois.
- [ ] Separar por posição: `calcada_lado_A` / `canteiro_central_ou_faixa`
      / `calcada_lado_B` / `faixa_servidao` — nunca somar. Só calçada é
      o que o IBGE conta por face.
- [ ] Grupos: indivíduos por grupo + separação estimada (é onde o
      detector perde, 4 → 1–2). Foto só de grupos e ambíguos; problemas
      (fogo, lixo, buraco, poda, galhos) foto de cada um.
- [ ] Cada foto marcada: trecho contado = held_out (nunca treino) ×
      extra de outro quarteirão = candidata a anotação futura.
- [ ] Contar postes por lado no trecho (converte "~30 m" em medida).
- [ ] "0 observadas" nunca "0 existentes"; detecção onde o campo
      observou ausência = FP por classe e posição.

## LGPD

Log bruto privado (trajeto pessoal de horas); derivado recorta só a
janela da rota; metadado de localização removido de qualquer derivado;
interior pós-queda descartado; placas/rostos com desfoque antes de
qualquer frame sair do privado; nenhum frame em relatório, só
agregados. Nada publicado sem decisão expressa de Marcos.

## CORREÇÃO 27/12/2026 18:40 BRT — caso do log (3)

O parágrafo "Caso 26/12" acima está errado (histórico mantido): o log
`(3)` era versão estendida (2.078 pts, 24 e 26/12) e os dois vídeos de
26/12 têm GPS a 1 Hz; a cópia no Drive era antiga (940 pts, só 24/12).
PARAR continua regra: PAUSAR gerou arquivo multi-dia difícil de achar.
Após subir ao Drive, conferir **tamanho e data** do arquivo, não só o
nome — nome igual com tamanho antigo = cópia velha. Lição de 27/12
18:57, dos dois lados: conferir o **conteúdo** do arquivo (nº de
pontos, data do último ponto, tamanho), não a tela de resumo do app
nem o nome no Drive — a leitura de resumo pode ser anterior à saída.
