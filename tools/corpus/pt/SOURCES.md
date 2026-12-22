# Fontes e Critérios Filológicos — Antologia Poética em Língua Portuguesa (`pt`, 365 Poemas)

## 1. Escopo e Composição Verificada (`poems/poems_pt.json`)

A antologia portuguesa de `Reader's Poems` reúne **365 poemas integrais em domínio público**, representando **81 poetas distintos** desde a lírica trovadoresca galego-portuguesa dos séculos XIII–XIV até dezembro de 1930:

- **Portugal**: **196 poemas** (**48 poetas**), dos trovadores medievais (Nuno Fernandes Torneol, Airas Nunes, Martim Codax, Dom Dinis), do *Cancioneiro Geral* (1516) e do Renascimento/Maneirismo (João Roiz de Castelo Branco, Gil Vicente, Bernardim Ribeiro, Cristóvão Falcão, D. Francisco de Portugal, Francisco de Sá de Miranda, D. Manuel de Portugal, António Ferreira, Pedro de Andrade Caminha, Francisco de Sá de Meneses, Diogo Bernardes, Luís de Camões com 15 poemas, Fernão Correia de Lacerda, Francisco Rodrigues Lobo) ao Barroco, Arcadismo, Romantismo, Realismo, Simbolismo e primeiro Modernismo (*A Renascença*, *Orpheu*, *Ressurreição*, *Contemporânea*, *Athena*, *Presença* até 1930).
- **Brasil**: **163 poemas** (**32 poetas**), do Barroco e Arcadismo mineiro (Gregório de Matos, Manuel Botelho de Oliveira, Cláudio Manuel da Costa, Alvarenga Peixoto, Tomás António Gonzaga) ao Romantismo (Gonçalves Dias, Maria Firmina dos Reis, Bernardo Guimarães, Luís Gama, Álvares de Azevedo, Junqueira Freire, Casimiro de Abreu, Joaquim Serra, Tobias Barreto, Fagundes Varela, Castro Alves, Narcisa Amália), Realismo/Parnasianismo (Machado de Assis, Luís Guimarães Júnior, Alberto de Oliveira, Adelino Fontoura, Raimundo Correia, Olavo Bilac, Vicente de Carvalho, Francisca Júlia), Simbolismo (Cruz e Sousa, Alphonsus de Guimaraens, Auta de Souza, Augusto dos Anjos, Eduardo Guimaraens, Ronald de Carvalho) e Modernismo de 1922–1925 (Mário de Andrade, *Pauliceia Desvairada* e *A Revista*).
- **África Lusófona**: **6 poemas** (**1 poeta**) — **José da Silva Maia Ferreira** (Luanda, Angola, 1827–1881; *Espontaneidades da Minha Alma*, Luanda: Imprensa do Governo, 1849 — 6 poemas).
- **Autoria feminina**: **8 poetas** (**28 poemas**) — Soror Violante do Céu (2), Marquesa de Alorna (4), Maria Firmina dos Reis (2), Narcisa Amália (3), Maria Amália Vaz de Carvalho (1), Francisca Júlia (4), Auta de Souza (3) e Florbela Espanca (9 poemas extraídos exclusivamente de *Livro de Mágoas*, 1919, e *Livro de «Sóror Saudade»*, 1923).
- **Fernando Pessoa e heterónimos**: **18 poemas** (Fernando Pessoa 6, Alberto Caeiro 5, Álvaro de Campos 4, Ricardo Reis 3), todos publicados em periódicos até dezembro de 1930: *A Renascença* (fev. 1914), *Ressurreição* (fev. 1920), *Contemporânea* (1922–1926, incluindo *Mar Português* e *O Infante* de 1922), *Athena* N.º 1, 3, 4 e 5 (out. 1924 – fev. 1925) e *Presença* N.º 27 (jun.–jul. 1930).
- **Lírica trovadoresca medieval (`era: "trovadorismo"`, `"medievalEdition": true`)**: **5 cantigas** (*Ai flores, ai flores do verde pino* e *Quer’eu em maneira de proençal* de Dom Dinis; *Ondas do mar de Vigo* de Martim Codax; *Bailemos nós ja todas tres, ai amigas* de Airas Nunes; *Alvorada — «Levad’, amigo! que dormides as manhanas frias!»* de Nuno Fernandes Torneol), reproduzidas na grafia exata das edições em domínio público em cache (*Cancioneiro da Biblioteca Nacional*, ed. Ernesto Monaci, 1875; Carolina Michaëlis de Vasconcelos, *As Cem Melhores Poesias*, 1910), sem modernização ortográfica automática.

