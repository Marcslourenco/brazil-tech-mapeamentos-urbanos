# Held-out de campo Rua Luiz Zanola + arquitetura/guardas — 24/12/2026

Ordem de Marcos (A–P). Rota held-out (vídeo) segue prioridade 1 quando
chegar; este held-out complementa, não fura fila. R-GOV integral:
nenhum e-mail, mensagem, formulário, pagamento ou cartão. Material
bruto privado fora do repo público:
`~/workspace/brazil-tech-mapeamentos/heldout_luiz_zanola_2026-12-24/`
(README + `registry_2026-12-24.csv` com SHA-256 de cada arquivo/imagem).

## A. Arquivos no Drive — VERIFICADO 24/12/2026

Localizados por prefixo na conta do projeto. São **RAR v4**, não ZIP
(divergência de formato registrada, conteúdo íntegro):

- `rua_luiz_zanola_heldout_2026-12-24 lado_impar_descendo.rar` —
  4.263.823 bytes, SHA-256
  `1f54f4ec3a2977e3ef39d282e57de7ccbb08c7a4c5ca70231d0f3d45f10753d4`,
  15 imagens + Thumbs.db.
- `rua_luiz_zanola_heldout_2026-12-24 lado_par_descendo.rar` —
  3.142.829 bytes, SHA-256
  `0eb2819fc0e984974a0f583ee76ea10545a3362af7021cf1a78513083a8c3e94`,
  11 imagens + Thumbs.db; 3 imagens da Rua Mario Meira Marcílio
  classificadas no registry como `ledger_area_mata_ciliar` (item I),
  nunca contagem de via. Estrutura por lado preservada, nomes
  originais mapeados no registry, nada renomeado em silêncio.

EXIF **vazio** nas 26 imagens (1280×960): hora/GPS **PENDENTE**, sem
inventar; ancoragem pelo endereço declarado. Sem README nos arquivos:
README gerado do relato, atribuído ao coletor Marcos Lourenço.

Achado: `04_45_amoreira_close.jpg` ≡ `05_45_amoreira_contexto.jpg`
(SHA-256 idêntico `ed8993fe…14c9`) — não há contexto distinto; teste
de espécie com/sem fruto tem 1 imagem até nova foto (PENDENTE do
coletor, se quiser). Fotos do topo/panorâmica: pista única, **sem
canteiro_central** observado.

## B/C. Contrato e contagem de referência

fonte=`campo_morador`, coletor=Marcos Lourenço (mora na rua),
2026-12-24T09:00-03:00, `held_out` (NUNCA treino), caminhada ambos os
lados descendo, unidade=lado de quadra (face), critério tronco
lenhoso > ~2 m (mudas à parte), só calçada/espaço público.

| face | árvores | frutíferas | bocas_lobo | galhos_fios |
|---|---|---|---|---|
| ímpar descendo | 13 | 2 (mamoeiro 211 + amoreira 202, nº 45) | 2 | 0 |
| par descendo | 14 | 1 (mamoeiro 211, final, entrelaçado) | 0 observadas | 3 |
| total | 27 | 3 | 2 | 3 |

Casos-limite e canteiro_calcada ~50×50 cm nos nº 23/25 (=0,25 m², mínimo
legal Lei 3.830/2003 art. 6º f; estimativa visual sem trena, no
mínimo, não abaixo) e portes PARCIAL (médio, grande ipê nº 75, muda
nº 95; sem muito grande/pequena/arbusto): detalhe no README privado.
Lixeira do topo (par) não é `lixo_irregular`: detecção = FP.

## D/E. Leitura de campo e ausência observada

Fonte primária é o coletor: nº 207 na foto final do ímpar fica como
relatado; convenção de paridade não corrige campo; divergência futura
registra as duas leituras com fonte. "Altura do nº 160" é referência
de posição (lado par), bocas no lado ímpar conforme o coletor.
Detalhe parcial dos trechos genéricos não trava nem é erro.
Bocas no par: **"0 observadas"**, nunca "0 existentes"; detecção = FP.

## F. Fiação compartilhada — implementado

`guardas.py`: `TIPOS_REDE`, `severidade_copa_fio()` (tipo_rede é
metadado, nunca rebaixa severidade), `ROTULO_GALHOS_FIOS` exato:
"contato aparente copa–fiação aérea compartilhada — risco elétrico
potencial, NÃO confirmado em campo". Portão de semântica de
`copa_fio.py` mantido (2D nunca gera "tocando"). São os primeiros
positivos reais de `galhos_fios` (3, lado par).

## G. IBGE — registrar, não extrapolar

Faixa ≥5 correta; piso 5 subestima 2,6×–2,8× nestas 2 faces (n=2,
rua arborizada; proibido extrapolar para a cidade). 27.876 segue
PISO, não estimativa central. 1 quadra/2 faces físicas × 3
trechos/3 bairros no cadastro = divergência de segmentação; não
somar trechos como faces sem declarar o casamento.

## H. Tabela de validação — preparada, executar com o vídeo

Held-out (verdade) e vídeo (insumo) separados; nunca treinar com o
held-out. Sem acurácia única: acertos/FP/FN e incerteza por classe.

