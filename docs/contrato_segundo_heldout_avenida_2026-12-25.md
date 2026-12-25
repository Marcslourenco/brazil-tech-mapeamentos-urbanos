# Segundo held-out — Av. Dudu Ferraz, contrato de entrada (25/12/2026)

Preparado antes da saída do coletor. Held-out nunca entra em treino;
vídeo do mesmo trecho é insumo de teste, também fora de treino, e os dois
permanecem separados (campo = verdade; vídeo = insumo). R-GOV integral;
LGPD: fotos de campo privadas, desfoque de rostos/placas antes de
qualquer saída do privado.

## Contrato

- fonte = campo_morador | coletor = Marcos Lourenço
- tipo = held_out (NUNCA treino)
- data/hora = registrar na coleta, com fuso -03:00
- trecho = ~2 quarteirões (~200 m) definido por **esquinas** (nomear as
  duas esquinas e o sentido); registrar se inclui os aglomerados de
  poste do CSV de verificação ou trecho distinto
- método = caminhada, contagem e foto por indivíduo/grupo; depois vídeo
  curto do MESMO trecho com logger (GPS antes do vídeo e depois do
  vídeo, sair do logger por Home/seletor, nunca Voltar; conferir na aba
  "arquivo" que o log casa com o início do vídeo antes de sair da rua;
  suporte firme; 1080p conferido em teste de 10 s e nas propriedades já
  no Drive; envio galeria→Drive em Wi-Fi, nunca WhatsApp/Telegram)
- critério_árvore = tronco lenhoso, altura > ~2 m; mudas à parte
- escopo = só espaço público; quintal/paisagismo privado NÃO entra na
  contagem de via (registrar à parte se fotografado)

## Contagem separada por posição — nunca somar

| posição | o que é | regra |
|---|---|---|
| calcada_lado_A | calçada do lado A (declarar qual: sentido centro→bairro, esquerda/direita) | é o que o IBGE conta por face |
| calcada_lado_B | calçada do lado B | idem |
| canteiro_central_ou_faixa | faixa gramada central/lateral entre ou ao lado das pistas | declarar se há outra pista além dela |
| faixa_servidao | sob torres/linha de transmissão, se houver no trecho | largura oficial PENDENTE; não afirmar risco |

Por posição registrar: total de indivíduos; **grupos** (quantos grupos,
indivíduos por grupo, separação estimada dentro do grupo); frutíferas
identificadas (espécie só com evidência, foto do fruto/folha); mudas;
poda radical/saúde visível; galhos em fiação com o rótulo "contato
aparente copa–fiação aérea compartilhada — risco elétrico potencial,
NÃO confirmado em campo" quando for o caso; bocas de lobo; placas
danificadas; mato alto; buracos; lixo/entulho irregular (lixeira não é
descarte irregular).

Observações de geometria que resolvem o denominador: pista dupla ou
única; onde fica a outra pista; largura da faixa gramada medida (trena
ou referência declarada, com incerteza); fileiras por beirada
(A/centro/B) se distinguíveis; largura da calçada nos dois lados.

## Postes — verificação dos candidatos

Para cada aglomerado do CSV `verificacao_campo_avenida_2026-12-25.csv`
(estações ≈0, 223, 300, 1.122 e 2.281 m; o de estação 0 é o início da
rota, carro parado): há poste caído/inclinado? há/não há, foto,
o que existe no ponto (torre treliçada, luminária com painel solar,
poste íntegro em ângulo, outro). Idem aglomerado de galhos_fios
(estação ≈248 m): há contato aparente copa–fiação? foto. E os 5
buracos de maior confiança: há/não há, foto. Resultado volta como
verdade de campo dos candidatos; até lá, proibido publicar os números
como ocorrência.

## Ausência

"0 observadas" nunca "0 existentes" (uma passada, um observador).
Detecção do modelo onde o campo observou ausência = falso positivo a
registrar por classe e posição.

## Tabela esperado × detectado (preencher quando o vídeo chegar)

Por posição e classe, sem acurácia única; FP/FN e incerteza por linha.
Detectado vem do vídeo curto do mesmo trecho (v3 árvore; F1.2 problema;
boca/placa/frutífera/poda = FN por desenho, linha própria).

| posição | classe | esperado_campo | detectado_video | acertos | FP | FN | incerteza/nota |
|---|---|---|---|---|---|---|---|
| calcada_lado_A | arvore | | | | | | |
| calcada_lado_B | arvore | | | | | | |
| canteiro_central_ou_faixa | arvore | | | | | | |
| faixa_servidao | arvore | | | | | | |
| calcada_lado_A | frutiferas | | | | | | FN desenho |
| calcada_lado_B | frutiferas | | | | | | FN desenho |
| canteiro_central_ou_faixa | frutiferas | | | | | | FN desenho |
| faixa_servidao | frutiferas | | | | | | FN desenho |
| todas_separadas | galhos_fios | | | | | | portão semântica |
| todas_separadas | poste_caido | | | | | | classe reprovada |
| todas_separadas | buraco_asfalto | | | | | | |
| todas_separadas | mato_alto | | | | | | candidato fraco |
| todas_separadas | boca_lobo | | | | | | FN desenho |
| todas_separadas | placa_sinalizacao | | | | | | FN desenho |
| todas_separadas | poda_saude | | | | | | FN desenho |

Grupos: esperado por grupo × detectado por grupo, linha por grupo
(grupo de N → quantas detecções), porque é onde o detector perde.

## Guardas

Não somar posições num total. Não transferir verdade da Luiz Zanola
(13/14/27) para a avenida nem o inverso. Presença em frame não é
acurácia. Porte sem referência de escala = PENDENTE. Mata ciliar, se
aparecer, vai ao ledger de área, denominador nunca somado à via.
