import json, sys
BASE = './zonas'
U = 'https://www.tre-ma.jus.br/legislacao/compilada/portaria-zona-eleitoral/2026/'

def path(z, slug): return f'{BASE}/MA-{z}/edital/rotas_{slug}.json'
def load(p): return json.load(open(p, encoding='utf-8'))
def save(p, d):
    with open(p, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=1)

def reorder(d, extra_after):
    # insert keys keeping template order
    order = ['municipio','zona','uf','fonte','edital','edital_pendente','pendencia','zona_nome','sede_zona','juiz','tratamento','dje','vale_2turno','trecho_2turno','observacao','horarios','veiculos','rotas']
    out = {k: d[k] for k in order if k in d}
    for k in d:
        if k not in out: out[k] = d[k]
    return out

def set_juiz(d, juiz, sede, fem):
    if juiz: d['juiz'] = juiz
    if sede: d['sede_zona'] = sede
    if fem: d['tratamento'] = 'juiza'

# ---------- Regra 2 ----------
R2 = {
 '009': (['pedreiras','trizidela-do-vale'], 'A Portaria nº 8/2026 da 9ª ZE (referência do DJE-MA não informada no site do TRE-MA) declarou "prejudicada [...] a instalação da supracitada Comissão de Transporte para as Eleições 2026"; o dispositivo não cita o 2º turno (os considerandos citam "primeiro e eventual segundo turnos" só ao tratar dos prazos de indicação)', 'Dr. Bernardo Luiz de Melo Freire', None, False),
 '011': (['alto-parnaiba','tasso-fragoso'], 'A Portaria nº 5/2026 da 11ª ZE (DJE-MA nº 179 de 13.09.2026, p. 2) revogou a Portaria nº 3/2026, que instalara a Comissão de Transporte, porque a zona "não dispõe de recursos financeiros e nem de pessoal suficientes para proporcionar transporte gratuito aos eleitores domiciliados nas zonas rurais"; o dispositivo não cita o 2º turno', 'Dr. Haniel Sóstenis Rodrigues da Silva', 'Alto Parnaíba', False),
 '012': (['araioses','agua-doce-do-maranhao'], 'A Portaria nº 3/2026 da 12ª ZE (DJE-MA nº 132 de 12.08.2026, p. 170-171) determinou "Não realizar qualquer transporte e/ou fornecer alimentos por parte desta Justiça Eleitoral a eleitores da zona rural ou urbana pertencentes a 12ª Zona Eleitoral no dia do pleito"; não cita o 2º turno', 'Dra. Jerusa de Castro Duarte Mendes Fontenele Vieira', None, True),
 '014': (['cururupu'], 'A Portaria nº 7/2026 da 14ª ZE (DJE-MA nº 170 de 05.09.2026, p. 11-12) determinou "Não realizar qualquer transporte e/ou fornecer alimentos, por parte desta Justiça Eleitoral, a eleitores da zona rural ou urbana pertencentes à 14ª Zona Eleitoral no dia do pleito"; não cita o 2º turno', 'Dr. André Francisco Gomes de Oliveira', 'Cururupu', False),
 '016': (['itapecuru-mirim'], 'A Portaria nº 2/2026 da 16ª ZE (DJE-MA nº 176 de 11.09.2026, p. 8-9) declarou "prejudicada [...] a instalação da supracitada Comissão de Transporte para as Eleições 2026"; o dispositivo não cita o 2º turno (os considerandos citam "primeiro e eventual segundo turnos" só ao tratar dos prazos)', 'Dr. Celso Serafim Júnior', None, False),
 '030': (['cedral','central-do-maranhao'], 'A Portaria nº 3/2026 da 30ª ZE (DJE-MA nº 183 de 15.09.2026, p. 102-104) tornou sem efeito a Portaria nº 2/2026 (que instalara as comissões) e determinou: "Não será disponibilizado transporte de eleitores pela Justiça Eleitoral nos Municípios de Cedral e Central do Maranhão nas Eleições Gerais de 2026"; não cita o 2º turno', 'Dr. Marco Antônio Abritta Júnior', 'Guimarães', False),
 '034': (['sao-raimundo-das-mangabeiras','sambaiba'], 'A Portaria nº 6/2026 da 34ª ZE (DJE-MA nº 199 de 25.09.2026, p. 126) declarou "prejudicada a instalação da Comissão de Transporte nos municípios de São Raimundo das Mangabeiras e Sambaíba para o pleito corrente"; não cita o 2º turno', 'Dra. Talita Myreia Alves Camilo', None, True),
 '036': (['parnarama'], 'A Portaria nº 3/2026 da 36ª ZE (DJE-MA nº 162 de 1.09.2026, p. 2-3) declarou "desnecessária a instalação da Comissão Especial de Transporte no Município de Parnarama/MA, para as Eleições Gerais de 2026"; não cita o 2º turno', 'Dra. Kalina Alencar Cunha Feitosa', 'Parnarama', True),
 '042': (['chapadinha','mata-roma'], 'A Portaria nº 4/2026 da 42ª ZE (DJE-MA nº 180 de 14.09.2026, p. 6-7) declarou "prejudicada [...] a instalação da supracitada Comissão de Transporte para as Eleições 2026"; não cita o 2º turno', 'Dra. Karen Borges Costa', None, True),
 '045': (['penalva'], 'A Portaria nº 4/2026 da 45ª ZE (DJE-MA nº 161 de 01.09.2026, p. 159-160) declarou "prejudicada [...] a instalação de Comissão de Transporte no município de Penalva/MA" e vedou "qualquer tipo de transporte e/ou fornecimento de alimentos a eleitores", ressalvados os casos legais; não cita o 2º turno', 'Dra. Jylyanne Maria Ribeiro Bernardo', None, True),
 '049': (['vitorino-freire','brejo-de-areia','altamira-do-maranhao'], 'A Portaria nº 6/2026 da 49ª ZE (DJE-MA nº 170 de 05.09.2026, p. 12-13) declarou "prejudicada [...] a instalação de Comissão de Transporte nos municípios de Vitorino Freire/MA, Brejo de Areia/MA e Altamira do Maranhão/MA"; não cita o 2º turno', 'Dra. Talita de Castro Barreto', 'Vitorino Freire', True),
 '051': (['sao-bernardo','santana-do-maranhao','magalhaes-de-almeida'], 'A Portaria nº 1/2026 da 51ª ZE (DJE-MA nº 173 de 10.09.2026, p. 347-348) declarou "prejudicada [...] a instalação de Comissão de Transporte nos municípios de São Bernardo/MA, Santana do Maranhão/MA e Magalhães de Almeida/MA"; não cita o 2º turno', 'Dra. Lyanne Pompeu de Sousa Brasil', 'São Bernardo', True),
 '054': (['presidente-dutra','joselandia','sao-jose-dos-basilios'], 'A Portaria nº 2/2026 da 54ª ZE (DJE-MA nº 156 de 28.08.2026, p. 10) declarou "prejudicada [...] a instalação de Comissão de Transporte nos municípios de Presidente Dutra, Joselândia e São José dos Basílios"; não cita o 2º turno', 'Dra. Cristina Leal Meireles', None, True),
 '055': (['carutapera','luis-domingues'], 'A Portaria nº 4/2026 da 55ª ZE (DJE-MA nº 169 de 09.09.2026, p. 91-92) determinou "Não realizar qualquer transporte e/ou fornecer alimentos por parte desta Justiça Eleitoral a eleitores da zona rural ou urbana pertencentes a 55ª Zona Eleitoral no dia do pleito"; não cita o 2º turno', 'Dra. Jéssica Gomes Dias', 'Carutapera', True),
 '061': (['esperantinopolis','pocao-de-pedras','sao-raimundo-do-doca-bezerra','sao-roberto'], 'A Portaria nº 6/2026 da 61ª ZE (DJE-MA nº 161 de 01.09.2026, p. 176-177) estabeleceu "que não será instalada Comissão Especial de Transporte na circunscrição da 61ª Zona Eleitoral"; não cita o 2º turno', 'Dra. Lorena Santos Costa Plácido', None, True),
 '064': (['amapa-do-maranhao','candido-mendes','godofredo-viana'], 'A Portaria nº 1/2026 da 64ª ZE (DJE-MA nº 203 de 27.09.2026, p. 192-193) declarou "prejudicada [...] a instalação de Comissão de Transporte nos municípios de Amapá do Maranhão/MA, Cândido Mendes/MA e Godofredo Viana/MA"; não cita o 2º turno', 'Dra. Luana Cardoso Santana', 'Cândido Mendes', True),
 '065': (['davinopolis'], 'A Portaria nº 2/2026 da 65ª ZE (DJE-MA nº 161 de 01.09.2026, p. 177-178) determinou: "Fica vedada a realização de transporte e/ou o fornecimento de alimentação, por parte desta Justiça Eleitoral, a eleitores da zona rural ou urbana pertencentes à 65ª Zona Eleitoral, nos dias do pleito eleitoral"; fala em "dias do pleito", mas não cita o 2º turno', 'Dr. André Bezerra Ewerton Martins', 'Imperatriz', False),
 '067': (['bernardo-do-mearim','igarape-grande','lima-campos'], 'A Portaria nº 5/2026 da 67ª ZE (DJE-MA nº 170 de 05.09.2026, p. 31-32) declarou "prejudicada [...] a instalação de Comissão de Transporte nos municípios de Bernardo do Mearim/MA, Igarapé Grande/MA e Lima Campos/MA"; não cita o 2º turno', 'Dr. Luiz Emilio Brauna Bittencourt Junior', None, False),
 '072': (['mirador','sucupira-do-norte'], 'A Portaria nº 2/2026 da 72ª ZE (DJE-MA nº 181 de 15.09.2026, p. 304-305) declarou "prejudicada [...] a instalação da supracitada Comissão de Transporte para as Eleições 2026"; o dispositivo não cita o 2º turno (os considerandos citam "primeiro e eventual segundo turnos" só ao tratar dos prazos)', 'Dra. Mirna Cardoso Siqueira', None, True),
 '080': (['nova-olinda-do-maranhao','presidente-medici','santa-luzia-do-parua'], 'A Portaria nº 4/2026 da 80ª ZE (DJE-MA nº 193 de 22.09.2026, p. 285-286) declarou "prejudicada [...] a instalação de Comissão de Transporte nos municípios de Nova Olinda do Maranhão/MA, Presidente Médici/MA e Santa Luzia do Paruá/MA"; não cita o 2º turno', 'Dra. Giulia Pires de Brito', None, True),
 '081': (['matoes'], 'A Portaria nº 3/2026 da 81ª ZE (DJE-MA nº 173 de 10.09.2026, p. 408-409) declarou "prejudicada [...] a instalação da supracitada Comissão de Transporte para as Eleições 2026"; o dispositivo não cita o 2º turno (os considerandos citam "primeiro e eventual segundo turnos" só ao tratar dos prazos)', 'Dra. Cinthia de Sousa Facundo', None, True),
 '087': (['olho-d-agua-das-cunhas','satubinha','pio-xii'], 'A Portaria nº 3/2026 da 87ª ZE (DJE-MA nº 155 de 28.08.2026, p. 145) declarou "prejudicada [...] a instalação de Comissão de Transporte nos municípios de Olho D\'Água das Cunhãs/MA, Satubinha/MA e Pio XII/MA"; não cita o 2º turno', 'Dr. Antônio Henrique Jorge Leite', "Olho D'Água das Cunhãs", False),
 '100': (['maracacume','junco-do-maranhao','centro-novo-do-maranhao','boa-vista-do-gurupi'], 'A Portaria nº 4/2026 da 100ª ZE (DJE-MA nº 173 de 10.09.2026, p. 427-428) declarou "prejudicada [...] a instalação de Comissão de Transporte nos municípios de Maracaçumé/MA, Junco do Maranhão/MA, Centro Novo do Maranhão e Boa Vista do Gurupi/MA"; não cita o 2º turno', 'Dr. Bruno Chaves de Oliveira', 'Maracaçumé', False),
 '107': (['bacuri','serrano-do-maranhao','apicum-acu'], 'A Portaria nº 10/2026 da 107ª ZE (DJE-MA nº 173 de 10.09.2026, p. 434-435) determinou "Não realizar qualquer transporte e/ou fornecer alimentos por parte desta Justiça Eleitoral a eleitores da zona rural ou urbana pertencentes a 107ª Zona Eleitoral no dia do pleito"; não cita o 2º turno', 'Dra. Erica Moreira Costa', None, True),
 '111': (['bequimao','peri-mirim'], 'A Portaria nº 3/2026 da 111ª ZE (DJE-MA nº 163 de 02.09.2026, p. 127-128) declarou "prejudicada a instalação da Comissão de Transporte nos municípios de Bequimão/MA e Peri Mirim/MA para as Eleições de 2026"; não cita o 2º turno', 'Dra. Patrícia Bastos de Carvalho Correia', None, True),
}

