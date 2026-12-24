# Ordem diagnóstico A–J — 24/12/2026 (consolidado)

Held-out e vídeo Luiz Zanola fora de qualquer treino; nenhum frame
publicado (LGPD); R-GOV integral; custo zero. Detalhes:
`fusao_v3_de_luiz_zanola_2026-12-24.md` (D/E),
`fechamento_itemF_manchete_2026-12-24.md` (F),
`diagnostico_ao_vivo_g_2026-12-24.md` (G),
`rota_teste_dudu_ferraz_h_2026-12-24.md` (H),
`ordem_b_c_d_e_v5_leituras_j_2026-12-24.md` (I/J),
CSV `fps_grupos_10fps_v3_resumo_2026-12-24.csv` e
`zeroshot_tronco_resumo_2026-12-24.csv` (B/C).

## A. Premissa corrigida

Espaçamento é AGRUPADO (grupos a <1 m, trechos vazios), não uniforme.
Espaçamento médio proibido como parâmetro de fusão — registrado em
`tools/tracking_fusao_v3_de.py`, `ausencia.py` e como SUPERADO no
comentário antigo de `fusao_faixas.py`. Tolerância de casamento é erro
de posição/estação-proxy, não distância entre árvores.

## B. FPS 10 seletivo em grupos — não separa a ≥0,25

Janelas por copa contínua (ExG) + estimativa nº75/nº40 (HIPÓTESE de
posição, fachada não lida): 40,2 s → 398 frames, inferência 67,5 s CPU.
Nenhuma janela atinge 4 simultâneas no lado de interesse a ≥0,25 em
2 ou 10 fps. Grupo nº75 (4 árvores): máximo 1 simultânea ≥0,25 nas
duas passadas e nos dois fps. Grupo nº40: máximo 3 (1 frame), nunca 4.
Ganho só a ≥0,10 (duplicata/ruído não validados, não é contagem).
Confundidor declarado: JPEG 10 fps com qualidade maior que os frames
2 fps originais — parte do ganho de média é qualidade/fase; o teto de
simultâneas ≥0,25 não sobe mesmo com viés favorável ao 10 fps.
10 fps seletivo fica como custo baixo p/ tracking/fusão, não solução
de separação.

## C. Tronco zero-shot — pior que árvore; gap de treino

YOLOE prompts `tree trunk`/`tronco de árvore`/`tronco`/`tree trunks`
em 161 frames de via + 22 fotos únicas: vídeo só dispara em
f_0001–f_0006 (início próximo), subida 0; fotos máx. 1 detecção ≥0,10
contra 12/5 do prompt árvore. Grupos nº75/nº40: nenhum prompt retorna
4 nem 2 troncos. Não se afirma contagem por tronco zero-shot.
Registrado: tronco como alvo de contagem em grupo = gap de dado de
treino (tronco anotado, outras ruas); frontal sobrepõe, lateral
separa, melhor ângulo borda do quadro; captura: lente aberta /
velocidade menor em grupo. Perda começa na detecção: apertar fusão
não recupera o que o detector nunca viu.

## D. Fusão — gargalo é recall, não tolerância

Base reproduzida 19/21/30 vs verdade 27 (ímpar 13, par 14).
D1 tolerância |Δs| 0,02→pontual 26; 0,03→24; 0,05→22; 0,12→21;
largura 11 em todas. Relativa ao span do track não muda o quadro.
Mesmo a 0,02, 26<27 e melhor passada por lado é 9/13 e 10/14:
**gargalo = recall do detector/tracking**. Teto 30 contém a verdade
mas pode conter FP/duplicata (inseparáveis sem GT por árvore).
D2 singleton×singleton entre passadas: efeito máximo +1, instável
(só a 0,03), não fecha o gap. D3 faixa central recuperada via track:
descida 17→18 tracks, intervalo 20/22/31 (tol 0,05/0,12), ganho real
+1 piso/pontual, largura segue 11. D4 contexto RGB dilatado 2× não
discrimina (casados mediana 0,598 vs não casados próximos 0,661;
critério exploratório p75: sobrevivem 3/9) — não usar como veto.
IDF1/ID-switch não computáveis sem identidade GT — declarado.

## E. Intervalo por trecho e ausência como produto

Piso/pontual/teto por lado×terço de estação-proxy (terço de tempo ≠
físico) com confiança por largura relativa; soma de pisos de trecho
(21) ≠ piso global (19), não somar. Fila curta de vistoria: par,
terço 2 (subida sem detecção confirmada = ausência não observada).
Schema `ausencia.py`: `ausencia_confirmada` só ≥2 passadas boa
visibilidade e nada; resto `ausencia_nao_observada`; nunca FN, nunca
remoção; distinto de `arvore_removida_sem_replantio` (N=3). Auditoria
estratificada aberto × grupo_denso, sem taxa única misturada.
Distribuição real de espaçamento: PENDENTE do coletor, não inventada.

