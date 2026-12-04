"""Processa municípios de ponta a ponta: locais (TRE-CE ou TSE) -> localidades (OSM + IBGE) -> distâncias -> cobertura das rotas
do edital -> rotas propostas -> relatório (PDF, mapa, minuta, resumo para o site).

Uso:
  /usr/bin/python3 scripts/processar.py                 # todos os municípios com zonas/*/edital/rotas_<slug>.json e sem relatório
  /usr/bin/python3 scripts/processar.py frecheirinha     # só os indicados (refaz mesmo se já existir)
  /usr/bin/python3 scripts/processar.py --uf=RN [slugs]  # outro estado (padrão: CE)
Pré-requisitos: locais (CE: fontes/tre-ce/locais/, scripts/baixar_locais_ce.py; demais: fontes/tse/locais_votacao/<UF>/,
scripts/locais_tse.py), fontes/ibge/<UF>/<UF>_localidades_2022.gpkg e os contornos (scripts/baixar_malhas.py <UF>).
Municípios já feitos à mão (Ubajara, Ibiapina, Tianguá) são pulados no modo "todos".
"""
import csv, glob, json, os, shutil, subprocess, sys, time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = "/usr/bin/python3"
S = os.path.join(RAIZ, "scripts")
UF = next((a[5:] for a in sys.argv[1:] if a.startswith("--uf=")), "CE").upper()
IBGE = os.path.join(RAIZ, "fontes", "ibge", UF, f"{UF}_localidades_2022.gpkg")
TSE_COORD = os.path.join(RAIZ, "fontes", "tse", "locais_votacao", f"coord_locais_{UF.lower()}.json")  # scripts/coord_locais_tse.py
LOCAIS = os.path.join(RAIZ, "fontes", "tre-ce", "locais") if UF == "CE" else os.path.join(RAIZ, "fontes", "tse", "locais_votacao", UF)

# servidor de rotas local do estado (scripts/osrm_estado.sh), quando estiver no ar; senão, o público
_portas = dict(l.split() for l in open(os.path.join(RAIZ, "fontes", "osm", "portas.txt"))) if os.path.exists(os.path.join(RAIZ, "fontes", "osm", "portas.txt")) else {}
if UF in _portas and "OSRM_URL" not in os.environ:
    _u = f"http://localhost:{_portas[UF]}"
    if subprocess.run(["curl", "-s", "-m", "5", "-o", "/dev/null", "-w", "%{http_code}", f"{_u}/nearest/v1/driving/0,0"], capture_output=True, text=True).stdout in ("200", "400"):
        os.environ["OSRM_URL"] = _u
print("rotas por:", os.environ.get("OSRM_URL", "servidor público"), flush=True)
# localidades do OSM tiradas do arquivo do estado (scripts/osm_localidades.py), em vez do Overpass
LOC_OSM = os.path.join(RAIZ, "fontes", "osm", UF.lower(), "localidades.json")
CNEFE, COD_IBGE, EXTRAS = {}, {}, {}
IBGE_COD = {r["codigo_tse"]: r["codigo_ibge"] for r in csv.DictReader(open(os.path.join(RAIZ, "fontes", "tse", "municipios_tse.csv")))}


def osm_local(nome, destino):
    """Recorta as localidades do arquivo do estado pela caixa do contorno do município (municipio.py filtra pelo contorno)."""
    mal = os.path.join(RAIZ, "fontes", "ibge", "malhas", UF, nome + ".geojson")  # nome do IBGE (nome_ibge)
    xs, ys = [], []
    for f in json.load(open(mal))["features"]:
        g = f["geometry"]
        for poly in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
            for x, y in poly[0]:
                xs.append(x); ys.append(y)
    m = 0.02
    el = []
    for e in json.load(open(LOC_OSM))["elements"]:
        c = e if "lat" in e else e.get("center", {})
        if c and min(xs) - m <= c["lon"] <= max(xs) + m and min(ys) - m <= c["lat"] <= max(ys) + m:
            el.append(e)
    json.dump({"elements": el}, open(destino, "w"))
    return len(el)