# ---------- Regra 3 (linha extra na observacao) ----------
R3 = {
 '004': (['caxias'], 'A Portaria nº 9/2026 da 4ª ZE (DJE-MA nº 175 de 11.09.2026, p. 19) instituiu a Comissão Especial de Transportes de Caxias; não traz rotas'),
 '037': (['pinheiro'], 'A Portaria nº 2/2026 da 37ª ZE (DJE-MA nº 140 de 19.08.2026, p. 345-346) instalou a Comissão Especial de Transporte, a quem cabe publicar o quadro de percursos "no primeiro e segundo turno, se houver"; não traz rotas'),
 '038': (['sao-bento','palmeirandia','bacurituba'], 'A Portaria nº 8/2026 da 38ª ZE (DJE-MA nº 119 de 22.07.2026, p. 92-95) instalou a Comissão Especial de Transporte de São Bento, Palmeirândia e Bacurituba; não traz rotas'),
 '044': (['passagem-franca','buriti-bravo','lagoa-do-mato'], 'A Portaria nº 4/2026 da 44ª ZE (DJE-MA nº 155 de 28.08.2026, p. 92-93) instalou a Comissão Especial de Transportes "com atuação no primeiro turno e eventual segundo turno"; não traz rotas'),
 '047': (['sao-jose-de-ribamar'], 'A Portaria nº 9/2026 da 47ª ZE (DJE-MA nº 176 de 11.09.2026, p. 59-60) instalou a Comissão de Transporte; veículos à disposição "no dia do pleito em primeiro turno e, eventualmente, no segundo turno"; não traz rotas'),
 '048': (['dom-pedro','governador-archer'], 'A Portaria nº 5/2026 da 48ª ZE (DJE-MA nº 169 de 09.09.2026, p. 88-89) criou a Comissão Especial de Transporte de Dom Pedro e Governador Archer; não traz rotas'),
 '056': (['barreirinhas'], 'A Portaria nº 3/2026 da 56ª ZE (DJE-MA nº 210 de 01.10.2026, p. 28-29) proibiu candidatos, partidos e coligações de transportar eleitores em 04/10/2026; não trata de comissão nem de rotas'),
 '069': (['santo-antonio-dos-lopes','capinzal-do-norte'], 'A Portaria nº 2/2026 da 69ª ZE (DJE-MA nº 138 de 18.08.2026, p. 114-116) instalou a Comissão Especial de Transporte, a quem cabe publicar o quadro de percursos "no primeiro e segundo turno, se houver"; não traz rotas'),
 '071': (['acailandia'], 'A Portaria nº 7/2026 da 71ª ZE (DJE-MA nº 173 de 10.09.2026, p. 364-365) nomeou os membros da Comissão Especial de Transportes; não traz rotas'),
 '079': (['tuntum','santa-filomena-do-maranhao'], 'A Portaria nº 4/2026 da 79ª ZE (DJE-MA nº 167 de 04.09.2026, p. 90-91) instalou a Comissão Especial de Transporte para 04/10 e 25/10 ("segundo turno, se houver"); não traz rotas'),
 '101': (['governador-nunes-freire','centro-do-guilherme','maranhaozinho'], 'A Portaria nº 5/2026 da 101ª ZE (DJE-MA nº 142 de 20.08.2026, p. 192), que dispensava o transporte, foi revogada pela Portaria nº 8/2026 (DJE-MA nº 186 de 17.09.2026, p. 48-49), que manda publicar edital para a constituição da Comissão Especial de Transporte; não traz rotas'),
 '110': (['morros','presidente-juscelino','cachoeira-grande'], 'A Portaria nº 3/2026 da 110ª ZE (DJE-MA nº 151 de 26.08.2026, p. 137-138) instalou a Comissão Especial de Transporte para o dia da eleição (04/10/2026); não traz rotas'),
}
R3_75 = {
 'riachao': 'A Portaria nº 5/2026 da 75ª ZE (DJE-MA nº 169 de 09.09.2026, p. 95-96) instalou a Comissão Especial de Transporte de Riachão "para atuar no primeiro e eventual segundo turnos"; não traz rotas',
 'feira-nova-do-maranhao': 'A Portaria nº 6/2026 da 75ª ZE (DJE-MA nº 169 de 09.09.2026, p. 97-98) instalou a Comissão Especial de Transporte de Feira Nova do Maranhão "para atuar no primeiro e eventual segundo turnos"; não traz rotas',
}