---

## 2. Domínio Público e Política de Colofão Atestado (`CORPUS_RULES.md` §1.2)

- **Limite de falecimento (`authorDeath <= 1945`)**: todos os 81 autores faleceram até **1945** (os falecimentos mais recentes são Mário de Andrade, † 25 fev. 1945, e Eugénio de Castro, † 17 ago. 1944).
- **Limite de publicação impressa (`year <= 1930` ou `sourceYear <= 1930`)**: todos os 365 poemas provêm de edições impressas até 1930.
- **Política de colofão atestado**:
  - Quando a fonte digital primária em cache atesta o livro/periódico e o ano de publicação, registam-se `collection` e `year` (`<= 1930`).
  - Nos **56 poemas** cuja página ou antologia-fonte em cache (como Michaëlis 1910, Monaci 1875, Sá de Miranda 1885, Bell 1920, Moraes 1903 ou páginas manuscritas de Gregório de Matos sem indicação de edição *princeps*) não atesta diretamente a data da primeira impressão, `year` fica `null` (e `collection` fica vazio quando não atestado) e o campo `sourceYear` (`<= 1930`) regista o ano da edição-fonte em cache.
  - **`"posthumousPre1931": true`**: **63 poemas** cuja publicação impressa (ou edição-fonte pré-1931, no caso de autores inéditos em vida) é póstuma e anterior a 1931.
  - **`"allowLongSummit": true`**: **5 poemas** longos integrais autorizados até ao teto de 140 versos (*Profissão de Fé*, de Olavo Bilac, 124 versos; *Vozes d’África*, de Castro Alves, 114 versos; *A Lua de Londres*, de João de Lemos, 90 versos; *O Canto do Guerreiro*, de Gonçalves Dias, 88 versos; além de *Ó Rio de Leça*, de Francisco de Sá de Meneses, integral com 21 quadras / 84 versos).

---

## 3. Fontes Digitais Primárias em Cache (Colação Mecânica 365/365)

Todos os 365 textos são colacionados verso a verso contra ficheiros primários guardados em cache local (`tools/.cache/` e `tools/corpus/pt/.cache/`) por `tools/collate_corpus.py pt` (`uncached=0`, `uncollated=0`, `middle_gaps=0`):

1. **Wikisource em língua portuguesa (`https://pt.wikisource.org`)**: **239 poemas** extraídos de **238 URLs únicos** (incluindo transcrições ProofreadPage com digitalização associada, como *Pauliceia Desvairada*, 1922, *A Revista*, 1925, *Horto*, 1910, *Pastoral aos Crentes do Amor e da Morte*, 1923, *Eu*, 1912, *Mármores*, 1895, *Rosa, Rosa de Amor*, 1902, e *Obras Completas de Fagundes Varela*, 1920).
2. **Project Gutenberg (`https://www.gutenberg.org`)** — **66 poemas** em **19 volumes únicos**:
   - `pg16385` (1 poema) — Carolina Michaëlis de Vasconcelos (org.), *As Cem Melhores Poesias (Líricas) da Língua Portuguesa* (1910: Nicolau Tolentino, *Cantigas das Caldas*, integral)
   - `pg17193` (9 poemas) — António Nobre, *Só* (1892)
   - `pg17534` (3 poemas) — Guerra Junqueiro, *Os Simples* (1892)
   - `pg20940` (4 poemas) — Gomes Leal, *Claridades do Sul* (1875)
   - `pg21799` (3 poemas) — Mário de Sá-Carneiro, *Dispersão* (1914)
   - `pg23109` (1 poema) — Manuel Maria Barbosa du Bocage, *Improvisos de Bocage* (1854: *Adeus ao Tejo*)
   - `pg23620` (6 poemas) e `pg23621` (4 poemas) — *Orpheu: Revista Trimestral de Literatura*, N.º 1 e N.º 2 (Lisboa, 1915: Mário de Sá-Carneiro, Ronald de Carvalho, Eduardo Guimaraens, Ângelo de Lima)
   - `pg25925` (2 poemas) — Alexandre Herculano, *Poesias* (1850)
   - `pg27599` (6 poemas) — João de Deus, *Flores do Campo* (1876)
   - `pg28399` (1 poema) — Gil Vicente, *Four Plays of Gil Vicente* (ed. Aubrey F. G. Bell, 1920)
   - `pg31509` (1 poema) e `pg37192` (2 poemas) — Luís de Camões, *Obras Completas* (1843)
   - `pg39992` (4 poemas) — Soares de Passos, *Poesias* (1856)
   - `pg44211` (3 poemas) — Gonçalves Crespo, *Noturnos* (1882)
   - `pg67935` (1 poema) — Machado de Assis, *Relíquias de Casa Velha* (*A Carolina*, 1906)
   - `pg70764` (10 poemas) — Teófilo Braga (org.), *Parnaso Português Moderno* (1877: Bernardo Guimarães, Casimiro de Abreu, Gonçalves Crespo, Joaquim Serra, José Simões Dias, João de Deus, João de Lemos, Narcisa Amália, Raimundo de Bulhão Pato)
   - `pg71724` (2 poemas) — Gregório de Matos, *Obras Poéticas*, Tomo I (ed. Alfredo do Vale Cabral, 1882: *A Jesus Cristo Nosso Senhor* e *Aos Vícios*)
   - `pg74854` (3 poemas) — Gonçalves Dias, *Cantos* (3.ª ed., Leipzig: Brockhaus, 1860)
