# Fontes de Referência e Critérios Filológicos — Antologia Poética em Língua Portuguesa (`pt`, 365 Poemas)

## 1. Escopo Canónico e Equilíbrio Lusófono (Portugal, Brasil e África Lusófona)

A antologia portuguesa de `Reader's Poems` (`poems/poems_pt.json`) reúne **365 poemas integrais em domínio público mundial**, representando **84 poetas distintos** de cinco séculos de lírica em língua portuguesa (1516–1930):

- **Portugal**: **190 poemas** (**45 poetas**), do *Cancioneiro Geral* e do Renascimento (João Roiz de Castelo Branco, Gil Vicente, Bernardim Ribeiro, Cristóvão Falcão, Sá de Miranda, António Ferreira, Andrade Caminha, Diogo Bernardes, Luís de Camões com 15 poemas, Francisco Rodrigues Lobo) ao Barroco, Arcadismo, Romantismo, Realismo, Simbolismo e primeiro Modernismo (*Orpheu*, *Contemporânea*, *Athena*, *Presença* até 1930).
- **Brasil**: **169 poemas** (**37 poetas**), do Barroco e Arcadismo mineiro (Gregório de Matos, Manuel Botelho de Oliveira, Cláudio Manuel da Costa, Alvarenga Peixoto, Tomás António Gonzaga) ao Romantismo (Gonçalves Dias, Maria Firmina dos Reis, Bernardo Guimarães, Laurindo Rabelo, Luís Gama, Álvares de Azevedo, Junqueira Freire, Sousândrade, Casimiro de Abreu, Tobias Barreto, Fagundes Varela, Castro Alves, Narcisa Amália), Realismo/Parnasianismo (Machado de Assis, Alberto de Oliveira, Raimundo Correia, Olavo Bilac, Vicente de Carvalho, Emílio de Menezes, Francisca Júlia), Simbolismo (Cruz e Sousa, Alphonsus de Guimaraens, Auta de Souza, Augusto dos Anjos, Eduardo Guimaraens, Ronald de Carvalho, Raul de Leoni) e Modernismo de 1922 (Mário de Andrade, *Pauliceia Desvairada*).
- **África Lusófona (pioneiros oitocentistas)**: **6 poemas** (**2 poetas**) — **José da Silva Maia Ferreira** (Luanda, Angola, 1827–1881; *Espontaneidades da Minha Alma*, Luanda, 1849 — 3 poemas) e **Caetano da Costa Alegre** (São Tomé e Príncipe, 1864–1890; *Versos*, Lisboa, 1916 — 3 poemas).
- **Autoria feminina**: **8 poetas** (**29 poemas**) — Soror Violante do Céu (2), Marquesa de Alorna (4), Maria Firmina dos Reis (3), Narcisa Amália (3), Maria Amália Vaz de Carvalho (1), Francisca Júlia (4), Auta de Souza (3) e Florbela Espanca (9 poemas extraídos exclusivamente de *Livro de Mágoas*, 1919, e *Livro de «Sóror Saudade»*, 1923).
- **Fernando Pessoa e heterónimos**: **18 poemas no total** (Fernando Pessoa 6, Alberto Caeiro 5, Álvaro de Campos 4, Ricardo Reis 3), todos estritamente verificados em **primeiras publicações impressas em revista até dezembro de 1930**: *A Renascença* (fev. 1914), *Orpheu* N.º 2 (jun. 1915), *Ressurreição* (fev. 1920), *Contemporânea* (1922–1926, incluindo a série *Mar Português* de 1922), *Athena* N.º 1, 3, 4 e 5 (out. 1924 – fev. 1925) e *Presença* N.º 27 (jun.–jul. 1930). Foram integralmente excluídos poemas impressos pela primeira vez após 1930 (como *Autopsicografia*, 1932; *Tabacaria*, 1933; poemas de *Mensagem* inéditos antes de 1934; e inéditos póstumos das edições Ática de 1942–1946).

### Antologias Críticas de Referência

