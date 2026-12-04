import re,sys,html
t=open(sys.argv[1],errors='ignore').read()
# corta navegação: pega do primeiro h1/main
i=t.find('<main'); t2=t[i:] if i>0 else t
seen=set()
for m in re.finditer(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>',t2,re.S):
    u=m.group(1); s=html.unescape(re.sub(r'<[^>]+>','',m.group(2))).strip()
    s=re.sub(r'\s+',' ',s)
    if not s or u in seen: continue
    if any(x in u for x in ['servicos-eleitorais/','/partidos/','/jurisprudencia/','acessibilidade','ouvidoria','transparencia']): continue
    seen.add(u); print(u,'|',s[:140])