## F. Manchete fechada: 5 de 8, sem asterisco

Sem imagens full-frame no val (`model.val` canônico, controle
reproduz publicado ao dígito): entulho AP50 **0,721** (era 0,742),
lixo **0,812** (era 0,815); ambos ≥0,60. Média das 8: **0,662**.
Ressalva: caixas >0,8 restam no val (entulho 31,9%) e treino segue
contaminado (entulho 62 FF train) — v5 remove/reanota.
Prefixo antes de `__` é 100% nome da classe; pelo padrão após `__`,
caixa gigante/FF de entulho concentra no subconjunto numérico
(INDÍCIO de classificação misturada). poste_caido: SHA 0 duplicatas;
nome-base colapsa train 1.436→527 fontes (718 `_augflip`), +dHash
flip-normalizado → 396 fontes efetivas; manifesto de 1.040 removíveis
em `poste_caido_duplicatas_removiveis_2026-12-24.csv`, nada apagado;
4 pares cross-split suspeitos por dHash (INDÍCIO, revisar pré-v5).

> **Alerta urgente abaixo do portão: arvore_caida 0,412,
> poste_caido 0,548, fumaca_incendio 0,518 (regrediu vs baseline
> 0,549). NÃO prometer alerta automático nessas 3 classes.** Fumaça:
> D-Fire subamostrado a 678/21.527 por teto sem critério de qualidade
> = problema de dado/seleção, não de limiar.

## G. Modo diagnóstico ao vivo — implementado e testado

Transporte HTTP local stdlib (PWA → notebook, frame 1/2 s, timeout
2,5 s; rede caiu → grava local + fila no aparelho + estado visível,
nunca falha silenciosa). Backend detector plugável (fake sintético
rotulado; sem pesos e sem flag, não sobe). HUD: caixas+classe+
confiança, contador por lado, resolução real com aviso <1920×1080,
estado GPS sempre visível. Sinalizador 3 camadas (ExG real;
MobileSAM interface+regra, sem torch aqui declarado; segundo modelo
em desacordo) com rótulo exato "possível omissão — massa vegetal sem
marcação" + área/posição → fila de revisão JSONL, não motorista.
Track perdido por oclusão separado. Curadoria: nada entra em treino
sem aprovação humana + portões bbox/anti-vazamento. Diagnóstico
tethered 1–3 s ≠ produção edge (benchmark Redmi Note 15 PENDENTE).
Testes sintéticos rotulados; PWA não testado em aparelho real.
Limiares não calibrados (PENDENTE held-out/rota).

## H. Rota teste Dudu Ferraz — protocolo registrado, não executada

Prova sincronia/posição métrica/homografia/sync PWA/face/fusão
canteiro_central 2 beiradas com GPS; não prova contagem (sem verdade
de campo; validação segue Luiz Zanola 13/14/27; ~100 m a pé = 2º
held-out opcional, nunca treino). Canteiro: largura medida como
restrição, faixas beirada A/centro/beirada B, nunca excluir
automaticamente, intervalo largo onde não distinguir.

## I. Ordem e v5

B→C→D→E executados; G em paralelo executado; H quando o coletor
gravar. v5 só depois: full-frame fora/reanotado, dedup poste (nível 1
seguro, nível 2 revisar), proveniência, modelo único append slots
0–4 legados mascarados, data.yaml versionado código↔índice SHA
pareado, critério de troca 1 passada sem perder problema vs F1.2 e
sem voltar a 0 em árvore. v3 diagnóstico privado (720/1.676, treino
416 × teste 640, fork PENDENTE), pesos não publicados.

## J. Leituras mantidas

FP=0 nas classes-alvo é silêncio, não precisão. FN por desenho
(boca_lobo 501, placa E1 310, frutíferas 202/211, poda/saúde) ≠ FN
por dado/limiar. Porte sem escala = PENDENTE, nunca fração do quadro.
Mata ciliar no ledger de área, denominadores nunca somados à via.
Estação sem GPS = proxy de tempo declarado. IDF1 não computável sem
GT. Nenhum e-mail/mensagem/pagamento/cartão.

## Síntese

Nem fps, nem tronco zero-shot, nem tolerância de fusão destravam a
subcontagem em grupo neste material. Destrava: dado de treino de
OUTRAS ruas com caixa real (tronco anotado se virar alvo) + captura
corrigida + diagnóstico ao vivo dando feedback na filmagem. Contagem
segue intervalo honesto [20,31] com D3 (pontual 22) contra 27 —
não validada como inventário.