done = []
for z,(slugs,obs,juiz,sede,fem) in R2.items():
    for s in slugs:
        p = path(z,s); d = load(p)
        d['edital_pendente'] = True
        d['pendencia'] = 'Aguardando confirmação para o 2º turno'
        d['observacao'] = obs
        set_juiz(d, juiz, sede, fem)
        save(p, reorder(d,None)); done.append((2,p))
# Imperatriz (arquivo na 33ª ZE; dispensa vale só para a parte da 65ª ZE)
p = path('033','imperatriz'); d = load(p)
d['edital_pendente'] = True
d['pendencia'] = 'Aguardando confirmação para o 2º turno'
d['observacao'] = ('A Portaria nº 2/2026 da 65ª ZE (DJE-MA nº 161 de 01.09.2026, p. 177-178) determinou: "Fica vedada a realização de transporte e/ou o fornecimento de alimentação, por parte desta Justiça Eleitoral, a eleitores da zona rural ou urbana pertencentes à 65ª Zona Eleitoral, nos dias do pleito eleitoral"; fala em "dias do pleito", mas não cita o 2º turno. '
                   'Imperatriz tem 2 zonas (33ª e 65ª): a portaria só cobre os eleitores da 65ª ZE; não há portaria da 33ª ZE entre as 47 coletadas no site do TRE-MA')