3. **Internet Archive (`https://archive.org`)** — **60 poemas** em **11 volumes digitalizados**:
   - `cemmelhorespoesi00vascuoft` (36 poemas) — Carolina Michaëlis de Vasconcelos (org.), *As Cem Melhores Poesias (Líricas) da Língua Portuguesa* (1910: Nuno Fernandes Torneol, Gil Vicente, Bernardim Ribeiro, Cristóvão Falcão, D. Francisco de Portugal, Sá de Miranda, D. Manuel de Portugal, António Ferreira, Pedro de Andrade Caminha, Francisco de Sá de Meneses, Diogo Bernardes, Luís de Camões, Fernão Correia de Lacerda, Francisco Rodrigues Lobo, D. Francisco Manuel de Melo, Correia Garção, Nicolau Tolentino, Bocage, Almeida Garrett, Alexandre Herculano, Gonçalves Crespo, António Nobre)
   - `poetasbrasileir00moragoog` (5 poemas) — Mello Moraes Filho (org.), *Poetas Brasileiros Contemporâneos* (Rio de Janeiro: Garnier, 1903: Tobias Barreto, Fagundes Varela, Luís Guimarães Júnior, Adelino Fontoura)
   - `obraspoeticasde00alorgoog` (4 poemas) — Marquesa de Alorna, *Obras Poéticas*, Tomo I (Lisboa: Imprensa Nacional, 1844)
   - `horascas00cast` (3 poemas) e `sylvacast00cast` (3 poemas) — Eugénio de Castro, *Horas* (1891) e *Silva* (1894)
   - `parnasolusitano00conggoog` (2 poemas) — Soror Violante do Céu, *Parnaso Lusitano de Divinos e Humanos Versos* (Lisboa, 1733)
   - `Nebulosas` (2 poemas) — Narcisa Amália, *Nebulosas* (Rio de Janeiro: Garnier, 1872)
   - `diasenoitespubli00barr` (2 poemas) — Tobias Barreto, *Dias e Noites* (Rio de Janeiro, 1881)
   - `bub_gb_PLsQAAAAIAAJ` (1 poema) — António Ferreira, *Poemas Lusitanos* (2.ª ed., Lisboa, 1771)
   - `poesias00bocagoog` (1 poema) — Manuel Maria Barbosa du Bocage, *Poesias* (1853)
   - `umaprimaveradem00carvgoog` (1 poema) — Maria Amália Vaz de Carvalho, *Uma Primavera de Mulher* (Lisboa, 1867)

---

## 4. Critérios Ortográficos (`PT-PT` / `PT-BR`, AO90) e Preservação Prosódica

O módulo `tools/corpus/pt/modernize_pt.py` e o auditor `tools/corpus/pt/audit_pt.py` aplicam modernização ortográfica segundo o Acordo Ortográfico de 1990 aos poemas pós-medievais, respeitando a norma nacional de cada autor (0 fugas inter-norma nos 365 poemas):

