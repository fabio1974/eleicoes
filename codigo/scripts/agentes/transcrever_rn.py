"""Transcreve as rotas dos editais de transporte do DJE/TRE-RN (fontes/dje-tre-rn/textos) para zonas/RN-<zz>/edital/rotas_<slug>.json"""
import json, os, sys

RAIZ = "."
S = "Sede"

# ---------------- dados por zona ----------------
Z = {
 "036": dict(sede="Caraúbas", juiz="Dr. Rafael Barbosa da Cunha", trat=None,
   edital="nº 018/2026",
   fonte="Edital nº 018/2026 da 36ª ZE, DJE/TRE-RN nº 194 (disp. 18/09/2026), idMateria 6119559; Rota 06 alterada pela Portaria nº 06/2026 da 36ª ZE (troca do Gol OXU1F95 pelo Fiat Cronos RQF0F35), DJE/TRE-RN nº 208 (disp. 29/09/2026), idMateria 6143402",
   dje="DJE/TRE-RN nº 194, disponibilizado em 18/09/2026 (alteração no DJE/TRE-RN nº 208, disponibilizado em 29/09/2026)",
   vale="NÃO DIZ",
   trecho="\"VEÍCULOS QUE FICARÃO A DISPOSIÇÃO DA JUSTIÇA ELEITORAL PARA O TRANSLADO DOS ELEITORES NO DIA 04/10/2024\" (sic); a Portaria nº 06/2026 cita \"o transporte de eleitores no 1º turno das Eleições 2026\""),
 "042": dict(sede="Luís Gomes", juiz="Dr. Rivaldo Pereira Neto", trat=None,
   edital="s/nº (Quadros Gerais de Percursos da 42ª ZE)",
   fonte="Edital sem número (Quadros Gerais de Percursos para o transporte de eleitores das zonas rurais) da 42ª ZE, DJE/TRE-RN nº 194 (disp. 18/09/2026), idMateria 6119591",
   dje="DJE/TRE-RN nº 194, disponibilizado em 18/09/2026",
   vale="SIM-expresso",
   trecho="\"A entrega das credenciais com as rotas e crachás dos motoristas será feita [...] nos dias 04/10/2026 e 25/10/2026 segundo turno se houver\""),
 "026": dict(sede="Caicó", juiz="Dr. Isaac Costa Soares de Lima", trat=None,
   edital="nº 16/2026",
   fonte="Edital nº 16/2026/ZE026 da 26ª ZE, DJE/TRE-RN nº 207 (disp. 29/09/2026), idMateria 6142787",
   dje="DJE/TRE-RN nº 207, disponibilizado em 29/09/2026",
   vale="NÃO DIZ",
   trecho="\"o quadro geral de percursos e horários programados para o transporte de eleitores nas Eleições 2024\" (sic)"),
 "047": dict(sede="Pendências", juiz=None, trat="neutro",
   edital="nº 13/2026",
   fonte="Edital nº 13/2026 da 47ª ZE, DJE/TRE-RN nº 194 (disp. 18/09/2026), idMateria 6120554",
   dje="DJE/TRE-RN nº 194, disponibilizado em 18/09/2026",
   vale="SIM-expresso",
   trecho="\"QUADRO GERAL DE PERCURSOS E HORÁRIOS PROGRAMADOS (Anexo I) para o transporte de eleitoras e eleitores para o 1º e eventual 2º turno das Eleições Gerais de 2026\"",
   horarios="Saídas da cidade para a zona rural às 8h, 10h, 13h e 15h; retornos da zona rural às 9h, 11h e 14h; almoço dos motoristas das 12h às 13h (sem deslocamento); última viagem às 16h; recolhimento das urnas às 17h"),
 "015": dict(sede="São José do Campestre", juiz=None, trat="neutro",
   edital="nº 0015/2026",
   fonte="Edital nº 0015/2026 da 15ª ZE, DJE/TRE-RN nº 194 (disp. 18/09/2026), idMateria 6121733",
   dje="DJE/TRE-RN nº 194, disponibilizado em 18/09/2026",
   vale="NÃO DIZ",
   trecho="\"o Plano Especial de Rotas e Transporte de Eleitores da Zona Rural para o pleito das Eleições de 2026\"",
   veiculos="não informados no edital (credenciamento de veículos até 18/09/2026; entrega das credenciais em 01/10/2026)"),
 "037": dict(sede="Patu", juiz="Dr. Valdir Flávio Lobo Maia", trat=None,
   edital="nº 3/2026",
   fonte="Portaria nº 3/2026/ZE037 da 37ª ZE, DJE/TRE-RN nº 196 (disp. 21/09/2026), idMateria 6122010",
   dje="DJE/TRE-RN nº 196, disponibilizado em 21/09/2026",
   vale="NÃO DIZ",
   trecho="\"para o transporte de eleitores das Zonas Rurais nas Eleições 2026\"",
   horarios="Saídas às 06h30, 08h30, 10h30, 13h30 e 15h30"),
 "041": dict(sede="Alexandria", juiz="Dr. Guilherme Melo Cortez", trat=None,
   edital="nº 39/2026",
   fonte="Edital nº 39/2026 da 41ª ZE, DJE/TRE-RN nº 196 (disp. 21/09/2026), idMateria 6122470",
   dje="DJE/TRE-RN nº 196, disponibilizado em 21/09/2026",
   vale="SIM-expresso",
   trecho="\"QUADRO GERAL DE PERCURSOS E HORÁRIOS PROGRAMADOS para o transporte de eleitoras e eleitores para o 1º e eventual 2º turno das Eleições Gerais de 2026\""),
 "043": dict(sede="São Miguel", juiz="Dr. Marco Antônio Mendes Ribeiro", trat=None,
   edital="nº 06/2026",
   fonte="Portaria nº 06/2026 da 43ª ZE, DJE/TRE-RN nº 196 (disp. 21/09/2026), idMateria 6122776",
   dje="DJE/TRE-RN nº 196, disponibilizado em 21/09/2026",
   vale="SIM-expresso",
   trecho="\"O transporte de eleitores será realizado no dia 05/10/2026 e em 25 de outubro de 2026, em caso de eventual segundo turno\"",
   horarios="Embarque a partir das 06h30 (ou conforme a distância até a sede); retorno conforme a demanda, até as 17h ou até atender todos os eleitores"),
 "009": dict(sede="Goianinha", juiz="Dr. Mark Clark Santiago Andrade", trat=None,
   edital="nº 37/2026",
   fonte="Edital nº 37/2026 da 9ª ZE (consolida os Anexos do Edital nº 21/2026 e das retificações nº 30/2026 e nº 34/2026 como quadro definitivo), DJE/TRE-RN nº 211 (disp. 01/10/2026), idMateria 6148771",
   dje="DJE/TRE-RN nº 211, disponibilizado em 01/10/2026",
   vale="SIM-expresso",
   trecho="\"Os dísticos serão entregues [...] até o dia 03 de outubro de 2026 (no caso do 1º turno) e até o dia 24 de outubro de 2026 (no caso de eventual 2º turno)\"",
   horarios="Saídas com intervalo de 1 hora a partir do ponto de saída de cada rota",
   obs="O edital descreve os percursos por ruas, escolas, viadutos e rodovias; as paradas transcritas são as localidades, comunidades e bairros citados no percurso, na ordem do texto (ruas, escolas, viadutos e rodovias omitidos)"),
 "012": dict(sede="Nova Cruz", juiz="Dra. Miriam Jácome de Carvalho Simões", trat="juiza",
   edital="nº 04/2026",
   fonte="Portaria nº 04/2026/ZE012 da 12ª ZE, DJE/TRE-RN nº 205 (disp. 28/09/2026), idMateria 6141288 (mantida para o 2º turno pelo art. 4º da Portaria nº 09/2026, DJE/TRE-RN nº 230, idMateria 6174521)",
   dje="DJE/TRE-RN nº 205, disponibilizado em 28/09/2026",
   vale="SIM-expresso",
   trecho="\"realizar o transporte gratuito de eleitores nos dias 04/10/2026 e 25/10/2026, em eventual segundo turno\"",
   horarios="Das 06h às 17h, cumprindo as rotas designadas"),
 "008": dict(sede="São Paulo do Potengi", juiz="Dra. Vanessa Lysandra Fernandes Nogueira de Souza", trat="juiza",
   edital="nº 0028/2026",
   fonte="Edital nº 0028/2026 da 8ª ZE (alteração de rotas, em complemento ao Edital nº 020/2026), DJE/TRE-RN nº 211 (disp. 01/10/2026), idMateria 6149518",
   dje="DJE/TRE-RN nº 211, disponibilizado em 01/10/2026",
   vale="SIM-expresso",
   trecho="\"quadro geral de percursos e horários programados para o transporte de eleitores no dia 04 de outubro de 2026, primeiro turno, e, no dia 25 de outubro de 2026, eventual segundo turo\" (sic)"),
 "021": dict(sede="Florânia", juiz="Dr. Rúsio Lima de Melo", trat=None,
   edital="nº 27/2026",
   fonte="Edital nº 27/2026/ZE021 da 21ª ZE (quadros definitivos, republicado por mudança em transportes), DJE/TRE-RN nº 214 (disp. 02/10/2026), idMateria 6152954; versão anterior no DJE/TRE-RN nº 209, idMateria 6146476",
   dje="DJE/TRE-RN nº 214, disponibilizado em 02/10/2026",
   vale="SIM-expresso",
   trecho="\"QUADROS DEFINITIVO DE PERCURSOS E HORÁRIOS DEFINITIVOS para o transporte de eleitores [...] no tocante ao primeiro e segundo turno, (se houver), das eleições gerais de 2026\"",
   horarios="Das 06h00 às 11h30 e das 12h30 às 17h00"),
 "011": dict(sede="Canguaretama", juiz="Dra. Daniela do Nascimento Cosmo", trat="juiza",
   edital="nº 35/2026",
   fonte="Edital nº 35/2026/ZE011 da 11ª ZE (quadros definitivos, em substituição ao Edital nº 33/2026/ZE011), DJE/TRE-RN nº 213 (disp. 02/10/2026), idMateria 6152992",
   dje="DJE/TRE-RN nº 213, disponibilizado em 02/10/2026",
   vale="NÃO DIZ",
   trecho="\"QUADROS DEFINITIVOS DE PERCURSOS E HORÁRIOS [...] para as Eleições Gerais 2026\""),
 "022": dict(sede="Acari", juiz="Dr. Marcus Vinícius Pereira Júnior", trat=None,
   edital="nº 016/2026",
   fonte="Edital nº 016/2026 da 22ª ZE (republicado por incorreção), DJE/TRE-RN nº 213 (disp. 02/10/2026), idMateria 6152321",
   dje="DJE/TRE-RN nº 213, disponibilizado em 02/10/2026",
   vale="SIM-expresso",
   trecho="\"ROTAS PARA TRANSPORTE DE ELEITORES - MUNICÍPIO DE CRUZETA – DIAS 04 DE OUTUBRO DE 2026 (1º TURNO) e 25 DE OUTUBRO DE 2026 (2º TURNO)\""),
 "027": dict(sede="Jucurutu", juiz="Dr. Uedson Bezerra Costa Uchôa", trat=None,
   edital="nº 33/2026",
   fonte="Edital nº 33/2026/ZE027 da 27ª ZE (atualiza os quadros dos Editais nº 24, 26 e 28/2026; exclui as antigas rotas 05 e 08 de Jucurutu), DJE/TRE-RN nº 227 (disp. 13/10/2026), idMateria 6171042",
   dje="DJE/TRE-RN nº 227, disponibilizado em 13/10/2026",
   vale="SIM-expresso",
   trecho="\"somente os veículos listados nos anexos estarão autorizados para o transporte de eleitores nesse primeiro turno, e eventual segundo turno\""),
}

