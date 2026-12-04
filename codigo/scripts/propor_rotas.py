"""Propõe rotas automaticamente a partir da cobertura (regra: só acrescentar; nunca reduzir ou remover).

Uso: /usr/bin/python3 propor_rotas.py <resultado.json> <cobertura.json> <saida novas_rotas.json>

- Localidade a 3 km ou mais do local de votação e com a rota passando a 1–2 km -> "Parada extra na Rota X"
  (desvio a partir do ponto do percurso mais próximo, agrupando as localidades da mesma rota).
- Localidade a 3 km ou mais e sem rota (mais de 2 km) -> "Rota nova" saindo do local de votação mais próximo,
  passando pelas localidades daquela região (ordem do vizinho mais próximo) e voltando.
"""
import re, os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from rede import get_json, OSRM
import json, math, sys, time, urllib.request

RES, COB, OUT = sys.argv[1:4]
R, C = json.load(open(RES)), json.load(open(COB))
LIM_GRUPO_KM = 12  # localidades a mais de 12 km uma da outra viram rotas separadas


def hav(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def osrm(pts):
    """Trecho a trecho: se a estrada de um trecho for absurdamente maior que a linha reta (estrada que falta no mapa),
    usa a ligação direta, com tempo estimado a 40 km/h."""
    if len(pts) < 2:
        return _osrm(pts)
    linha, km, mi = [], 0.0, 0.0
    for a, b in zip(pts, pts[1:]):
        if a == b:
            continue
        la, lk, lm = _osrm([a, b])
        reta = hav(a, b)
        if lk > max(3 * reta, reta + 8):
            la, lk, lm = [[a[1], a[0]], [b[1], b[0]]], reta * 1.3, reta * 1.3 / 40 * 60
        linha += la if not linha else la[1:]
        km += lk; mi += lm
    return (linha or [[pts[0][1], pts[0][0]]]), km, mi


def _osrm(pts):
    u = OSRM + "/route/v1/driving/" + ";".join(f"{p[1]},{p[0]}" for p in pts) + "?overview=full&geometries=geojson"
    for _ in range(4):
        try:
            d = get_json(u)
            if d.get("code") == "Ok":
                r = d["routes"][0]
                return r["geometry"]["coordinates"], r["distance"] / 1000, r["duration"] / 60
        except Exception as ex:
            print("retry", ex, file=sys.stderr)
        time.sleep(3)
    raise SystemExit("osrm falhou")


def ordem(inicio, itens):
    resto, seq, atual = list(itens), [], inicio
    while resto:
        prox = min(resto, key=lambda l: hav(atual, (l["lat"], l["lon"])))
        seq.append(prox); resto.remove(prox); atual = (prox["lat"], prox["lon"])
    return seq


def agrupa(itens):
    grupos = []
    for l in sorted(itens, key=lambda x: -x["km_local"]):
        for g in grupos:
            if min(hav((l["lat"], l["lon"]), (o["lat"], o["lon"])) for o in g) <= LIM_GRUPO_KM:
                g.append(l); break
        else:
            grupos.append([l])
    return grupos


locais = {}
for p in R["places"]:
    if p["coord"]:
        locais.setdefault(p["local"], (tuple(p["coord"]), p["osm"] or "Sede"))
precisam = [l for l in C["locs"] if l["km_local"] >= 3 and l["situacao"] != "atendida"]
propostas = []

# 1) rotas novas para as localidades sem rota, por local de votação mais próximo
por_local = {}
for l in precisam:
    if l["situacao"] == "sem rota" and not l.get("fluvial"):
        por_local.setdefault(l["local_prox"], []).append(l)
for local, itens in por_local.items():
    origem, nome_origem = locais[local]
    for g in agrupa(itens):
        seq = ordem(origem, g)
        pts = [origem] + [(l["lat"], l["lon"]) for l in seq] + [origem]
        linha, km, mi = osrm(pts)
        alvo = max(g, key=lambda x: x["km_local"])["nome"]
        nomes = {l["nome"].lower() for l in seq}
        # local de votação homônimo de uma localidade da rota ("Lagoa Grande – Lagoa Grande – …"): usa o nome da escola
        partida = re.sub(r"\b(De|Da|Do|Dos|Das|E)\b", lambda m: m.group(1).lower(), local.title()) + " (local de votação)" if nome_origem.lower() in nomes else nome_origem
        propostas.append(dict(tipo="nova", rota=f"Rota nova – {alvo}", origem=local, origem_nome=partida,
                              seq=[partida] + [l["nome"] for l in seq] + [partida], localidades=[l["nome"] for l in seq],
                              km=round(km, 1), min=round(mi), linha=linha))
        time.sleep(1)

# 2) paradas extras onde a rota já passa a 1–2 km
por_rota = {}
for l in precisam:
    if l["situacao"] == "perto":
        por_rota.setdefault(l["rota_prox"], []).append(l)
for rota, itens in sorted(por_rota.items()):
    if rota not in C["rotas"]:
        continue
    linha_ed = C["rotas"][rota]["linha"]
    for g in agrupa(itens):
        p0 = min(((q[1], q[0]) for q in linha_ed), key=lambda q: hav(q, (g[0]["lat"], g[0]["lon"])))
        seq = ordem(p0, g)
        p1 = min(((q[1], q[0]) for q in linha_ed), key=lambda q: hav(q, (seq[-1]["lat"], seq[-1]["lon"])))
        linha, km, mi = osrm([p0] + [(l["lat"], l["lon"]) for l in seq] + [p1])
        propostas.append(dict(tipo="parada", rota=f"Parada extra na {rota}", rota_edital=rota, seq=[l["nome"] for l in seq],
                              localidades=[l["nome"] for l in seq], km=round(km, 1), min=round(mi), linha=linha))
        time.sleep(1)

json.dump(propostas, open(OUT, "w"), ensure_ascii=False)
for p in propostas:
    print(f"{p['rota']}: {', '.join(p['localidades'])} | +{p['km']} km, {p['min']} min")
print(len(precisam), "localidades precisam;", len(propostas), "propostas")
