# DJE (dje-consulta.tse.jus.br): API usada pela consulta pública

Levantado em 16/10/2026 pelo Chrome (o Chrome abre o site; o curl desta máquina recebe 403).
Front-end: Angular 7 em modo produção. Base REST: `https://dje-consulta.tse.jus.br/dje-consulta/rest/`.

## 1. Pesquisa ("Pesquisa" na página do calendário): EXIGE hCaptcha

Dois POSTs são disparados juntos a cada clique em "Pesquisar" ou a cada troca de página:

- `POST /dje-consulta/rest/materia/pesquisa`: lista de **matérias** (publicações)
- `POST /dje-consulta/rest/pesquisa/pesquisa`: lista de **edições** que contêm o termo

Corpo (JSON, igual nos dois):

```json
{"size":15,"page":0,"termoBusca":"transporte de eleitores","numeroEdicao":null,"ano":null,
 "disponibilizacaoInicial":"…","disponibilizacaoFinal":"…",
 "publicacaoMateriaInicial":null,"publicacaoMateriaFinal":null,
 "subsecao":null,"secao":null,"expediente":null,"siglaTribunal":"tre-rn",
 "token":"P1_eyJ… (token hCaptcha, de uso único)"}
```

Resposta: `{"collection":[…],"totalRegistros":103,"totalPaginas":0}`. Cada item de matéria vem assim:

```json
{"idMateria":6174521,"titulo":"PORTARIA Nº 09/2026","numeroEdicao":230,"anoEdicao":2026,
 "tipoPrazo":3,"dataPublicacao":"2026-10-15T03:00:00.000+00:00",
 "dataDisponibilizacao":"2026-10-14T03:00:00.000+00:00","tribunal":"TRE-RN",
 "trecho":"…<b>transporte de eleitores</b>… (HTML com entidades escapadas duas vezes)"}
```

- O item **não traz a zona**; ela sai do título ou do texto ("ZE027", "27ª Zona").
- A interface só oferece 5, 10 ou 15 resultados por página.
- O hCaptcha costuma passar invisível nas primeiras buscas. Depois de umas 3 buscas ou
  páginas seguidas, abre um desafio interativo ("arraste o animal"), que uma pessoa precisa
  resolver. Não foi contornado.
- Sintoma de token recusado: a resposta volta com `totalRegistros: 0` e a tela mostra
  "Nenhuma matéria foi encontrada", embora a mesma busca tenha trazido 103 antes.
- Os campos de data são somente leitura (`readonly`): é preciso escolher pelo calendário (ícone).

## 2. Texto da matéria: SEM captcha

`GET /dje-consulta/rest/materia/conteudo/{idMateria}` devolve o **HTML completo da matéria**
(`text/html`), com os anexos em `<table>`. Não pede token; basta o `idMateria` da pesquisa.
É o mesmo conteúdo do botão (i) da lista de matérias.

Exemplo: `…/materia/conteudo/6171042` (TRE-RN, Edital 33/2026/ZE027) devolve 48 KB de HTML.

Ressalva: algumas matérias citam anexos que são PDFs à parte e que não vêm no HTML.
Exemplo: 6146957 (Edital 26/2026/ZE046, TRE-RN) termina com "QUADRO DE TRANSPORTE DE
ELEITORES_IELMO MARINHO.pdf", "…_PUREZA.pdf" e "…_TAIPU.pdf".

Esses anexos são links `<a href>` no HTML da matéria (o texto convertido perde o link) para o SITDoc:
`https://sitdoc.tse.jus.br/sitdoc-consulta-publica//DownloadFile?id=<uuid>&app=dje&extensao=pdf`.
- Abre no Chrome **sem captcha** (daqui dá 403). Basta estar numa página de `sitdoc.tse.jus.br`
  e fazer `fetch` do link (mesma origem).
- Salvos em `dje-tre-<uf>/anexos/<idMateria>_<uuid>.pdf`, com `indice.csv` (bytes e sha256 conferidos
  com o navegador).
- Varredura em 16/10/2026 das 29 matérias do RN já salvas: só a 6146957 tem anexos no SITDoc (3 PDFs,
  2 páginas cada, já baixados). A 6146476 (21ª ZE, "Republicado por mudança em transportes") tem só um link
  para `acrobat.adobe.com`, fora do TSE, que não foi baixado.

## 3. Outros endpoints

- `POST /dje-consulta/rest/diario/periodo`: lista de edições por período, **sem captcha**.
  Foi usado para gerar `dje-tre-ce/edicoes_2026-08-01_a_2026-10-04.csv`.
