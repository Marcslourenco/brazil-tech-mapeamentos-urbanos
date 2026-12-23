# Contrato rota→painel (F) e receita multi-município (G) — 23/12/2026

## F. Contrato `rotas_cam.json` (estável, registrado)

Implementado e testado: `src/brazil_tech_mapeamentos/rotas_cam.py`,
`tests/test_rotas_cam.py`.

- Chave: `id_face` (junção com IBGE Entorno). Por face: `data_passada`
  (ISO com fuso), `faixa_arvores` na régua IBGE (`0`/`1-2`/`3-4`/`>=5`),
  `boca_lobo`, `calcada`, `obstaculo_calcada`, `ocorrencias[]`,
  `cobertura` (completa/parcial), `fonte`.
- **Não observado = `null`, nunca zero.** Zero/faixa `0` é observação.
- **Não sobrescreve a base IBGE 2022.** Painel exibe as duas fontes lado
  a lado, cada uma com data. Uma passada atualiza só o que a câmera viu;
  oclusão/sem cobertura permanece nulo.
- Contagem pontual de árvores, quando a rota produzir, vai em campo
  próprio com intervalo piso/teto (B5) — nunca derivada da faixa, e
  faixa nunca vira "total de árvores" (IBGE é mínimo de 2022).

## G. Receita multi-município (documentação; NÃO executar agora)

Entrada única: **código IBGE do município**. Testar numa segunda cidade
só depois da rota held-out aceita. NUNCA reaproveitar dado de Jaú em
outra cidade; o que faltar = PENDENTE, com fonte/data/licença sempre.

| Camada | Fonte | Método | Ressalva |
|---|---|---|---|
| Entorno por face 2022 | WFS `geoservicos.ibge.gov.br`, camada `entorno_face_cd22` da UF | filtro por código do município, união por `id_face` | experimental, setores selecionados; faixa/presença, não contagem |
| Setores censitários | IBGE malha 2022 | recorte por código | unidade oficial de publicação |
| Bairro aproximado | CNEFE (endereços) + nós OSM | nome por proximidade/endereço | aproximação; proibido desenhar limite/área; limite oficial pode não existir (Jaú: não localizado, PENDENTE) |
| Ruas | OSM (ODbL) | extrato local, consulta offline | cobertura varia por cidade |
| Rios/hidrografia | ANA BHO | recorte municipal/perímetro | largura ausente = buffer APP aproximação declarada; APP urbana regra própria |
| Verde/cobertura | Sentinel-2 10 m | NDVI/NDMI com data e método | índice ≠ copa; hectares de copa PENDENTES sem calibração |
| Calor | Landsat LST | média declarada (simples × ponderada) | declarar método e data da cena |
| Série uso do solo | MapBiomas (coleção vigente) | estatísticas municipais | camada separada CC-BY-SA por cautela, atribuição, sem relicenciar; 30 m não mede praça pequena |
| APP/nascentes modeladas | FBDS (se houver cobertura) | recorte municipal | ano-base/licença podem ser PENDENTES; nascente modelada ≠ GPS de campo |
| Por cidade (manual) | leis locais, perímetro urbano, nascentes de campo, fotos licenciadas, histórico de cheias, secretarias | documento a documento | sem fonte = PENDENTE; nenhum contato externo (R-GOV); zero documento por cidade no caminho crítico |

Denominadores por cidade, nunca misturados: faces malha total × faces
com dado Entorno × faces residenciais; perímetro urbano × município;
ledger indivíduos (via/praça) × ledger hectares (mata ciliar/
remanescente). Rótulos obrigatórios: "cobertura vegetal verde por
índice, composição não discriminada" até classificação calibrada;
"demonstração sem autenticação" e "simulado/ilustrativo" onde não há
backend/modelo real; LGPD (desfoque rostos/placas, retenção) antes de
qualquer imagem real pública.

## H. Não executar agora (registrado)

Frota em tempo real; login "funcionando" sem servidor; contagem de
árvores a partir do IBGE; hectares de copa sem classificação calibrada;
limite de bairro desenhado; backend completo antes do MVP aceito;
contato externo (R-GOV); publicação sem decisão expressa de Marcos.
Nome "Cidade Viva 360": checagem de marca antes de uso público =
pendência do contratante, não perseguir. LGPD ausente bloqueia imagem
real pública; login só tela = risco ALTA; "diagnóstico existe" vale
para Jaú — pipeline multi-município não existe.
