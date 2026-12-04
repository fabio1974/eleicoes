"""Procura, nas edições do DJE baixadas (fontes/dje/<UF>/<nº>.txt), atos de transporte de eleitores que citem
municípios ainda pendentes (zonas/*/edital/rotas_*.json com "edital_pendente": true).

Uso: /usr/bin/python3 scripts/varrer_dje.py [--novas] [UF ...]
     --novas: só as edições listadas em fontes/dje/<UF>/novas.txt (a última rodada do baixar_dje.py)
Saída: fontes/dje/achados.md (por município: edição, página aproximada e trecho) e fontes/dje/achados.json
"""
import glob, json, os, re, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
NOVAS = "--novas" in sys.argv
UFS = [u.upper() for u in args] or ["CE", "RN", "PB", "PE", "AL", "SE", "BA", "PI", "MA"]
TRANSP = re.compile(r"transporte (gratuito )?de eleitores|quadro (geral )?de percursos|comiss[aã]o especial de transporte|lei n?[ºo°]? ?6\.091", re.I)
TURNO2 = re.compile(r"2[ºo°] turno|segundo turno|25 de outubro|25/10/2026|25\.10\.2026", re.I)
sem = lambda s: unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()

achados = {}
for uf in UFS:
    pend = {}
    for f in glob.glob(os.path.join(RAIZ, "zonas", f"{uf}-*", "edital", "rotas_*.json")):
        E = json.load(open(f))
        if E.get("edital_pendente"):
            pend[E["municipio"]] = (int(f.split(f"{uf}-")[1][:3]), E.get("pendencia", ""))
    pasta = os.path.join(RAIZ, "fontes", "dje", uf)
    if NOVAS:
        lst = open(os.path.join(pasta, "novas.txt")).read().split() if os.path.exists(os.path.join(pasta, "novas.txt")) else []
        txts = [os.path.join(pasta, f"{n}.txt") for n in lst]
    else:
        txts = sorted(glob.glob(os.path.join(pasta, "*.txt")), key=lambda p: int(re.sub(r"\D", "", os.path.basename(p)) or 0))
    for t in txts:
        if not os.path.exists(t):
            continue
        ed = os.path.basename(t)[:-4]
        paginas = open(t, errors="ignore").read().split("\f")
        for pg, txt in enumerate(paginas, 1):
            if not TRANSP.search(txt):
                continue
            low = sem(txt)
            for mun, (zona, pendencia) in pend.items():
                zona_re = re.compile(rf"\b0*{zona}\s*(ª|a|º)?\s*(zona|ze)\b|ze[- ]?0*{zona}\b", re.I)
                if sem(mun) in low or zona_re.search(low):
                    m = TRANSP.search(txt)
                    trecho = re.sub(r"\s+", " ", txt[max(0, m.start() - 300): m.end() + 500])
                    achados.setdefault(f"{uf} | {mun}", []).append(dict(
                        edicao=ed, pagina=pg, zona=zona, pendencia=pendencia, cita_2turno=bool(TURNO2.search(txt)), trecho=trecho))

json.dump(achados, open(os.path.join(RAIZ, "fontes", "dje", "achados.json"), "w"), ensure_ascii=False, indent=1)
L = ["# Atos de transporte no DJE que citam municípios pendentes", ""]
for k in sorted(achados):
    L.append(f"## {k} — {achados[k][0]['pendencia']}")
    for a in achados[k][-5:]:
        L.append(f"- ed. {a['edicao']}, p. {a['pagina']}{' · cita 2º turno' if a['cita_2turno'] else ''}: {a['trecho'][:400]}")
    L.append("")
open(os.path.join(RAIZ, "fontes", "dje", "achados.md"), "w").write("\n".join(L))
print(len(achados), "municípios pendentes com algum ato de transporte nas edições varridas")
