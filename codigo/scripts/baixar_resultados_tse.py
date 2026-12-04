"""Baixa do TSE o resultado do 1º turno de 2026 para Presidente em cada município de um estado (padrão: CE)
(votos de Lula e de Flávio Bolsonaro) e o comparecimento/abstenção.

Uso: /usr/bin/python3 scripts/baixar_resultados_tse.py [UF]
Saída: fontes/tse/presidente_1t_2026_<uf>.json  {codigo_tse: {municipio, lula, flavio, validos, eleitores, comparecimento, abstencao}}
Fonte: https://resultados.tse.jus.br/oficial/ele2026/6257/dados/ce/ce<codigo>-c0001-e006257-u.json
"""
import csv, json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rede import get_json

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UF = (sys.argv[1] if len(sys.argv) > 1 else "CE").upper()
uf = UF.lower()
URL = "https://resultados.tse.jus.br/oficial/ele2026/6257/dados/" + uf + "/" + uf + "{cod}-c0001-e006257-u.json"
CAND = {"13": "lula", "22": "flavio"}

out = {}
for r in csv.DictReader(open(os.path.join(RAIZ, "fontes", "tse", "municipios_tse.csv"))):
    if r["uf"] != UF:
        continue
    cod = r["codigo_tse"]
    try:
        d = get_json(URL.format(cod=cod.zfill(5)), tentativas=4, timeout=40)  # curl: o Python do macOS trava no TLS de alguns servidores
    except Exception as ex:
        print("falhou", cod, ex)
        continue
    res = dict(municipio=r["nome_municipio"], codigo_ibge=r["codigo_ibge"], validos=int(d["v"]["vv"]),
               eleitores=int(d["e"]["te"]), comparecimento=int(d["e"]["c"]), abstencao=int(d["e"]["a"]),
               abstencao_pct=d["e"]["pa"], atualizado=d.get("dg"))
    for cargo in d["carg"]:
        for agr in cargo["agr"]:
            for par in agr["par"]:
                for c in par["cand"]:
                    if c["n"] in CAND:
                        res[CAND[c["n"]]] = int(c["vap"])
                        res[CAND[c["n"]] + "_pct"] = c["pvap"]
    out[cod] = res

json.dump(out, open(os.path.join(RAIZ, "fontes", "tse", f"presidente_1t_2026_{uf}.json"), "w"), ensure_ascii=False, indent=1)
print(len(out), "municípios")
