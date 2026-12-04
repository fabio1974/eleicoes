# Código do levantamento — transporte de eleitores da zona rural (Lei 6.091/1974)

Código que gerou os relatórios publicados em https://fabio1974.github.io/eleicoes/ para os municípios dos nove
estados do Nordeste, no 2º turno das eleições de 2026.

Autor: José Fábio Sousa Barros. Código sob licença MIT (`LICENSE`); dados e relatórios gerados sob CC BY 4.0
(`LICENCA-DADOS.md`).

## O que o pipeline faz

Para cada município:

1. **Locais de votação** com as coordenadas oficiais dos dados abertos do TSE (`eleitorado_local_votacao_2026`):
   `locais_tse.py`, `coord_locais_tse.py` (no Ceará também `baixar_locais_ce.py`).
2. **Localidades rurais**: IBGE Localidades 2022, OpenStreetMap e CNEFE 2022 (`municipio.py`, `osm_localidades.py`,
   `cnefe_localidades.py`). O contorno do município vem da API de malhas do IBGE (`baixar_malhas.py`).
3. **Distâncias pelas estradas** num servidor OSRM 5.27.1 (perfil `car.lua`) para cada estado, montado a partir do
   recorte do Nordeste do Geofabrik (`osrm_estado.sh`, `rede.py`). "Longe" quer dizer a 3 km ou mais do local de
   votação pela estrada.
4. **Rotas oficiais** de transporte, transcritas dos editais e portarias das zonas eleitorais publicados no DJE de
   cada TRE (`baixar_dje.py`, `indexar_dje.py`, `varrer_dje.py`, `extrair_editais.py`, `juizes_dje.py`; no Piauí, o
   sistema INFO ROTAS do TRE-PI: `inforotas_pi.py`). Os scripts em `scripts/agentes/` aplicaram as transcrições
   feitas por agentes de busca (Bahia, Maranhão, Rio Grande do Norte, Piauí, Sergipe).
5. **Cobertura** (`cobertura_municipio.py`): a localidade está atendida se fica a até 1 km, em linha reta, do
   percurso traçado da rota; a rota passa perto entre 1 e 2 km; não tem rota acima de 2 km.
6. **Rotas propostas** (`propor_rotas.py`): agrupamento guloso das localidades sem rota num raio de 12 km e ordem
   das paradas pelo vizinho mais próximo, até o local de votação.
7. **Relatório** (`relatorio_municipio.py`, `mapa_municipio.py`): mapa, PDF, página HTML e minuta de ofício da
   Prefeitura ao Juiz Eleitoral. Nomes de motoristas copiados dos editais são omitidos (`anonimizar.py`).
8. **Site** (`montar_site.py`, `publicar_site.sh`).

O comando de ponta a ponta é `processar.py` (um estado: `rodar_estado.sh`). Os scripts usam só a biblioteca padrão
do Python 3 e devem ser rodados da raiz do projeto (os de `scripts/agentes/` usam caminhos relativos a ela).
`analise_73ze.py`, `cobertura.py`, `mapa3.py`, `rotas.py` e `novas_rotas.py` são a primeira versão, feita para a
73ª Zona Eleitoral do Ceará; `municipio.py` é a versão genérica.

**Regra do projeto:** as rotas propostas só acrescentam ou estendem; nenhuma rota ou localidade do edital é
reduzida ou removida.

## Fontes

As fontes de dados, a origem e a data de coleta de cada uma estão em `fontes/LEIAME.md`. A forma de acesso ao DJE
(o que exige captcha e o que não exige) está em `fontes/dje-api.md`. Os dados brutos não estão neste repositório
pelo tamanho; todos são públicos e podem ser baixados das origens indicadas.

Não fazem parte desta pasta os scripts de envio de e-mail, as listas de contatos e os registros de execução.