def R(*rotas):
    return {f"Rota {i:02d}": list(r) for i, r in enumerate(rotas, 1)}

# ---------------- dados por município ----------------
M = {}

M[("036", "caraubas")] = dict(
  horarios="Não informados; inspeção dos veículos em 03/10/2026. Embarque/desembarque: Praça Reinaldo Pimenta (Centro), Praça Luís Carlos (Centro), Praça Elisabeth Elita de Lima (Leandro Bezerra), Praça dos Hospitais (Sebastião Maltês) e Largo da Rádio Centenário (Alto São Severino)",
  veiculos="Veículos listados após cada rota no anexo: Rota 1: ônibus 09 OJW2J46 e micro-ônibus 19 RQF1D65; Rota 2: nenhum veículo listado; Rota 3: micro-ônibus 13 OJY7G13; Rota 4: micro-ônibus 16 RKF1D54; Rota 5: ônibus 10 RKB1A77; Rota 6: Fiat Cronos RQF0F35 (Portaria nº 06/2026); Rota 7: micro-ônibus QGS8G15; Rota 8: micro-ônibus 12 OJY7G12 e ônibus 15 NOH6427; Rota 9: micro-ônibus 11 RKB1E77; Rota 10: ônibus 03 NNT9523; Rota 11: micro-ônibus 14 OJY7G03; Rota 12: micro-ônibus 17 RQF1D55 e micro-ônibus 18 OJY7G13; Rota 13: Doblô QUN3E87 e Doblô JHW6791; Rota 14: Mobi RQC1A40, Gol QGS4J55 e Sprinter OKC4856; Rota 15: Ducato RGM7B04; Rota 16: van Renault Master e micro-ônibus OJT4994; Rota 17: Mobi RGJ3H30 e Sprinter OKC4856; Rota 18: van Sprinter RKF4B68; Rota 19: Ducato PVK4A33; Rota 20: Mobi RGJ3H70 e Spin RKC0G90; Rota 21: Fiat Mobi OJW6J85",
  obs="No texto, \"Caraúbas\" no fim das rotas foi transcrito como \"Sede\". Rota 05 repete \"Volta do Juazeiro\" (transcrita uma vez)",
  rotas=R(
    ["Santana", "Pacó", "Apanha Peixe II", "Mariana II", "Mariana", "Sabe Muito", "Língua de Vaca", "Via 233", "Mariana"],
    ["Sabe Muito", "PA Santa Agostinha", "Ursulina", "Pedrês", "Nova Iorque", "Mariana"],
    ["PA de Firmeza", "Atoleiro", "PA São José", "Borracha", "Aroeira", "Diamantina", "Baluarte", S],
    ["Serrote", "Umari", "Outono", "Marrecas", "Sítio Residência", "Xique-Xique", "São Geraldo", "Ipu", "Apanha Peixe I"],
    ["Queimadas", "Cachoeirinha", "Fortaleza", "Quixaba", "Favone", "Trindade", "Volta do Juazeiro", "Boa Água I", "Boa Água II", "São Geraldo", "Apanha Peixe I"],
    ["São Geraldo", "Moreno", "Fortuna", "Apanha Peixe"],
    ["Ipu", "Trindade", "Fortaleza", "Varzinha", "Conceição", "Olho D'água do Milho", "Olho D'Aguinha", S],
    ["Campos", "Lages", "Livramento", "Igarapé", "Poço da Baixa", "Pátio da Baixa", "PA 09 de Outubro", "Brasília", "Cacimbinha", "Vertente", "Primavera", "Cabo", "Cachoeira"],
    ["Olho D'água da Onça", "PA 08 de Março", "Baixa do Diôgo", "PA 09 de Outubro", "Pedra Pintada", "São Bento", "Cachoeira", S],
    ["PA Silvério Bezerra", "Sítio do Padre", "Sossego", "Morada Nova", "KM 21", "PA Nova Morada", "PA 1º de Maio", "KM 105", "Baixa Grande", "Pontal", "Jatobá", "Petrolina", "Pedra II", S],
    ["Morada Nova", "Recanto", "Canto do Feijão", "KM 92", "KM 101", "PA 1º de Maio", "Nova Morada", S],
    ["Mirandas", "Baixa dos Defuntos", "Defuntos", "Ilharga", "Morada Nova", "Maloca", "PA Petrolina", "Retiro", "Pedra I", "Timbaúba", "Campo de Aviação", S],
    ["Forte do Mato", "São Francisco", "Formosa", "Sombras Grandes", "Boa Vista", "PA Glênio Sá", "Palestina", "São Paulo de Alípio", S],
    ["Gado Bravo", "Bela Vista I e II", "Soledade", "Belém", "Santa Luzia", "Santo Antônio", "Junco", "Piraquira", "Junquilo", "Pedra Branca", S],
    ["Sombras Grandes", "Baixa Fechada", "Dois Irmãos", "Galho de Angicos", "Milagre", "Brejinho", S],
    ["Logradouro", "Santa Maria", "Jordão", "Tirol", "PA Pitombeira", "Riacho Grande", "Santo Antônio", "Seringada", "Olhos D'água", S],
    ["PA Maravilha", "Timbaúba", S],
    ["Sítio Encantado", "Jacu", "Canafístola", "Abderramant", "Caçimba do Meio", "Poço Redondo", S],
    ["Mirandas", "Defuntos", "Galho do Angico", "Ilharga", "1º de Maio"],
    ["Petrolina", "Santa Clara", "Serrote Vermelho", "Retiro", "Pontal", "Canto do Feijão", "1º de Maio"],
    ["Pedrês", "Vertente da Mala", "Alto da Formiga", "Mariana"]))

H42 = "1ª viagem às 7h (sede do município para a zona rural); 2ª às 10h30 (deixar os eleitores da 1ª viagem e retorno à sede); 3ª às 14h (sede para a zona rural); 4ª às 17h (deixar os eleitores nas zonas rurais); viagem extra autorizada se os veículos não comportarem todos os eleitores. "
OBS42 = "Itinerários separados por \"–\"; onde a conversão do texto juntou linhas da célula sem separador (ex.: \"SÍTIO OLIVEIRA VILA SÃO BERNARDO\"), as localidades foram separadas. O nome do município no itinerário foi transcrito como \"Sede\""
M[("042", "luis-gomes")] = dict(
  horarios=H42 + "Embarque/desembarque na Praça Gaudêncio Torquato",
  veiculos="Rota 01: ônibus QGC-8999 e QGY-7H12; Rota 02: ônibus NNM-5011; Rota 03: ônibus OJZ-0876; Rota 04: ônibus TST-7G31 e OJZ-0876; Rota 05: ônibus TSU-0A23 e OJX-6207; Rota 06: Mobi QGF-5854 e ônibus QGY-7E72; Rota 07: Fiat Mobi QGM-5355 e RGJ-2A21; Rota 08: ônibus OJX-6207; Rota 09: ônibus RQH-6E41; Rota 10: ônibus QGC-8999 e QGY-7H12; Rota 11: ônibus NNM-5011, Argo RGF-4F14 e Mobi TSH-8H61; acessibilidade: Argo USU-9G78; recolhimento das urnas: ônibus RQH-6E41",
  obs=OBS42,
  rotas=R(
    [S, "Vila Aparecida", "Sítio Oliveira", "Vila São Bernardo"],
    [S, "Arara", "Barro Vermelho", "Pitombeira"],
    [S, "Placas", "Baixio I", "Baixio II"],
    [S, "Lagoa do Mato", "Coatí", "Lagoinha", "Santo Antônio", "Lagoa de Pedra", "Baixa Grande"],
    [S, "Vila Aparecida", "Alto dos Cândidos", "Carneiro", "Baixa Verde"],
    [S, "Coatí", "Lagoa do Mato", "Barra", "Baixas", "Mirador"],
    [S, "Lagoa do Mato"],
    [S, "Barra", "Lagoa do Mato", "Coatí"],
    [S, "Sítio Macaco"],
    [S, "Alto dos Cândidos"],
    [S, "Caetitú", "Catingueira", "Cirino", "Tigre", "Salobro", "Monte Alegre"]))
