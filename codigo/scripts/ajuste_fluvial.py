"""Localidades sem estrada dentro do município: quando o único caminho por estrada até o local de votação dá a volta por
fora (distância por estrada muito maior que a reta), a localidade é marcada como de provável acesso fluvial.
Ela continua na lista de carências, com a distância em linha reta, e não recebe rota rodoviária proposta.

Uso: /usr/bin/python3 scripts/ajuste_fluvial.py <resultado.json> <cobertura.json>   (reescreve o cobertura.json)
"""
import json, math, sys

R = json.load(open(sys.argv[1]))
f = sys.argv[2]
C = json.load(open(f))


def reta(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


locais = {}
for p in R["places"]:
    if p.get("coord"):
        locais.setdefault(p["local"], tuple(p["coord"]))
n = 0
for l in C["locs"]:
    c = locais.get(l.get("local_prox"))
    if not c or l.get("fluvial"):
        continue
    d = reta((l["lat"], l["lon"]), c)
    if (l["km_local"] - d > 40 and l["km_local"] > 1.5 * d) or l["km_local"] > 150:  # volta por fora, ou longe demais por estrada
        l["fluvial"] = True
        l["km_estrada"] = l["km_local"]
        l["km_local"] = round(d, 1)
        n += 1
json.dump(C, open(f, "w"), ensure_ascii=False)
print(f"{n} localidades sem estrada no município (provável acesso fluvial)")
