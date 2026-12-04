"""Lista os municípios que ainda não podem ir ao site, por estado, motivo e zona (para pedir o quadro ao cartório).

Uso: /usr/bin/python3 scripts/listar_pendentes.py
Saída: fontes/faltam_editais.md e fontes/faltam_editais.json
"""
import glob, json, os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UFS = ["CE", "RN", "PB", "PE", "AL", "SE", "BA", "PI", "MA"]


def motivo(p):
    p = (p or "").lower()
    if "1º turno" in p or "1o turno" in p:
        return "Rotas publicadas só para o 1º turno"
    if "2º turno" in p or "confirmação" in p:
        return "Dispensa ou ato sem dizer se vale para o 2º turno"
    if re.search(r"anexo|cart[óo]rio|mural|afixad", p):
        return "Quadro citado no edital, mas não publicado no DJE (anexo ou mural do cartório)"
    if "comiss" in p:
        return "Comissão de transporte instalada, sem quadro de percursos publicado"
    return "Nenhum ato de transporte localizado no DJE"


dados, L = {}, ["# Municípios sem ato do 2º turno no DJE (publicados com ressalva ou rotas sugeridas)", "",
               "Gerado por `scripts/listar_pendentes.py`. Para cada um, o caminho é pedir ao Cartório Eleitoral da zona o quadro",
               "de percursos do transporte de eleitores no 2º turno (25/10/2026), ou o ato que dispense o transporte.", ""]
for uf in UFS:
    grupos = {}
    for f in sorted(glob.glob(os.path.join(RAIZ, "zonas", f"{uf}-*", "edital", "rotas_*.json"))):
        E = json.load(open(f))
        # sem ato do 2º turno no DJE: pendente, sem rotas no DJE (sem_dje) ou só com ato do 1º turno (publicados com ressalva desde 18/10)
        if E.get("fora_escopo") or not (E.get("edital_pendente") or E.get("sem_dje") or E.get("vale_2turno") == "1º TURNO"):
            continue
        z = E.get("zona_nome") or f.split("/")[-3]
        juiz = E.get("juiz", "")
        juiz = "" if "[" in juiz else juiz
        sede = E.get("sede_zona", "")
        sede = "" if "[" in sede else sede
        grupos.setdefault(motivo(E.get("pendencia") or E.get("pendencia_original")), {}).setdefault(z, {"juiz": juiz, "sede": sede, "municipios": []})["municipios"].append(E["municipio"])
    n = sum(len(z["municipios"]) for g in grupos.values() for z in g.values())
    dados[uf] = grupos
    L.append(f"## {uf}: {n} municípios")
    for m in sorted(grupos, key=lambda k: -sum(len(z["municipios"]) for z in grupos[k].values())):
        zs = grupos[m]
        L.append(f"### {m} ({sum(len(z['municipios']) for z in zs.values())})")
        for z, d in sorted(zs.items(), key=lambda x: int(re.sub(r"\D", "", x[0]) or 0)):
            extra = " · ".join(x for x in [d["sede"] and f"sede {d['sede']}", d["juiz"]] if x)
            L.append(f"- {z}: {', '.join(sorted(d['municipios']))}" + (f" ({extra})" if extra else ""))
        L.append("")
open(os.path.join(RAIZ, "fontes", "faltam_editais.md"), "w").write("\n".join(L))
json.dump(dados, open(os.path.join(RAIZ, "fontes", "faltam_editais.json"), "w"), ensure_ascii=False, indent=1)
print({uf: sum(len(z["municipios"]) for g in d.values() for z in g.values()) for uf, d in dados.items()})