| teste | esperado (campo) | detectado (modelo) | FP | FN | incerteza/nota |
|---|---|---|---|---|---|
| árvores ímpar | 13 | PENDENTE vídeo | | | |
| árvores par | 14 | PENDENTE vídeo | | | |
| árvores total | 27 | PENDENTE vídeo | | | |
| mamoeiro 211 | 2 (nº 45 ímpar; final par entrelaçado) | PENDENTE | | | final difícil de carro |
| amoreira 202 | 1 (nº 45, só pelo fruto) | PENDENTE | | | 1 imagem (duplicata A); com/sem fruto parcial |
| bocas_lobo ímpar | 2 (1 fácil + 1 difícil altura nº 160) | PENDENTE | | | |
| bocas_lobo par | 0 observadas | PENDENTE | qualquer detecção = FP | — | ausência observada a pé |
| galhos_fios par | 3 | PENDENTE | | | rótulo F; 2D ≠ contato |
| galhos_fios ímpar | 0 | PENDENTE | qualquer detecção = FP | — | |
| poda radical nº 25 | 1 (saúde) | PENDENTE | | | |
| muda nº 95 | 1 com mato | PENDENTE | | | limite inferior de detecção |
| lixeira topo par | não é lixo_irregular | PENDENTE | detecção = FP | — | |
| portes | médio/grande/muda | PENDENTE | | | PARCIAL: sem muito grande/pequena/arbusto |
| canteiro_central | não observado | PENDENTE | | | pista única nas fotos |

## I. Mata ciliar Mario Meira Marcílio

3 imagens no ledger de ÁREA (registry: `ledger_area_mata_ciliar`),
separadas das árvores de via; dois métodos, dois cadernos,
denominadores nunca somados; não contar indivíduos por foto de mata.
Sem área/hectares afirmados a partir de foto: PENDENTE de polígono e
método do ledger (canônico 23/12, sem número de "mata ciliar" até
classificação calibrada).

## J. Faixa de servidão de transmissão — sem modelo novo

`guardas.avaliar_risco_faixa_servidao()`: cruza `mato_alto` +
`fumaca_incendio` com a faixa; risco é vegetação pegando fogo e
desligamento sem contato físico (calor/ionização). Traçado: Mapa
Arruamento 2022, legenda "alta tensão" (referência visual oficial,
aproximado, incerteza declarada). Largura da faixa **PENDENTE** de
fonte oficial, não inventada: sem largura/geometria o resultado é
indeterminado.

## K. Hipótese energia × chuva/vento — HIPÓTESE, não causa

"Em Jaú a energia cai/intermitente quando chove e venta": plausível,
causas concorrentes (galho rompendo condutor, queda de árvore, raio,
vento em cabo, objeto levado, flashover, sobrecarga). Teste
desenhado: cruzar (a) contatos copa-fiação nossos por trecho/data,
(b) chuva/vento Cemaden/INMET, (c) registro de interrupção por local
— (c) PENDENTE de fonte; sem ele, proibido afirmar causalidade.

## L. Arborização + Segura — portal lido 24/12/2026

VERIFICADO no portal da Prefeitura (lido 2026-12-24):
https://jau.sp.gov.br/noticia/15540/arborizacao-segura-substituicao-de-arvores-comeca-em-julho
— programa CPFL em parceria com municípios, Jahu 70ª cidade da CPFL
Paulista; 350 indivíduos a suprimir por levantamento da empresa
aprovado pela SEMEIA; 20 plantadas por removida (~7.000); empresa
corta, tritura, destoca, conserta calçadas e doa mudas sem custo ao
município; acompanhamento e plantio com a SEMEIA; termo assinado "na
manhã (28)", substituição a partir do mês seguinte (julho). A página
não exibe ano: "termo jun/2024", "campo desde nov/2024", laudo
individual e poda preventiva municipal seguem **INDÍCIO/PENDENTE**
do relato, não confirmados nesta fonte. Sem contato (R-GOV).

Distinção implementada em `guardas.classificar_conflito_arvore()`:
leucena/tulipa-africana (art. 19, inclusive área particular urbana,
substituição em espaço público 180/365 dias) e proibidas em vias
(eucalipto, guapuruvu, figueiras, flamboyant, paineira, pinheiros,
espirradeira, grevílea) = substituição legalmente devida, base legal
expressa; árvore saudável/nativa sob fiação = conflito de manejo,
não justificativa de corte.

## M. Guardas do produto — schema e rótulos

`guardas.GUARDAS_PRODUTO`/`ROTULO_GUARDAS`: não emite laudo, não
autoriza corte, não recomenda supressão; documenta, prioriza
vistoria, mede antes/depois. `schema_evento.validar()` rejeita
registro com `emite_laudo`/`autoriza_corte`/`recomenda_supressao`
verdadeiro em extras. Neutralidade registrada.

## N. Auditoria de compensação — capacidade, sem número afirmado

Com o que existe (`comparacao_dias.py`, contagem por track, LST por
setor): medir sobrevivência de mudas plantadas (1/2/3 anos) e
temperatura de superfície antes/depois de remoção; copa e sombra são
medíveis. Carbono e alometria **parqueados**, não prometer. Nenhum
número de compensação sem passada real: 350×20=7.000 é aritmética do
programa, não sobrevivência medida.

## O. Destinação por config — sem contato

`guardas.DESTINACAO_OCORRENCIA_JAU`: `galhos_fios` → SEMEIA (poda
preventiva municipal); risco iminente pode acionar a concessionária
em caráter emergencial como decisão/ação humanas. Config apenas;
nenhum e-mail, mensagem ou WhatsApp.

## P. Não executar / não perseguir

Treinar com o held-out; publicar sem autorização expressa; somar com
o censo Fatec UDP 01; tratar como inventário completo da rua (uma
passada, uma pessoa, um dia); contato externo; atas COMDEMA/Câmara,
LAI, manifestação, contato SEMEIA/CPFL. LGPD: desfoque de
rostos/placas antes de qualquer publicação.