M[("042", "jose-da-penha")] = dict(
  horarios=H42 + "Embarque/desembarque na Praça Clóvis Leite (em frente à Prefeitura)",
  veiculos="Rota 01: ônibus RQB-1F07 e QGP-4C75 e Fiat Argo TST-5J58; Rota 02: ônibus RQB-1F07 e Fiat Pulse RQI-9F25; Rota 03: van Ford TSY-9A58 e Fiat Pulse TSR-8E86; Rota 04: van Ford TSY-9A58 e VW Gol RGI-2J10; Rota 05: ônibus QGX-8G22, Argo RVG-4G67, VW Gol RGI-4B30 e ônibus QGR-3304; Rota 06: ônibus VAH-4C44 e Fiat Argo TST-5J66; Rota 07: ônibus QGO-5A06 e VW Gol RGJ-6I80; acessibilidade: Toro RGF-4I38; recolhimento das urnas: van UJL-5D48",
  obs=OBS42,
  rotas=R(
    ["Carnaubinha", "Ema", "Recanto", "Jerimum", "Carro Quebrado", "Vila Major Felipe", S, "Angicos"],
    ["Barra do Catolé", "Baixa do Fogo", "Paul", "Vila Major Felipe", "Catolezinho", "Pejuaba de Baixo", "Papagaio", "Baixa Grande", S],
    ["Boa Vista", "Flexas", "Boi Redondo", S, "Vila Major Felipe", "Carnaubinha", "Ema", "Recanto"],
    ["Pejuaba de Cima", "Pejuaba de Baixo", "Papagaio", "Baixa do Fogo", "Paul", "Vila Major Felipe", S],
    ["Vila Major Felipe", "Baixa do Fogo", "Barra Marajó", "Catolezinho", S],
    ["Baixa Grande", "Luís Gomes", "Vila Major Felipe", "Angicos", S],
    ["Carro Quebrado", "Jerimum", "Ameixeira", "Angicos", "Vila Major Felipe", S, "Caiçarinha", "Vulcão"]))
M[("042", "major-sales")] = dict(
  horarios=H42 + "Embarque/desembarque na Praça Central",
  veiculos="Rota 01: ônibus RGN-1B78 e RGN-8G56; Rota 02: van/micro-ônibus RQH-5C00; Rota 03: ônibus NNW-3623; Rotas 04, 05 e 06: micro-ônibus Volare TSY-4F71; acessibilidade: Fiat Cronos TSX-4C66; recolhimento das urnas: micro-ônibus TSP-0E45",
  obs="O quadro lista só os sítios; as rotas começam em \"Sede\" porque o edital fixa a 1ª viagem às 7h \"Sede do município para a Zona Rural\"",
  rotas=R(
    [S, "Sítio Fazenda Nova", "Sítio Cavalo Morto", "Sítio Cavas", "Sítio Baixio"],
    [S, "Sítio Damasco", "Sítio Volta Redonda"],
    [S, "Sítio Canta Galo", "Sítio Oitís", "Sítio Cana Brava", "Sítio São Miguel"],
    [S, "Sítio Betânia", "Sítio Divisão", "Sítio Timbaubinha"],
    [S, "Sítio Javari", "Sítio Gessem", "Sítio Diamantino"],
    [S, "Sítio Lourenço", "Sítio Bom Jardim", "Sítio Suçuarana"]))
M[("042", "parana")] = dict(
  horarios=H42 + "Embarque/desembarque no Posto Paraná e na Escola Municipal Cel. Antônio Gonçalves (Vila Caiçara)",
  veiculos="Rota 01: ônibus QGP-4225; Rota 02: Renault Master RQG-8C80; Rotas 03 e 04: micro-ônibus VW 15.190 OJV-2167; Rota 05: Mercedes Sprinter RBM-1H85; Rota 06: ônibus VW 15.190 OWE-9645; Rota 07: ônibus RGN-8G47; acessibilidade: Fiat Toro RGM-5A47; recolhimento das urnas: ônibus QGX-8A12",
  obs=OBS42,
  rotas=R(
    ["Caiçara", "Barro Vermelho", "Antas", "Pitombeira", "Aroeira"],
    [S, "Cardoso", "Espanha", "São Francisco", "Monte Alegre", "Pitombeira", "Aroeira"],
    [S, "Unha de Gato", "Massapê", "Nova Olinda", "Caiçara"],
    [S, "Vieira", "Cardoso", "Espanha", "São Francisco", "Monte Alegre", "Boa Vista", "Carnaubinha", "Floresta", "Caiçara"],
    [S, "Caiçara", "Monte Alegre"],
    ["Caiçara", "Cardoso", "Espanha", "Monte Alegre", "Carnaubinha", "Floresta", S],
    ["Caiçara", "Martins", S]))

OBS26 = "O anexo não numera as rotas; foram numeradas na ordem do quadro (uma por veículo)"
M[("026", "serra-negra-do-norte")] = dict(
  horarios="Saída das localidades às 07h00 e 13h00 (Rotas 01 e 04), 07h00 e 12h00 (Rotas 02, 03 e 06), 06h00 e 13h00 (Rota 05)",
  veiculos="Rota 01: ônibus M. Benz RQB6F09; Rota 02: ônibus Volare V8L RGH8J06; Rota 03: ônibus VW OKB7749; Rota 04: ônibus Volare V8 OJX6137; Rota 05: ônibus VW 15.190 QGT4D49; Rota 06: ônibus VW 15.190 OWE2289",
  obs=OBS26,
  rotas=R(
    ["Jurema", "Serrote Vermelho", "Torrões", "Jatobá", "Pitombeira", "Boa Vista", "Monte Alegre"],
    ["Campos", "Lagoa da Serra 1 e 2", "Solidão 1", "Carnaubinha", "Logradouro", "Coruja", "Picos", "Palestras"],
    ["Belo Monte", "Pintado", "Boqueirão", "Morada Nova", "Pissarreira", "Aroeira", "Saquinho", "Entre Serras"],
    ["Solidão 2", "Lagoas", "Pocinhos", "Rolinha", "Barra de Carnaúba", "Jurema 1", "Arroz", "Nova Vida"],
    ["Saudade", "Diniz", "Alecrim", "Angicos", "Belo Vista", "Tungão", "Sarna", "Cachoeira", "Poços"],
    ["Cova do Defunto", "Várzea Redonda-1", "Curral Queimado", "Ramadinha", "Flutuoso", "Arapuá", "Vapor", "Alto do Rosilho"]))
M[("026", "sao-joao-do-sabugi")] = dict(
  horarios="Saída das localidades às 07h00 e 13h00 (Sacramento só 07h00; São João de Cima só 08h00)",
  veiculos="Rota 01: ônibus VW Induscar NNW2F32; Rota 02: ônibus Iveco Cityclass OVZ0965; Rota 03: ônibus M.Polo Volare (placa não informada); Rota 04: ônibus VW RQB5B22; Rota 05: ônibus VW NOH5E47; Rota 06: ônibus VW Induscar OJV1I37",
  obs=OBS26,
  rotas=R(
    ["Riacho Fora", "Poço dos Cercados", "Caeira", "Mossoró", "Quixeré"],
    ["Melado", "Jatobá", "Jerusalém", "Vaca Brava"],
    ["Sacramento"],
    ["São João de Cima"],
    ["Caiçara"],
    ["Vila da Barra", "Cachos", "Santo Antônio", "Riacho do Cipó"]))
M[("026", "ipueira")] = dict(
  horarios="Saída das localidades: Rota 01 – Boa Esperança 07h00/13h00, Carnaúbas 07h30/13h30, Jataí 08h00/14h00; Rota 02 – Boa Vista 09h30/15h30, Campo Alegre 09h00/15h00, Volta da Jurema 08h30/14h30; Rota 03 – Curral Queimado 08h00/14h00, Jardim 07h30/13h30, Bela Vista 07h00/13h00",
  veiculos="Rota 01: micro-ônibus Agrale TSY-2G51; Rota 02: Renault Master RQE6J60; Rota 03: ônibus VW RQC0D23",
  obs=OBS26 + "; paradas na ordem em que aparecem no quadro (os horários indicam a ordem inversa nas Rotas 02 e 03)",
  rotas=R(
    ["Comunidade Boa Esperança", "Sítio Carnaúbas", "Sítio Jataí"],
    ["Comunidade Boa Vista", "Comunidade Campo Alegre (Vila Balcão)", "Sítio Volta da Jurema"],
    ["Fazenda Curral Queimado", "Sítio Jardim", "Sítio Bela Vista"]))
M[("026", "jardim-de-piranhas")] = dict(
  horarios="Saída das localidades às 06h00 e 14h00",
  veiculos="Rota 01: ônibus QGC-6G58; Rota 02: micro-ônibus RGH-9A68; Rota 03: micro-ônibus NOG-3G18; Rota 04: Iveco Bus micrão sem placa; Rota 05: ônibus QGQ 9H90",
  obs=OBS26,
  rotas=R(
    ["Ferreiro", "Caldeirão", "Piedade", "Catingueira", "Caiçara", "Cruz", "Terceira Morada", "Riacho dos Couros", "Timbaubinha", "Massapê"],
    ["Sobrado", "Cerâmica", "Branco", "Panorama", "Góis I e II", "Lagoa Rachada", "Logradouro", "Alto da Paz", "Barragem de Celi", "Riacho da Palha"],
    ["Santana", "Cais", "Santa Cruz", "Fechado", "Duas Barras", "Angicos", "Juazeiro", "Firmeza", "Extrema", "Batalha", "São Francisco", "Campo da Paz", "Logradouro", "Riacho da Palha", "Sandi", "Rapa", "Juazeiro", "Grossos"],
    ["Barra de Baixo", "Catucái", "Assembleia", "Cachoeirinha", "Cajazeiras do Barão", "Sobrado de Zezinho de Lica"],
    ["Amparo", "Brás", "Retiro", "Poçinhos", "Maritacaca", "Urubu", "Diniz", "Amparo", "Vista Alegre", "Riachão", "Flores", "Sítio Jardim", "Três Riachos", "Maracujá"]))