- PDF da edição: POST com token hCaptcha; abre em uma aba `blob:` (ver `dje-tre-ce/LEIAME.md`).
- **Não há sumário de edição.** Verificado em 16/10 pela rede:
  - Clicar num dia do calendário só faz `GET /rest/diario/captcha` e `POST /rest/diario/periodo`,
    e o popup lista as edições do dia.
  - Clicar numa edição dispara o hCaptcha e baixa o PDF.
  - O código do front-end não tem endpoint que liste as matérias de uma edição. Os caminhos
    REST que aparecem nele são `secao`, `subsecao`, `pesquisa`, `conteudo/`, `captcha`, `rede`,
    `pdf`, `recente`, `ultima/`, `periodo` e `horalimite/`.
  - Os `idMateria` só vêm da pesquisa, que tem captcha.
- Não existe URL direta de edição. A rota da SPA é
  `https://dje-consulta.tse.jus.br/#/dje/calendario?trib=tre-xx`.

## 3b. Sites dos TREs (sem captcha)

Verificados pelo Chrome em 16/10/2026:
- **TRE-MA**: `https://www.tre-ma.jus.br/legislacao/compilada/portaria-zona-eleitoral/2026` é uma tabela
  com todas as portarias de zona de 2026, cada uma com link para uma página que traz o texto integral.
  - 315 linhas; 47 citam transporte, percurso, rota ou a Lei 6.091.
  - Salvas em `dje-tre-ma/textos/site_ma_<zona>_<slug>.txt`.
  - A maioria declara a comissão de transporte prejudicada ou não instalada (sem transporte).
  - Algumas instalam a comissão. As da 15ª ZE (Grajaú e Itaipava do Grajaú) trazem a tabela de rotas,
    motoristas e placas.
  - A Portaria 5/2026 da 19ª ZE (Timon) cita o Edital 35/2026 com as rotas, mas esse edital não está no site.
  - Não há seção de editais de zona.
- **TRE-RN, CE, PB, PE, AL, SE, BA e PI**: a página "Legislação" não tem seção de atos de zona eleitoral.
  - O CE só tem portarias do tribunal, da conjunta e da CRE.
  - A busca interna (`/@@search-es?searchable_text=…`) devolveu só notícias e, no RN, um edital de 2024
    (`/eleicoes/eleicoes-anteriores/eleicoes-2024/eleitores-1/eleitores`).
  - Não há página equivalente de 2026 (`/eleicoes/eleicoes-2026/...` dá 404 ou redireciona para a
    "Plataforma das Eleições").
  - Para esses tribunais, a fonte continua sendo o DJE.

## 4. Como foi feita a coleta (para repetir)

1. No Chrome, fazer a pesquisa pela interface (tribunal, termo, datas pelo calendário,
   15 por página) e guardar as respostas de `materia/pesquisa` com um gancho em `XMLHttpRequest`
   (só leitura).
2. Para cada `idMateria`, buscar `materia/conteudo/{id}` (sem captcha), converter o HTML em
   texto (tabelas viram linhas com colunas separadas por " | ") e trazer o texto para esta máquina.
3. Gravar em `fontes/dje-tre-<uf>/textos/<edicao>-<ano>_<disponibilizacao>_<idMateria>.txt`,
   com cabeçalho de tribunal, zona, edição, datas, título e termo. Há um `indice.csv` na mesma pasta.

Automação fora do Chrome: o item 2 (`conteudo/{id}`) é um GET simples e funcionaria com curl
a partir de um IP brasileiro, porque daqui o site responde 403. O item 1 sempre precisa de
um token hCaptcha resolvido no navegador.

## 5. Situação da coleta (16/10/2026)

| Tribunal | Termo | Período | Matérias achadas | Textos salvos |
|---|---|---|---|---|
| TRE-RN | "transporte de eleitores" | 01/08–16/10/2026 | 103 (em 34 edições) | 29 (as mais recentes, disp. 18/09 a 14/10) |
| TRE-RN | "quadro geral de percursos" | — | não pesquisado | — |
| TRE-MA (site, não DJE) | portarias de zona 2026 sobre transporte | até 16/10/2026 | 47 | 47 |
| TRE-CE, PB, PE, AL, SE, BA, PI, MA (DJE) | todos | — | não pesquisado | — |

As 74 matérias do TRE-RN que faltam (disp. até 18/09) e todas as outras buscas esperam
alguém resolver o hCaptcha no Chrome durante a paginação.
