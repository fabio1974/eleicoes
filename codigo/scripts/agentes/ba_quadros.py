import json
B='./zonas/'
URL='https://sitdoc.tse.jus.br/sitdoc-consulta-publica//DownloadFile?id=%s&app=dje&extensao=pdf'
def upd(path, new):
    d=json.load(open(path))
    for k in ('edital_pendente','pendencia'): d.pop(k,None)
    rotas=new.pop('rotas')
    d.update(new); d['rotas']=rotas
    json.dump(d,open(path,'w'),ensure_ascii=False,indent=1)
    print(path, len(rotas))

# Santo Estêvão — Edital 57 (versão posterior, superconjunto do Edital 56)
se={
 "Rota 01":["Boiadeira","Barra","Murim","Figura","Poço Escuro","Dique"],
 "Rota 02":["Paiaiá","Pedra Branca","Pedra Redonda","KM 50"],
 "Rota 03":["Altamira","Primavera","Rebouças","Estiva","Paulista","Várzea da Casa"],
 "Rota 04":["Lamarão","Queijo","Encruzo","Varginha"],
 "Rota 05":["Várzea Nova","Baraúnas","Teixeira","Cabeça da Vaca"],
 "Rota 06":["Areal","Pereira","Pai João","Tapera","Várzea da Casa"],
 "Rota 07":["Caboclo","Várzea Suja","Campo da Onça","Coreia","Dique"],
 "Rota 08":["Barriguda","Uruçu","Mumbira","Sítio do Aragão","Capoeira do Ribeiro"],
 "Rota 09":["Paratigi","Pedra Branca","Pedra Redonda","Barriguda","Sítio do Aragão"],
 "Rota 10":["Jurema","Juazeiro","Posto Fiscal","Mendes","Viração","Conga","Lagoinha"],
 "Rota 11":["Mamona","Trapiá","Caatinguinha","Amargoso"],
 "Rota 12":["Novo Porto Castro Alves","Magalhães","Antas","Brejo","Sede"],
 "Rota 13":["Riacho do Cipó","Salto da Ema","Mucambo","Caatinga","Sede"],
 "Rota 14":["Modelo","Campo Alegre","Boa Vista"],
 "Rota 15":["Cantinho","Tamburi","KM 51","KM 50"],
}
upd(B+'BA-143/edital/rotas_santo-estevao.json',{
 "fonte":"Quadro Geral de Percursos e Horários de Santo Estêvão, Anexo ao Edital 57/2026/143ª ZE/BA (anexo do DJE, sitdoc id 57272923-f89f-47f5-93a1-cbb7552088d3, "+URL%'57272923-f89f-47f5-93a1-cbb7552088d3'+"), via Internet Archive (captura 05/10/2026). Versão anterior: Anexo ao Edital 56/2026 (sitdoc id 0f6d5560-5c2b-4476-ac0c-d817fcbff703, captura IA 08/10/2026), substituída pelo Edital 57, que acrescenta paradas e troca o motorista da Rota 5",
 "edital":"Quadro Geral de Percursos e Horários da 143ª ZE — Anexo ao Edital 57/2026/143ª ZE/BA (retifica o Anexo ao Edital 56/2026)",
 "dje":"Anexo do DJE/TRE-BA (sitdoc 57272923-f89f-47f5-93a1-cbb7552088d3), obtido via Internet Archive; nº/data da edição não constam no anexo",
 "observacao":"Rotas transcritas do quadro geral de percursos (Edital 57/2026/143ª ZE/BA). As paradas seguem a ordem do texto; o quadro não lista a Sede como ponto de partida (só aparece ao fim das Rotas 12 e 13). Data da eleição e 2º turno não mencionados no anexo",
 "horarios":"SAÍDA 8H (horário único informado no quadro)",
 "veiculos":"Rota 1: ônibus THC-0H43; Rota 2: ônibus THC-9I49; Rota 3: ônibus THC-5G00; Rota 4: ônibus RPQ-6H79; Rota 5: ônibus RPQ-5I72; Rota 6: ônibus RPQ-3I77; Rota 7: ônibus RPQ-7I67; Rota 8: ônibus RPQ3H63; Rota 9: ônibus OKT-4120; Rota 10: ônibus RPK-3D58; Rota 11: ônibus OUJ-1994; Rota 12: micro-ônibus TGZ-9E37; Rota 13: micro-ônibus TGZ-8H76; Rota 14: micro-ônibus TMN-2B45; Rota 15: micro-ônibus SKR-3I58",
 "vale_2turno":"NÃO DIZ","trecho_2turno":"",
 "rotas":se})

