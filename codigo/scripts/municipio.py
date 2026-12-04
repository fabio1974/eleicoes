"""Análise genérica de um município: geolocaliza locais de votação, lista localidades rurais e
calcula a distância por estrada (OSRM) de cada localidade ao local de votação mais próximo.

Uso: /usr/bin/python3 municipio.py <Nome do município> <locais.csv> <osm.json> <saida.json> [ajustes.json]

ajustes.json (opcional): {"cod_local": "Nome da localidade no OSM" | [lat, lon] | null}
para corrigir casamentos errados ou posicionar locais que não estão no mapa.
--tse=coord_locais_ce.json --cod=<código TSE>: coordenadas oficiais dos locais (dados abertos do TSE), usadas
antes de qualquer outra fonte; o casamento por nome (OSM/IBGE) e os ajustes ficam só para locais sem coordenada no TSE.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from rede import get_json, OSRM
import csv, json, math, re, sys, time, unicodedata, urllib.request

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
OPTS = dict(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("--"))
MUN, CSV_IN, OSM_IN, OUT = ARGS[:4]
AJ = json.load(open(ARGS[4])) if len(ARGS) > 4 else {}
MUN_IBGE = OPTS.get("nome-ibge", MUN)  # nome do município na base do IBGE, quando difere do TSE
IBGE = OPTS.get("ibge")  # --ibge=fontes/ibge/CE/CE_localidades_2022.gpkg (Localidades do Brasil 2022)
TSE = json.load(open(OPTS["tse"])).get(OPTS.get("cod", ""), {}) if "tse" in OPTS else {}


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"^(sitio|fazenda|distrito( de)?|localidade|comunidade|assentamento|agrovila do pa)\s+", "", s.strip())
    s = re.sub(r"\s+(i|ii|iii|iv)$", "", s)          # "Poço de Areia II" = "Poço de Areia"
    s = re.sub(r"\b(de|do|da|dos|das)\b", " ", s)    # "Pé do Morro" = "Pé de Morro"
    s = re.sub(r"j(?=[ei])", "g", s)                 # "Lajes" = "Lages"
    return re.sub(r"\s+", " ", s).strip()


osm = json.load(open(OSM_IN))["elements"]
loc = {}
for e in osm:
    t = e["tags"]
    if "place" not in t or "name" not in t:
        continue
    c = e if "lat" in e else e.get("center")  # área (way/relation) vem com "center"
    if c:
        loc.setdefault(t["name"], (c["lat"], c["lon"], t["place"]))
MALHA = OPTS.get("malha")  # --malha=fontes/ibge/malhas/<UF>/<Município>.geojson (contorno oficial do IBGE)
TOL_KM = 1.0  # folga na divisa: urnas e localidades precisam estar no município, ou a até 1 km do limite


def no_municipio(la, lo):
    return True  # sem contorno, não filtra


if MALHA and _os.path.exists(MALHA):
    # só ficam as localidades do OSM dentro do município (com 1 km de folga na divisa): a busca por nome traz
    # também homônimos de outros estados (ex.: Aurora/CE e Aurora/SC)
    aneis = []
    for f in json.load(open(MALHA))["features"]:
        g = f["geometry"]
        for poly in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
            aneis.append(poly[0])

    def dentro(la, lo):
        d = False
        for a in aneis:
            for (x1, y1), (x2, y2) in zip(a, a[1:] + a[:1]):
                if (y1 > la) != (y2 > la) and lo < x1 + (la - y1) * (x2 - x1) / (y2 - y1):
                    d = not d
        return d

    def perto_divisa(la, lo, km=1.0):
        c = math.cos(math.radians(la))
        for a in aneis:
            for (x1, y1), (x2, y2) in zip(a, a[1:]):
                ax, ay, bx, by = (x1 - lo) * c * 111.32, (y1 - la) * 111.32, (x2 - lo) * c * 111.32, (y2 - la) * 111.32
                dx, dy = bx - ax, by - ay
                L = dx * dx + dy * dy
                t = 0 if L == 0 else max(0, min(1, (-ax * dx - ay * dy) / L))
                if math.hypot(ax + t * dx, ay + t * dy) <= km:
                    return True
        return False

    def no_municipio(la, lo):
        return dentro(la, lo) or perto_divisa(la, lo, TOL_KM)

    fora = [n for n, v in loc.items() if not no_municipio(v[0], v[1])]
    for n in fora:
        del loc[n]
    if fora:
        print(f"Fora do município (descartadas): {len(fora)}", file=sys.stderr)
if IBGE:  # acrescenta localidades do IBGE que o OpenStreetMap não tem (mesmo nome normalizado = mesma localidade)
    import sqlite3
    TIPO = {"Cidade": "town", "Vila": "village", "Povoado": "village"}
    ja = {re.sub(r"\s+(i|ii|iii|iv)$", "", re.sub(r"^(sitio|fazenda)\s+", "", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower())) for n in loc}
    con = sqlite3.connect(IBGE)
    tab = con.execute("select table_name from gpkg_contents").fetchone()[0]
    for ct, nome, la, lo in con.execute(f"select CT_LOCALIDADE, NM_LOCALIDADE, LAT_LOCALIDADE, LONG_LOCALIDADE from '{tab}' where NM_MUN = ?", (MUN_IBGE,)):
        k = re.sub(r"\s+(i|ii|iii|iv)$", "", re.sub(r"^(sitio|fazenda|agrovila do pa)\s+", "", unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()))
        if k in ja or ct == "Cidade":
            continue
        ja.add(k)
        if not no_municipio(la, lo):  # ponto do IBGE fora do contorno do próprio município
            print(f"IBGE fora do município (descartada): {nome}", file=sys.stderr)
            continue
        loc[re.sub(r"\s+(I|II|III|IV)$", "", nome)] = (la, lo, TIPO.get(ct, "hamlet"))
sede =next((v[:2] for n, v in loc.items() if v[2] in ("town", "city") and norm(n) == norm(MUN)), None)
if sede is None:  # OSM às vezes marca a sede como village: usa o ponto "Cidade" do IBGE ou o lugar com o nome do município
    sede = next((v[:2] for n, v in loc.items() if norm(n) == norm(MUN)), None)
if sede is None and IBGE:
    r = con.execute(f"select LAT_LOCALIDADE, LONG_LOCALIDADE from '{tab}' where NM_MUN = ? and CT_LOCALIDADE = 'Cidade'", (MUN_IBGE,)).fetchone()
    sede = tuple(r) if r else None
if sede is None:
    sede = next(v[:2] for v in loc.values() if v[2] in ("town", "city"))
index = {}
for n, v in loc.items():
    k = norm(n)
    for key in {k, k.rstrip("s"), k + "s"}:
        index.setdefault(key, n)

def dist_km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


RURAL_HINT = re.compile(r"\b(S[IÍ]TIO|DISTRITO|ASSENTAMENTO|LOCALIDADE|COMUNIDADE|FAZENDA|ZONA RURAL|[AÁ]REA RURAL)\b", re.I)


def candidatos(r, rural):
    out = []
    for campo in (r["endereco"], r["bairro"]):
        for m in re.finditer(r"(?:S[IÍ]TIO|DISTRITO(?: DE)?|ASSENTAMENTO|LOCALIDADE|COMUNIDADE)\s+([A-ZÀ-Ü' ]+?)(?:\s*[-,/(]|$)", campo, re.I):
            out.append(m.group(1))
    # o bairro só vale como localidade rural se o endereço indica zona rural ou se é um distrito (vila)
    k = norm(r["bairro"])
    if rural or (k in index and loc[index[k]][2] == "village"):
        out.append(r["bairro"])
    if rural:  # bairro com sufixo do TRE: "PERNAMBUQUINHO-DISTRITO", "AGOSTINHO-SITIO", "ESPINHOS-LOCALIDADE"
        out.append(re.split(r"\s*[-,/(]", r["bairro"])[0])
    if rural:  # endereço rural sem prefixo ("OITICICA", "OITICICA - ÁREA RURAL")
        out.append(re.split(r"\s*[-,/(]", r["endereco"])[0])
    return [c for c in out if c and "RURAL" not in c.upper()]


places = []
for r in csv.DictReader(open(CSV_IN)):
    cod = r["cod"]
    rural = bool(RURAL_HINT.search(r["endereco"] + " " + r["bairro"]))
    nome_osm, coord = None, None
    if cod in TSE and not no_municipio(*TSE[cod]):
        print(f"Coordenada do TSE fora do município (descartada): {cod} {r['local']}", file=sys.stderr)
    if cod in TSE and no_municipio(*TSE[cod]):  # coordenada oficial do TSE; rural se o endereço indica ou se fica a mais de 3 km da sede
        coord = tuple(TSE[cod])
        # longe da sede só conta como rural se não for endereço de rua nem bairro urbano ("-SEDE", bairro de cidade grande)
        urbano = "-SEDE" in r["bairro"].upper() or bool(re.match(r"(?i)(RUA|R\.|AV\.?|AVENIDA|TRAVESSA|TV\.?|ALAMEDA|PRA[CÇ]A|CONJUNTO)\s", r["endereco"].strip()))
        kb = norm(re.split(r"\s*[-,/(]", r["bairro"])[0])
        urbano = urbano or (kb in index and loc[index[kb]][2] in ("town", "city", "suburb", "neighbourhood"))
        rural = rural or (dist_km(coord, sede) > 3 and not urbano)
        nome_osm = next((index[norm(c)] for c in candidatos(r, rural) if norm(c) in index), None) if rural else None
    elif cod in AJ:
        a = AJ[cod]
        if isinstance(a, list):
            coord, rural = tuple(a), True
        elif isinstance(a, str):
            nome_osm = a
            coord = loc[a][:2]
            rural = loc[a][2] not in ("town", "city", "suburb", "neighbourhood")
    else:
        for c in candidatos(r, rural):
            k = norm(c)
            if k in index:
                nome_osm = index[k]
                if loc[nome_osm][2] in ("town", "city", "suburb", "neighbourhood") and not rural:
                    nome_osm = None
                    break
                coord, rural = loc[nome_osm][:2], True
                break
        if coord is None and not rural:
            coord = sede  # local urbano: posto no centro da sede
    places.append(dict(cod=cod, local=r["local"], bairro=r["bairro"], endereco=r["endereco"], aptos=int(r["aptos"]),
                       secoes=int(r["secoes"]), rural=int(rural), coord=coord, osm=nome_osm))


def osrm_table(srcs, dsts):
    pts = srcs + dsts
    url = (OSRM + "/table/v1/driving/" + ";".join(f"{p[1]:.6f},{p[0]:.6f}" for p in pts)
           + "?sources=" + ";".join(str(i) for i in range(len(srcs)))
           + "&destinations=" + ";".join(str(len(srcs) + i) for i in range(len(dsts))) + "&annotations=distance,duration")
    for _ in range(4):
        try:
            d = get_json(url)
            if d.get("code") == "Ok":
                return d["distances"], d["durations"]
        except Exception as ex:
            print("osrm retry", ex, file=sys.stderr)
        time.sleep(3)
    raise SystemExit("osrm falhou")


geo = [p for p in places if p["coord"]]
uniq = list(dict.fromkeys(p["coord"] for p in geo))
d, t = osrm_table([sede], uniq)
km = {c: (round(d[0][i] / 1000, 1), round(t[0][i] / 60)) if d[0][i] is not None else (None, None) for i, c in enumerate(uniq)}
for p in geo:
    p["km_sede"], p["min_sede"] = km[p["coord"]]

locs = [(n, v) for n, v in loc.items() if v[2] not in ("town", "city", "suburb", "neighbourhood")]
D, T = [], []
for i in range(0, len(locs), 40):
    a, b = osrm_table([v[:2] for _, v in locs[i:i + 40]], uniq)
    D += a; T += b
    time.sleep(1)
Ds, _ = osrm_table([sede], [v[:2] for _, v in locs])
nome_por_coord = {}
for p in geo:
    nome_por_coord.setdefault(p["coord"], p["local"])
L = []
for i, (n, v) in enumerate(locs):
    js = [j for j in range(len(uniq)) if D[i][j] is not None]
    if not js:  # sem estrada no OSM até a localidade: não dá para medir por estrada
        print("Sem rota por estrada:", n, file=sys.stderr)
        continue
    j = min(js, key=lambda j: D[i][j])
    L.append(dict(nome=n, tipo=v[2], lat=v[0], lon=v[1], km_local=round(D[i][j] / 1000, 1), min_local=round(T[i][j] / 60),
                  local_prox=nome_por_coord[uniq[j]], km_sede=round(Ds[0][i] / 1000, 1) if Ds[0][i] else None))
L.sort(key=lambda x: -x["km_local"])
json.dump(dict(municipio=MUN, sede=sede, places=places, locs=L), open(OUT, "w"), ensure_ascii=False, indent=1)

tot = sum(p["aptos"] for p in places)
rur = [p for p in places if p["rural"]]
print(f"{MUN}: {len(places)} locais, {tot} aptos, {sum(p['secoes'] for p in places)} seções; rurais {len(rur)} locais, {sum(p['aptos'] for p in rur)} aptos")
print("Sem coordenada:", [(p["cod"], p["endereco"]) for p in places if not p["coord"]])
for p in sorted(rur, key=lambda p: -(p.get("km_sede") or -1)):
    print(f"  {p['cod']} {p['local'][:38]:<38} | {p['endereco'][:30]:<30} -> {p['osm']} | {p['aptos']} | {p.get('km_sede')} km")
print("Localidades a 3 km ou mais do local de votação:")
for l in L:
    if l["km_local"] >= 3:
        print(f"  {l['nome']:<28} {l['km_local']:>5} km  (sede {l['km_sede']} km)  -> {l['local_prox'][:35]}")
