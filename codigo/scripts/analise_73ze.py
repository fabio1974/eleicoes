import csv, json, math, sys, time, urllib.request, unicodedata

S = sys.argv[1]
osm = json.load(open(f"{S}/osm.json"))["elements"]
loc = {}  # (mun, name) -> (lat, lon, place)
for e in osm:
    t = e["tags"]
    loc.setdefault((t["mun"], t["name"]), (float(t["lat"]), float(t["lon"]), t["place"]))

SEDE = {"Ubajara": loc[("Ubajara", "Ubajara")][:2], "Ibiapina": loc[("Ibiapina", "Ibiapina")][:2]}

# polling place code -> (OSM locality name | 'SEDE' | None, rural?)
MAP = {
 "Ubajara": {
  "1023": ("SEDE", 0), "1040": ("Jaburuna", 1), "1066": ("Monte Castelo", 0), "1082": ("SEDE", 0),
  "1090": ("SEDE", 0), "1112": ("SEDE", 0), "1120": ("Araticum", 1), "1139": ("Araticum", 1),
  "1198": ("SEDE", 0), "1210": ("SEDE", 0), "1236": ("SEDE", 0), "1260": ("Monte Castelo", 0),
  "1279": ("Cachoeira@W", 1), "1287": ("Chapada", 1), "1295": (None, 1), "1309": ("Moritinga", 1),
  "1317": ("Nova Veneza", 1), "1325": (None, 0), "1333": ("Tabocas", 1), "1341": ("São Luís", 1),
  "1350": ("Pitanga", 1), "1376": (None, 1), "1384": (None, 1), "1392": ("Santa Luzia", 1),
  "1406": ("Monte Castelo", 0), "1414": ("SEDE", 0), "1422": ("Itaperalima", 1), "1449": ("Amazonas", 1),
  "1465": ("SEDE", 0), "1473": ("Pau Alto", 1), "1481": ("SEDE", 0), "1503": ("SEDE", 0),
  "1511": ("SEDE", 0), "1546": ("Nova Veneza", 1), "1554": ("Fornalhão", 1)},
 "Ibiapina": {
  "1040": ("SEDE", 0), "1074": ("SEDE", 0), "1082": ("SEDE", 0), "1104": ("SEDE", 0),
  "1112": ("Alto Lindo", 1), "1120": ("Betânia", 1), "1139": ("SEDE", 0), "1163": ("SEDE", 0),
  "1201": ("Santo Antônio da Pindoba", 1), "1210": ("Caiçara", 1), "1244": ("São José", 1),
  "1252": ("São João", 0), "1260": (None, 1), "1279": ("Araçá", 1), "1287": ("Jurema Sul", 1),
  "1295": ("Canto Alegre", 1), "1309": (None, 1), "1317": ("Pejuaba", 1), "1325": (None, 0),
  "1333": (None, 1), "1341": ("Janeiro", 1), "1350": ("PEDRINHAS", 0), "1368": ("Santa Bárbara", 1),
  "1376": (None, 1), "1384": ("Paratibe de Cima", 1), "1392": ("Veredas", 1), "1406": ("SEDE", 0),
  "1414": ("São João", 0), "1422": ("SEDE", 0), "1430": ("Sítio Jurema Norte", 1), "1449": ("Taquara", 1),
  "1457": ("Santa Teresa", 1), "1465": ("Alto Lindo", 1), "1473": ("PEDRINHAS", 0), "1481": ("SEDE", 0),
  "1490": ("SEDE", 0), "1503": ("SEDE", 0)},
}
EXTRA = {"Cachoeira@W": (-3.8818405, -41.0146283), "PEDRINHAS": (-3.92660, -40.8838), "Tabocas": (-3.81964, -40.96467), "Santa Teresa": (-3.99105, -40.98984)}

# localities named in the Edital 34/2026 routes (Ubajara) / Edital 33 (Ibiapina, only route 01 is in the file)
ROTAS = {
 "Ubajara": {
  "01": ["Boa Vista", "Jaburuna", "Cachoeira", "Bulhões", "Trizidela", "Porteiras", "Jaburu"],
  "02": ["Suminário", "Cajueiro", "Jaburuna"],
  "03": ["Potó", "Azedo", "Laranjeiras", "Buriti"],
  "04": ["Buriti", "Potó", "Torre", "São Luís", "Itaperalima", "Taboca"],
  "05": ["Carpina", "Pitanga", "Nova Veneza", "Tucuns", "Poço de Areia", "Jatobá", "Pilões"],
  "06": ["Paraíso", "Sabiá", "Pau Alto", "Caiçara", "Moritinga", "Salgado", "Suminário"],
  "07": ["Fornalhão", "Araticum", "Chapada", "Pedra Branca", "Santo Albino", "Poção", "Ipuzinho"]},
 "Ibiapina": {"01": ["Janeiro", "Tuam", "América", "Pituba"]},
}

