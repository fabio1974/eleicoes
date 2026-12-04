"""Índice de coordenadas dos locais de votação de um estado (padrão: CE) a partir dos dados abertos do TSE
(eleitorado_local_votacao_2026_<UF>.csv, em fontes/tse/locais_votacao/).

Uso: /usr/bin/python3 scripts/coord_locais_tse.py
Uso: /usr/bin/python3 scripts/coord_locais_tse.py [UF]
Saída: fontes/tse/locais_votacao/coord_locais_<uf>.json  {codigo_tse: {nr_local: [lat, lon]}}
"""
import csv, json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, "fontes", "tse", "locais_votacao")
UF = (sys.argv[1] if len(sys.argv) > 1 else "CE").upper()
idx, sem = {}, 0
for r in csv.DictReader(open(os.path.join(PASTA, f"eleitorado_local_votacao_2026_{UF}.csv"), encoding="latin1"), delimiter=";"):
    if r["NR_TURNO"] != "1":
        continue
    la, lo = (float(r[k].replace(",", ".")) for k in ("NR_LATITUDE", "NR_LONGITUDE"))
    if la == -1 or lo == -1 or la == 0:
        sem += 1
        continue
    idx.setdefault(r["CD_MUNICIPIO"], {})[r["NR_LOCAL_VOTACAO"]] = [round(la, 6), round(lo, 6)]
json.dump(idx, open(os.path.join(PASTA, f"coord_locais_{UF.lower()}.json"), "w"))
print(len(idx), "municípios,", sum(len(v) for v in idx.values()), "locais com coordenada;", sem, "seções sem coordenada")
