# Fontes de dados (tudo local)

Todas as fontes usadas no levantamento estão nesta pasta, com a data de coleta. Os scripts em `scripts/` leem daqui.
Os sites da Justiça Eleitoral (DJE, TREs) e o JusBrasil bloqueiam acesso automatizado e de fora do Brasil; o que veio
deles foi baixado pelo Chrome do Fábio (sessões com a extensão Claude in Chrome) ou à mão.

| Pasta / arquivo | O que é | Origem | Coleta | Usado por |
|---|---|---|---|---|
| `tse/prefeitos_2024.json` (e `tse/candidatos_2024/`) | Prefeito(a) eleito(a) em 2024 de cada município (nome, gênero, partido; eleição suplementar prevalece) | cdn.tse.jus.br/estatistica/sead/odsele/consulta_cand (consulta_cand_2024.zip) | 18/10/2026 | `relatorio_municipio.py` (assinatura da minuta) |
| `tse/municipios_tse.csv` | Códigos TSE e IBGE dos municípios | TSE | 10/2026 | vários |
| `tse/locais_votacao/eleitorado_local_votacao_2026_<UF>.csv` | Locais de votação, seções, eleitores e **coordenadas oficiais** (1º turno) | Dados abertos TSE (cdn.tse.jus.br/estatistica/sead/odsele/eleitorado_locais_votacao) | 16/10/2026 | `locais_tse.py`, `coord_locais_tse.py` |
| `tse/locais_votacao/<UF>/` | Locais por município (formato do TRE-CE) e `municipios_zonas.json` | gerado de cima | 16/10/2026 | `processar.py` |
| `tse/locais_votacao/coord_locais_<uf>.json` | Coordenadas por local de votação | gerado de cima | 16/10/2026 | `municipio.py` |
| `tse/presidente_1t_2026_<uf>.json` | Votos de Lula e Flávio Bolsonaro e abstenções no 1º turno, por município | resultados.tse.jus.br | 16/10/2026 | `montar_site.py` |
| `tre-ce/locais/`, `tre-ce/municipios_zonas.json` | Locais de votação do CE pelo site do TRE-CE | apps.tre-ce.jus.br | 15/10/2026 | `processar.py` (CE) |
| `tre-ce/juizes_zonas.json` | Juiz e sede de cada zona do CE (dos DJEs) | `indexar_juizes.py` | 16/10/2026 | `gerar_pendentes.py` |
| `dje-tre-ce/*.pdf` | Edições do DJE/TRE-CE nº 194–224 (até 04/10/2026), baixadas à mão | dje-consulta.tse.jus.br | 15–16/10/2026 | transcrição das rotas do CE |
| `dje-tre-<uf>/textos/` | Texto completo de cada matéria do DJE (editais, portarias) | GET /materia/conteudo/{id} pelo Chrome | 16/10/2026 → | transcrição das rotas |
| `dje-tre-<uf>/anexos/` | Anexos PDF das matérias (quadros de rotas) | SITDoc do TSE, pelo Chrome | 16/10/2026 → | transcrição das rotas |
| `dje-tre-ma/textos/site_ma_*` | Portarias de zona do TRE-MA (site do tribunal) | tre-ma.jus.br/legislacao/compilada/portaria-zona-eleitoral/2026 | 16/10/2026 | MA |
| `dje/<UF>/<nº>.pdf`, `.txt` | **Edições inteiras do DJE dos 9 TREs** (nº 130/2026 em diante), com texto extraído; `achados.md` = atos de transporte que citam municípios pendentes | dje-rest.tse.jus.br/dje/rest/downloadDiario (link público, sem captcha) | 17/10/2026 → (de hora em hora) | `baixar_dje.py`, `varrer_dje.py` |
| `dje-api.md` | Como funciona a API do DJE (o que pede captcha e o que não pede) | levantado no Chrome | 16/10/2026 | — |
| `dje-indice/` | Mapa de edições do DJE com editais de transporte (JusBrasil) | jusbrasil.com.br/diarios | 16/10/2026 | planejamento dos downloads |
| `tre-pi/inforotas_*.json` | **Todas as rotas do TRE-PI** (sistema oficial INFO ROTAS) | inforotas.tre-pi.jus.br/api | 16/10/2026 (vigiado de hora em hora) | `inforotas_pi.py` |
| `editais_web/<UF>/` | Resultado dos agentes de busca na web por zona (JSON + RESUMO.md), com links | web, blogs, prefeituras | 16/10/2026 | importação de rotas |
| `editais_web/INSTRUCOES.md` | Regras de busca e formato dos agentes | — | — | — |
| `faltam_editais.md` / `.json` | Checklist dos municípios e zonas ainda sem edital (2º turno) | gerado de `zonas/*/edital` | atualizado | coleta no DJE |
| `coleta_agentes/` | Material bruto baixado pelos agentes: páginas de portais e prefeituras, 1.000 PDFs do SITDoc arquivados no Internet Archive (`internet_archive_e_web/sitdoc/` + `txt/`), índices CDX | web.archive.org, portais | 16/10/2026 | proveniência |
| `ibge/<UF>/<UF>_localidades_2022.gpkg` | Localidades do Brasil 2022 (sítios, povoados, vilas) | geoftp.ibge.gov.br (Localidades_UFs_gpkg.zip) | 10/2026 | `municipio.py` |
| `ibge/malhas/<UF>/*.geojson` | Contorno oficial de cada município | API de malhas do IBGE | 16/10/2026 | mapas e filtros de limite |
| `ibge/cnefe/<cod>_<UF>.zip`, `<UF>_localidades.json` | CNEFE 2022 (endereços do Censo com coordenadas) e lista de localidades por município | ftp.ibge.gov.br/Cadastro_Nacional_de_Enderecos… | 16/10/2026 | localizar paradas dos editais |
| `inep/<UF>.json` (bruto: `inep/bruto/catalogo_escolas_<UF>.csv` + `microdados_censo_escolar_2024.zip`) | **Escolas** com lat/lon (≈65% têm coordenada), urbana/rural, situação; `localidade` = bairro do Censo ou, na escola rural sem bairro, o logradouro (geralmente o sítio); IBGE e distrito dos Microdados 2024 | INEP Catálogo de Escolas (anonymousdata.inep.gov.br, análise "Tabela da lista das escolas - Detalhado", CSV por UF) + download.inep.gov.br/dados_abertos | 18/10/2026 | `inep/gerar.py` |
| `incra/<UF>.json` (bruto: `incra/bruto/Assentamento_Brasil.zip`) | **Assentamentos** da reforma agrária: nome do projeto, código SIPRA, famílias, ponto interior do polígono; município pelo ponto (malha IBGE) + `municipio_incra` original | certificacao.incra.gov.br/csv_shp/zip/Assentamento Brasil.zip (Acervo Fundiário) | 18/10/2026 | `incra/gerar.py` |
| `cnes/<UF>.json` (bruto: `cnes/bruto/cnes_estabelecimentos_csv.zip`) | **Estabelecimentos de saúde** (postos, UBS, hospitais…) com lat/lon, bairro (`localidade`), tipo de unidade, flag `desabilitado` | OpenDataSUS — s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/CNES/cnes_estabelecimentos_csv.zip | 18/10/2026 (base de 17/10/2026) | `cnes/gerar.py` |
| `ibge_bc250/<UF>.json` (bruto: `ibge_bc250/bruto/lml_*_p.*`) | **Vilas, povoados e aglomerados rurais** da BC250 2025; `em_localidades_2022=false` = não está nas Localidades 2022 (nome+3 km) | geoftp.ibge.gov.br/.../bc250/versao2025/shapefiles/bc_250_shapefiles_2026_03_03.zip (só as camadas `lml_`) | 18/10/2026 | `ibge_bc250/gerar.py` |
| `osm/nordeste-latest.osm.pbf` | Mapa do OpenStreetMap do Nordeste | download.geofabrik.de | 16/10/2026 | `osrm_estado.sh` |
| `osm/<uf>/` | Recorte do estado, servidor de rotas OSRM e localidades do OSM | gerado de cima | 16/10/2026 | `processar.py` (portas em `osm/portas.txt`) |

Formato comum de `inep/`, `incra/`, `cnes/` e `ibge_bc250/<UF>.json`: lista de `{nome, cod_ibge (7 díg.), municipio, lat, lon, tipo: escola|assentamento|saude|localidade, rural, ...campos extras da fonte}`. Os `gerar.py` do INCRA e da BC250 precisam de `PYSHP_DIR=ferramentas/pyshp`.

Registros de execução (logs) ficam em `../logs/`.
