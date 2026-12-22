# Testemunhos (`tools/corpus/pt/witnesses/`)

Imagens de página e registo dos pedidos feitos à rede para a v1.1.2 do corpus português.
Os textos completos (OCR DjVu) ficam em `tools/corpus/pt/.cache/<sha256(url)>.cache`, onde
`tools/collate_corpus.py` os encontra; `FETCHED.tsv` dá, para cada ficheiro, o URL de origem.
Pedidos feitos um a um, com pausa, por `tools/corpus/pt/fetch_witness.py`.

## Edições postas em cache

| Edição | URL do texto |
|---|---|
| A. F. G. Bell (org.), *The Oxford Book of Portuguese Verse*, Oxford, 1925 | https://archive.org/download/oxfordbookofport0000aubr/oxfordbookofport0000aubr_djvu.txt |
| C. Lopes de Moura (ed.), *Cancioneiro d'el-rei D. Diniz*, Paris, Aillaud, 1847 | https://archive.org/download/cancioneirodelre00dini/cancioneirodelre00dini_djvu.txt |
| H. R. Lang, *Das Liederbuch des Königs Denis von Portugal*, Halle, 1894 | https://archive.org/download/dasliederbuchde00langgoog/dasliederbuchde00langgoog_djvu.txt |
| F. A. de Varnhagen, *Florilégio da Poesia Brasileira*, t. I, 1850 | https://archive.org/download/florilegiopoesia01varn/florilegiopoesia01varn_djvu.txt |
| J. M. Pereira da Silva, *Parnaso Brasileiro*, 1843 | https://archive.org/download/parnasobrazilei00silvgoog/parnasobrazilei00silvgoog_djvu.txt |

Bell e Lopes de Moura são fontes de poemas. Lang serviu de segundo testemunho. Varnhagen e o
*Parnaso* foram consultados à procura dos seis sonetos de Gregório de Matos sem edição: não os trazem.

## Imagens de página

Obtidas em `https://archive.org/download/<item>/page/n<folha>_w1000.jpg`.

| Ficheiro | Item, folha | O que prova |
|---|---|---|
| `bell1925_p013_n48.jpg` | oxfordbookofport0000aubr, n48 | Martim Codax, n.º 20: capitular «ONDAS», «verrá», «o por que sospiro», último verso sem sinal final |
| `bell1925_p032_n67.jpg`, `bell1925_p033_n68.jpg` | idem, n67–n68 | Airas Nunes, n.º 50 «Bailada»: capitular «BAILEMOS», «verrá bailar.», «louçana… louçanas» |
| `bell1925_p064_n99.jpg`, `bell1925_p065_n100.jpg` | idem, n99–n100 | Dom Dinis, n.º 71: capitular «AI flores», «será», pontos finais, «Ai Deus, e u é?» |
| `moura1847_p064_n107.jpg`, `moura1847_p065_n108.jpg` | cancioneirodelre00dini, n107–n108 | Dom Dinis, «Quer'eu en maneyra de proençal»: «um cantar», «muyt'y», «val», «deve; er deu lhi», «lh'outra», «al.» |
| `lang1894_p041_n195.jpg`, `lang1894_p042_n196.jpg` | dasliederbuchde00langgoog, n195–n196 | A mesma cantiga no texto crítico de Lang (n.º XLIII), não seguido: o aparato fica entre as estrofes na mudança de página |
| `nebulosas1872_p049_n52.jpg`, `nebulosas1872_p050_n53.jpg` | Nebulosas, n52–n53 | Narcisa Amália, «Desalento» (título, epígrafe e sete quadras): «phantasia, ó lindas flôres», «regaço», «debruçados», «paixão», «ó Deos», «fria ? !...», «descançarei», «Enlaça-se», «que me embalaste». A página 50 traz duas linhas de pontos entre a 4.ª e a 5.ª quadra, não reproduzidas (o corpus não imprime linhas de pontos) |
| `michaelis1910_p096_n119.jpg` | cemmelhorespoesi00vascuoft, n119 | Sá de Miranda, n.º 32: «que soe de ser fria:», «Ó coisas todas vãs, todas mudáves,», «fazendo m'eu», pontuação |