OBS47 = "O edital não numera as rotas (numeradas na ordem do anexo); todas saem do ponto de saída na cidade, por isso começam em \"Sede\""
M[("047", "alto-do-rodrigues")] = dict(
  veiculos="Rota 01: ônibus NNJ 8I52; Rota 02: ônibus LPI 9A58; Rota 03: ônibus RGH9B88; Rota 04: Chev/Spin QXO4G09",
  obs=OBS47 + ". Saída: Escola Municipal Monsenhor Walfredo Gurgel (centro); chegada: Av. Ângelo Varela, em frente às Escolas Municipais Francisco de Oliveira Melo e Luiz Moreira",
  rotas=R([S, "Tabatinga", "Ponciana", "Estreito"], [S, "Listrada", "Barrocas"], [S, "Sítio São José"], [S, "Sítio Canafistula"]))
M[("047", "pendencias")] = dict(
  veiculos="Rota 01: micro-ônibus TSR-7D03; Rota 02: micro-ônibus RGM-7187; Rota 03: ônibus OWB-9087",
  obs=OBS47 + ". Saída: Rua Francisco Rodrigues, em frente ao Fórum; chegada: Av. Félix Rodrigues (Posto de Saúde) e Ginásio Oto Bezerra de Medeiros (Conjunto Independência)",
  rotas=R([S, "Pedrinhas", "Porto do Carão"], [S, "Boa Vista", "Amargoso"], [S, "Sítio Mulungu"]))
M[("047", "carnaubais")] = dict(
  veiculos="Rota 01: ônibus OWE 2F59; Rota 02: ônibus RGN 8G57; Rota 03: ônibus RGN 8G57; Rota 04: ônibus OWE 2F59",
  obs=OBS47 + ". Saída: Escola Estadual Profa. Adalgiza Emídia Costa (centro); chegada: Escola Alcides Wanderley, Escola Municipal Abel Alberto da Fonseca e Escola Adalgiza Emídia Costa",
  rotas=R(
    [S, "Bela Vista I e II", "Alemão", "Assent. Margarida Alves", "Jenipapeiro", "Sítio Água Branca", "Sítio Pai João", "Alto de São José", "Entroncamento", "Olho Dagua", "Assent. Rosa Luxemburgo", "Assent. Irmã Doroty", "Casinhas"],
    [S, "Canto Comprido", "Canto das Pedras", "Morada do Sol", "Umbuzeiro"],
    [S, "Ligação", "Vassouras", "Nova Descoberta", "Umbuzeiro"],
    [S, "Vila Nova", "Arenosa", "Mutamba", "Mutambinha", "Pacheco"]))

H15 = "Não informados no edital"
M[("015", "sao-jose-do-campestre")] = dict(horarios=H15, rotas=R(
  ["Picos", "Japi", "Jacu", "Sagu"], ["Favela", "Barrinha", "Barriguda"], ["Quixaba", "Pedra Lisa", "Zamba"],
  ["Volta do Rio", "Macassa", "Poço Verde"], ["Pai Joaquim", "Tanque do Meio", "São Domingos", "Assentamento Esperança"],
  ["Lagoa da Pedra", "Quarta Feira", "Poço do André"], ["Carrapateira", "Cruz de São Pedro", "Terra Nova"]))
M[("015", "serra-de-sao-bento")] = dict(horarios=H15, rotas=R(
  ["Serra do Meio", "Lagoa Salgada", "Cabaceiras"], ["Rajada", "Geraldo"], ["Umari", "Juca"],
  ["Cacimbas", "Forno Velho", "Panelas", "Magalhães"], ["Sítio Cruz", "Calabouço do Meio", "Calabouço de Baixo"], ["Mariana", "Craibeira"]))
M[("015", "monte-das-gameleiras")] = dict(horarios=H15 + "; embarque/desembarque na Praça São Sebastião e em frente à Câmara de Vereadores", rotas=R(
  ["Magalhães", "Serra do Bico", "Barbaço (Oeste)", "Macambira", "Serra Bonita (Sul)"], ["Cacimbas", "Jucá"],
  ["Pituaçu", "Jacu de Órfãos"], ["Mata Fome"], ["Cercado Grande"]))
M[("015", "lagoa-d-anta")] = dict(horarios=H15 + "; embarque/desembarque em frente à Praça Santa Terezinha e à Loja Claudino Móveis", rotas=R(
  ["Lameiro", "Baixio", "Vitor"], ["Pau Queimado", "João Gomes", "Juriti"],
  ["Lagoa Queimada", "Umbuzeiro", "Lagoa da Carnaúba"], ["Lagoa do Chico", "Serrote da Macambira"]))

M[("037", "patu")] = dict(
  veiculos="Rota 1: ônibus NNW-3083; Rota 2: ônibus RGN-8F88; Rota 3: micro-ônibus QGO 5176; Rota 4: ônibus OJX-9166; Rota 5: micro-ônibus OJZ-0296",
  rotas=R(
    ["Hortelã", "Videl", "Jatobá", "Logradouro"],
    ["Caraúba Torta", "Boa Vista", "Timbaúba", "Divisa", "Morada Nova", "Castanheiro", "Bo'água", "Torado"],
    ["Fortuna", "Escondido", "Xavier", "Lagoa de Pedra", "Tuiuiu", "Exú", "Timbaúba", "Gameleira", "Palmeira", "Patu de Fora"],
    ["João Pereira", "Picos", "Passagem Nova", "Oiticica", "Córrego Verde", "Alto da Moça", "Sítio Saco", "Sítio Saquinho", "Horizonte", "Gameleira"],
    ["Serrote dos Lima", "Posto Petro", "Paulista", "Lajes", "Fazenda Nova", "Tourão"]))
M[("037", "messias-targino")] = dict(
  veiculos="Rota 1: ônibus RQC-5B74; Rota 2: ônibus NNQ-2713; Rota 3: micro-ônibus RGH 2G50; Rota 4: ônibus RQC-5B55",
  rotas=R(
    ["Trincheira I e II", "Trincheira de Zé Marcos", "Trincheira da Serra", "Cumaru", "Canta Galo", "Bom Lugar", "Alagamar", "Tapuio", "Salgado", "Paulo Afonso", "Oiteiro", "Ipueira", "Capitão", "Pau Darco"],
    ["Logradouzinho", "Junco de Cima", "Várzea da Onça", "Caçimba do Mirante"],
    ["Vinagre", "Caeira", "Cordão de Pedra", "Monte Alegre", "Salobro", "Atenas", "Sítio Saquinho"],
    ["Pacuti", "Maturi", "Cangaira", "Cacimba de Baixo", "Quixaba"]))
M[("037", "almino-afonso")] = dict(
  veiculos="Rota 1: ônibus NNS 8732; Rota 2: ônibus OJX 6188; Rota 3: ônibus NOH-8748",
  rotas=R(
    ["Jandaira", "Serra de São Miguel", "Alívio", "Trapiá", "Maria José", "Limoeiro", "Serra 3 Cabeças", "Cajazeiras", "Coroatá", "Milagres", "Várzea da Onça", "Lajinha"],
    ["Riacho do Logradouro", "Lagoa de Pedra", "Fogueteiro", "Tapuiu", "Umburana", "Três Altos", "Exú", "Umarizeira", "Torada"],
    ["Caraúba Torta", "Várzea do Antônio", "Rodeador", "Piranhas", "Poço", "Deserto", "Carvoeiro"]))
M[("037", "rafael-godeiro")] = dict(
  veiculos="Rota 1: ônibus VW Neobus Mini QGP 4565; Rota 2: ônibus NOH 8928; Rota 3: ônibus Neobus Mini QGP 4525; Rota 4: ônibus NOB 1446",
  rotas=R(
    ["Várzea do Barro", "Caiçara", "Teixeira", "Riacho Verde", "Cachoeira", "Tanques", "Pedra D'água", "Flores", "Fidalgo"],
    ["Piranhas dos Paivas", "Piranhas dos Batistas", "Piranhas dos Regalados", "Poço", "Várzea de Cima", "Maniçoba", "Várzea da Onça", "Riacho Grande", "Várzea de Caatinga", "Deserto"],
    ["Formoso", "Tatu Gordo", "Cacimbinha", "Posto de Petro", "Timbaúba", "Limites"],
    ["Umarí", "Rodeador", "Raposa"]))

H41 = "Saída às 7h e retorno às 10h; saída às 14h e retorno às 16h30"
M[("041", "alexandria")] = dict(
  horarios=H41 + ". Embarque/desembarque no pátio da Igreja Matriz Nossa Senhora da Conceição (Centro)",
  veiculos="Rota 1: ônibus RGH 7105; Rota 2: ônibus TSY4H11; Rota 3: ônibus NOD5592; Rota 4: micro-ônibus OWF 0075; Rota 5: ônibus NOH 6577; Rota 6: ônibus QGR3454; Rota 7: ônibus OJX 9076; Rota 8: ônibus OWE 5736; Rota 9: micro-ônibus NNK6961; rota especial (eleitores com deficiência ou mobilidade reduzida, ponto de apoio na Escola Municipal Gregório de Paiva): micro-ônibus FQGR3494",
  obs="Cada rota tem o nome de uma região (ex.: \"Região da Maniçoba\"); transcritas as localidades listadas. \"Cidade\" transcrita como \"Sede\". A rota 10 (especial, para eleitores com deficiência ou mobilidade reduzida) não tem percurso e não foi incluída",
  rotas=R(
    ["Maniçoba", "Inveja", "Cacimba de Cima", "Pé da Serra", "Cazumba", "Liege"],
    ["Ilha de Baixo", "Ilha de Cima", S],
    ["Apolinário", "Tatu", "Vertente", "Cachoeira", "Logradouro", "Malhada Branca", "Serrota", "Bananeiras", "Outeiro"],
    ["Lagoa de Lajes", "Piabas", "Torto de Fora", "Torto de Dentro"],
    ["Riacho do Meio", "Trapiá", "Monteiro", "Papagaio", "Piató", "Pulgas", "Vila Jerônimo", "Loteamento São Miguel", "Alto da Boa Vista"],
    ["Riachão", "Quixaba", "Curral Velho", "Pendências", "Bairro Novo Horizonte", "Santo Amaro"],
    ["Vázea", "Lagoa Vermelha", "Jatobá", "Loteamento São Miguel", "Alto Boa Vista"],
    ["Panati"],
    ["São Bernardo"]))
