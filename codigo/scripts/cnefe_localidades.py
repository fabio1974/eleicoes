"""Lista de localidades por município a partir do CNEFE 2022 (IBGE, cadastro de endereços do Censo, com coordenadas):
para cada nome de localidade (DSC_LOCALIDADE) e de logradouro rural ("SITIO X", "FAZENDA Y"...), o ponto mediano
dos endereços. Serve para localizar no mapa as paradas citadas nos editais (sítios que não estão no IBGE nem no OSM).

Uso: /usr/bin/python3 scripts/cnefe_localidades.py <UF>
Lê:  fontes/ibge/cnefe/<cod>_<UF>.zip (https://ftp.ibge.gov.br/Cadastro_Nacional_de_Enderecos_para_Fins_Estatisticos/
     Censo_Demografico_2022/Arquivos_CNEFE/CSV/UF/)
Saída: fontes/ibge/cnefe/<UF>_localidades.json  {codigo_ibge: {nome: [lat, lon, n_enderecos]}}
"""
import csv, glob, io, json, os, sys, zipfile
from collections import defaultdict

UF = sys.argv[1].upper()
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, "fontes", "ibge", "cnefe")
TIPOS_RURAIS = {"SITIO", "FAZENDA", "LOCALIDADE", "POVOADO", "COMUNIDADE", "ASSENTAMENTO", "VILA", "CORREGO", "LUGAR",
                "NUCLEO", "AGROVILA", "CHACARA", "RECANTO", "GRANJA", "COLONIA", "ALDEIA", "QUILOMBO", "SERRA", "RIACHO", "LAGOA"}
pts = defaultdict(lambda: defaultdict(list))
z = zipfile.ZipFile(glob.glob(os.path.join(PASTA, f"*_{UF}.zip"))[0])
with z.open(z.namelist()[0]) as f:
    for r in csv.DictReader(io.TextIOWrapper(f, encoding="utf-8", errors="replace"), delimiter=";"):
        try:
            la, lo = float(r["LATITUDE"]), float(r["LONGITUDE"])
        except ValueError:
            continue
        mun = r["COD_MUNICIPIO"]
        loc = r["DSC_LOCALIDADE"].strip()
        if loc:
            pts[mun][loc].append((la, lo))
        tipo = r["NOM_TIPO_SEGLOGR"].strip().upper()
        if tipo in TIPOS_RURAIS and r["NOM_SEGLOGR"].strip():
            nome = " ".join(x for x in (tipo, r["NOM_TITULO_SEGLOGR"].strip(), r["NOM_SEGLOGR"].strip()) if x)
            pts[mun][nome].append((la, lo))
out = {}
for mun, locs in pts.items():
    d = {}
    for nome, ps in locs.items():
        las, los = sorted(p[0] for p in ps), sorted(p[1] for p in ps)
        d[nome.title()] = [las[len(las) // 2], los[len(los) // 2], len(ps)]
    out[mun] = d
json.dump(out, open(os.path.join(PASTA, f"{UF}_localidades.json"), "w"), ensure_ascii=False)
print(UF, len(out), "municípios,", sum(len(v) for v in out.values()), "nomes de localidade")