- **Português Europeu (`PT-PT`)** para os autores de Portugal e Angola: *génio*, *demónio*, *ténue*, *subtil*, *cetro*, *húmido*, *connosco*, *trémulo*, *efémero*, *ingénuo*, *Vénus*, *Adónis*, *António*, *matrimónio*, *prémio*, *facto*, *aspeto*.
- **Português do Brasil (`PT-BR`)** para os autores do Brasil: *gênio*, *demônio*, *tênue*, *sutil*, *cetro*, *úmido*, *conosco*, *trêmulo*, *efêmero*, *ingênuo*, *Vênus*, *Adônis*, *Antônio*, *matrimônio*, *prêmio*, sem tremas abolidos nem acentos diferenciais revogados.
- **Preservação métrica, rimática e autoral**: mantêm-se as cantigas trovadorescas na grafia da edição crítica em cache (`era: "trovadorismo"`), bem como formas exigidas pela medida ou pela rima (*mançanas* em Gil Vicente; *giolhos* em Camões; *a mi* em rima com *a ti* em Sá de Meneses; *rutilos* paroxítono em Narcisa Amália; *doudas* em rima com *todas* em Auta de Souza; síncopes quinhentistas como *esprito*, *imigo*, *soía*; maiúsculas alegóricas de Ângelo de Lima em *Nínive*; e fala poveira em *Poveiro*, de António Nobre).
- **Estrutura estrófica**: remoção de epígrafes alógrafas, dedicatórias e rodapés editoriais; aspas uniformizadas em `«…»`, reticências em `…` e travessões em `—`; formatação `4+4+3+3` (14 versos) verificada em **todos os 155 sonetos**.

---

## 5. Taxonomia e Escalonamento Anual (`tools/schedule_corpus.py`)

- **7 épocas literárias (`era`)**:
  - `trovadorismo`: 5 poemas
  - `renascimento_maneirismo`: 45 poemas
  - `barroco_arcadismo`: 49 poemas
  - `romantismo`: 80 poemas
  - `realismo_parnasianismo`: 77 poemas
  - `simbolismo_decadentismo`: 64 poemas
  - `modernismo`: 45 poemas
- **6 formas/estilos (`style`)**:
  - `soneto`: 155 poemas
  - `elegia`: 77 poemas
  - `cancao_redondilha`: 76 poemas
  - `romance_narrativo`: 19 poemas
  - `ode_hino`: 19 poemas
  - `verso_moderno`: 19 poemas
- **Calendário lusófono sem colisões adjacentes**: **0 repetições adjacentes** de autor, época ou estilo ao longo dos 365 dias (incluindo 31 dez. → 1 jan.), restrições sazonais/mensais coerentes com os dois hemisférios (`allowedMonths` para *Balada do Caixão* `[2, 3]`, *Uns esperam a quaresma* `[2, 3, 4]`, *Convite a Marília* `[3, 4, 9, 10]`, *Sambinha* `[4]`, *Hino à Beleza* `[5]`, *Taciturno* `[10]`, *Inverno* e *O Beijo da Morta* `[12, 1, 2, 6, 7, 8]`) e 9 datas fixas (`fixedDate`):
  - **1 de janeiro (`[1, 1]`)**: Luís de Camões — *Mudam-se os tempos, mudam-se as vontades*
  - **14 de fevereiro (`[2, 14]`)**: Luís de Camões — *Amor é um fogo que arde sem se ver*
  - **10 de junho (`[6, 10]`)**: Luís de Camões — *Alma minha gentil, que te partiste*
  - **15 de outubro (`[10, 15]`)**: Álvaro de Campos — *Aniversário*
  - **2 de novembro (`[11, 2]`)**: Antero de Quental — *Na Mão de Deus*
  - **23 de dezembro (`[12, 23]`)**: Auta de Souza — *Natal*
  - **24 de dezembro (`[12, 24]`)**: José da Silva Maia Ferreira — *Uma Noite de Natal*
  - **25 de dezembro (`[12, 25]`)**: Machado de Assis — *Soneto de Natal*
  - **31 de dezembro (`[12, 31]`)**: Alberto Caeiro — *O Guardador de Rebanhos, IX («Sou um guardador de rebanhos»)*