save(p, reorder(d,None)); done.append((2,p))

for z,(slugs,line) in R3.items():
    for s in slugs:
        p = path(z,s); d = load(p)
        d['observacao'] = d['observacao'] + '\n' + line
        save(p, d); done.append((3,p))
for s,line in R3_75.items():
    p = path('075',s); d = load(p)
    d['observacao'] = d['observacao'] + '\n' + line
    save(p, d); done.append((3,p))

# ---------- Regra 1: 21ª ZE ----------
url21 = U + 'portaria-no-2-2026-tre-ma-ze-21-de-15-de-outubro-de-2026'
for s in ['barao-de-grajau','sao-francisco-do-maranhao']:
    p = path('021',s); d = load(p)
    d.pop('edital_pendente',None); d.pop('pendencia',None)
    d['rotas'] = {}
    d['edital'] = 'Portaria nº 2/2026'
    d['fonte'] = f'Portaria nº 2/2026 TRE-MA/ZE-21, de 15/10/2026, DJE-MA nº 233 de 16.10.2026, p. 141-144 ({url21})'
    d['dje'] = 'DJE-MA nº 233 de 16.10.2026, p. 141-144'
    d['vale_2turno'] = 'SIM-expresso'
    d['trecho_2turno'] = '"DECLARAR prejudicada, para as Eleições Gerais de 2026, inclusive no 2º Turno, a instalação da Comissão Especial de Transporte de Eleitores no âmbito da 21ª Zona Eleitoral do Maranhão"'
    d['observacao'] = 'A Portaria nº 2/2026 da 21ª ZE (DJE-MA nº 233 de 16.10.2026, p. 141-144) declarou "prejudicada, para as Eleições Gerais de 2026, inclusive no 2º Turno, a instalação da Comissão Especial de Transporte de Eleitores": não haverá rotas de transporte da Justiça Eleitoral em Barão de Grajaú e São Francisco do Maranhão no 1º nem no 2º turno'
    set_juiz(d, 'Dr. David Mourão Guimarães de Morais Meneses', None, False)
    save(p, reorder(d,None)); done.append((1,p))

