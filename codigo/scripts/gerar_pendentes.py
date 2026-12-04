"""Cria zonas/CE-<nnn>/edital/rotas_<slug>.json (rotas vazias, "edital_pendente") para os municípios do Ceará cujo
quadro de percursos ainda não foi localizado no DJE. O relatório sai como preliminar e analisa só a distância até o
local de votação; quando o edital for transcrito, o arquivo é substituído pelas rotas reais.

Uso: /usr/bin/python3 scripts/gerar_pendentes.py
Usa: fontes/tre-ce/municipios_zonas.json, fontes/tre-ce/juizes_zonas.json (scripts/indexar_juizes.py), IBGE (nome oficial)
"""
import glob, json, os, re, sqlite3, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
chave = lambda x: re.sub(r"j", "g", re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()))  # Itapagé (TSE) = Itapajé (IBGE)
UF = (sys.argv[1] if len(sys.argv) > 1 else "CE").upper()
MZ = json.load(open(os.path.join(RAIZ, "fontes", "tre-ce", "municipios_zonas.json") if UF == "CE"
                    else os.path.join(RAIZ, "fontes", "tse", "locais_votacao", UF, "municipios_zonas.json")))
jz = os.path.join(RAIZ, "fontes", f"tre-{UF.lower()}", "juizes_zonas.json")
JZ = json.load(open(jz)) if os.path.exists(jz) else {}
con = sqlite3.connect(os.path.join(RAIZ, "fontes", "ibge", UF, f"{UF}_localidades_2022.gpkg"))
NOME = {chave(n): n for (n,) in con.execute(f"select distinct NM_MUN from {UF}_localidades_2022")}
feitos = {os.path.basename(f)[6:-5] for f in glob.glob(os.path.join(RAIZ, "zonas", f"{UF}-*", "edital", "rotas_*.json"))}
novos = 0
for cod, m in sorted(MZ.items(), key=lambda x: x[1]["slug"]):
    if m["slug"] in feitos or (UF == "CE" and m["slug"] in ("ubajara", "ibiapina", "tiangua")) or not m["zonas"]:  # feitos à mão
        continue
    nome = NOME.get(chave(m["municipio"]), m["municipio"].title())
    zs = sorted(m["zonas"])
    z = zs[0]
    j = JZ.get(str(z), {})
    outras = [f"{x}ª" for x in zs]
    obs = ("O quadro de percursos do transporte de eleitores (edital da zona no DJE/TRE-" + UF + ") ainda não foi incorporado a este levantamento"
           + (f"; {nome} tem {len(zs)} zonas eleitorais ({', '.join(outras[:-1])} e {outras[-1]}), e a Prefeitura deve confirmar no cartório qual delas coordena o transporte" if len(zs) > 1 else "")
           + ". A análise considera apenas a distância até o local de votação")
    E = dict(municipio=nome, zona=f"{UF}-{z:03d}", uf=UF, fonte="Quadro de percursos não localizado nas edições do DJE/TRE-" + UF + " consultadas",
             edital=f"de transporte de eleitores da {z}ª ZE", edital_pendente=True, zona_nome=f"{z}ª Zona Eleitoral",
             sede_zona=j.get("sede", "[sede da zona]"), juiz=j.get("juiz", "[nome do(a) Juiz(a) Eleitoral]"), tratamento="neutro",
             dje="não localizado", observacao=obs, horarios="não informados", veiculos="não informados", rotas={})
    pasta = os.path.join(RAIZ, "zonas", f"{UF}-{z:03d}", "edital")
    os.makedirs(pasta, exist_ok=True)
    json.dump(E, open(os.path.join(pasta, f"rotas_{m['slug']}.json"), "w"), ensure_ascii=False, indent=1)
    novos += 1
    print(f"{UF}-{z:03d} {nome:<28} juiz: {E['juiz']}")
print(novos, "municípios pendentes criados")