M[("041", "joao-dias")] = dict(
  horarios=H41 + ". Embarque/desembarque: zona urbana na Praça Poeta Severino Ferreira; zona rural na quadra do Mini-Posto de Saúde (Vila Rosário)",
  veiculos="Rota 1: van Master RGH6D62; Rota 2: ônibus NNP 8503; Rota 3: ônibus OJV1757; Rota 4: Mobi RGK7E80; rota especial (eleitores com deficiência ou mobilidade reduzida, Escola Estadual Professor José Osias): Mobi RGK7E90",
  obs="\"Cidade\" transcrita como \"Sede\". A rota 5 (especial, para eleitores com deficiência ou mobilidade reduzida) não tem percurso e não foi incluída",
  rotas=R(
    ["Figueiredo", "Saco do Frade", "Boa Vista"],
    ["Serraria dos Oliveiras", "Serraria de Baixo", "Serraria dos Germanos", "Lagoa", "Alto dos Paulo", "Caboclo", S],
    ["Sítio Currais", "Currais de Cima", "Rosário", "Santa Hozana", S],
    ["Serra Nova", S]))
M[("041", "piloes")] = dict(
  horarios=H41 + ". Embarque/desembarque na Praça da Igreja Matriz",
  veiculos="Rota 1: ônibus VW OJW7164; Rota 2: VW Gol QGU4B19; Rota 3: micro-ônibus Volare OJX6167; rota especial (acessibilidade, Escola Estadual Francisco Antônio de Moura): Chevrolet Spin TSP9E31",
  obs="A rota 4 (especial de acessibilidade) não tem percurso e não foi incluída",
  rotas=R(
    ["Algodões", "Lagoa Vermelha", "Várzea Comprida", "Cachoeirinha", "Porcinhos", "Cascavel", "Assentamento", "Almas", "Poço da Pedra", "Pilões"],
    ["Oiticica", "Duas Passagens"],
    ["Baliza", "Sítio Glória", "Sítio Macambira", "Xique-Xique", "Capim Grande", "Sítio Volta", "Sítio Pilões", "Vila Tamarindo"]))
M[("041", "tenente-ananias")] = dict(
  horarios=H41 + ". Embarque/desembarque na Câmara Municipal e no posto de combustível ao lado do Acadêmico Mauro Abrantes",
  veiculos="Rota 1: ônibus OJV2357; Rota 2: ônibus QGR3884; Rota 3: ônibus Volare V9 NNW6512; Rota 4: Onix QGP 1611; Rota 5: Onix QGP 1631; Rota 6: ônibus OVZ 0465; Rota 7: ônibus QGP4045; Rota 8: ônibus RQJ1A96; Rota 9: Gol OJW7B17; Rota 10: Onix OJW6J20; rota especial (acessibilidade, Escola Estadual Mauro Abrantes): Chevrolet Spin QGX2D89",
  obs="O nome que abre cada rota (ex.: \"TANQUINHO:\") foi mantido como primeira parada. \"Cidade\"/\"Centro\" transcritos como \"Sede\". As rotas 4 e 5 e as rotas 6 e 7 têm o mesmo percurso (veículos diferentes). A rota 11 (especial de acessibilidade) não tem percurso e não foi incluída",
  rotas=R(
    ["Tanquinho", "Carnaubinha", "Cabeça do Boi-Quilombo", "Farias", S],
    ["Cajazeiras dos Venturas", "Macaco", "Cajazeiras dos Origens", "Cajazeiras de Sônia", "Bezerro", "Conceição", "Riacho de Cima", "Seixo", "Quilombo II", S],
    ["Barro Preto", "Barro Vermelho", "Cachoeira", "Malhada de Areia", "Várzea", "Santa Luzia", S],
    ["Jogo", "Caibro", "Poço de Açude", "Santo Amaro", "Barro Alto", S],
    ["Jogo", "Caibro", "Poço de Açude", "Santo Amaro", "Barro Alto", S],
    ["Fazenda Mata", "Vila Mata", "Paquevê", "Mata do Julião", "Garimpo", "Morais", "Boa Vista", S],
    ["Fazenda Mata", "Vila Mata", "Paquevê", "Mata do Julião", "Garimpo", "Morais", "Boa Vista", S],
    [S, "Boa Vista – Projeto Crescer"],
    [S, "Bela Vista – Projeto Crescer"],
    ["Farias", "Rua Nova", S]))

OBS43 = "No texto do DJE as paradas vêm separadas só por espaço (sem vírgula ou traço); a separação dos nomes é uma leitura do texto"
M[("043", "coronel-joao-pessoa")] = dict(
  veiculos="Rota 01: ônibus oficial não emplacado; Rota 02: micro-ônibus Iveco Daily IXC8A38 (locado); Rota 03: ônibus oficial OJT8155; Rota 04: Fiat Ducato RQI7C14 (locado)",
  obs="O anexo não numera as rotas (numeradas na ordem do quadro); \"Sedes\" transcrito como \"Sede\". Desembarque na Praça São José (Centro) ou na Escola Municipal Adília Tertulina de Freitas (Vila Caldeirão)",
  rotas=R(
    ["Sítio Santa Rita", "Sítio Pé de Serra", "Sítio Quintos", "Sítio Carrasco", "Sítio Lagoa Funda", S],
    ["Sítio Salgado", "Sítio Comum", "Sítio Grotas", "Sítio Pau Branco", S],
    ["Sítio Queimadas", "Poço de Varas I", "Sítio Poço de Varas II", "Vila Campo Limpo", S],
    ["Sítio Mata Redonda", "Sítio Serra de São José", "Sítio Poço", "Sítio Pescaria", S]))
M[("043", "doutor-severiano")] = dict(
  veiculos="Rota 01: ônibus oficial NOG 6584; Rota 02: micro-ônibus oficial MYS 0893; Rota 03: ônibus oficial OJX 5116; Rota 04: ônibus oficiais OJX 8058 e QGP 4305; Rota 05: ônibus oficial NOG 8214; Rota 06: ônibus oficial OJX 6147",
  obs=OBS43 + ". Embarque na Praça Adelaide de Abrantes (centro) e/ou nos locais de votação da zona rural",
  rotas=R(
    ["Merejo de Baixo", "Merejo de Cima", "Vila Nogueira", "Pé de Serra", S],
    ["Mendes", "Trapiá", "Vila Nogueira", "Pedra do Caboclo", S],
    ["Frade", "Bom Sucesso", "Santa Luzia", "Lagoa do Arroz", "Vila Nogueira", S],
    ["Jardim", "Chapada", "Conceição", "Junco", "Frade", "Vila Nogueira", S],
    ["Lagoa de Dentro", "Pé de Serra", "Merejo", S],
    ["Macaúba", "Catingueira", S]))
M[("043", "sao-miguel")] = dict(
  veiculos="Ônibus escolares oficiais: Rota 01 OJW 8D34; Rota 02 NOH 5108; Rota 03 MYB 2595; Rota 04 NOH 5108; Rota 05 OJZ 0746; Rota 06 QGO 4118; Rota 07 OJZ 0738; Rota 08 QGA 0071; Rota 09 NOC 3992; Rota 10 OJV 1637; Rota 11 NOA 0996; Rota 12 NOC 3992; Rota 13 QGO4128",
  obs=OBS43 + " (leitura incerta em \"Olho D'Água Dantas\" na Rota 01, \"São Paulo\"/\"Mata\" na Rota 02 e \"Lagoa Nova\"/\"Cruz\" na Rota 11). Desembarque em frente à agência do Banco do Brasil",
  rotas=R(
    ["Riacho Fundo", "Bonito", "Olho D'Água Dantas", "Cachoeirinha", S],
    ["Retiro", "Mulungu", "Calumbi", "Cedro", "Canindezinho", "São Paulo", "Mata", "Timbaúba", S],
    ["Sítio Pau Branco", "Sítio Jacó", "São Gonçalo", "Serrinha", S],
    ["Sítio São João", "Galinhas", "Calumbi", S],
    ["Porões", "Mucunã", S],
    ["Riacho Fundo", "Saco dos Bem-vindos", "Buraco D'Água", S],
    ["Serrote Verde", "Vila Cachoeira", "Estrada Velha", S],
    ["Jacó", "Pau Branco", "Serrinha", "Salgado", "Oiteiro", S],
    ["Timbaúba", "Mulungu", "Retiro", "Cedro", "Lagoinha", S],
    ["Agreste de Cima", "Agreste de Baixo", S],
    ["Lagoa Nova", "Cruz", "Estivas", S],
    ["Sítio Cidade", S],
    ["São Pedro", "Boa Vista", "Lagoa de Dentro", S]))
M[("043", "venha-ver")] = dict(
  veiculos="Rota 01: Neobus oficial (renavam 400376, em emplacamento); Rota 02: Neobus oficial RQJ1E54; Rota 03: Volare V8L oficial QGV6E35; Rota 04: Neobus 8 oficial TSP4151; Rota 05: Volare W7 oficial GHE3I70",
  obs=OBS43 + " (leitura incerta em \"Taboca I\"/\"Bezerra\"/\"Abraão\" na Rota 01 e \"Samanau\"/\"Mata Rufino\" na Rota 03). Desembarque na Praça Pedro Paulo Apostolo (zona urbana). O cabeçalho do Anexo IV traz \"PORTARIA Nº 05/2024\" (sic)",
  rotas=R(
    ["Taboca I", "Bezerra", "Abraão", "Riachão dos Jocas", "Chapada do Formoso", "Formoso dos Cristinos", "Formoso dos Justinos", "Formoso dos Robertos", S],
    ["Cabo", "Barrinha", "Riachão dos Pereiras", "Formoso dos Cristinos", "Formoso dos Justinos", "Formoso dos Robertos", S],
    ["Samanau", "Mata Rufino", S],
    ["Riachão dos Pereiras", "Barrinha", S],
    ["Bandeiras", "Salgada", S]))

