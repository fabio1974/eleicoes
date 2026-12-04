import json,glob,re,collections
B='./fontes/coleta_agentes/rodada2/BA/'
MUN=json.load(open(B+'municipios_ba.json'))
c=collections.Counter(); por=collections.defaultdict(list)
for f in sorted(glob.glob(B+'staging/*.json')):
    try: s=json.load(open(f))
    except Exception as e: print('JSON INVÁLIDO',f,e); continue
    p=[]
    if s.get('slug') not in MUN: p.append('slug?')
    if s.get('situacao') not in ('ROTAS','SEM_TRANSPORTE','SO_PISTA'): p.append('situacao?')
    if s.get('vale_2turno') not in ('SIM-expresso','NÃO','NÃO DIZ'): p.append('vale?')
    if s.get('situacao')=='ROTAS':
        r=s.get('rotas') or {}
        if not r: p.append('sem rotas')
        for k,v in r.items():
            if not isinstance(v,list) or not v or not all(isinstance(x,str) and x.strip() for x in v): p.append('rota mal formada '+k)
            if any(x.isupper() and len(x)>3 for x in v): p.append('maiúsculas '+k)
    for k in ('fonte','edital','dje','link'):
        if not s.get(k) and s.get('situacao')!='SO_PISTA': p.append('falta '+k)
    if s.get('vale_2turno')=='SIM-expresso' and not s.get('trecho_2turno'): p.append('sem trecho')
    por[s.get('slug')].append(f.split('/')[-1])
    c[(s.get('situacao'),s.get('vale_2turno'))]+=1
    if p: print(f.split('/')[-1],p)
print(c)
print('slugs com >1 arquivo:',{k:v for k,v in por.items() if len(v)>1})
print('municípios distintos:',len(por))
