"""Locais de votação de um estado a partir dos dados abertos do TSE (eleitorado por local de votação, 1º turno 2026),
no mesmo formato da lista do TRE-CE (fontes/tre-ce/locais), para estados sem raspador do TRE.

Uso: /usr/bin/python3 scripts/locais_tse.py RN
Lê:  fontes/tse/locais_votacao/eleitorado_local_votacao_2026_<UF>.csv
Saída: fontes/tse/locais_votacao/<UF>/<cod>_<slug>.csv  (cod, local, endereco, bairro, cep, aptos, secoes, zona)
       fontes/tse/locais_votacao/<UF>/municipios_zonas.json  {codigo_tse: {municipio, slug, zonas, locais, eleitores}}
"""
import csv, json, os, re, sys, unicodedata

UF = sys.argv[1].upper()
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, "fontes", "tse", "locais_votacao")
OUT = os.path.join(PASTA, UF)
os.makedirs(OUT, exist_ok=True)
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")

muns = {}
for r in csv.DictReader(open(os.path.join(PASTA, f"eleitorado_local_votacao_2026_{UF}.csv"), encoding="latin1"), delimiter=";"):
    if r["NR_TURNO"] != "1":
        continue
    m = muns.setdefault(r["CD_MUNICIPIO"], dict(nome=r["NM_MUNICIPIO"], locais={}))
    k = (r["NR_ZONA"], r["NR_LOCAL_VOTACAO"])
    l = m["locais"].setdefault(k, dict(cod=r["NR_LOCAL_VOTACAO"], local=r["NM_LOCAL_VOTACAO"], endereco=r["DS_ENDERECO"],
                                       bairro=r["NM_BAIRRO"], cep=r["NR_CEP"], aptos=0, secoes=0, zona=r["NR_ZONA"]))
    l["aptos"] += int(r["QT_ELEITOR_SECAO"] or 0)
    l["secoes"] += 1

idx = {}
for cod, m in sorted(muns.items()):
    s = slug(m["nome"])
    with open(os.path.join(OUT, f"{cod}_{s}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cod", "local", "endereco", "bairro", "cep", "aptos", "secoes", "zona"])
        for l in sorted(m["locais"].values(), key=lambda l: (int(l["zona"]), int(l["cod"]))):
            w.writerow([l["cod"], l["local"], l["endereco"], l["bairro"], l["cep"], l["aptos"], l["secoes"], l["zona"]])
    idx[cod] = dict(municipio=m["nome"], slug=s, zonas=sorted({int(l["zona"]) for l in m["locais"].values()}),
                    locais=len(m["locais"]), eleitores=sum(l["aptos"] for l in m["locais"].values()))
json.dump(idx, open(os.path.join(OUT, "municipios_zonas.json"), "w"), ensure_ascii=False, indent=1)
print(UF, len(idx), "municípios,", sum(v["locais"] for v in idx.values()), "locais,", sum(v["eleitores"] for v in idx.values()), "eleitores")
