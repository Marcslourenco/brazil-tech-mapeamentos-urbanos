# Instrumento de captura PWA — decisão, marco e regra de compressão (25/12/2026)

Decisão do contratante: **NÃO construir o app-produto agora.** Ele mantém
câmera+logger na próxima saída. Autorizado apenas o **instrumento de
captura**: consertos bounded na PWA existente (`app-captura/`), sem
servidor, sem publicação, sem app de terceiros.

## Marco registrado — primeiro material sincronizado

Av. Dudu Ferraz, subida centro→bairro, original
`VID_20261224_165010.mp4` (1920×1080, duração medida no contêiner
313,67 s; corte em 290,9 s, interior descartado por LGPD) × log GPS
completo (940 pontos): **291 pontos a 1 Hz na janela útil, lacuna máxima
1 s, 2.518,9 m, mediana 3,1 m ao segmento de face IBGE, 51 segmentos.**
`id_face` PENDENTE (ID ausente na base local); homografia PENDENTE (sem
referência de escala). Nenhum erro inventado. O vídeo da Luiz Zanola
segue sincronia **impossível** (terminou antes de o log começar).
Detalhe: `docs/avenida_original_1080p_2026-12-25.md`.

## Regra nova — compressão fabrica detecção

Achado: `mato_alto` 1 detecção no original 1080p × 8 na cópia WhatsApp
854×480 (mesmos frames pareados). Compressão não só perde detalhe:
**fabrica detecção**.

- **PROIBIDO** usar detecção obtida de material comprimido como
  ocorrência ou como positivo de treino.
- Toda detecção citada declara a **resolução de origem**.
- `mato_alto` nesta avenida: candidato fraco/instável, **não ocorrência**
  (corrige leitura anterior de "positivos visíveis").
- `galhos_fios` 3 (só no original, 0–45 s, centro): candidatos sob
  portão de semântica, nunca "tocando" (sobreposição 2D não prova contato).
- `poste_caido` 7 e `fumaca_incendio` 0 no original seguem abaixo do
  portão de aceitação (0,548 e 0,518): **não prometer alerta** nessas
  classes, nem em `arvore_caida` (0,412).

## Seis consertos na app-captura — estado

a) **Perda de dado — corrigido.** Sem `SYNC_URL`, o envio baixa os
   arquivos e **mantém** o item na fila em estado
   `baixado_aguardando_conferencia`; apagar só após o operador conferir
   tamanho + SHA-256 do arquivo baixado contra os exibidos e confirmar.
   Com endpoint, apagar só com ack de integridade por arquivo
   (tamanho+SHA-256); resposta sem ack mantém o item
   (`enviado_sem_ack_integridade`). Nunca apagar por disparo de download.
b) **WakeLock + visibilidade — corrigido.** WakeLock de tela durante a
   gravação, repedido ao voltar à aba; perda/retorno de foco viram
   eventos marcados nos registros (`eventosVisibilidade`) com alerta na
   tela. Nunca falha silenciosa. Sem suporte a WakeLock, aviso visível.
c) **Portão de pré-partida ("OK para sair") — corrigido.** A gravação só
   começa com todos os itens OK, cada um exibido com estado: precisão
   GPS ≤8 m estável por ≥10 s com ≥5 fixes e GPS ativo; resolução REAL
   da trilha 1920×1080 confirmada (pedido `exact`, sem rebaixar em
   silêncio); espaço livre ≥2,0 GB estimado; bateria ≥30% ou carregando.
   Item desconhecido (API não exposta) = não confirmado = recusa.
   **O navegador NÃO expõe contagem de satélites/SNR** — o portão é por
   precisão em metros, não geometria de constelação; isso só um app
   nativo leria e não é prometido.
d) **`videoBitsPerSecond` explícito — corrigido:** 16 Mbps
   (~120 MB/min), em vez de escolha do navegador. Valor declarado em
   `app-captura/logica.js` (`LIMIARES`), gravado no manifesto.
e) **Offset GPS×vídeo — corrigido.** GPS começa no portão, vídeo depois;
   `gpsIniciadoEm`, `videoIniciadoEm` e `offsetGpsVideoMs` vão no
   manifesto de registros, mesma base de tempo do aparelho.
