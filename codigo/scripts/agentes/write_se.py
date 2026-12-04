import csv,collections,json,os,sys
base='.'
out=base+'/fontes/editais_web/SE'
d=collections.defaultdict(set)
for r in csv.DictReader(open(base+'/fontes/tse/locais_votacao/eleitorado_local_votacao_2026_SE.csv',encoding='latin1'),delimiter=';'):
    d[int(r['NR_ZONA'])].add(r['NM_MUNICIPIO'])
over=json.load(open(sys.argv[1])) if len(sys.argv)>1 else {}
def tc(s):
    small={'de','da','do','das','dos','d'}
    w=s.lower().split(); return ' '.join(x if x in small and i>0 else x.capitalize() for i,x in enumerate(w)).replace("D'ajuda","d'Ajuda")
sede={1:'Aracaju',2:'Aracaju',27:'Aracaju',3:'Aquidabã',4:'Boquim',5:'Capela',6:'Estância',8:'Gararu',9:'Itabaiana',11:'Japaratuba',12:'Lagarto',13:'Laranjeiras',14:'Maruim',15:'Neópolis',16:'Nossa Senhora das Dores',17:'Nossa Senhora da Glória',18:'Porto da Folha',19:'Propriá',21:'São Cristóvão',22:'Simão Dias',23:'Tobias Barreto',24:'Campo do Brito',26:'Ribeirópolis',28:'Canindé de São Francisco',29:'Carira',30:'Itabaianinha',31:"Itaporanga d'Ajuda",34:'Nossa Senhora do Socorro',35:'Umbaúba'}
GERAL=["https://www.tre-se.jus.br/comunicacao/noticias/2026/Outubro/tre-se-informa-como-funcionara-o-transporte-gratuito-de-eleitoras-e-eleitores-nas-eleicoes-2026",
"https://web.archive.org/web/20261002235148/https://www.tre-se.jus.br/comunicacao/noticias/2026/Outubro/tre-se-informa-como-funcionara-o-transporte-gratuito-de-eleitoras-e-eleitores-nas-eleicoes-2026",
"https://ndmais.com.br/politica/em-sergipe-transporte-gratuito-muda-rotina-dos-eleitores-durante-a-eleicao/"]
for z in sorted(d):
    muns=sorted(tc(m) for m in d[z])
    grande = z in (1,2,21,27,34)
    obs = ("Grande Aracaju: segundo o TRE-SE (notícia de 02/10/2026), em Aracaju, Barra dos Coqueiros, N. Sra. do Socorro e São Cristóvão o transporte é feito pelos ônibus das concessionárias do transporte coletivo, com gratuidade pelo Decreto nº 8.860/2026 da Prefeitura de Aracaju. Não foi localizado edital da zona com quadro de percursos rurais nem ato expresso de dispensa."
           if grande else
           "O TRE-SE informa (notícia de 02/10/2026) que as 26 zonas do interior publicaram no DJE/TRE-SE, a partir de 16/09/2026, locais de embarque, horários e itinerários (ônibus requisitados a órgãos públicos). O edital/quadro de percursos desta zona não foi localizado em fonte acessível: tre-se.jus.br, dje.tse.jus.br, sitdoc.tse.jus.br, sintse.tse.jus.br e jusbrasil retornam 403 a partir desta rede; buscas na web e imprensa local não trouxeram o texto.")
    j={"uf":"SE","zona":z,"sede_zona":sede.get(z,muns[0]),"juiz":"","municipios":muns,
       "situacao":"NAO_ENCONTRADO","vale_2turno":"NÃO DIZ","trecho_2turno":"","ato":"","publicacao":"",
       "fontes":list(GERAL),"rotas":{},"veiculos_horarios":"","texto":"","observacao":obs}
    j.update(over.get(str(z),{}))
    json.dump(j,open(f'{out}/SE-{z:03d}.json','w'),ensure_ascii=False,indent=2)
print(len(d))
