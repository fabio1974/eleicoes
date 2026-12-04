"""Indexa as edições do DJE/TRE-CE baixadas em fontes/dje-tre-ce/ e encontra os editais de transporte de eleitores
(Lei 6.091/74) por zona eleitoral.

Uso: /usr/bin/python3 scripts/indexar_dje.py [pasta]   (padrão: fontes/dje-tre-ce)
Saída: <pasta>/indice_editais_transporte.json e um resumo na tela (edições baixadas, duplicadas, faltantes).
"""
import csv, glob, hashlib, json, os, re, subprocess, sys

PASTA = sys.argv[1] if len(sys.argv) > 1 else "fontes/dje-tre-ce"
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
CHAVE = re.compile(r"transporte (gratuito )?d[eo]s? eleitor|quadro geral de percursos|ve[ií]culos e motoristas", re.I)

vistos, edicoes, dup = {}, {}, []
for f in sorted(glob.glob(os.path.join(PASTA, "*.pdf"))):
    h = hashlib.md5(open(f, "rb").read()).hexdigest()
    if h in vistos:
        dup.append((os.path.basename(f), os.path.basename(vistos[h])))
        continue
    t = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True, text=True).stdout
    m = re.search(r"Ano 2026 - n\. ?(\d+)", t)
    n = int(m.group(1)) if m else None
    d = re.search(r"disponibiliza(?:do|ção:?)\s+[^,]+,\s+(\d+)\s+de\s+([a-zç]+)", t, re.I)
    if n and d:  # renomeia downloads com nome de hash para dje_tre-ce_<numero>_<AAAA-MM-DD>.pdf
        dia, mes = d.group(1), d.group(2)
        novo = os.path.join(PASTA, f"dje_tre-ce_{n}_2026-{MESES.index(mes.lower()) + 1:02d}-{int(dia):02d}.pdf")
        if f != novo and not os.path.exists(novo):
            os.rename(f, novo)
            print(f"renomeado: {os.path.basename(f)} -> {os.path.basename(novo)}")
            f = novo
    vistos[h] = f
    partes = re.split(r"\n\s*(0?\d{1,3}ª ZONA ELEITORAL)\s*\n", t)
    zonas = {}
    for i in range(1, len(partes), 2):
        corpo = partes[i + 1]
        if CHAVE.search(corpo):
            z = int(re.match(r"0?(\d+)", partes[i]).group(1))
            muns = sorted({x.strip().title() for x in re.findall(r"MUNIC[IÍ]PIO D[EO] ([A-ZÀ-Ü ]+?)\s*/\s*CE", corpo)})
            zonas[z] = muns
    edicoes[n] = dict(arquivo=os.path.basename(f), disponibilizado=f"{d.group(1)} de {d.group(2)}" if d else "", paginas=t.count("\f"), zonas=zonas)

json.dump({str(k): v for k, v in sorted(edicoes.items(), key=lambda x: x[0] or 0)},
          open(os.path.join(PASTA, "indice_editais_transporte.json"), "w"), ensure_ascii=False, indent=1)

print("Edições baixadas:")
for n, e in sorted(edicoes.items(), key=lambda x: x[0] or 0):
    zs = "; ".join(f"{z}ª ZE" + (f" ({', '.join(m)})" if m else "") for z, m in sorted(e["zonas"].items())) or "-"
    print(f"  n.{n} ({e['disponibilizado']}): {zs}")
if dup:
    print("Duplicados (pode apagar o primeiro):", "; ".join(f"{a} = {b}" for a, b in dup))

zonas_ok = sorted({z for e in edicoes.values() for z in e["zonas"]})
print(f"\nZonas com edital encontrado ({len(zonas_ok)}):", ", ".join(f"{z}ª" for z in zonas_ok))

idx = glob.glob(os.path.join(PASTA, "edicoes_*.csv"))
if idx:
    faltam = []
    for r in csv.DictReader(open(idx[0])):
        if "2026-09-01" <= r["disponibilizacao"] <= "2026-10-02" and int(r["numero"]) not in edicoes:
            faltam.append(f"n.{r['numero']} (publicação {r['publicacao'][8:]}/{r['publicacao'][5:7]}{', eleitoral' if r['tipo'] == '3' else ''})")
    print(f"\nEdições de 01/09 a 02/10 ainda não baixadas ({len(faltam)}):", "; ".join(faltam))