# ---------- Regra 4: 15ª ZE ----------
url4 = U + 'portaria-no-4-2026-tre-ma-ze-ze-15-de-25-de-setembro-de-2026'
url5 = U + 'portaria-no-5-2026-tre-ma-ze-ze-15-de-02-de-outubro-de-2026'
trecho15 = ('"Requisitar os veículos constantes no Anexo I e II desta Portaria, no período de 02/10/2026 a 04/10/2026" (Portarias nº 4 e 5/2026); '
            'a Portaria nº 3/2026 (DJE-MA nº 177 de 14.09.2026, p. 50-51) instalou a comissão para "o dia do pleito, 04 de outubro do corrente ano"')
graj = {
 'Rota 01': ['Povoado Mamui','Povoado Matusalém'],
 'Rota 02': ['Comunidade Curral Velho','Projeto Boa Vista'],
 'Rota 03': ['Taboca Seca','Grajaú'],
 'Rota 04': ['Nova Aldeia','Alto Brasil'],
 'Rota 05': ['Alto do Coco','Alto Brasil','Grajaú'],
 'Rota 06': ['Lagoa da Telha','Solta','Lagoa de Pedra','Alto Brasil'],
 'Rota 07': ['Aldeia Nova',"Ponta D'Água",'Sambaíba','Grajaú'],
 'Rota 08': ['Bela Estrela','Boa Vista','Mirante do Falcão','Grajaú'],
 'Rota 09': ['São Felix','Imburuçu','Baixão Grande','Grajaú'],
 'Rota 10': ["Olho D'Água dos Mundicos",'Ponto da Nega','Morros','Grajaú'],
 'Rota 11': ['Angico','Remanso','Grajaú'],
 'Rota 12': ['Flores','Nova Terra','Nova Conquista','Grajaú'],
 'Rota 13': ['Mata Fria','Morro Tanques','Grajaú'],
 'Rota 14': ['Aldeia Tamarino','Aldeia Ipú','Aldeia Arymy','Grajaú'],
 'Rota 15': ['Lagoa Comprida','Aldeia Romana','Pedra Grande','Terra Nossa',"Olho D'Água",'Aldeia Deus É Fiel','Aldeia Planíce','Cocal Grande','Bacurizinho'],
 'Rota 16': ['Sede','Parque Grajaú','Frei Alberto','Extrema'],
 'Rota 17': ['Sede','Vila Nova','Nova Grajaú','Aeroporto'],
 'Rota 18': ['Sede','Aldeia Morro Branco','Formigueiro','Chapadinha'],
 'Rota 19': ['Sede','Recanto dos Passáros','Vila Esperança'],
 'Rota 20': ['Sede','Vila Tucum','Vila Itama Guará'],
 'Rota 21': ['Sede','Expoagra','Bairro de Fátima','Vila São Pedro'],
}
veic_graj = ('Rota 01: ônibus KVK9135; Rota 02: ônibus OXT8230; Rota 03: ônibus PSX6191; Rota 04: ônibus HBN0F01; '
             'Rota 05: ônibus HBZ7E51 e ônibus KYU6078; Rota 06: ônibus NWU4379; Rota 07: ônibus OWI5C07; Rota 08: ônibus NKB4034; '
             'Rota 09: ônibus NKH6A74; Rota 10: ônibus NNG5143; Rota 11: ônibus NKX3J73; Rota 12: ônibus JFQ1I76; Rota 13: ônibus NNG7980; '
             'Rota 14: ônibus LPO3042; Rota 15: ônibus CUC5452; Rota 16: micro-ônibus ELW3E17; Rota 17: ônibus OYS4E57; Rota 18: ônibus NKB5C24; '
             'Rota 19: ônibus NKA1F77; Rota 20: ônibus HWJ9G46; Rota 21: ônibus KRL4A78 (placas da retificação da Portaria nº 5/2026; Rotas 02 e 15 com as placas da Portaria nº 4/2026)')
