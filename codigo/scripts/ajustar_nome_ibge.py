"""Grava "nome_ibge" nos arquivos de rotas quando o nome do município no IBGE difere do TSE
(ex.: Boa Saúde/RN = Januário Cicco), casando pelo código do IBGE (fontes/tse/municipios_tse.csv).
O nome do IBGE é usado nos contornos e nas localidades; o relatório continua com o nome do TSE.

Uso: /usr/bin/python3 scripts/ajustar_nome_ibge.py   (rodar depois de scripts/gerar_pendentes.py)
"""
import csv, glob, json, os, sqlite3

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ibge_cod = {r["codigo_tse"]: r["codigo_ibge"] for r in csv.DictReader(open(f"{R}/fontes/tse/municipios_tse.csv"))}
nomes, nomes_uf = {}, {}
for g in glob.glob(f"{R}/fontes/ibge/*/*_localidades_2022.gpkg"):
    uf = os.path.basename(g)[:2]
    for cd, nm in sqlite3.connect(g).execute(f"select distinct CD_MUN, NM_MUN from {uf}_localidades_2022"):
        nomes[str(cd)] = nm
        nomes_uf.setdefault(uf, set()).add(nm)
n = 0
for f in glob.glob(f"{R}/zonas/*/edital/rotas_*.json"):
    if f.endswith("extraidas.json"):
        continue
    uf, slug = f.split("/zonas/")[1][:2], os.path.basename(f)[6:-5]
    pasta = f"{R}/fontes/tre-ce/locais" if uf == "CE" else f"{R}/fontes/tse/locais_votacao/{uf}"
    cs = glob.glob(f"{pasta}/*_{slug}.csv")
    nm = nomes.get(ibge_cod.get(os.path.basename(cs[0]).split("_")[0], "")) if cs else None
    E = json.load(open(f))
    if E["municipio"] in nomes_uf.get(uf, set()):  # o nome do TSE já existe no IBGE: não mexe
        if E.pop("nome_ibge", None):
            json.dump(E, open(f, "w"), ensure_ascii=False, indent=1)
            print(uf, E["municipio"], "(nome_ibge removido)")
        continue
    if nm and nm != E["municipio"] and E.get("nome_ibge") != nm:
        E["nome_ibge"] = nm
        json.dump(E, open(f, "w"), ensure_ascii=False, indent=1)
        n += 1
        print(uf, E["municipio"], "->", nm)
print(n, "arquivos ajustados")