1. **Carolina Michaëlis de Vasconcelos** (org.), *As Cem Melhores Poesias (Líricas) da Língua Portuguesa*, Londres / Glasgow: Gowans & Gray; Lisboa: Ferreira Limitada; Rio de Janeiro: Da Silva & C.ª, **1910**.
2. **Aubrey F. G. Bell** (org.), *The Oxford Book of Portuguese Verse: XIIth Century – XXth Century*, Oxford: Clarendon Press, **1925** (e *Four Plays of Gil Vicente*, Cambridge University Press, **1920**).
3. **Teófilo Braga** (org.), *Parnaso Português Moderno, precedido de um estudo da poesia moderna portuguesa*, Lisboa: Francisco Arthur da Silva, **1877**.
4. **Manuel Bandeira** (org.), *Antologia dos Poetas Brasileiros da Fase Romântica* (1937), *Antologia dos Poetas Brasileiros da Fase Parnasiana* (1938) e *Antologia dos Poetas Brasileiros da Fase Simbolista* (1946).
5. **José Régio & Alberto de Serpa** (orgs.), *Líricas Portuguesas*, 1.ª série, Lisboa: Portugália.

---

## 2. Regras Estritas de Domínio Público Mundial (`year <= 1930` e `authorDeath <= 1945`)

- **Limite de falecimento (`authorDeath <= 1945`)**: todos os 84 autores faleceram até **1945** (os falecimentos mais recentes são Mário de Andrade, † 25 fev. 1945, e Eugénio de Castro, † 17 ago. 1944), cumprindo integralmente os prazos de *vida + 70 anos* (Portugal, União Europeia, Brasil) e *vida + 80 anos* (Colômbia/Espanha pré-1987). Autores falecidos após 1945 (como Oswald de Andrade, † 1954; Teixeira de Pascoaes, † 1952; Jorge de Lima, † 1953; Afrânio Peixoto, † 1947; António Botto, † 1959; Virgínia Vitorino, † 1967; Gilka Machado, † 1980) foram excluídos sem exceção.
- **Limite de primeira publicação impressa (`year <= 1930`)**: o campo `year` regista sempre o **ano da primeira publicação impressa verificada**, nunca datas manuscritas supostas; todos os 365 poemas têm `year <= 1930` (domínio público nos Estados Unidos). Por essa razão, *Charneca em Flor* (jan. 1931) de Florbela Espanca e todas as publicações pessoanas pós-1930 foram excluídas.
- **Edições póstumas pré-1931 (`"posthumousPre1931": true`)**: os **89 poemas** cuja primeira edição impressa ocorreu após a morte do autor e até 1930 trazem a marca explícita `"posthumousPre1931": true` e a data real da primeira impressão:
  - Luís de Camões († 1580) — *Rimas*, 1595 e 1598; António Ferreira († 1569) — *Poemas Lusitanos*, 1598; Francisco de Sá de Miranda († 1558) — *Obras*, 1595; Cristóvão Falcão († 1557) — *Crisfal / Trovas*, 1559; Diogo Bernardes († 1595) — *Rimas Várias: Flores do Lima*, 1596.
  - Soror Violante do Céu († 1693) — *Parnaso Lusitano de Divinos e Humanos Versos*, 1733.
  - Gregório de Matos († 1696, inédito em livro no séc. XVII) — *Florilégio da Poesia Brasileira* (org. F. A. de Varnhagen, 1850), *Obras Poéticas* (org. Vale Cabral, 1882) e *Obras de Gregório de Matos* (Academia Brasileira de Letras, 1923–1930).
  - Tomás António Gonzaga († 1810) — *Marília de Dirceu*, Parte III, 1812; Marquesa de Alorna († 1839) — *Obras Poéticas de D. Leonor d'Almeida Portugal Lorena e Lencastre*, 1844; Alvarenga Peixoto († 1793) — *Obras Poéticas*, ed. Joaquim Norberto de Sousa Silva, 1865.
  - Álvares de Azevedo († 1852) — *Lira dos Vinte Anos*, 1853; Laurindo Rabelo († 1864) — *Obras Poéticas*, 1876; Castro Alves († 1871) — *Vozes d'África* / *O Navio Negreiro* (1880) e *Os Escravos* (1883).
  - Cesário Verde († 1886) — *O Livro de Cesário Verde*, ed. Silva Pinto, 1887; Cruz e Sousa († 1898) — *Faróis* (1900) e *Últimos Sonetos* (1905); Caetano da Costa Alegre († 1890) — *Versos*, 1916; Olavo Bilac († 1918) — *Tarde*, 1919; Alphonsus de Guimaraens († 1921) — *Pastoral aos Crentes do Amor e da Morte*, 1923.