ac={
 "Rota 01":["Jurema","Mangabeira","Boa Vista","Poço"],
 "Rota 02":["Moco","Sitio Novo","Cabana Velha e Nova","Oleiro"],
 "Rota 03":["Poço","BA-499","SEV-Sede"],
 "Rota 04":["Ilha","Canto Escuro","Sede"],
 "Rota 05":["Barra do Paraguaçu","Queimada","Pernambuco","Sede"],
 "Rota 06":["Santo Antonio","Tocos","Caroa","Poço"],
 "Rota 07":["Ieda Barradas","Gaviao (Ponto de Gerinho)","SEV-Sede"],
 "Rota 08":["Lagoa","Maxixe","Umbuzeiro","Sede"],
 "Rota 09-1":["Santa Barbara","Poço"],
 "Rota 09-2":["Peri","Mata","Poço"],
 "Rota 10":["Travessao","Limoeiro","Quarana","Posto Fiscal","Crumatai","KM 28","Serrinha","Santo Estevao Velho"],
}
upd(B+'BA-143/edital/rotas_antonio-cardoso.json',{
 "fonte":"Quadro Geral de Percursos e Horários de Antônio Cardoso, Anexo ao Edital 58/2026/143ª ZE/BA (anexo do DJE, sitdoc id cbd28dd3-40e2-4ec3-82e6-7382a4af8ad9, "+URL%'cbd28dd3-40e2-4ec3-82e6-7382a4af8ad9'+"), via Internet Archive (captura 06/10/2026)",
 "edital":"Quadro Geral de Percursos e Horários da 143ª ZE — Anexo ao Edital 58/2026/143ª ZE/BA",
 "dje":"Anexo do DJE/TRE-BA (sitdoc cbd28dd3-40e2-4ec3-82e6-7382a4af8ad9), obtido via Internet Archive; nº/data da edição não constam no anexo",
 "observacao":"Rotas transcritas do quadro geral de percursos (Edital 58/2026/143ª ZE/BA), paradas na ordem do texto (separadores '/', '-' e '–'). A Rota 9 tem dois percursos (09-1 e 09-2) com o mesmo veículo. 'SEV-SEDE' e 'Cabana Velha e Nova' mantidos como no original. Data da eleição e 2º turno não mencionados no anexo",
 "horarios":"SAÍDA 8H (horário único informado no quadro)",
 "veiculos":"Rota 1: ônibus TGS3B96; Rota 2: micro-ônibus SKD9D69; Rota 3: ônibus OUW5644; Rota 4: ônibus KVP8C54; Rota 5: ônibus OZN9842; Rota 6: micro-ônibus RPB0A58; Rota 7: micro-ônibus RPQ6A67; Rota 8: micro-ônibus RDF9J10; Rota 9: van Sprinter NZR2229; Rota 10: ônibus HDI1H71",
 "vale_2turno":"NÃO DIZ","trecho_2turno":"",
 "rotas":ac})