M[("009", "goianinha")] = dict(
  veiculos="Rota 01: RQA7F08, NNT1861, OJT8265 e QGA9494; Rota 02: QGL8842 e LUO0838; Rota 03: MZF9I77 e RQH5H62; Rota 04: TYS9G44 e KKV2F58; Rota 05: MNI1861; Rota 06: MVJ6125, MYL4390, MNG8342, KFW9D84, KIO4550, LOC5931 e KHS6731; Rota 07: KKU8C66, JPX9G22 e MNH5F26; Rota 08: KKJ2224, KLN3711, LOE7E63 e DCT3265; Rota 09: QGR4274",
  rotas=R(
    [S, "Altos de Goianinha", "Novo Horizonte", "Coqueiral", "Carnaubais", "Jardim Botânico", "Una", "Estação", "Bosque das Palmeiras", "Litoral Sul", "Vale Verde", "Novo Horizonte", S],
    [S, "Carnaubal", "Paquetá", "Sumaré", "Aterro", "Umari", "Una", "Novo Horizonte", S],
    [S, "Gruta do Bode", "Fazenda Pituba", "Catú", "Novo Horizonte", "Una", S],
    [S, "Usina Limoal", "Campo de Necão", "Anequim", "Estação", "Novo Horizonte", S],
    [S, "Una", "Itaperubú", "Monte Santo", "Jundiá de Baixo", "Novo Horizonte", S],
    ["Anacé", "Malhadinha", "Santa Catarina", "Barro Vermelho", "Campo Limpo", "1º Rio", "Estação", "Novo Horizonte", S],
    [S, "Una", "Sapucaia", "Novo Paraíso", "Matadouro", "Novo Mucambo", "Lagoa do Poço", "Bosque", "Bom Jardim", "Guariba", "Pitombeira", "Boa Vista", "Novo Horizonte", S],
    ["Morro do Grito", "Manoel Paz", "Miranda", "Cachimbo Seco", "Carnaúba", "Barrocas", "Novo Horizonte", "Una", S],
    ["Sumaré", "Aterro"]))
M[("009", "espirito-santo")] = dict(
  veiculos="Rota 01: OWF0355; Rota 02: QGA9607 e RGI7D13; Rota 03: GWI7D16; Rota 04: LNB1J83",
  rotas=R(
    [S, "Assentamento Timbó", "Mata Verde", S],
    [S, "Carnaúbas", "Poção", "Riachão", "Cachoeira", S],
    [S, "Retiro", "Taboca", S],
    [S, "Sítio Cascavel", "Barrocas", "Miranda", "Carnaúba", S]))
M[("009", "tibau-do-sul")] = dict(
  veiculos="Rota 01: RQA-9I07, RQG-9G23 e NMM-6501; Rota 02: NZA-0B69 e KHQ-3H14; Rota 03: RGL-9E09 e MNJ8068",
  rotas=R(
    ["Umari de Baixo", "Sítio São Luiz", "Conjunto Veredas de Pipa", "Piau", "Bela Vista", "Manimbú", "Munim", "Cabeceiras", "Pernambuquinho", S, "Umari de Baixo"],
    ["Sibaúma", "Cabeceiras", "Pernambuquinho", S],
    ["Pipa", "Coqueirais", "Tabuleiro", "Fazenda Santa Rita", S]))
M[("009", "jundia")] = dict(
  fonte_extra="; Rota 03 com o veículo JHL8G38 em substituição ao OWE5496 pelo Edital nº 38/2026 da 9ª ZE, DJE/TRE-RN nº 213 (disp. 02/10/2026), idMateria 6152426",
  veiculos="Rota 01: TSZ5F54; Rota 02: RQI0I44; Rota 03: JHL8G38 (Edital nº 38/2026, em substituição ao ônibus OWE5496); Rota 04: OWE5436",
  rotas=R(
    [S, "Arisco dos Pires", "Carauba", "Lajedo Grande", S],
    [S, "Corredor de Baton", "Gravatá", "Lagoa Grande", S],
    [S, "Sítio Vertentes I", "Santa Fé", "Jundiá dos Moreiras", "Rêgo de Pedras", S],
    [S, "Sítio Vertentes II", "Oliveira", "Santa Fé", S]))

M[("012", "nova-cruz")] = dict(
  veiculos="Rota 1: ônibus RGN 8G16 e NNW 2A71; Rota 2: ônibus OJT 4653 e QGL 4215; Rota 3: ônibus OJT 4G33; Rota 4: ônibus NOH 8018 e TSW 4E66; Rota 5: ônibus OJT 4643, OJT 4623 e OJZ 0896; Rota 6: ônibus OWE 9225 e OWE 9C45; Rota 7: ônibus OJT 4G63",
  obs="Desembarque: Praça de Eventos, Praça São Sebastião, ao lado da Rodoviária e IFRN",
  rotas=R(
    ["Cachoeira do Juriti", "Juriti", "Bom Pastor", "Lagoa do Lima", "Capim Assú", "Barbaço dos Henrique", "Barbaço do Leite", "Lagoa dos Currais", "Lagoa Seca"],
    ["Serrote dos Bezerras", "Arisco", "Lagoa Limpa do Fernando", "Primeira Lagoa", "Cajazeiras", "Lagoa Seca"],
    ["Açude Novo", "Jatobá", "Xique-Xique", "Bastiões", "Lajeiro da Onça"],
    ["Lajeiro do Paiva", "Macacos", "Lagoa Limpa da Pista", "Gravatá", "Lagoa do Couro", "Barro Vermelho"],
    ["Pedras Grande", "Três Voltas", "Botafogo", "Lagoa de Serra", "Fortaleza", "Trigueiro"],
    ["Curralinho", "Riachão da Conceição", "Maranhão", "Conceição", "Assentamento"],
    ["Carnaúba", "Relâmpago", "Lagoa da Mata", "Lagoa Verde", "Catolé"]))
M[("012", "passa-e-fica")] = dict(
  veiculos="Rota 1: ônibus OJX 9336; Rota 2: ônibus OWD 6982",
  obs="Desembarque no Mercado Público",
  rotas=R(["Fernando dos Inácios", "Fernando do Meio", "Cipoal", "Fernando da Pista"], ["Sítio Barra do Geraldo"]))
M[("012", "montanhas")] = dict(
  edital="nº 09/2026",
  fonte="Portaria nº 09/2026/ZE012 da 12ª ZE, DJE/TRE-RN nº 230 (disp. 14/10/2026), idMateria 6174521, que altera para o 2º turno (25/10/2026) as rotas e veículos de Montanhas da Portaria nº 04/2026/ZE012 (DJE/TRE-RN nº 205, disp. 28/09/2026, idMateria 6141288; 1º turno com 3 rotas)",
  dje="DJE/TRE-RN nº 230, disponibilizado em 14/10/2026",
  trecho="\"DETERMINAR a alteração das rotas do município de Montanhas/RN, bem como dos veículos que trafegarão, para as relacionadas no Anexo I, para o transporte gratuito de eleitores, no dia 25/10/2026\"",
  horarios="Das 06h às 17h do dia 25/10/2026",
  veiculos="Rota 1: van Sprinter RGM 2J80; Rota 2: van Jumper RGH 3G39; Rota 3: micro-ônibus OJX 7997; Rota 4: micro-ônibus RQA 0B66; Rota 5: micro-ônibus TSP 1C27; Rota 6: van Master TSZ 5B64; Rota 7: van Sprinter RGM 3A40",
  obs="Desembarque na Praça da Matriz. Rotas do 2º turno (Portaria nº 09/2026), que substituem as 3 rotas do 1º turno",
  rotas=R(
    ["Rua da Pista", "Cidade Nova"], ["Boa Esperança", "Jurema"], ["Rua do Toco", "Capim Grosso", "Riacho Limpo"],
    ["Botafogo", "Oficina", "Curimatã"], ["Lagoa Nova", "Lagoa de Pedras", "Serrote"], ["Barbaço", "Palmeirinha", "Barbatão"],
    ["São Miguel", "Campestre", "Gravata", "Ingá"]))

M[("008", "riachuelo")] = dict(
  horarios="Saídas às 6h30 e 12h30; retornos às 11h e 17h",
  veiculos="Rota 01: Neobus RGH9F55; Rota 02: Neobus RGH9F45; Rota 03: Iveco RQI6C14; Rota 04: Iveco RQI6C24; rota 05 (reserva, recolhimento das urnas no Severiano, Gurgel e Creche): Iveco RQI6C64",
  obs="Rota 01 no texto: \"Cachoeira do Sapo (Melosa e fazenda)\". A rota 05 é reserva para recolhimento das urnas e não foi incluída",
  rotas=R(["Cachoeira do Sapo", "Melosa"], ["Patativa do Assaré", "Tijuca"], ["Furnas", "Arisco", "As 18", "Serra Azul"], ["Serra da Formiga", "Bandeira"]))
M[("008", "santa-maria")] = dict(
  horarios="Rotas 01, 03 e 04: saídas às 07h e 13h, retornos às 10h e 16h; Rota 02: saídas às 08h e 14h, retornos às 11h e 17h",
  veiculos="Rota 01: ônibus TSQ6134; Rota 02: ônibus NNZ2358; Rota 03: ônibus RQB9230; Rota 04: ônibus OJT4673",
  rotas=R(["Campos Novos"], ["Bancos", "Vila Tota Azevedo"], ["São Luiz"], ["Jurumenha", "Caiçara dos Badecos"]))