obs_graj = ('Rotas do Anexo I da Portaria nº 4/2026 da 15ª ZE (DJE-MA nº 203 de 27.09.2026, p. 112-115), com a retificação do Anexo I pela Portaria nº 5/2026 (DJE-MA nº 215 de 04.10.2026, p. 143-145). '
            'A retificação trocou a Rota 04 de "Aldeia Sabonete do Leão para Alto Brasil" para "Nova Aldeia para Alto Brasil", pôs 2 ônibus na rota Alto do Coco–Alto Brasil–Grajaú e trocou motoristas e placas; '
            'ela não relista as Rotas 02 (Curral Velho → Projeto Boa Vista) e 15 (Lagoa Comprida … Bacurizinho), que foram mantidas como na Portaria nº 4. '
            'O texto não separa as localidades: a divisão das paradas usa os nomes dos locais de votação, e "Morro Tanques" (Rota 13) e "Vila Itama Guará" (Rota 20) ficaram como no texto. A grafia segue o texto (ex.: "Passáros")')
itai = {
 'Rota 01': ['Paraiso','Lagoa de Fatima','Criolizão'],
 'Rota 02': ['Criulizinho','Ferrugem','Jabuti','Pintada','Gavião','Miundé','Criulizão'],
 'Rota 03': ['Sede','Lagoa Redonda','Calumbí'],
 'Rota 04': ['Criulizinho','Aldeia Urucu','Aldeia Juruá'],
 'Rota 05': ['Redonda','Liberalino Redonda','Calumbí','Araguacema','Italiano'],
 'Rota 06': ['Vila Monte Alegre','Galiléia','Italiano'],
 'Rota 07': ['Pau Ferrado','Madaíl','Italiano'],
}
veic_itai = ('Rota 01: ônibus Mercedes-Benz Caio Foz Super PSY-3196; Rota 02: ônibus Mercedes-Benz Caio Foz Super OXZ-5057; Rota 03: micro-ônibus VW Neobus PSY-9650; '
             'Rota 04: micro-ônibus Mercedes-Benz Neobus CYB-1044; Rota 05: micro-ônibus Marcopolo Volare 4x4 OXY-6694; Rota 06: micro-ônibus Iveco Mascarello NFX-9740; Rota 07: Mercedes 313 Sprinter NHT-4H66')
