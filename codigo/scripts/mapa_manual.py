"""Redesenha, como imagem estática, o mapa aprovado de um relatório feito à mão no Claude Docs (Ubajara, Ibiapina,
Tianguá), com os mesmos dados (rotas do edital, rotas propostas, locais de votação e localidades) e o mesmo visual,
acrescentando o contorno do município (IBGE) como nos relatórios automáticos.

Uso: /usr/bin/python3 scripts/mapa_manual.py <slug> <Município> <pasta do município>
Lê outros/docs_manuais/<slug>_mapa.jsx (código do mapa no documento); quando os dados do mapa estão em anexo no
documento (Ibiapina), usa as cópias locais zonas/CE-073/dados/mapa3_<Município>_rows.csv e _rotas.csv.
Saída: <pasta>/relatorio/Mapa_<Município>.png (substitui o PNG do site) e mapa.svg.
"""
import ast, csv, html, json, math, os, re, subprocess, sys, unicodedata

SLUG, MUN, PASTA = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
code = open(os.path.join(RAIZ, "outros", "docs_manuais", f"{SLUG}_mapa.jsx")).read()
esc = lambda s: html.escape(str(s), quote=True)


def fonte(nome):
    """Lista de dados de uma fonte do componente: sources={{nome:{kind:'data', data:[...]}}}."""
    m = re.search(nome + r":\{kind:'data', data:(\[.*?\])\}", code, re.S)
    if not m:
        return None
    txt = m.group(1)
    if nome == "sede":  # {nome:'Sede de X', lat:-3.8, lon:-40.9}
        txt = re.sub(r"(\{|, )(\w+):", r"\1'\2':", txt)
    return ast.literal_eval(txt)


def csv_local(suf):
    num = {"lat", "lon", "aptos", "n", "rural", "km", "kmr", "lab", "at", "secoes"}
    with open(os.path.join(RAIZ, "zonas", "CE-073", "dados", f"mapa3_{MUN}_{suf}.csv")) as f:
        return [{k: (float(v) if k in num and v != "" else v) for k, v in r.items()} for r in csv.DictReader(f)]


rows = fonte("rows") or csv_local("rows")
rotas = fonte("rotas") or csv_local("rotas")
novas = fonte("novas") or []
sd = fonte("sede")[0]
titulo = re.search(r"data-claude-text-id='title'[^>]*>([^<]+)<", code).group(1)
sub = re.search(r"data-claude-text-id='sub'[^>]*>([^<]+)<", code).group(1)
legs = dict(re.findall(r"data-claude-text-id='(leg-[a-z]+)'[^>]*>([^<]+)<", code))
pts_de = lambda s: [tuple(map(float, q.split(","))) for q in s.split()]

aneis = []
mal = os.path.join(RAIZ, "fontes", "ibge", "malhas", "CE", f"{MUN}.geojson")
for f in json.load(open(mal))["features"]:
    g = f["geometry"]
    for poly in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
        aneis.append([(la, lo) for lo, la in poly[0]])

todos = [(r["lat"], r["lon"]) for r in rows] + [q for t in rotas + novas for q in pts_de(t["pts"])] + [q for a in aneis for q in a]
la0, la1 = min(p[0] for p in todos), max(p[0] for p in todos)
lo0, lo1 = min(p[1] for p in todos), max(p[1] for p in todos)
W, x0, y0 = 690, 35, 80
k = W / (lo1 - lo0); H = (la1 - la0) * k
X = lambda lo: x0 + (lo - lo0) * k
Y = lambda la: y0 + (la1 - la) * k
path = lambda pts: " ".join(f"{X(lo):.1f},{Y(la):.1f}" for la, lo in pts)
tri = lambda x, y, s: f"{x:.1f},{y - s:.1f} {x - s * .95:.1f},{y + s * .75:.1f} {x + s * .95:.1f},{y + s * .75:.1f}"
rad = lambda a: 3 + math.sqrt(a) / 6
num = lambda v: f"{v:.1f}".replace(".", ",")
VERM, AZUL, VERDE, CINZA, TX, TX2 = "#d1453b", "#2f6fd6", "#3fa34d", "#b9b9b2", "#1d1d1b", "#5c5c57"

o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {H + 212:.0f}" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="11">',
     '<rect width="100%" height="100%" fill="#fff"/>',
     f'<text x="20" y="26" font-size="15" font-weight="600" fill="{TX}">{esc(titulo)}</text>',
     f'<text x="20" y="46" fill="{TX2}">{esc(sub)}</text>']
for a in aneis:
    o.append(f'<polygon points="{path(a)}" fill="#f6f6f2" stroke="{TX}" stroke-width="1.2" stroke-dasharray="5 3" stroke-linejoin="round"/>')
for t in rotas:
    o.append(f'<polyline points="{path(pts_de(t["pts"]))}" fill="none" stroke="{VERM}" stroke-width="1.8" stroke-opacity=".85" stroke-linejoin="round"/>')
for t in novas:
    o.append(f'<polyline points="{path(pts_de(t["pts"]))}" fill="none" stroke="{AZUL}" stroke-width="2.4" stroke-dasharray="6 4" stroke-linejoin="round"/>')
for r in rows:
    if r["kind"] == "loc":
        o.append(f'<circle cx="{X(r["lon"]):.1f}" cy="{Y(r["lat"]):.1f}" r="2.2" fill="{CINZA}"/>')