def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()

def hav(a, b):
    R = 6371.0
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))

def osrm_table(srcs, dsts):
    pts = srcs + dsts
    coords = ";".join(f"{p[1]:.6f},{p[0]:.6f}" for p in pts)
    si = ";".join(str(i) for i in range(len(srcs)))
    di = ";".join(str(len(srcs) + i) for i in range(len(dsts)))
    url = f"https://router.project-osrm.org/table/v1/driving/{coords}?sources={si}&destinations={di}&annotations=distance,duration"
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "claude-transport-analysis"}), timeout=60) as r:
                d = json.load(r)
            if d.get("code") == "Ok":
                return d["distances"], d["durations"]
        except Exception as ex:
            print("osrm retry", ex, file=sys.stderr)
        time.sleep(2)
    raise SystemExit("osrm failed")

def osrm_chunked(srcs, dsts, n=40):
    D, T = [], []
    for i in range(0, len(srcs), n):
        d, t = osrm_table(srcs[i:i + n], dsts)
        D += d; T += t
        time.sleep(1)
    return D, T

out = {}
for mun in ("Ubajara", "Ibiapina"):
    rows = list(csv.DictReader(open(f"{S}/{'ub' if mun == 'Ubajara' else 'ib'}.csv")))
    places = []
    for r in rows:
        key, rural = MAP[mun][r["cod"]]
        if key == "SEDE":
            c = SEDE[mun]
        elif key in EXTRA:
            c = EXTRA[key]
        elif key:
            c = loc[(mun, key)][:2]
        else:
            c = None
        places.append(dict(cod=r["cod"], local=r["local"], bairro=r["bairro"], aptos=int(r["aptos"]),
                           secoes=int(r["secoes"]), rural=rural, coord=c, osm=key))
    geo = [p for p in places if p["coord"]]
    # road distance sede -> each polling place
    d, t = osrm_table([SEDE[mun]], [p["coord"] for p in geo])
    for p, dd, tt in zip(geo, d[0], t[0]):
        p["km_sede"] = round(dd / 1000, 1) if dd is not None else None
        p["min_sede"] = round(tt / 60) if tt is not None else None
    # rural localities (exclude the seat town and urban suburbs)
    locs = [(n, v) for (m, n), v in loc.items() if m == mun and v[2] not in ("town", "suburb")]
    rural_geo = [p for p in geo if p["rural"]]
    allpp = geo
    lc = [v[:2] for _, v in locs]
    D, T = osrm_chunked(lc, [p["coord"] for p in allpp])
    Ds, Ts = osrm_table([SEDE[mun]], lc)
    routes_named = {norm(x): k for k, xs in ROTAS[mun].items() for x in xs}
    L = []
    for i, (n, v) in enumerate(locs):
        best = min(((D[i][j], T[i][j], allpp[j]) for j in range(len(allpp)) if D[i][j] is not None), key=lambda x: x[0])
        line = hav(v[:2], best[2]["coord"])
        L.append(dict(nome=n, tipo=v[2], lat=v[0], lon=v[1],
                      km_local=round(best[0] / 1000, 1), min_local=round(best[1] / 60),
                      km_reta=round(line, 1), local_prox=best[2]["local"], cod_prox=best[2]["cod"],
                      km_sede=round(Ds[0][i] / 1000, 1) if Ds[0][i] else None,
                      rota=routes_named.get(norm(n))))
    L.sort(key=lambda x: -x["km_local"])
    out[mun] = dict(places=places, locs=L, sede=SEDE[mun])

json.dump(out, open(f"{S}/resultado.json", "w"), ensure_ascii=False, indent=1)
for mun, o in out.items():
    P = o["places"]
    print(f"\n==== {mun}: {len(P)} locais, {sum(p['aptos'] for p in P)} aptos, rurais {sum(p['aptos'] for p in P if p['rural'])}")
    for p in sorted(P, key=lambda p: -(p.get('km_sede') or 0)):
        print(p["cod"], p["local"][:40], "|", p["bairro"][:25], "|", p["aptos"], "| rural" if p["rural"] else "| urb", "|", p.get("km_sede"), "km", p.get("min_sede"), "min", "" if p["coord"] else "SEM COORD")
    print("-- localidades")
    for l in o["locs"]:
        print(l["nome"], "|", l["tipo"], "| prox:", l["local_prox"][:30], l["km_local"], "km", l["min_local"], "min | reta", l["km_reta"], "| sede", l["km_sede"], "| rota", l["rota"])