- **Exclusões editoriais**: foram eliminadas traduções apresentadas como originais (p. ex. *A Nuvem*, tradução de Théophile Gautier por Gonçalves Crespo), cantigas medievais galego-portuguesas não modernizáveis, poemas truncados ou com mais de 84 versos, e peças obscenas, escatológicas ou ofensivas incompatíveis com uma antologia geral.

---

## 3. Fontes Digitais Primárias Utilizadas

Todas as recolhas HTTP passam exclusivamente pelo limitador global com cache local (`tools/wikisource_helper.py` / `tools/corpus/pt/pt_ws.py`), sem reconstruções de memória:

1. **Wikisource em língua portuguesa (`https://pt.wikisource.org`)**: **239 poemas** extraídos de **233 URLs únicos** verificados (Camões, Sá de Miranda, Botelho de Oliveira, Cláudio Manuel da Costa, Alvarenga Peixoto, Tomás António Gonzaga, Bocage, Almeida Garrett, Gonçalves Dias, Maria Firmina dos Reis, José da Silva Maia Ferreira, Luís Gama, Álvares de Azevedo, Junqueira Freire, Casimiro de Abreu, Fagundes Varela, Castro Alves, Machado de Assis, Antero de Quental, Cesário Verde, Alberto de Oliveira, Raimundo Correia, António Feijó, Olavo Bilac, Vicente de Carvalho, Francisca Júlia, Cruz e Sousa, Camilo Pessanha, Alphonsus de Guimaraens, Auta de Souza, Augusto dos Anjos, Florbela Espanca, Mário de Sá-Carneiro, Mário de Andrade e Fernando Pessoa / Caeiro / Reis / Campos).
2. **Project Gutenberg (`https://www.gutenberg.org`)** — **65 poemas** distribuídos por **18 volumes únicos**:
   - `pg16385` (1 poema) — *As Cem Melhores Poesias (Líricas) da Língua Portuguesa* (org. Carolina Michaëlis de Vasconcelos, 1910: Nicolau Tolentino)
   - `pg17193` (9 poemas) — António Nobre, *Só* (1892)
   - `pg17534` (3 poemas) — Guerra Junqueiro, *Os Simples* (1892)
   - `pg20940` (4 poemas) — Gomes Leal, *Claridades do Sul* (1875)
   - `pg21799` (3 poemas) — Mário de Sá-Carneiro, *Dispersão* (1914)
   - `pg23109` (1 poema) — Manuel Maria Barbosa du Bocage, *Rimas* (soneto *Adeus ao Tejo*)
   - `pg23620` (6 poemas) & `pg23621` (5 poemas) — *Orpheu: Revista Trimestral de Literatura*, N.º 1 e N.º 2 (Lisboa, 1915: Fernando Pessoa, Mário de Sá-Carneiro, Ronald de Carvalho, Eduardo Guimaraens, Ângelo de Lima)
   - `pg25925` (2 poemas) — Alexandre Herculano, *Poesias* (1850)
   - `pg27599` (4 poemas) — João de Deus, *Flores do Campo* (1868/1893)
   - `pg28399` (2 poemas) — Gil Vicente, *Four Plays of Gil Vicente* (ed. Aubrey F. G. Bell, 1920)
   - `pg31509` (1 poema) & `pg37192` (2 poemas) — Luís de Camões, *Obras Completas*
   - `pg39992` (4 poemas) — Soares de Passos, *Poesias* (1856)
   - `pg44211` (3 poemas) — Gonçalves Crespo, *Noturnos* (1882)
   - `pg67935` (1 poema) — Machado de Assis, *Relíquias de Casa Velha* (*A Carolina*, 1906)
   - `pg70764` (13 poemas) — Teófilo Braga (org.), *Parnaso Português Moderno* (1877: Bernardo Guimarães, Bettencourt Sampaio, Casimiro de Abreu, Gonçalves Crespo, Joaquim Serra, João de Deus, João de Lemos, Júlio Dinis, Lúcio de Mendonça, Narcisa Amália, Raimundo de Bulhão Pato)
   - `pg71724` (1 poema) — Gregório de Matos, *Obras Poéticas*, Tomo I (ed. Vale Cabral, 1882)