M[("008", "sao-paulo-do-potengi")] = dict(
  horarios="Saídas às 07h e 11h; retornos às 12h e 17h",
  veiculos="Rota 01: ônibus LOY7G86; Rota 02: ônibus RQL7J08; Rota 03: ônibus NOC6B11; Rota 04: ônibus TST0C85; Rota 05: ônibus MYM9J03; Rota 06: ônibus 6PT1C32; Rota 07: ônibus MYL9370; Rota 08: ônibus KHY5F53",
  rotas=R(
    ["Potengi", "Jurema", "Condessa", "Arisco dos Ernestos", "Carnaúba", "Várzea Fria", "Pedra Branca"],
    ["Lagoa Comprida", "Arisco da Condessa", "Santa Rita", "Vila Campo Grande"],
    ["Curicaca", "São Francisco"],
    ["Monsenhor Expedito", "Assentamento Pedra Branca", "Várzea Fria", "Coloral"],
    ["Cachoeirinha"], ["Barra de Santo Estevam"], ["Manjericão"], ["Cabaço"]))
M[("008", "sao-pedro")] = dict(
  horarios="Saídas às 06h e 11h; chegadas às 12h e 17h",
  veiculos="Rota 01: micro-ônibus RGI 6A97; Rota 02: ônibus OWG 3561; Rota 03: ônibus RQG 8A47; Rota 04: micro-ônibus RGI 4D56; Rota 05: micro-ônibus LCM 1C92; Rota 06: ônibus CUA 5E58; Rota 07: Kombi MZA 4222; Rota 08: Kombi MYW 9C01",
  rotas=R(
    ["Riacho da Telha", "Lagoa do Sobrado", "Barra de Campos Novos", "Lagoa do Machado"],
    ["Telha \"B\"", "Lagoa do Canto", "Lagoa Grande", "Pedra Branca"],
    ["Assentamento Bela Vista", "Boa Agua", "Riacho da Cruz"],
    ["Lagoa Redonda", "Sítio Muquém", "Sítio 29", "Cordeiros"],
    ["Furnas", "Lameiro", "Sítio Santo Antônio"],
    ["As Marias", "Lagoa de Fora", "Sítio Coqueiros"],
    ["Sítio Serrote"],
    ["Faz São Vicente", "Sítio Sombra"]))

M[("021", "tenente-laurentino-cruz")] = dict(
  veiculos="Rota 01: Polo TSP3H00; Rota 02: van RQL1E68; Rota 03: ônibus RGI6J03; Rota 04: ônibus RGN9H16; Rota 05: Polo TSP3H49; rota 06 (idosos e pessoas com deficiência): Gol RGI5E89; rotas 07 e 08 (à disposição da Justiça Eleitoral): Fiat Argo RQD5F35 e Ducato RQL9D16",
  obs="Embarque/desembarque na zona rural, no itinerário, e no perímetro urbano na Praça Padre Sinval Laurentino (em frente à Igreja de Santo Antônio). As rotas 06 a 08 (à disposição da Justiça Eleitoral, sem percurso) não foram incluídas",
  rotas=R(
    ["Baixa do Matheus", "Patrício", "Programa Assentamento São Sebastião", "Sítio Lagoa"],
    ["Programa Assentamento Nossa Senhora das Vitórias", "Muniz", "Canafístula", "Boa Vista"],
    ["Curicaca", "Cinco Canto", "Lanchinha", "José Antônio"],
    ["Umbuzeiro 1, 2 e 3"],
    ["Pé de Serra", "Patacorô", "Dizimeiro"]))
M[("021", "florania")] = dict(
  veiculos="Rota 01: ônibus escolar RQA 7F37; Rota 02: ônibus escolar OJZ8E31; Rota 03: Sprinter JXL6B20; Rota 04: Fiat Ducato OSK3D38; Rota 05: Fiat Doblò OJU1D75; Rota 06: Sprinter QGY9J51; Rota 07: ônibus escolar NOA9977; Rota 08: Sprinter MNS8237; Rota 09: van Mercedes COL1059; Rota 10: micro-ônibus QGY8A22; rotas 11 a 16 (à disposição da Justiça Eleitoral, idosos/PcD e urnas): Polo TSX6D96, Polo TST9I84, Spin QGV5H46, Master SSO2F40, Polo TSP4H39 e micro-ônibus OJZ8E31",
  obs="\"Florânia-RN\" no itinerário transcrito como \"Sede\". Embarque/desembarque na zona rural, no itinerário, e no perímetro urbano no Parque da Cidade (bairro Paz e Amor). As rotas 11 a 16 (à disposição da Justiça Eleitoral, sem percurso) não foram incluídas",
  rotas=R(
    ["Assentamento João da Cruz", "Cajueiro", "Paulo Jorge", "Paraíso", S],
    ["Canassú", "Garganta", "Passagem 1 e 2", "Comunidade Jucurí", S, "Belo Horizonte", "Boa Sorte", "Catolé", "Assentamento do Catolé", S],
    ["Fechado de Pedro de Hermínio", "Juazeiro do Padre", "Barrocas", "Barra da Pitombeira", "Pitombeira", "Feijão", S],
    [S, "Pedra Lisa", "Riacho dos Bois", "Suturno", "Tanques", "Bentos", "Alto Vermelho", S],
    [S, "Ipueira", "Poço Branco", "Sebo", "Pitombeira", "Barra da Pitombeira", S],
    [S, "Ipueira Cercada", "Carretão", "Tanquinhos", "Dizimeiro", "Pata Corô", "Macacos", "Fechado do Parque de Vaquejada", S],
    [S, "São Bento", "Paquinharé", "Bom Jesus", "Serra Vermelha", "Feijão", S],
    ["São Jerônimo", "Cachoeirinha", "Xique-xique", "Poço da Pedra", "Marias Preta", S],
    [S, "Salgadinho", "Sabão", "Divisão", "Livramento", "Assentamento do Livramento", "Umari Preto", "Fechado de Cima", "Severino Alexandre", "Caiçara"],
    ["Bela Vista", "Feijão", "Barra da Pitombeira", "Barrocas", "Poço Branco", "Ipueira Cercada", S]))
M[("021", "sao-vicente")] = dict(
  veiculos="Rota 01: ônibus KNT6E06; Rota 02: micro-ônibus RQB1F47; Rota 03: van Ducato SUJ8J15; Rota 04: ônibus NOA4A85; Rota 05: van Sprinter TFB1H86; Rota 06: Doblò QGV8D87; Rota 07: VW Gol QGS8053; rota 08 (idosos e pessoas com deficiência): VW Gol RGF2I67; rotas 09 a 11 (equipe técnica e urnas): Spin STU7J15, Spin SEZ1D57 e ônibus RGN9G76",
  obs="Embarque/desembarque na zona rural, no itinerário, e no perímetro urbano na Praça Joaquim Araújo Filho (em frente à Igreja Matriz). As rotas 08 a 11 (à disposição da Justiça Eleitoral, sem percurso) não foram incluídas",
  rotas=R(
    ["Barro Branco", "Alagoinha", "Umarizeiro", "Baixa do Sítio"],
    ["Para Velho", "Baixa do Matheus", "José Antônio", "Baixa do Sítio", "Monte Alegre"],
    ["Saco da Luíza", "Pé de Serra", "Sítio Boa Sorte"],
    ["Exú", "Mari", "Torrão", "Ipueira do Mato", "Sítio Jucurutu"],
    ["Juremal", "Quinquê", "Pau' Darco"],
    ["Carretão", "Ipueira Cercada", "Vaca Brava 2", "Cachoeirinha"],
    ["Córrego", "Quinquezinho", "Pedra Preta"]))

H11 = "Das 07h30 às 11h30 e das 12h30 às 17h00"
M[("011", "vila-flor")] = dict(
  horarios=H11 + "; embarque/desembarque na zona rural, no itinerário, e no perímetro urbano na Praça da Estação (Centro)",
  veiculos="Rota 01: Volare V8L RQL2E03; rota 02 (à disposição da Justiça Eleitoral): VW Polo Track TSX0D43",
  obs="Rota 01 no texto: \"CENTRO / VILA FLOR/ ENTRE RIOS\". A rota 02 (à disposição da Justiça Eleitoral, sem percurso) não foi incluída",
  rotas=R([S, "Entre Rios"]))
M[("011", "pedro-velho")] = dict(
  horarios=H11 + "; embarque/desembarque na zona rural, no itinerário, e no perímetro urbano na Rodoviária Pública (Centro)",
  veiculos="Rota 01: ônibus OES 8454; Rota 02: ônibus OEO 2665; Rota 03: ônibus QGB 9886; Rota 04: ônibus OES 8664; Rota 05: ônibus OES 8424; Rota 06: ônibus OES 8784; Rota 07: micro-ônibus QGH 7351; Rota 08: van Toyota TSY6E07; rotas 09 e 10 (à disposição da Justiça Eleitoral): Ducato TSS5E09 e Polo Track TSY9D54; rota 11 (idoso/cadeirante): Polo Track TSY9D57",
  obs="Cada rota vem como \"ORIGEM / CENTRO – VIA ...\"; transcrita como origem, localidades do \"via\" e \"Sede\" (centro). As rotas 09 a 11 (à disposição da Justiça Eleitoral e transporte de idoso/cadeirante, sem percurso) não foram incluídas",
  rotas=R(
    ["Carnaúba do Padre", "Carnaúba dos Limas", "Pau D'Óleo", "Timbó", S],
    ["Rua do Toco", "Sítio Reta", "Incra", "Porteiras de Cima", "Conjunto Brasil Novo", S],
    ["Recreio", "Balneário", "Conjunto Vilma de Farias", "Conjunto Patrícia Targino", S],
    ["Nova Descoberta", "Bocas", "Mucuri", "Alecrim", S],
    ["Cuité", "Cuité dos Crentes", "Nova Floresta", "Mucuri", "Alecrim", S],
    ["Porteiras de Baixo", "Três Aroeiras", "Estrada Nova", S],
    ["Casaca", "Tamatanduba", S],
    ["Balneário", S]))
