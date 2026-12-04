"""Cobertura genérica: traça as rotas do edital pelas estradas (OSRM) e mede a distância de cada localidade ao percurso.

Uso: /usr/bin/python3 cobertura_municipio.py <resultado.json> <rotas.json> <saida.json> [paradas.json]

rotas.json: {"rotas": {"Rota 01": ["parada", ...], ...}} na ordem do edital ("Sede" = centro da sede;
"Bairro X" = sede). paradas.json (opcional): {"nome da parada": [lat, lon]} para paradas fora do mapa.
Paradas não localizadas ficam fora do traçado e são listadas na saída (o percurso real pode passar por elas).
Situação: atendida = percurso a até 1 km; rota passa perto = 1–2 km; sem rota = mais de 2 km.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from rede import get_json, OSRM
import difflib, json, math, os, re, sys, time, unicodedata, urllib.request

_args = [a for a in sys.argv[1:] if not a.startswith("--")]
RES, ROT, OUT = _args[:3]
EXTRA = json.load(open(_args[3])) if len(_args) > 3 else {}
R, E = json.load(open(RES)), json.load(open(ROT))


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("'", "")
    # abreviações dos quadros: "Assent. X", "Ass. X", "L. Papagaio", "Cab. Grande", "Sta. Rita", "Sto. Antônio", "S. José"
    for a, b in ((r"\bassent\.\s*", "assentamento "), (r"\bass\.\s*", "assentamento "), (r"\bfaz\.\s*", "fazenda "),
                 (r"\bpov\.\s*", "povoado "), (r"\bl\.\s*", "lagoa "), (r"\bcab\.\s*", "cabeceira "),
                 (r"\bsta\.?\s+", "santa "), (r"\bsto\.?\s+", "santo "), (r"\bs\.\s*", "sao "), (r"\bn\.?\s?s(ra)?\.\s*", "nossa senhora ")):
        s = re.sub(a, b, s)
    s = re.sub(r"^((sitio|fazenda|faz\.?|distrito( de)?|localidade|comunidade( quilombola)?|assentamento|projeto de assentamento|p\.?a\.?|agrovila( do pa)?|povoado|povado|pov\.?|vila|lugar|vilarejo|regiao( de| do| da)?|data)\s+)+", "", s.strip())
    s = re.sub(r"\s+(i|ii|iii|iv)$", "", s)
    s = re.sub(r"\b(de|do|da|dos|das)\b", " ", s)
    s = re.sub(r"j(?=[ei])", "g", s)
    return re.sub(r"\s+", " ", s).strip()


SEDE = tuple(R["sede"])
# a parada precisa estar no município (ou a até 2 km da divisa): evita homônimos de municípios vizinhos
_mal = next((a[8:] for a in sys.argv if a.startswith("--malha=")), None)
_aneis = []
if _mal and os.path.exists(_mal):
    for _f in json.load(open(_mal))["features"]:
        _g = _f["geometry"]
        for _p in ([_g["coordinates"]] if _g["type"] == "Polygon" else _g["coordinates"]):
            _aneis.append(_p[0])


def no_municipio(c, km=2.0):
    if not _aneis or c is None:
        return True
    la, lo = c
    d = False
    for a in _aneis:
        for (x1, y1), (x2, y2) in zip(a, a[1:] + a[:1]):
            if (y1 > la) != (y2 > la) and lo < x1 + (la - y1) * (x2 - x1) / (y2 - y1):
                d = not d
    if d:
        return True
    cs = math.cos(math.radians(la))
    for a in _aneis:
        for (x1, y1), (x2, y2) in zip(a, a[1:]):
            ax, ay, bx, by = (x1 - lo) * cs * 111.32, (y1 - la) * 111.32, (x2 - lo) * cs * 111.32, (y2 - la) * 111.32
            dx, dy = bx - ax, by - ay
            L = dx * dx + dy * dy
            t = 0 if L == 0 else max(0, min(1, (-ax * dx - ay * dy) / L))
            if math.hypot(ax + t * dx, ay + t * dy) <= km:
                return True
    return False



class _Coord(dict):
    def setdefault(self, k, v):
        if k not in self and no_municipio(v):
            self[k] = v
        return self.get(k)


coord = _Coord()
for l in R["locs"]:
    coord.setdefault(norm(l["nome"]), (l["lat"], l["lon"]))
for p in R["places"]:
    if p["coord"] and p["osm"]:
        coord.setdefault(norm(p["osm"]), tuple(p["coord"]))
for p in R["places"]:  # local de votação rural (coordenada do TSE) localiza a parada de mesmo nome: "SANTO IZIDIO-LOCALIDADE"
    if p["coord"] and p["rural"]:
        for campo in (p["bairro"], p["endereco"]):
            nome = re.sub(r"(?i)^(localidade|s[ií]tio|distrito)( de| da| do)?\s+", "", re.split(r"\s*[-,/(]", campo)[0])
            if nome and not re.search(r"(?i)\b(rua|avenida|rodovia|travessa|ce-?\d|s/n)\b", nome):
                coord.setdefault(norm(nome), tuple(p["coord"]))
# nome da escola do local de votação: muitos editais citam a parada pela escola ("E.M. José de Alencar")
ESCOLA = re.compile(r"^(e\.?\s?e\.?\s?f\.?|e\.?\s?m\.?\s?e\.?\s?i\.?\s?e\.?\s?f\.?|e\.?\s?m\.?\s?e\.?\s?f\.?|e\.?\s?m\.?|e\.?\s?e\.?|emeif|emeief|emef|emei|eeief|eeef|eef|eem|escola( municipal| estadual)?( de ensino (infantil e )?fundamental)?|unidade escolar|u\.?\s?e\.?|grupo escolar|creche( municipal)?)\s+")
def nome_escola(x):
    return norm(ESCOLA.sub("", norm(x)))
for p in R["places"]:
    if p["coord"]:
        coord.setdefault(nome_escola(p["local"]), tuple(p["coord"]))
# localidades do recorte do município que o municipio.py não usou (vizinhança, pontos sem tipo): só para achar paradas
_osm = os.path.join(os.path.dirname(RES), "osm.json")
if os.path.exists(_osm):
    for e in json.load(open(_osm)).get("elements", []):
        t, c = e.get("tags", {}), (e if "lat" in e else e.get("center"))
        if c and t.get("name"):
            coord.setdefault(norm(t["name"]), (c["lat"], c["lon"]))
# localidades do CNEFE 2022 (endereços do Censo): acha os sítios que não estão no IBGE nem no OSM
_cn = os.path.join(os.path.dirname(RES), "cnefe.json")
if os.path.exists(_cn):
    for n, (la, lo, q) in sorted(json.load(open(_cn)).items(), key=lambda x: -x[1][2]):  # o nome com mais endereços primeiro
        coord.setdefault(norm(n), (la, lo))
# escolas (INEP), assentamentos (INCRA), saúde (CNES) e localidades da BC250 do IBGE deste município (processar.py)
_ex = os.path.join(os.path.dirname(RES), "extras.json")
if os.path.exists(_ex):
    for n, c in json.load(open(_ex)).items():
        coord.setdefault(norm(n), tuple(c))
        coord.setdefault(nome_escola(n), tuple(c))
for n, c in EXTRA.items():
    coord[norm(n)] = tuple(c)
CHAVES = list(coord)


def onde(parada):
    # ponto de embarque na cidade ("Praça ACM", "Rua da Palha", "Novo CRAS", "Conjunto X", "Prefeitura"): aproximado pela sede
    if norm(parada) in ("sede", "centro", "cidade", "sede municipio", norm(R["municipio"])) or re.match(r"(?i)(bairro|pra[çc]a|rua|avenida|av\.|travessa|conjunto|conj\.|loteamento|cras|creas|prefeitura|mercado|rodovi[áa]ria|f[óo]rum|c[âa]mara|igreja matriz|gin[áa]sio|novo cras)\b", parada):  # o nome do município é a sede
        return SEDE
    k = norm(parada)
    if k in coord:
        return coord[k]
    k2 = re.sub(r"\s+(de cima|de baixo)$", "", k)  # "Taboca de Cima" -> "Taboca"
    if k2 in coord:
        return coord[k2]
    k3 = nome_escola(parada)
    if k3 in coord:
        return coord[k3]
    # grafia parecida ("Lagoa de Mato" = "Lagoa do Mato", "Cajazeira" = "Cajazeiras"): só nomes com 5+ letras
    if len(k) >= 5:
        m = difflib.get_close_matches(k, CHAVES, n=1, cutoff=0.88)
        if m:
            return coord[m[0]]
    if re.match(r"(?i)^(zona urbana|perimetro urbano|centro da cidade)$", k):
        return SEDE
    # parada composta: "Cebola e Alegria", "Povoado Cerâmica: Salobro", "Pilões/Salgado" -> a primeira parte que existir
    partes = [x for x in re.split(r"\s*(?::|/|;|\s+e\s+|\s+-\s+)\s*", parada) if x.strip() and x.strip() != parada.strip()]
    for x in reversed(partes) if ":" in parada else partes:
        c = onde(x)
        if c:
            return c
    return None


def _reta_km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def rota_osrm(pts):
    """Traça a rota trecho a trecho. Se o caminho pelas estradas de um trecho for absurdamente maior que a linha reta
    (estrada vicinal que falta no OpenStreetMap: o roteador dá uma volta por rodovias distantes), usa a ligação direta."""
    if len(pts) < 2:
        return _rota_osrm(pts)
    linha, km = [], 0.0
    for a, b in zip(pts, pts[1:]):
        if a == b:
            continue
        la, lk = _rota_osrm([a, b])
        reta = _reta_km(a, b)
        if lk > max(3 * reta, reta + 8):
            la, lk = [[a[1], a[0]], [b[1], b[0]]], reta * 1.3
        linha += la if not linha else la[1:]
        km += lk
    return (linha or [[pts[0][1], pts[0][0]]]), km


def _rota_osrm(pts):
    u = (OSRM + "/route/v1/driving/" + ";".join(f"{p[1]},{p[0]}" for p in pts)
         + "?overview=full&geometries=geojson")
    for _ in range(4):
        try:
            d = get_json(u)
            if d.get("code") == "Ok":
                r = d["routes"][0]
                return r["geometry"]["coordinates"], r["distance"] / 1000
            print("osrm:", d.get("code"), d.get("message"), file=sys.stderr)
        except Exception as ex:
            print("retry", ex, file=sys.stderr)
        time.sleep(3)
    raise SystemExit("osrm falhou")


def dist_linha(p, linha):
    k, cx, best, prev = 111.32, math.cos(math.radians(p[0])), 1e9, None
    for lon, lat in linha:
        q = ((lon - p[1]) * k * cx, (lat - p[0]) * k)
        if prev:
            (ax, ay), (bx, by) = prev, q
            dx, dy = bx - ax, by - ay
            L = dx * dx + dy * dy
            t = 0 if L == 0 else max(0, min(1, (-ax * dx - ay * dy) / L))
            best = min(best, math.hypot(ax + t * dx, ay + t * dy))
        prev = q
    return best


rotas, faltam = {}, {}
for nome, seq in E["rotas"].items():
    pts, sem = [], []
    for s in seq:
        c = onde(s)
        if c is None:
            sem.append(s)
        elif not pts or pts[-1] != c:
            pts.append(c)
    if len(pts) == 1:
        pts.append(SEDE)  # rota com uma só parada localizada: liga até a sede
    # nenhuma parada localizada: a rota fica na lista sem traçado (as paradas citadas continuam contando como atendidas)
    if "fluvial" in nome.lower() and pts:  # barco: linha direta entre as paradas (aproximação do trajeto pelo rio), não pelas estradas
        linha = [[p[1], p[0]] for p in pts]
        km = sum(_reta_km(a, b) for a, b in zip(pts, pts[1:]))
    else:
        linha, km = rota_osrm(pts) if pts else ([], 0.0)
    rotas[nome] = dict(paradas=seq, nao_localizadas=sem, km=round(km, 1), linha=linha)
    for s in sem:
        faltam.setdefault(s, []).append(nome)
    print(f"{nome}: {km:.1f} km, {len(seq) - len(sem)}/{len(seq)} paradas localizadas" + (f" | fora do mapa: {', '.join(sem)}" if sem else ""))
    time.sleep(1)

citadas = {}  # localidade citada como parada no edital conta como atendida, mesmo sem traçado (regra conservadora)
for n, seq in E["rotas"].items():
    for s in seq:
        citadas.setdefault(norm(s), n)
locs = []
for l in R["locs"]:
    p = (l["lat"], l["lon"])
    nome_r, d = min(((n, dist_linha(p, r["linha"])) for n, r in rotas.items()), key=lambda x: x[1]) if rotas else ("nenhuma", 999.0)
    sit = "atendida" if d <= 1 else "perto" if d <= 2 else "sem rota"
    cit = citadas.get(norm(l["nome"]))
    if cit and sit != "atendida":
        sit, nome_r = "atendida", cit
    locs.append(dict(l, rota_prox=nome_r, km_rota=round(d, 1), situacao=sit, citada_no_edital=bool(cit)))
json.dump(dict(rotas=rotas, paradas_fora_do_mapa=faltam, locs=locs), open(OUT, "w"), ensure_ascii=False)

print("\nLocalidades a 3 km ou mais do local de votação:")
for l in sorted(locs, key=lambda x: -x["km_local"]):
    if l["km_local"] >= 3:
        print(f"  {l['nome']:<28} {l['km_local']:>5} km do local | {l['km_rota']:>5} km da {l['rota_prox']} -> {l['situacao']}")
print(f"\nParadas fora do mapa ({len(faltam)}):", "; ".join(f"{s} ({', '.join(r)})" for s, r in faltam.items()))