3. **Internet Archive e Edições Críticas em Domínio Público (`tools/corpus/pt/curated_texts_pt.py`)** — **61 poemas** distribuídos por **11 fontes digitais**:
   - Carolina Michaëlis de Vasconcelos, *As Cem Melhores Poesias (Líricas) da Língua Portuguesa* (1910, colação crítica para Sá de Miranda, Cristóvão Falcão, Diogo Bernardes, Andrade Caminha, Francisco Rodrigues Lobo, D. Francisco Manuel de Melo, Correia Garção, Nicolau Tolentino e Bocage)
   - Soror Violante do Céu, *Parnaso Lusitano de Divinos e Humanos Versos* (Lisboa, 1733)
   - António Ferreira, *Poemas Lusitanos* (Lisboa, 1598 / 2.ª ed. 1771)
   - Marquesa de Alorna, *Obras Poéticas de D. Leonor d'Almeida Portugal Lorena e Lencastre*, Tomo I (Lisboa: Imprensa Nacional, 1844)
   - Sousândrade, *Harpas Selvagens* (Rio de Janeiro, 1857)
   - Maria Amália Vaz de Carvalho, *Uma Primavera de Mulher* (Lisboa, 1867)
   - Narcisa Amália, *Nebulosas* (Rio de Janeiro: Garnier, 1872)
   - Tobias Barreto, *Dias e Noites* (Rio de Janeiro, 1881)
   - Eugénio de Castro, *Oaristos* (1890), *Horas* (Coimbra, 1891) e *Silva* (1894)
   - Mello Moraes Filho, *Parnaso Brasileiro* (Rio de Janeiro: Garnier, 1903 — Laurindo Rabelo e Emílio de Menezes)
   - Caetano da Costa Alegre, *Versos* (Lisboa: Livraria Ferin, 1916)
   - Raul de Leoni, *Luz Mediterrânea* (Rio de Janeiro, 1922)

---

## 4. Modernização Ortográfica Pluricêntrica (`PT-PT` / `PT-BR`) e Higiene Filológica

O módulo `tools/corpus/pt/modernize_pt.py` e o auditor lexical `tools/corpus/pt/audit_pt.py` aplicam modernização ortográfica integral segundo o Acordo Ortográfico em vigor, **respeitando rigorosamente a norma nacional de cada poeta** (0 fugas inter-norma nos 365 poemas):

