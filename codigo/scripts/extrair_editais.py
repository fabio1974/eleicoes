"""Extrai dos DJEs baixados (fontes/dje-tre-ce/*.pdf) o texto dos editais de transporte de eleitores de cada zona
e tenta separar as rotas.

Uso: /usr/bin/python3 scripts/extrair_editais.py
Saída por zona: zonas/CE-<nnn>/edital/edital_texto.txt (texto bruto, para conferência)
                zonas/CE-<nnn>/edital/rotas_extraidas.json  {"municipios": [...], "rotas": {"Rota 01": "percurso", ...}, "fonte": ...}
A separação de rotas é automática e deve ser conferida; o texto bruto fica ao lado.
"""
import glob, json, os, re, subprocess

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAVE = re.compile(r"transporte (gratuito )?d[eo]s? eleitor|quadro geral de percursos|ve[ií]culos e motoristas|percursos? e hor[aá]rios", re.I)
resumo = {}
for f in sorted(glob.glob(os.path.join(RAIZ, "fontes", "dje-tre-ce", "dje_tre-ce_*.pdf"))):
    m = re.search(r"dje_tre-ce_(\d+)_(\d{4}-\d{2}-\d{2})", f)
    ed, data = m.group(1), m.group(2)
    t = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True, text=True).stdout
    partes = re.split(r"\n\s*(0?\d{1,3}ª ZONA ELEITORAL)\s*\n", t)
    for i in range(1, len(partes), 2):
        corpo = partes[i + 1]
        if not CHAVE.search(corpo):
            continue
        z = int(re.match(r"0?(\d+)", partes[i]).group(1))
        pasta = os.path.join(RAIZ, "zonas", f"CE-{z:03d}", "edital")
        os.makedirs(pasta, exist_ok=True)
        # só os editais (blocos que começam em "EDITAL") que falam de transporte
        blocos = re.split(r"\n\s*(?=EDITAL\s+N[ºo°.]?\s*\d)", corpo)
        trechos = [b for b in blocos if CHAVE.search(b)] or [corpo]
        texto = f"=== DJE/TRE-CE nº {ed} (disponibilizado em {data}) – {z}ª ZE ===\n\n" + "\n\n---\n\n".join(trechos)
        arq_txt = os.path.join(pasta, "edital_texto.txt")
        modo = "a" if os.path.exists(arq_txt) and z in resumo else "w"
        open(arq_txt, modo).write(texto + "\n\n")
        muns = sorted({x.strip().title() for x in re.findall(r"MUNIC[IÍ]PIO D[EO]\s+([A-ZÀ-Ü ]+?)\s*[/–-]\s*CE", "\n".join(trechos))})
        rotas = {}
        for b in trechos:
            plano = re.sub(r"[ \t]+", " ", b)
            for mm in re.finditer(r"(?im)^\s*ROTA\s*(\d{1,2})\s*[-–:.]?\s*(.+?)(?=^\s*ROTA\s*\d|^\s*CARRO|^\s*TIPO|^\s*VE[IÍ]CULO|^\s*PLACA|^\s*Para que chegue|^\s*Ficam|\Z)", plano, re.S):
                perc = re.sub(r"\s+", " ", mm.group(2)).strip(" ;.")
                if 3 < len(perc) < 600:
                    rotas.setdefault(f"Rota {int(mm.group(1)):02d}", perc)
        r = resumo.setdefault(z, dict(zona=z, municipios=set(), rotas={}, fontes=[]))
        r["municipios"].update(muns)
        for k, v in rotas.items():
            r["rotas"].setdefault(k, v)
        r["fontes"].append(f"DJE/TRE-CE nº {ed} (disp. {data})")

for z, r in sorted(resumo.items()):
    pasta = os.path.join(RAIZ, "zonas", f"CE-{z:03d}", "edital")
    json.dump(dict(zona=f"CE-{z:03d}", municipios=sorted(r["municipios"]), rotas=r["rotas"], fontes=r["fontes"]),
              open(os.path.join(pasta, "rotas_extraidas.json"), "w"), ensure_ascii=False, indent=1)
    print(f"{z:>3}ª ZE: {len(r['rotas']):>2} rotas | municípios no texto: {', '.join(sorted(r['municipios'])) or '?'} | {'; '.join(r['fontes'])}")
print(len(resumo), "zonas")