M[("011", "baia-formosa")] = dict(
  horarios=H11 + "; no centro, embarque/desembarque em frente às escolas onde estarão as urnas; nos distritos, no ponto de embarque dos alunos",
  veiculos="Rota 01: ônibus RGN8G10; Rota 02: ônibus OJY4F05; Rota 03: ônibus Iveco TSZ4J54; Rota 04: micro-ônibus TSS1F25; rotas 05 e 06 (à disposição da Justiça Eleitoral): Spin TSQ6C74 e Argo TSY1A88",
  obs="As rotas 05 e 06 (à disposição da Justiça Eleitoral, sem percurso) não foram incluídas",
  rotas=R(["Sagí", "Uriuna da Igreja"], ["Pituba", "Uriuna de Belo"], ["Casqueira", "Estreito"], ["Gonzaga", "Destilaria"]))
M[("011", "canguaretama")] = dict(
  horarios=H11 + " (Rotas 02, 03 e 06 até as 15h00); embarque/desembarque na zona rural, no itinerário, e no perímetro urbano na praça em frente à Igreja Matriz (Centro)",
  veiculos="Rota 01: ônibus QGC6889; Rota 02: micro-ônibus QGC7928; Rota 03: ônibus TSP2H32; Rota 04: ônibus NOG5772; Rota 05: ônibus TSV0I65; Rota 06: ônibus TSV1C68; Rota 07: micro-ônibus NNR7352; rotas 08 e 09 (à disposição da Justiça Eleitoral): Polo TSV4E36 e Spin TSW2J84",
  obs="\"Centro\" transcrito como \"Sede\". As rotas 08 e 09 (à disposição da Justiça Eleitoral, sem percurso) não foram incluídas",
  rotas=R(
    [S, "Conjunto Pastor José Fernandes", "Meira Lima"],
    [S, "Meira Lima", "Catu do Eleoteiro", "Nem", S],
    [S, "Cercado Grande", "Catu da Estrada"],
    [S, "Jiqui Campo", "Casa da Família", "Maxixe"],
    [S, "Estação", "Vale do Amanhecer", "Bonsucesso", "Gruta do Bode", "Nossa Senhora"],
    [S, "Cercado Grande", "Barra de Cunhaú", "Catu da Estrada"],
    [S, "Outeiro", "Casaca", "Piquiri"]))

M[("022", "cruzeta")] = dict(
  horarios="Três viagens pela manhã e três à tarde, a partir das 06h00; embarque/desembarque na Praça Silvino Bezerra de Melo",
  veiculos="Rota 01: ônibus OWC-2527; Rota 02: VW Neobus QGQ-3547; Rota 03: ônibus TSY-6A42; Rota 04: micro-ônibus RGL-7B47",
  rotas=R(
    ["Rio do Meio", "Salgado", "Salgadinho", "Água Doce", "Cachoeirinha I e II", "Riacho Fechado", "Conjuntos da Zona Urbana"],
    ["Pau D'Arco", "Todos os Santos", "Cauassú", "Rio do Meio", "Mulungu", "Pau Lagoa", "Cruzeta Velha", "Riacho da Barra", "Quimporó", "Timbaúba", "Perímetro Irrigado", "Badaruco"],
    ["São Bento", "Fortuna", "Sabão", "Margarida", "Saquinho", "Olho D'Água", "Bairro Alto dos Remédios"],
    ["Caiçara da Jurema", "Anis", "Riacho dos Jardins", "Malhada Grande"]))

M[("027", "jucurutu")] = dict(
  horarios="Saídas e retornos por rota (em geral 07h00–09h00, 10h00–12h00, 13h30–14h30 e 15h30–17h00; Rota 01 08h00–15h30; Rota 02 06h30–17h00; Rota 09 08h00–12h00 e 14h00–17h00)",
  veiculos="Rota 01: micro-ônibus RQA 9A17; Rota 02: micro-ônibus OJX 9767; Rota 03: ônibus OJX 9A86; Rota 04: ônibus QGE 4913; Rota 05: ônibus NOH 8078; Rota 06: ônibus RGN 9H76; Rota 07: ônibus MZL 0561; Rota 08: ônibus OJX 9788; Rota 09: ônibus NNY 6689; Rota 10: Sprinter CXU 4771; Rota 11: Kombi NNL 1448; Rota 12: Kombi KMB 0A47; Rota 13: Doblò HJP 6J80; Rota 14: Veraneio CEO 9F23, Hilux LWM 2I17, Veraneio MMR 5G58 e S10 SAU 2E55; Rota 15: Fiat Uno MOL 1G47; Rota 16: Doblò QFP 3754; Rota 17: Pajero NML 7743; Rota 18: Ducato RGJ 9C08; Rota 19: Corsa HWE 8C37; Rota 20: Toro RGH 6J95 e Citroën RQF 3C55",
  obs="\"Jucurutu\" no fim do trajeto transcrito como \"Sede\". O Edital nº 33/2026 renumera as rotas após excluir as antigas rotas 05 e 08 (comunidades já atendidas por outras rotas; Sítio Loca passou para a Rota 04)",
  rotas=R(
    ["Pedra do Navio", "Sítio João da Bomba", "Sítio Bela Vista", "Vila do Velame", S],
    ["Espinheiro", "Saco Grande", "Soledade", S],
    ["Colônia", "Ramada", "Vila Esperança", "Riachão de Baixo", "Riachão (Azenir)", S],
    ["Sítio Loca", "São Bento", "São Braz", "Barro Branco", "Vila do Velame", S],
    ["Boi Selado", "Entre Santos", "Santa Rita", "Jangada", S],
    ["Barra de Oiticica", "Agrovila", "Acampamento", "Aroeira", "Curral Velho", S],
    ["Sítio Adequê 1 e 2", "Sítio Cacimbas", S],
    ["Sítio Lagoa", "Braz Félix", "Angicos", S],
    ["Sítio Mutamba", "Lagoa Seca", "Retiro", "Vila Esperança", S],
    ["Sítio Saco de São Vicente", "Pedra do Navio", S],
    ["Sítio Fidalgo", "Pedra Ferrada", "Barra de Oiticica", "Braz Félix", "Saco do Anil", "Lagoa", S],
    ["Livramento", "Malhada Vermelha", "Fazenda Bela Vista", S],
    ["Sítio Lagoa Seca", "Cajá", "Retiro", S],
    ["Serra do João do Vale", "Saco dos Cavalos", S],
    ["Sítio Baixio", "Aroeira", S],
    ["Saquinho do Padre", "Soledade", "Tuiuiú", "Pedra Branca", S],
    ["Sítio Pau Ferrado", "Poço da Oiticica", S],
    ["Soá", "Logradouro", S],
    ["Sítio Camilos", "Poço dos Cavalos", "Poças", "Santa Rita", S],
    ["Sítio Pangoá", S]))
M[("027", "sao-rafael")] = dict(
  horarios="Em geral saídas às 07h00, 11h30 e 15h30 e retornos às 10h30, 13h00 e 17h00; Rota 05 só 11h30–13h00 e 15h30–17h00; Rotas 09 e 10 07h30–09h30 e 12h00–15h00; Rota 12 07h00–09h00, 10h00–11h15 e 14h00–15h30",
  veiculos="Rota 01: ônibus RQL 8G24; Rota 02: ônibus OJY 4F75; Rota 03: ônibus NOH 5268; Rota 04: ônibus OJZ 1218; Rota 05: micro-ônibus NNJ 8075; Rota 06: Doblô NNM 9G05; Rota 07: Spin ORS 0A20; Rota 08: Veraneio KHI 2C57; Rota 09: barco; Rota 10: Spin RLY 3E75; Rota 11: Doblô NOF 3696; Rota 12: van TSY 4H15",
  obs="\"Centro\" no fim do trajeto transcrito como \"Sede\". A Rota 09 é feita de barco até a Prainha",
  rotas=R(
    ["Sítio Entre Santos", "Serrote da Pista", S],
    ["Sítio Serrote de Dentro", "Serra Branca I e II", "Desterro", S],
    ["Sítio Santa Clara", "Oiti", "Estreito", "Mazagão", "Canafístola", S],
    ["Caraú da Pista", "Cavalo Bravo I e II", S],
    ["Coroa Grande I e II", S],
    ["Umburanas", "Cajazeiras", S],
    ["Caraú de Dentro", S],
    ["Sítio Curral Velho", "Capim Grosso", "Lájea Formosa", "Riacho de Salinas", S],
    ["Sítio Caiçarinha", "Bugio", "Floresta", "Prainha"],
    ["Prainha", "Coroa Grande", "Coroa Grande de Dentro", S],
    ["Sítio Carnaubinha", S],
    ["Sítio Belo Monte", S]))

# ---------------- gravação ----------------
resumo = []
for (z, slug), m in M.items():
    zd = Z[z]
    arq = os.path.join(RAIZ, "zonas", f"RN-{z}", "edital", f"rotas_{slug}.json")
    if not os.path.exists(arq):
        sys.exit("não existe: " + arq)
    old = json.load(open(arq))
    E = {"municipio": old["municipio"], "zona": f"RN-{z}", "uf": "RN",
         "fonte": m.get("fonte", zd["fonte"]) + m.get("fonte_extra", ""),
         "edital": m.get("edital", zd["edital"]), "zona_nome": f"{int(z)}ª Zona Eleitoral",
         "sede_zona": zd["sede"], "juiz": zd["juiz"] or old["juiz"]}
    if zd["trat"]:
        E["tratamento"] = zd["trat"]
    E["dje"] = m.get("dje", zd["dje"])
    E["horarios"] = m.get("horarios", zd.get("horarios", "não informados"))
    E["veiculos"] = m.get("veiculos", zd.get("veiculos", "não informados"))
    E["vale_2turno"] = m.get("vale", zd["vale"])
    E["trecho_2turno"] = m.get("trecho", zd["trecho"])
    obs = "; ".join(x for x in (m.get("obs"), zd.get("obs")) if x)
    if obs:
        E["observacao"] = obs
    for k, v in m["rotas"].items():
        assert v and all(isinstance(p, str) and p.strip() for p in v), (slug, k)
    E["rotas"] = m["rotas"]
    json.dump(E, open(arq, "w"), ensure_ascii=False, indent=1)
    resumo.append((z, old["municipio"], len(m["rotas"]), E["vale_2turno"]))
for r in resumo:
    print(*r, sep=" | ")
print(len(resumo), "municípios")