MANUAIS = {"ubajara", "ibiapina", "tiangua"}
OVERPASS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter", "https://maps.mail.ru/osm/tools/overpass/api/interpreter"]
# a busca por nome traz também homônimos de outros estados; municipio.py descarta o que fica fora do contorno do IBGE
QUERY = """[out:json][timeout:90];
area["boundary"="administrative"]["admin_level"="8"]["name"="{nome}"]->.a;
(
 node(area.a)["place"~"city|town|village|hamlet|isolated_dwelling|locality|neighbourhood|suburb|farm"];
 nwr(area.a)["amenity"~"school|clinic|community_centre"]["name"];
);
out center tags;"""


def run(args, log):
    r = subprocess.run(args, capture_output=True, text=True)
    log.write(f"$ {' '.join(os.path.basename(a) for a in args)}\n{r.stdout[-3000:]}{r.stderr[-2000:]}\n")
    if r.returncode != 0:
        raise RuntimeError(f"{os.path.basename(args[1])} falhou: {r.stderr.strip().splitlines()[-1] if r.stderr.strip() else r.returncode}")
    return r.stdout


def overpass(nome, destino):
    q = QUERY.format(nome=nome, uf=UF)
    for t in range(6):
        url = OVERPASS[t % len(OVERPASS)]
        r = subprocess.run(["curl", "-s", "-m", "150", "-A", "claude-transport-analysis", "--data-urlencode", f"data={q}", url], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
            if any("place" in e.get("tags", {}) for e in d.get("elements", [])):
                json.dump(d, open(destino, "w"))
                return len(d["elements"])
        except json.JSONDecodeError:
            pass
        time.sleep(10 + 10 * t)
    raise RuntimeError("Overpass sem resposta ou município sem localidades no OSM")


def processa(rotas_json):
    E = json.load(open(rotas_json))
    zona_dir = os.path.dirname(os.path.dirname(rotas_json))
    slug = os.path.basename(rotas_json)[6:-5]
    pasta = os.path.join(zona_dir, slug)
    dados = os.path.join(pasta, "dados")
    os.makedirs(dados, exist_ok=True)
    log = open(os.path.join(pasta, "processamento.log"), "w")
    nome = E["municipio"]
    nome_ibge = E.get("nome_ibge", nome)  # ex.: Boa Saúde (TSE) = Januário Cicco (IBGE)
    csvs = glob.glob(os.path.join(LOCAIS, f"*_{slug}.csv"))
    if not csvs:
        raise RuntimeError(f"locais de votação ainda não baixados ({LOCAIS})")
    shutil.copy(csvs[0], os.path.join(dados, "locais_votacao.csv"))
    if not os.path.exists(os.path.join(dados, "osm.json")) and os.path.exists(LOC_OSM):
        osm_local(nome_ibge, os.path.join(dados, "osm.json"))
    if not os.path.exists(os.path.join(dados, "osm.json")):
        try:
            overpass(nome, os.path.join(dados, "osm.json"))
        except RuntimeError as ex:  # Overpass fora do ar: segue só com as localidades do IBGE (sem gravar, para tentar de novo depois)
            log.write(f"AVISO: {ex}; usando só o IBGE\n")
            json.dump({"elements": []}, open(os.path.join(dados, "osm_vazio.json"), "w"))
    osm = os.path.join(dados, "osm.json") if os.path.exists(os.path.join(dados, "osm.json")) else os.path.join(dados, "osm_vazio.json")
    aj = os.path.join(dados, "ajustes.json")
    cod = os.path.basename(csvs[0]).split("_")[0]
    run([PY, "-I", f"{S}/municipio.py", nome, f"{dados}/locais_votacao.csv", osm, f"{dados}/resultado.json"] + ([aj] if os.path.exists(aj) else [])
        + [f"--ibge={IBGE}", f"--malha={os.path.join(RAIZ, 'fontes', 'ibge', 'malhas', UF, nome_ibge + '.geojson')}", f"--nome-ibge={nome_ibge}"]
        + ([f"--tse={TSE_COORD}", f"--cod={cod}"] if os.path.exists(TSE_COORD) else []), log)
    # localidades do CNEFE 2022 (IBGE) deste município, para localizar as paradas do edital (scripts/cnefe_localidades.py)
    cn = os.path.join(RAIZ, "fontes", "ibge", "cnefe", f"{UF}_localidades.json")
    if os.path.exists(cn):
        if UF not in CNEFE:
            CNEFE[UF] = json.load(open(cn))
        if not COD_IBGE:  # código do IBGE pelo nome na base do próprio IBGE (a tabela do TSE tem linhas desalinhadas)
            import sqlite3
            COD_IBGE.update({nm: str(cd) for cd, nm in sqlite3.connect(IBGE).execute(f"select distinct CD_MUN, NM_MUN from {UF}_localidades_2022")})
        cod_ibge = COD_IBGE.get(nome_ibge, IBGE_COD.get(cod, ""))
        json.dump(CNEFE[UF].get(cod_ibge, {}), open(os.path.join(dados, "cnefe.json"), "w"), ensure_ascii=False)
        # outras bases oficiais com nome + coordenada (escolas do INEP, assentamentos do INCRA, saúde do CNES, IBGE BC250):
        # {"nome": [lat, lon]} deste município, para localizar paradas que o IBGE/OSM/CNEFE não têm
        ext = {}
        for fonte in ("inep", "incra", "cnes", "ibge_bc250"):
            fj = os.path.join(RAIZ, "fontes", fonte, f"{UF}.json")
            if not os.path.exists(fj):
                continue
            if (fonte, UF) not in EXTRAS:
                EXTRAS[(fonte, UF)] = {}
                for r in json.load(open(fj)):
                    EXTRAS[(fonte, UF)].setdefault(str(r.get("cod_ibge", ""))[:7], []).append(r)
            for r in EXTRAS[(fonte, UF)].get(cod_ibge[:7], []):
                if r.get("lat") is None or r.get("lon") is None:
                    continue
                if fonte == "cnes" and str(r.get("tp_unidade")) not in ("1", "2"):  # só postos e centros de saúde/UBS
                    continue
                if fonte == "ibge_bc250" and r.get("em_localidades_2022") is not False:  # o resto já está nas Localidades 2022
                    continue
                # o bairro/logradouro só vale como nome de lugar na zona rural (escola rural; posto de saúde)
                rural = r.get("rural") is True or (fonte == "cnes" and str(r.get("tp_unidade")) == "1")
                for n in (r.get("nome"), r.get("localidade") if rural else None):
                    if n:
                        ext.setdefault(n, [r["lat"], r["lon"]])
        json.dump(ext, open(os.path.join(dados, "extras.json"), "w"), ensure_ascii=False)
    extra =os.path.join(dados, "paradas_aproximadas.json")
    run([PY, "-I", f"{S}/cobertura_municipio.py", f"{dados}/resultado.json", rotas_json, f"{dados}/cobertura.json"] + ([extra] if os.path.exists(extra) else [])
        + [f"--malha={os.path.join(RAIZ, 'fontes', 'ibge', 'malhas', UF, nome_ibge + '.geojson')}"], log)
    run([PY, "-I", f"{S}/ajuste_fluvial.py", f"{dados}/resultado.json", f"{dados}/cobertura.json"], log)
    run([PY, "-I", f"{S}/propor_rotas.py", f"{dados}/resultado.json", f"{dados}/cobertura.json", f"{dados}/novas_rotas.json"], log)
    out = run([PY, "-I", f"{S}/relatorio_municipio.py", pasta], log)
    return out.strip().splitlines()[-1]


alvo = [a for a in sys.argv[1:] if not a.startswith("--")]
arqs = sorted(glob.glob(os.path.join(RAIZ, "zonas", f"{UF}-*", "edital", "rotas_*.json")))
arqs = [a for a in arqs if not a.endswith("rotas_extraidas.json")]
feitos, erros = [], []
for a in arqs:
    slug = os.path.basename(a)[6:-5]
    if alvo and slug not in alvo:
        continue
    if UF == "CE" and slug in MANUAIS and "--forcar" not in sys.argv:  # feitos à mão e aprovados: nunca reprocessar
        continue
    if not alvo and (slug in MANUAIS or os.path.exists(os.path.join(os.path.dirname(os.path.dirname(a)), slug, "relatorio", "resumo.json"))):
        continue
    t0 = time.time()
    try:
        msg = processa(a)
        feitos.append(slug)
        print(f"OK   {slug:<28} {time.time() - t0:5.0f}s  {msg}", flush=True)
    except Exception as ex:
        erros.append((slug, str(ex)))
        print(f"ERRO {slug:<28} {ex}", flush=True)
print(f"\n{len(feitos)} processados, {len(erros)} com erro")
for s_, e_ in erros:
    print(f"  {s_}: {e_}")