obs_itai = ('Rotas do Anexo II da Portaria nº 4/2026 da 15ª ZE (DJE-MA nº 203 de 27.09.2026, p. 112-115); a Portaria nº 5/2026 só retificou o Anexo I (Grajaú). '
            'Palavras partidas no texto foram juntadas: "JA BUTI" → Jabuti, "MIU NDÉ" → Miundé, "ARAGU ACEMA" → Araguacema; "LAGOA REDODNDA" (sic) → Lagoa Redonda. Credenciamento dos veículos na Praça de Eventos em frente à Prefeitura de Itaipava do Grajaú em 02/10/2026')
for s,rotas,veic,obs,edital,fonte in [
    ('grajau', graj, veic_graj, obs_graj, 'Portarias nº 4/2026 e 5/2026', f'Portaria nº 4/2026 TRE-MA/ZE/ZE-15, Anexo I ({url4}), retificada pela Portaria nº 5/2026 ({url5})'),
    ('itaipava-do-grajau', itai, veic_itai, obs_itai, 'Portaria nº 4/2026', f'Portaria nº 4/2026 TRE-MA/ZE/ZE-15, Anexo II ({url4})')]:
    p = path('015',s); d = load(p)
    d['edital_pendente'] = True
    d['pendencia'] = 'Rotas publicadas só para o 1º turno'
    d['edital'] = edital; d['fonte'] = fonte
    d['dje'] = 'DJE-MA nº 203 de 27.09.2026, p. 112-115' + ('; retificação no DJE-MA nº 215 de 04.10.2026, p. 143-145' if s=='grajau' else '')
    d['vale_2turno'] = 'NÃO'
    d['trecho_2turno'] = trecho15
    d['observacao'] = obs
    d['horarios'] = 'Saída às 7:00 em todas as rotas, no dia 04/10/2026'
    d['veiculos'] = veic
    d['rotas'] = rotas
    set_juiz(d, 'Dr. Alexandre Magno Nascimento de Andrade', 'Grajaú', False)
    save(p, reorder(d,None)); done.append((4,p))

from collections import Counter
print(Counter(r for r,_ in done), len(done))