- **Português Europeu (`PT-PT`, verificado contra `/usr/share/dict/portuguese`)** para todos os poetas de Portugal, Angola e São Tomé e Príncipe: *génio*, *demónio*, *ténue*, *subtil*, *subtilmente*, *ceptro*, *húmido*, *humidade*, *connosco*, *trémulo*, *efémero*, *ingénuo*, *Vénus*, *Adónis*, *António*, *matrimónio*, *prémio*, *facto*, *aspeto*.
- **Português do Brasil (`PT-BR`, verificado contra `/usr/share/dict/brazilian` normalizado pós-AO90)** para todos os poetas brasileiros: *gênio*, *demônio*, *tênue*, *sutil*, *sutilmente*, *cetro*, *úmido*, *umidade*, *conosco*, *trêmulo*, *efêmero*, *ingênuo*, *Vênus*, *Adônis*, *Antônio*, *matrimônio*, *prêmio*, sem tremas pré-2009 (*tranquilo*, *cinquenta*) nem acentos diferenciais abolidos (*para*, *pelo*, *voo*, *ideia*, *heroico*).
- **Preservação prosódica e rimática**: elisões métricas com apóstrofo tipográfico (`d’alma`, `minh’alma`, `co’a`, `p’ra`, `’stá`), formas sincopadas exigidas pelo metro quinhentista (`esprito`, `imigo`, `soía`, `desaventura`), variantes rimáticas quinhentistas (`aspeito` em rima com *peito*/*respeito*) e marcas dialetais intencionais (fala poveira em *Poveiro*, de António Nobre) são integralmente respeitadas.
- **Limpeza editorial e estrófica**: remoção completa de dedicatórias, epígrafes alógrafas, rubricas *Mote*/*Glosa*/*Voltas*, indentação wiki `:`, hifens de translineação e rodapés de data/local; conversão uniforme de aspas para `«…»` balanceadas, reticências `…` e travessões `—`; e formatação estrita `4+4+3+3` (14 versos) em **todos os 158 sonetos** da antologia.

---

## 5. Taxonomia Histórica, Formal e Calendário Lusófono Neutro

- **6 épocas literárias (`era`)**:
  - `renascimento_maneirismo`: 45 poemas
  - `barroco_arcadismo`: 49 poemas
  - `romantismo`: 79 poemas
  - `realismo_parnasianismo`: 82 poemas
  - `simbolismo_decadentismo`: 65 poemas
  - `modernismo`: 45 poemas
- **6 formas/estilos (`style`)**:
  - `soneto`: 158 poemas (100% verificados com 14 versos em `4+4+3+3`)
  - `elegia`: 79 poemas
  - `cancao_redondilha`: 71 poemas
  - `romance_narrativo`: 20 poemas
  - `ode_hino`: 19 poemas
  - `verso_moderno`: 18 poemas
- **Calendário inter-hemisférico sem enviesamento sazonal (`tools/schedule_corpus.py`)**: como o espaço lusófono abrange os dois hemisférios (Portugal no hemisfério norte; Brasil, Angola e São Tomé no hemisfério sul/equatorial), o escalonamento evita ancoragens meteorológicas boreais ou austrais, garantindo **0 repetições adjacentes** de autor, época ou estilo ao longo dos 365 dias (incluindo a passagem 31 dez. → 1 jan.), ancorando no mês próprio os poemas com referência mensal ou festiva explícita (`allowedMonths`: *Balada do Caixão* `[2, 3]`, *Sambinha* `[4]`, *Hino à Beleza* `[5]`, *Ode ao Burguês* `[9]`, *Taciturno* `[10]`, *Adeus ao Mundo* `[11]`) e fixando efemérides universais partilhadas:
  - **1 de janeiro (`[1, 1]`)**: Luís de Camões — *Mudam-se os tempos, mudam-se as vontades*
  - **14 de fevereiro (`[2, 14]`)**: Luís de Camões — *Amor é um fogo que arde sem se ver*
  - **10 de junho (`[6, 10]`, Dia de Camões / Língua Portuguesa)**: Luís de Camões — *Alma minha gentil, que te partiste*
  - **15 de outubro (`[10, 15]`)**: Álvaro de Campos — *Aniversário* («No tempo em que festejavam o dia dos meus anos»)
  - **2 de novembro (`[11, 2]`, Dia de Finados)**: Antero de Quental — *Na Mão de Deus*
  - **23 de dezembro (`[12, 23]`)**: Auta de Souza — *Natal*
  - **24 de dezembro (`[12, 24]`, Consoada / Véspera de Natal)**: José da Silva Maia Ferreira — *Uma Noite de Natal*
  - **25 de dezembro (`[12, 25]`, Natal)**: Machado de Assis — *Soneto de Natal*
  - **31 de dezembro (`[12, 31]`)**: Alberto Caeiro — *O Guardador de Rebanhos, IX («Sou um guardador de rebanhos»)*