for r in rows:
    if r["kind"] == "local":
        s = rad(r["aptos"]) + 2
        o.append(f'<polygon points="{tri(X(r["lon"]), Y(r["lat"]), s)}" fill="{VERDE}" fill-opacity="{.45 if r["rural"] else .7}" stroke="{VERDE}"/>')
        if r.get("rot"):
            o.append(f'<text x="{X(r["lon"]):.1f}" y="{Y(r["lat"]) + rad(r["aptos"]) + 11:.1f}" text-anchor="middle" fill="{TX2}">{esc(r["rot"])}</text>')
for r in rows:
    if r["kind"] not in ("gap", "prox"):
        continue
    x, y = X(r["lon"]), Y(r["lat"])
    at, prox = bool(r.get("at")), r["kind"] == "prox"
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{"#fff" if at else AZUL}" stroke="{AZUL}" stroke-width="{1.8 if at else 0}" fill-opacity="{.45 if prox else 1}"/>')
    if r.get("lab"):
        pos = r.get("pos") or ""
        dir_ = pos.startswith("l") if pos else x > 560
        ty = y + 15 if pos in ("lb", "rb") else y - 5
        txt = f'{r["nome"]} {num(r["km"])} km' + (f' · {r["rota"]}' if at else "")
        o.append(f'<text x="{x - 7 if dir_ else x + 7:.1f}" y="{ty:.1f}" text-anchor="{"end" if dir_ else "start"}" fill="{AZUL}" '
                 f'fill-opacity="{.7 if prox or at else 1}" font-weight="{400 if at else 600}">{esc(txt)}</text>')
sx, sy = X(sd["lon"]), Y(sd["lat"])
o.append(f'<rect x="{sx - 5:.1f}" y="{sy - 5:.1f}" width="10" height="10" fill="{TX}"/><text x="{sx + 9:.1f}" y="{sy + 18:.1f}" font-weight="600" fill="{TX}">{esc(sd["nome"])}</text>')
h = H
o.append(f'<line x1="35" x2="{35 + k * 5 / 111:.1f}" y1="{h + 110:.1f}" y2="{h + 110:.1f}" stroke="#8a8a84" stroke-width="2"/><text x="35" y="{h + 124:.1f}" fill="{TX2}">5 km</text>')
# legenda: os mesmos itens e textos do mapa aprovado, mais o limite do município
o.append(f'<line x1="150" x2="174" y1="{h + 101:.1f}" y2="{h + 101:.1f}" stroke="{VERM}" stroke-width="2.2"/><text x="182" y="{h + 105:.1f}" fill="{TX}">{esc(legs["leg-rota"])}</text>')
o.append(f'<polygon points="{tri(428, h + 101, 7)}" fill="{VERDE}" fill-opacity=".6" stroke="{VERDE}"/><text x="442" y="{h + 105:.1f}" fill="{TX}">{esc(legs["leg-local"])}</text>')
o.append(f'<rect x="157" y="{h + 119:.1f}" width="10" height="10" fill="{TX}"/><text x="182" y="{h + 128:.1f}" fill="{TX}">{esc(legs["leg-sede"])}</text>')
o.append(f'<circle cx="248" cy="{h + 124:.1f}" r="4.5" fill="{AZUL}"/><text x="258" y="{h + 128:.1f}" fill="{TX}">{esc(legs["leg-gap"])}</text>')
o.append(f'<circle cx="162" cy="{h + 147:.1f}" r="2.2" fill="{CINZA}"/><text x="182" y="{h + 151:.1f}" fill="{TX}">{esc(legs["leg-loc"])}</text>')
if "leg-at" in legs:
    o.append(f'<circle cx="428" cy="{h + 147:.1f}" r="4.5" fill="none" stroke="{AZUL}" stroke-width="1.8"/><text x="442" y="{h + 151:.1f}" fill="{TX}">{esc(legs["leg-at"])}</text>')
else:
    o.append(f'<circle cx="428" cy="{h + 147:.1f}" r="4.5" fill="{AZUL}" fill-opacity=".45"/><text x="442" y="{h + 151:.1f}" fill="{TX}">{esc(legs["leg-prox"])}</text>')
o.append(f'<line x1="150" x2="174" y1="{h + 170:.1f}" y2="{h + 170:.1f}" stroke="{AZUL}" stroke-width="2.4" stroke-dasharray="6 4"/><text x="182" y="{h + 174:.1f}" fill="{TX}">{esc(legs["leg-nova"])}</text>')
o.append(f'<line x1="150" x2="174" y1="{h + 193:.1f}" y2="{h + 193:.1f}" stroke="{TX}" stroke-width="1.2" stroke-dasharray="5 3"/><text x="182" y="{h + 197:.1f}" fill="{TX}">Limite do município (IBGE)</text>')
o.append("</svg>")
svg = "\n".join(o)

out = os.path.join(PASTA, "relatorio")
open(os.path.join(out, "mapa.svg"), "w").write(svg)
mapa_html = os.path.join(out, "mapa_png.html")
open(mapa_html, "w").write(f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;background:#fff}} svg{{width:1344px;height:auto;display:block}}</style>{svg}')
png = os.path.join(out, "Mapa_" + unicodedata.normalize("NFKD", MUN).encode("ascii", "ignore").decode().replace(" ", "_") + ".png")
alt = int((H + 212) * 1344 / 760) + 2
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--screenshot={png}", f"--window-size=1344,{alt}", "file://" + mapa_html], capture_output=True)
os.remove(mapa_html)
print(png)
