import json, math, sys, time, urllib.request

S = sys.argv[1]
R = json.load(open(f"{S}/resultado.json"))
EXTRA = json.load(open(f"{S}/paradas_extra.json"))  # {"Ubajara": {"Bulhões": [lat, lon], ...}, ...}
RAIO = 1.0  # km: localidade a até 1 km do percurso conta como atendida

ROTAS = {
 "Ubajara": {
  "Rota 01": ["SEDE", "Boa Vista", "Jaburuna", "Cachoeira@W", "Bulhões", "Trizidela", "Porteiras", "Jaburu", "Jaburuna", "SEDE"],
  "Rota 02": ["SEDE", "Suminário", "Cajueiro@W", "Jaburuna", "SEDE"],
  "Rota 03": ["SEDE", "Potó", "Azedo", "Laranjeiras", "Buriti", "SEDE"],
  "Rota 04": ["SEDE", "Buriti", "Potó", "São Luís", "Itaperalima", "Taboca", "SEDE"],
  "Rota 05": ["SEDE", "Carpina", "Pitanga", "Nova Veneza", "Tucuns", "Poço de Areia", "Jatobá", "Pilões", "Nova Veneza", "SEDE"],
  "Rota 06": ["SEDE", "Paraíso", "Sabiá", "Pau Alto", "Caiçara", "Moritinga", "Salgado", "Suminário", "SEDE"],
  "Rota 07": ["Fornalhão", "Araticum", "Chapada", "Pedra Branca", "Santo Albino", "Poção", "Ipuzinho", "Araticum"]},
 "Ibiapina": {
  "Rota 01": ["SEDE", "Janeiro", "Tauá de Cima", "América", "Pituba", "SEDE"],
  # Rotas 02-10: DJE/TRE-CE nº 199 (12/09/2026), págs. 9-10, grafia do edital
  "Rota 02": ["SEDE", "Pneu", "Canto Alegre", "Taquara", "Taquaratis", "Jacobina", "Laranjeira", "Seis Paus", "Jardim", "SEDE"],
  "Rota 03": ["SEDE", "Coruja", "São José", "Paturi", "Betânia", "Tauã de Baixo", "Jurema Norte", "Alto do Major", "Paratibe de Baixo", "SEDE"],
  "Rota 04": ["SEDE", "São João", "Tauã de Cima", "Vereda", "Alto Lindo", "São Bento", "Santa Teresa", "Algodões", "Lagoinha", "SEDE"],
  "Rota 05": ["SEDE", "Jurema Sul", "Vereda", "Alto Lindo", "SEDE"],
  "Rota 06": ["SEDE", "Limão", "Escondido", "Moitinga", "Pernambuquinho", "Boágua", "SEDE"],
  "Rota 07": ["SEDE", "Araçás", "Lagoa", "Brejo", "Agudo", "Bebida", "Pejuaba", "SEDE"],
  "Rota 08": ["SEDE", "Ouro", "Cambito", "Cocal", "Santa Bárbara", "SEDE"],
  "Rota 09": ["SEDE", "Paratibe de Baixo", "Jurema Norte", "Betânia", "Pindoba", "SEDE"],
  "Rota 10": ["Caiçara", "Fechado", "Tamundé", "Barro Vermelho", "Caiçara"]},
}
FIXED = {"Cachoeira@W": (-3.8818405, -41.0146283), "Cajueiro@W": (-3.8899448, -40.9600354)}
# grafia do edital -> nome da localidade no OSM
ALIAS = {"Ibiapina": {"Tauã de Baixo": "Tauam de Baixo", "Jurema Norte": "Sítio Jurema Norte", "Vereda": "Veredas",
                      "Moitinga": "Lagoa da Moitinga", "Boágua": "Boa Água", "Araçás": "Araçá", "Bebida": "Bebidas",
                      "Pindoba": "Santo Antônio da Pindoba", "Fechado": "Flechado"}}


def coord(mun, n):
    if n == "SEDE":
        return tuple(R[mun]["sede"])
    n = ALIAS.get(mun, {}).get(n, n)
    if n in FIXED:
        return FIXED[n]
    if n in EXTRA.get(mun, {}):
        return tuple(EXTRA[mun][n])
    for l in R[mun]["locs"]:
        if l["nome"] == n:
            return (l["lat"], l["lon"])
    return None


def osrm_route(pts):
    u = ("https://router.project-osrm.org/route/v1/driving/" + ";".join(f"{p[1]},{p[0]}" for p in pts)
         + "?overview=full&geometries=geojson")
    for _ in range(3):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "claude-transport-analysis"}), timeout=60))
            if d.get("code") == "Ok":
                r = d["routes"][0]
                return r["geometry"]["coordinates"], r["distance"] / 1000
        except Exception as ex:
            print("retry", ex, file=sys.stderr)
        time.sleep(2)
    raise SystemExit("osrm failed")


def dist_to_line(p, line):
    # equirectangular projection around p, distance in km to the polyline
    k = 111.32
    cx = math.cos(math.radians(p[0]))
    px, py = 0.0, 0.0
    best = 1e9
    prev = None
    for lon, lat in line:
        q = ((lon - p[1]) * k * cx, (lat - p[0]) * k)
        if prev:
            ax, ay = prev; bx, by = q
            dx, dy = bx - ax, by - ay
            L = dx * dx + dy * dy
            t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
            best = min(best, math.hypot(ax + t * dx - px, ay + t * dy - py))
        prev = q
    return best


out = {}
for mun, rotas in ROTAS.items():
    geo, missing = {}, {}
    for nome, seq in rotas.items():
        pts, falt = [], []
        for n in seq:
            c = coord(mun, n)
            (pts.append(c) if c else falt.append(n))
        line, km = osrm_route(pts)
        geo[nome] = dict(line=line, km=round(km, 1), paradas=[n for n in seq if coord(mun, n)], faltando=sorted(set(falt)))
        print(f"{mun} {nome}: {km:.1f} km, sem coordenada: {sorted(set(falt))}")
        time.sleep(1)
    locs = []
    for l in R[mun]["locs"]:
        p = (l["lat"], l["lon"])
        ds = {nome: dist_to_line(p, g["line"]) for nome, g in geo.items()}
        rota, d = min(ds.items(), key=lambda x: x[1])
        locs.append(dict(nome=l["nome"], km_local=l["km_local"], min_local=l["min_local"], km_sede=l["km_sede"],
                         local_prox=l["local_prox"], rota_prox=rota, km_rota=round(d, 1), atendida=d <= RAIO,
                         lat=l["lat"], lon=l["lon"]))
    out[mun] = dict(rotas={k: {kk: vv for kk, vv in v.items() if kk != "line"} for k, v in geo.items()},
                    linhas={k: v["line"] for k, v in geo.items()}, locs=locs)
    print(f"\n== {mun}: localidades a >3 km do local de votação")
    for l in sorted(locs, key=lambda x: -x["km_local"]):
        if l["km_local"] >= 3:
            st = "ATENDIDA" if l["atendida"] else "sem rota"
            print(f"  {l['nome']:<18} {l['km_local']:>5} km do local | {l['km_rota']:>5} km da {l['rota_prox']} -> {st}")
json.dump(out, open(f"{S}/cobertura.json", "w"), ensure_ascii=False)
