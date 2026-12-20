# Frutíferas — decisão 20/12/2026 (redução 17 → 7 alvo)

- **Cancelado:** busca externa de frutíferas, coordenadas GigaDB/Pomar Urbano de outras cidades, nova caça a datasets, ampliação iNaturalist. As 560 iNat já baixadas: só pré-treino/sinal auxiliar (visual prompt YOLOE), não caminho.
- **Alvo MVP (7):** amoreira 202, goiabeira 207, mamoeiro 211, mangueira 212, pitangueira 215, roma 216, **abacateiro 218 novo** (*Persea americana*, Lauraceae, código livre, sem reutilizar ID).
- **Oportunistas (11):** demais espécies originais, IDs estáveis, sem meta de acurácia; só entram com evidência na rota. Nenhum ID aposentado.
- **Metadado inline** na taxonomia v5: nome científico, família, origem (nativa/exótica conforme listas de referência do artigo Fatec), porte típico. Pitangueira nativa; demais alvo exóticas.
- **Armadilha:** amora de árvore = *Morus nigra/alba*; amora-preta arbusto = *Rubus*. Mamoeiro priorizar (visual distinto).
- **Caminho único:** rota vídeo → keyframes → SAM/YOLOE propõem → revisão do contratante → treino. Portes: pitanga/goiaba/romã pequenas, amora média, manga/abacate grandes.

## SVMA (verificado 20/12/2026, baixa prioridade)

Manual Técnico de Arborização Urbana SVMA/SP (3ª ed., PDF oficial prefeitura.sp.gov.br): Anexo I exclui da lista de calçada espécies com **frutos grandes** (entre outros atributos); Anexo II (área interna) contempla espécies fora da lista de passeio por frutos grandes/espinhos etc. Frutíferas nativas de fruto pequeno aparecem indicadas (ex.: pitanga *Eugenia uniflora*, araçá). Leitura: frutífera não é proibida em si; **fruto grande em calçada é restrito** — para manga/abacate o dado serve sobretudo a **manejo/risco de queda de fruto**, não a recomendação de plantio em calçada; plantio cabe a nativas de fruto pequeno conforme lista local. Fonte: https://drive.prefeitura.sp.gov.br/cidade/secretarias/upload/meio_ambiente/MANUALARBURB.pdf

## Precisões 20/12/2026 (correção de atribuição)

- **SVMA/SP com página/item:** Manual princípios p.5 ("preferencialmente frutos pequenos"; frutífera comestível = projeto específico), Anexo I p.22 reproduz Portaria Intersecretarial 05/SMMA-SIS/02, Tabela 4 p.42 espécies inadequadas. Na Portaria: item 1.2.2 frutos pequenos, **item 1.2.5 em passeios não plantar *Persea americana* (abacateiro) e *Mangifera indica* (mangueira)**, item 1.3 projeto específico. Ou seja, o veto manga/abacate em passeio existe na norma de **SP capital** (não só Goiânia) — mas **não é lei de Jaú** e não se afirma "SVMA exclui" sem item/página. A redação anterior ("Anexo I exclui frutos grandes") fica corrigida por esta.
- **Jurisdição/config:** adequação = config por cidade (default técnico SVMA+CPFL + lei local). Jaú Lei 3.830/2003: compilado oficial maio/2023 p.22-23 é índice de ementas, sem artigos; adequação local PENDENTE do texto integral.
- **Classificação das 7** (fonte/página em `adequacao_especies.py`): plantio pitangueira e romã (CPFL 4.2.1 lado oposto à rede, 5 m, projeto específico); manejo/risco mangueira, abacateiro, amoreira e goiabeira (CPFL 4.2.3 exóticas invasoras a evitar); **mamoeiro PENDENTE** (ausente das fontes consultadas). Oportunistas: idem quando aparecerem.
- **Utility preventiva:** guia CPFL registrado (sem licença de redistribuição: citar, não copiar); espécie manejo/risco sob rede -> lista de substituição, além do copa-fio.
- **Risco composto derivado:** fruto grande + sob fiação + inclinação + poda drástica; 961 casos Fatec = referência de magnitude dos autores, não nosso dado.
- **Oferta:** dois deliverables distintos, plantio (adequada) e manejo/substituição/risco (inadequada). Nunca recomendar plantio de manga/abacate em calçada.