ec_raw=[
("01","ALTO DO PARAÍSO/ VILA CANAÃ/ SEDE","PKG-6263"),
("02","AMARGOSA/ SERRA VERMELHA/ CARNAÍBA/ ÁGUA DOCE/ PINHÕES/ SEDE","PKG-2375"),
("03","ASSENTAMENTO VARZINHA/ SERRA BRANCA","OKT-4207"),
("04","BARRA DO TANQUE I E II/ MUTAMBINHA/ SÍTIO DO JAIME/ SEDE","PKG-1921"),
("05","BARREIRO/ RIACHO DO SANTO ANTÔNIO/LAGOA DO PEDRO/SEDE","PKG-2518"),
("06","RIACHO D’ÁGUA/ ARATICUM/ LAGOA COMPRIDA/CONTENDAS/ ALECRIM/ SEDE","PKG-8024"),
("07","BATIPAN/ BREJINHO/ LAGOA DO GUEDES/TUCUCURU/ NOVA TRINDADE/LAJE/SEDE","PJN-2392"),
("08","CABORÉ/ VÁRZEA DO BURRO I e II/ LAGOA DO ARIBICÉ/ ARIBICÉ/ CAPOEIRA I e II/ TERRA BRANCA","PKG-0552"),
("09","MONTE ALEGRE/CAIMBÉ/ JUREMA/ BAIXA DO ENCHU/ SEDE","PKG-1025"),
("10","CAMPO GRANDE/ SERRANIA/ SERRA DA MÃE INÁCIA/SEDE","PKG-3753"),
("11","CARNAÍBA/ BARREIRA DO MEIO/ VÁRZEA DA CRUZ","PKG-3376"),
("12","CURRAL FALSO/ LAGOA D’ÁGUA/ LAGOA DO SACO/ALECRIM/SEDE","PKG-3871"),
("13","CURRALINHO/ CAXINGÓ/CURIRICI/ RASO DA LAJE/SEDE","PKG-2248"),
("14","DERBA/ CONTENDAS/SEDE","PKG-4378"),
("15","FAZ. BAIXAS/ CAL SUBLIME/ BACATELA/SEDE","PKG-1223"),
("16","GABRIELA/ CURRALINHO II/CAATINGA GRANDE/MURITI/MASSACARÁ","PKG-4344"),
("17","LAGOA DO CUPAN/ VERTENTE DO CUPAN/RUYLÂNDIA/MARIA PRETA I/MARIA PRETA II","PKG-7447"),
("18","LAGOA FECHADA/ SANTO ANTÔNIO/ MATA/ JUREMA DA MATA/ CASCALHEIRA/SEDE","OUR-6984"),
("19","MASSACARÁ/ CIPÓ/ FERRO DE ENGOMAR/ NOVA TRINDADE/ LAJE/ SEDE","PLX-9B75"),
("20","MUTAMBINHA/ JUAZEIRO/ BARRA DO TANQUE I E II/SERRA BRANCA","PKG-7945"),
("21","PAI JOÃO/ ZUMBI DE BAIXO/ MACACÔ/ FORMIGA/SEDE","RDF-3B71"),
("22-1","PAI TOMÉ/ TINGUI/ POPULARES/SEDE","PKG-9694"),
("22-2","PAI TOMÉ/ TINGUI/ POPULARES/SEDE","PKG-7228"),
("23","POÇO/ MORRINHO/ UMBUZEIRO/OITEIRO/ LAGOA DO OITEIRO/ SEDE","PKG-2243"),
("24","QUEIMADAS/ OITEIRO/ LAGOA DO OITEIRO/ SANTO ANTÔNIO/ SEDE","PKG-2878"),
("25","RIO VERMELHO/ PINHÕES/ LAGOA ANDADA/ ROÇA DE DENTRO/ GENERAL/ SEDE","PKG-8476"),
("26","RUYLANDIA/ MELANCIA/ QUIXABA/ USINA/ LAGOA DO LIMOEIRO/ SEDE","OKV-4316"),
("27","SEDE/ CEDRO/ARAÇÁS/SÍTIO DO JAIME/MUTAMBINHA II/SERRA BRANCA","NYS-1634"),
("28","SERRA BRANCA/ SERRA DO ANGICO/ SÍTIO DO JAIME/LAGOA FECHADA/LAGOA DO PEDRO/SANTO ANTÔNIO/ SEDE","PKP-7228"),
("29-1","SERRA VERMELHA DO JUNCO/ JUNCO/ CAATINGA GRANDE/ MURITI/ SOARES/ SEDE","PKG-0290"),
("29-2","SERRA VERMELHA DO JUNCO/ JUNCO/ CAATINGA GRANDE/ MURITI/ SOARES/ SEDE","PKG-0811"),
("30","SÍTIO DA GAMELEIRA/ ARAÇÁS/CEDRO/PEDREGULHO/SEDE","PKG-8209"),
("31","LAGOA DO TANQUE/ POÇÕES DE BAIXO/ POÇÕES DE CIMA/ ROÇA DE CIMA/ BRINGÉ/FORMIGA/ SEDE","PKG-4466"),
("32","JILÓ/ARARINHA/CASINHAS/SEDE","PKG-5382"),
("33","CIPÓ/BANANEIRAS/CAMPINHOS/SEDE","PKG-0571"),
("34","CAIMBÉ/MUCAMBO DE BAIXO/MUCAMBO DE CIMA/BARRA DO TANQUE DE CIMA/SERRA BRANCA","OKV-7240"),
("35","CHÃO VERMELHO/PORTEIRAS/ASSOCIAÇÃO NOVA AMÉRICA/SEDE","OKV-9023"),
("36","SOBEM/TANQUE DA NAÇÃO/CAMPO DE AVIAÇÃO/FORMIGA I/SEDE","PKG-8656"),
("37","VENEZA/ MUTAMBINHA DO FORNO/SERRA BRANCA","PKG-6793"),
]
SMALL={'de','do','da','dos','das','e'}
def tc(s):
    out=[]
    for i,w in enumerate(s.split()):
        lw=w.lower()
        if i>0 and lw in SMALL: out.append(lw)
        elif all(c in 'IVX' for c in w): out.append(w)
        else: out.append(lw[:1].upper()+lw[1:])
    return ' '.join(out).replace('D’á','D’Á')
