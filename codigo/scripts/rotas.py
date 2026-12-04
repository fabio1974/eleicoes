import json,sys,urllib.request,time
S=sys.argv[1]; R=json.load(open(f"{S}/resultado.json"))
def c(mun,n):
    if n=="SEDE": return R[mun]["sede"]
    for l in R[mun]["locs"]:
        if l["nome"]==n: return (l["lat"],l["lon"])
    raise KeyError(n)
P={"Ubajara":{
 "A – Sertão oeste (Queimadas/Ingazeira/Japtaraca)":["Cachoeira","Japtaraca","Ingazeira","Queimadas","Ingazeira","Japtaraca","Cachoeira"],
 "B – Pé da serra leste (Sambaíba/Pé do Morro/Alquebra/Acaraúbas)":["Chapada","Alquebra","Pé do Morro","Sambaíba","Acaraúbas","Fornalhão"],
 "C – Extensão da Rota 04 (Catarina/Gavião)":["Itaperalima","Gavião","Catarina","São Félix","São Luís"]},
 "Ibiapina":{
 "A – Sertão oeste (Pavuna/Cajueirinho/Monte/Nazaré)":["Santo Antônio da Pindoba","Algodões","Cajueirinho","Pavuna","Monte","Nazaré","Santo Antônio da Pindoba"],
 "B – Sul (Alagoinha/Angelim/Cacimbas/Januário)":["Alto Lindo","Angelim","Alagoinha","Januário","Cacimbas","Sítio Jurema Norte"],
 "C – Leste (Morro da Onça/Boa Vista/Carnaubal/Jatiraíde)":["SEDE","Morro da Onça","Boa Vista","Jatiraíde","Carnaubal","Barro Vermelho","Flechado","Caiçara","SEDE"],
 "D – Norte (Boa Água/Benedito/Lavagem/São Francisco)":["SEDE","Pernambuquinho","Benedito","Boa Água","São Francisco","Lavagem","São Domingos","SEDE"]}}
out={}
for mun,rs in P.items():
    for k,seq in rs.items():
        pts=[c(mun,n) for n in seq]
        u="https://router.project-osrm.org/route/v1/driving/"+";".join(f"{p[1]},{p[0]}" for p in pts)+"?overview=false"
        d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"claude-transport-analysis"}),timeout=60))
        r=d["routes"][0]; out.setdefault(mun,{})[k]=dict(seq=seq,km=round(r["distance"]/1000,1),min=round(r["duration"]/60))
        print(mun,k,out[mun][k]["km"],"km",out[mun][k]["min"],"min"); time.sleep(1)
json.dump(out,open(f"{S}/rotas.json","w"),ensure_ascii=False,indent=1)