f) **Teste de 5 min no Redmi Note 15 — PENDENTE** (sem acesso ao
   aparelho): aquecimento, bateria, taxa real de GPS, sobrevivência com
   tela apagada, resolução real gravada, operação sem sinal. Enquanto
   não passar item por item, plano para terceiros = **DOIS APARELHOS**
   (um filma, outro loga). Não buscar app de terceiros sem decisão
   expressa (marca d'água, assinatura, termos).

Lógica pura testável em `app-captura/logica.js` (portão, canal,
`podeApagar`, offset), coberta por `tests/test_app_captura.py` via Node.

## Arquitetura de envio — separação implementada na fila

Número que decide (original da câmera): 1080p a ~20,3 Mbps =
**152 MB/min**; rota de 15 min = **2,3 GB**; 1 h = **9,1 GB**. Registros
(GPS 1 Hz + detecções + foto de evento) ≈ **5 MB/h**. Diferença ~1.800×.

- **Vídeo só no Wi-Fi**, fica no aparelho até lá (`fila-video`).
  Conexão celular nunca libera vídeo; tipo de rede não exposto exige
  confirmação explícita de Wi-Fi pelo operador.
- **Registros podem ir por dados móveis a cada 1–2 min**
  (`fila-registros`, ciclo de 90 s quando houver endpoint; sem endpoint,
  download é ação do operador). "Enviar a cada X minutos" vale para
  registros, não para vídeo.
- Na PWA a 16 Mbps o vídeo é ~120 MB/min (15 min ≈ 1,8 GB): a conclusão
  não muda.

Registro no ADR: `docs/adr_edge_first.md`, seção "Envio: vídeo x
registros (25/12/2026)".

## O que o instrumento pode rotular — e o que não pode

Pode: nome de rua/avenida por geocodificação reversa **offline** já
existente, com GPS sincronizado, por trecho e com fonte; consulta à
camada de área na posição atual como **"fragmento candidato"** /
**"APP candidata"**, com os rótulos vigentes (cobertura vegetal verde
por índice, composição não discriminada; APP sem cobertura vegetal
detectada por índice = INDÍCIO com ressalvas).

Proibido: "identificar praça/bosque/mata ciliar" a partir do vídeo.
Nome de praça/bosque segue PENDENTE sem cadastro consolidado; "mata
ciliar" exige classificação calibrada. Posição por trecho continua
antes de qualquer contagem; sem posição resolvida, contagem = PENDENTE.

## Tempo real — separado, não acoplado

Custo medido nesta VM: v3 16,0 + F1.2 9,9 s por minuto de vídeo = 2,3×
mais rápido que o tempo real, decode fora da conta. Viável em
notebook/servidor; **no celular NÃO medido** (benchmark Redmi Note 15
PENDENTE). Alimentar o sistema exige endpoint — servidor/API/banco geo
é item AUSENTE da auditoria GitHub. O instrumento de captura funciona
**sem servidor**; diagnóstico ao vivo e sinalizador de possível omissão
("possível omissão — massa vegetal sem marcação", nunca "árvore
perdida") ficam para quando o endpoint existir.

## Próxima saída

Câmera + logger com a folha corrigida (`docs/folha_captura_2026-12-25.md`),
incluindo conferir o log na aba "arquivo" **antes** de sair da rua. A
PWA se valida em teste separado de 2 min, não numa passada que importa.
Descida da avenida = fusão/geometria, sem verdade de campo. Luiz Zanola
com captura corrigida = contagem contra 13 ímpar / 14 par / 27 total,
teste de maior valor. Suporte firme antes de qualquer passada.

Guardrails mantidos: custo zero; nada simulado como real; held-out e
vídeos fora de qualquer treino; LGPD (log bruto privado, derivado
recorta a janela; localização do metadado removida de derivados;
interior pós-290,9 s descartado); nenhum e-mail, mensagem, formulário,
pagamento ou cartão; nada publicado sem decisão expressa de Marcos.
