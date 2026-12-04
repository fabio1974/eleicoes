"""Converte as rotas do INFO ROTAS (sistema oficial do TRE-PI, https://inforotas.tre-pi.jus.br/, API pública
/api/rotas e /api/municipios) para os arquivos zonas/PI-<zona>/edital/rotas_<slug>.json usados no processamento.

Uso: /usr/bin/python3 scripts/inforotas_pi.py [fontes/tre-pi/inforotas_rotas_<data>.json]
O sistema não informa o turno: as rotas ficam com "vale_2turno": "NÃO DIZ".
Rotas sem itinerário de localidades (ex.: deslocamento de pessoas com mobilidade reduzida) ficam de fora.
"""
import difflib, glob, json, os, re, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARQ = sys.argv[1] if len(sys.argv) > 1 else sorted(glob.glob(os.path.join(RAIZ, "fontes", "tre-pi", "inforotas_rotas_*.json")))[-1]
DATA = re.search(r"(\d{4}-\d{2}-\d{2})", ARQ).group(1)
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")
MIN = {"de", "da", "do", "dos", "das", "e"}
titulo = lambda x: " ".join(w if w.lower() not in MIN or i == 0 else w.lower() for i, w in enumerate(x.title().split()))


def paradas(txt):
    """Separa o itinerário em paradas: "A – B – C", "A / B", "A, B", listas numeradas em linhas."""
    t = re.sub(r"\(.*?\)", "", txt)
    t = re.sub(r"(?m)^\s*\d{1,2}\s*[-–.)]?\s*", "", t)  # "01 - VILA BOA HORA"
    partes = re.split(r"\s*(?:\n+|[–—;/,]|\s-\s|\s+-|-\s+|\bat[ée]\b|>)\s*", t)
    out = []
    for p in partes:
        p = p.strip(" .:-")
        if not p or len(p) < 3 or re.match(r"(?i)^(rota|sa[ií]da|retorno|ida|volta)\b", p):
            continue
        if re.match(r"(?i)^(sede( do munic[ií]pio)?|cidade|centro)$", p):
            p = "Sede"
        out.append(titulo(p) if p != "Sede" else p)
    return out


rotas = json.load(open(ARQ))["rotas"]
por_mun = {}
for r in rotas:
    m = r["municipio"]
    cands = [r.get("itinerario") or "", r.get("numero") or ""]
    txt = max(cands, key=lambda c: len(re.findall(r"[–—/,;\n-]", c)))  # o campo com o itinerário (às vezes vem em "numero")
    if re.search(r"(?i)mobilidade reduzida|defici[eê]ncia", txt):
        continue
    ps = paradas(txt)
    if not ps:
        continue
    nome_rota = r.get("numero") if re.match(r"(?i)^\s*rota\s*\d", r.get("numero") or "") else (r.get("itinerario") if re.match(r"(?i)^\s*rota\s*\d", r.get("itinerario") or "") else None)
    d = por_mun.setdefault((m["nome"], m["zona"]), {})
    if ps in d.values():  # rota repetida (mesmo itinerário cadastrado duas vezes)
        continue
    k = (nome_rota or f"Rota {len(d) + 1:02d}").strip().title()
    while k in d:
        k += " (2)"
    d[k] = ps

n = 0
for (mun, zona), rs in sorted(por_mun.items()):
    fs = glob.glob(os.path.join(RAIZ, "zonas", "PI-*", "edital", f"rotas_{slug(mun)}.json"))
    if not fs:  # nome digitado com erro no INFO ROTAS ("São Mguel do Tapuio"): o mais parecido entre os municípios do PI
        todos = {os.path.basename(f)[6:-5]: f for f in glob.glob(os.path.join(RAIZ, "zonas", "PI-*", "edital", "rotas_*.json"))}
        m_ = difflib.get_close_matches(slug(mun), list(todos), n=1, cutoff=0.85)
        fs = [todos[m_[0]]] if m_ else []
    if not fs:
        print("sem arquivo:", mun, zona)
        continue
    E = json.load(open(fs[0]))
    if E.get("fonte") and "INFO ROTAS" not in E["fonte"].split(";")[0] and E.get("rotas"):
        continue  # rotas que vieram do DJE (edital da zona) têm prioridade: não sobrescreve
    E.update(rotas=dict(sorted(rs.items())), vale_2turno="NÃO DIZ",
             fonte=f"INFO ROTAS – sistema oficial do TRE-PI (inforotas.tre-pi.jus.br), consulta em {DATA}",
             edital=f"de transporte de eleitores da {zona} (INFO ROTAS/TRE-PI)",
             dje=f"INFO ROTAS/TRE-PI, consulta em {DATA}")
    for k in ("edital_pendente", "pendencia", "observacao"):
        E.pop(k, None)
    json.dump(E, open(fs[0], "w"), ensure_ascii=False, indent=1)
    n += 1
print(n, "municípios do PI com rotas do INFO ROTAS")