ec={}; vs=[]
for n,p,pl in ec_raw:
    ec["Rota "+n]=[tc(x.strip()) for x in p.split('/')]
    vs.append(f"Rota {n}: {pl}")
upd(B+'BA-102/edital/rotas_euclides-da-cunha.json',{
 "fonte":"Quadro Geral de Percursos para o Transporte dos Eleitores da Zona Rural de Euclides da Cunha/BA — Anexo 1 ao Edital nº 31/2026 da 102ª ZE/BA (SEI 0014760-40.2026.6.05.8102, doc. 4067708), assinado em 08/09/2026; anexo do DJE, sitdoc id 1304e7e9-46fe-4e4f-b019-bf56926442d7 ("+URL%'1304e7e9-46fe-4e4f-b019-bf56926442d7'+"), via Internet Archive (captura 11/09/2026)",
 "edital":"nº 31/2026 (Anexo 1 — Quadro Geral de Percursos da 102ª ZE)",
 "juiz":"Dione Cerqueira Silva",
 "dje":"Anexo do DJE/TRE-BA (sitdoc 1304e7e9-46fe-4e4f-b019-bf56926442d7), obtido via Internet Archive; nº/data da edição não constam no anexo",
 "observacao":"Rotas transcritas do Anexo 1 ao Edital nº 31/2026 da 102ª ZE, paradas na ordem do texto. Rotas 22 e 29 têm dois veículos cada (22-1/22-2 e 29-1/29-2, mesmo percurso)",
 "horarios":"Dia 04/10/2026 e, se houver segundo turno, 25/10/2026, das 06 às 19 horas; embarque/desembarque nos locais de votação e, na sede, na praça Roberto Santos; intervalo de 15 min entre rotas e 1 hora reservada para o almoço do condutor",
 "veiculos":"; ".join(vs),
 "vale_2turno":"SIM-expresso",
 "trecho_2turno":"O serviço de transporte de eleitores da zona rural será oferecido pela Justiça Eleitoral, no dia 04/10/2026 e, se houver segundo turno, no dia 25/10/2026, das 06 às 19 horas",
 "rotas":ec})
