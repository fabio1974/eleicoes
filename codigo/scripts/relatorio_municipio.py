"""Gera o relatório completo de um município no modelo aprovado (HTML -> PDF pelo Chrome), o mapa (PNG),
o resumo.json do site e a minuta do ofício.

Uso: /usr/bin/python3 relatorio_municipio.py <pasta do município>   (ex.: zonas/CE-081/frecheirinha)
Lê:  dados/resultado.json, dados/cobertura.json, dados/novas_rotas.json, ../edital/rotas_<slug>.json
Gera: relatorio/Relatorio_Transporte_Eleitores_<Nome>.pdf, relatorio/Mapa_<Nome>.png, relatorio/resumo.json,
      relatorio/minuta.txt, relatorio/relatorio.html, relatorio/mapa.svg
Seções: Resumo · Como a carência foi calculada · Mapa e localidades rurais · Rotas do Edital · Rotas propostas ·
        Base legal e minuta do ofício (com fontes). Regra: as propostas só acrescentam percurso.
"""
import datetime, html, json, math, os, re, subprocess, sys, unicodedata

PASTA = os.path.abspath(sys.argv[1])
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = os.path.basename(PASTA)
D = os.path.join(PASTA, "dados")
OUT = os.path.join(PASTA, "relatorio")
os.makedirs(OUT, exist_ok=True)
R = json.load(open(os.path.join(D, "resultado.json")))
C = json.load(open(os.path.join(D, "cobertura.json")))
N = json.load(open(os.path.join(D, "novas_rotas.json")))
E = json.load(open(os.path.join(os.path.dirname(PASTA), "edital", f"rotas_{SLUG}.json")))
MUN = R["municipio"]
UF = E.get("uf", "CE")
# nome do ato: "Edital nº 35/2026", "Portaria nº 04/2026" (o campo "edital" pode vir com ou sem o tipo)
ATO = (E["edital"] if E.get("sem_dje") or re.match(r"(?i)(edital|portaria)\b", E["edital"]) else
       ("Portaria " if re.match(r"(?i)portaria", E.get("fonte", "")) else "Edital ") + E["edital"])  # estado do município (arquivo de rotas); CE nos arquivos antigos
TRE = f"TRE-{UF}"
# no CE a lista de locais veio do TRE-CE; nos demais estados, dos dados abertos do TSE
LISTA_LOCAIS = "a lista do TRE-CE e a posição de cada local publicada pelo TSE" if UF == "CE" else "a lista de locais e a posição de cada um publicadas pelo TSE"
FONTE_LOCAIS = "TRE-CE e TSE" if UF == "CE" else "TSE"
ARQ = unicodedata.normalize("NFKD", MUN).encode("ascii", "ignore").decode().replace(" ", "_")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HOJE = datetime.date.today()
esc = html.escape
num = lambda n: f"{n:,}".replace(",", ".")
km = lambda x: f"{x:.1f}".replace(".", ",")
def hm(m):
    return f"~{m} min" if m < 60 else f"~{m // 60}h{m % 60:02d}"

# ---------- números ----------
P = R["places"]
tot = sum(p["aptos"] for p in P)
rur = [p for p in P if p["rural"]]
aptos_rur = sum(p["aptos"] for p in rur)
longe = sorted([p for p in rur if (p.get("km_sede") or 0) >= 10], key=lambda p: -p["km_sede"])
sem_coord = [p for p in P if not p["coord"]]
L3 = sorted([l for l in C["locs"] if l["km_local"] >= 3], key=lambda l: -l["km_local"])
sem = [l for l in L3 if l["situacao"] == "sem rota"]
perto = [l for l in L3 if l["situacao"] == "perto"]
precisam = sem + perto
fora = C.get("paradas_fora_do_mapa", {})
n_paradas = sum(len(r["paradas"]) for r in C["rotas"].values())
SIT = {"atendida": "Atendida (até 1 km da rota)", "perto": "Rota passa perto (1–2 km)", "sem rota": "Sem rota (mais de 2 km)"}
lista = lambda xs: ", ".join(xs[:-1]) + (" e " + xs[-1] if len(xs) > 1 else (xs[0] if xs else ""))
novas_n = sum(1 for n in N if n["tipo"] == "nova")
paradas_n = sum(1 for n in N if n["tipo"] == "parada")
def desc_propostas():
    partes = []
    if novas_n: partes.append(f"{novas_n} rota{'s' if novas_n > 1 else ''} nova{'s' if novas_n > 1 else ''}")
    if paradas_n: partes.append(f"{paradas_n} parada{'s' if paradas_n > 1 else ''} extra{'s' if paradas_n > 1 else ''} em rotas do edital")
    return " e ".join(partes) or "nenhuma proposta necessária"

# ---------- mapa (SVG estático, mesmo visual aprovado) ----------
def svg_mapa():
    pts = [(l["lat"], l["lon"]) for l in C["locs"]] + [tuple(p["coord"]) for p in P if p["coord"]]
    # contorno do município (IBGE, scripts/baixar_malhas.py): entra no enquadramento e é desenhado tracejado
    aneis = []
    mal = os.path.join(RAIZ, "fontes", "ibge", "malhas", UF, f"{E.get('nome_ibge', MUN)}.geojson")
    if os.path.exists(mal):
        for f in json.load(open(mal))["features"]:
            g = f["geometry"]
            for poly in ([g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]):
                aneis.append(poly[0])
    for anel in aneis:
        pts += [(q[1], q[0]) for q in anel]
    if not aneis:  # sem contorno: o enquadramento inclui os traçados
        for r in list(C["rotas"].values()) + N:
            pts += [(q[1], q[0]) for q in r["linha"]]
    la0, la1 = min(p[0] for p in pts), max(p[0] for p in pts)
    lo0, lo1 = min(p[1] for p in pts), max(p[1] for p in pts)
    W, x0, y0 = 690, 35, 80
    k = W / (lo1 - lo0); H = (la1 - la0) * k
    X = lambda lo: x0 + (lo - lo0) * k
    Y = lambda la: y0 + (la1 - la) * k
    def path(linha, tol=0.003):
        sp = [linha[0]]
        for q in linha[1:]:
            if abs(q[0] - sp[-1][0]) + abs(q[1] - sp[-1][1]) > tol: sp.append(q)
        sp.append(linha[-1])
        return " ".join(f"{X(q[0]):.1f},{Y(q[1]):.1f}" for q in sp)
    tri = lambda x, y, s: f"{x:.1f},{y - s:.1f} {x - s * .95:.1f},{y + s * .75:.1f} {x + s * .95:.1f},{y + s * .75:.1f}"
    rad = lambda a: 3 + math.sqrt(a) / 6
    titulo = (f"{MUN}: {len(precisam)} localidades rurais precisam de transporte, e as rotas propostas para atendê-las" if precisam else
              f"{MUN}: nenhuma localidade rural fica a 3 km ou mais do local de votação")
    sub = ("Rotas do " + esc(ATO) + " e rotas propostas" if C["rotas"] else ("Rotas propostas (não há rotas publicadas no DJE)" if E.get("sem_dje") else "Rotas propostas") if N else "Locais de votação e localidades rurais") + \
          ", com percursos e distâncias pelas estradas (OpenStreetMap / IBGE / OSRM)"
    # texto mais largo que o mapa: comprime para caber nos 720 px (título e subtítulo longos)
    caber = lambda t, px: (' textLength="720" lengthAdjust="spacingAndGlyphs"' if len(re.sub(r"<[^>]+>", "", t)) * px > 720 else "")
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 {H + 212:.0f}" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="11">',
         '<rect width="100%" height="100%" fill="#fff"/>',
         f'<text x="20" y="26" font-size="15" font-weight="600" fill="#1d1d1b"{caber(titulo, 8.4)}>{esc(titulo)}</text>',
         f'<text x="20" y="46" fill="#5c5c57"{caber(sub, 5.9)}>{sub}</text>']
    CLIP = ' clip-path="url(#mun)"' if aneis else ""
    if aneis:  # traçados cortados no limite do município
        o.append('<defs><clipPath id="mun">' + "".join(f'<polygon points="{path(a, tol=0.002)}"/>' for a in aneis) + '</clipPath></defs>')
    for anel in aneis:
        o.append(f'<polygon points="{path(anel, tol=0.002)}" fill="#f6f6f2" stroke="#1d1d1b" stroke-width="1.2" stroke-dasharray="5 3" stroke-linejoin="round"/>')
    for nome, r in C["rotas"].items():
        if r["km"] > 0:
            o.append(f'<polyline points="{path(r["linha"])}" fill="none" stroke="#d1453b" stroke-width="1.8" stroke-opacity=".85" stroke-linejoin="round"{CLIP}><title>{esc(nome)}</title></polyline>')
    for n in N:
        o.append(f'<polyline points="{path(n["linha"])}" fill="none" stroke="#2f6fd6" stroke-width="2.4" stroke-dasharray="6 4" stroke-linejoin="round"{CLIP}><title>{esc(n["rota"])}</title></polyline>')
    nomes_prec = {l["nome"] for l in precisam}
    for l in C["locs"]:
        if l["km_local"] > 0 and l["nome"] not in nomes_prec:
            o.append(f'<circle cx="{X(l["lon"]):.1f}" cy="{Y(l["lat"]):.1f}" r="2.2" fill="#b9b9b2"/>')
    agg = {}
    for p in P:
        if p["coord"]:
            kk = (round(p["coord"][0], 4), round(p["coord"][1], 4))
            nome = p["osm"] or re.split(r"\s*[-,/(]", p["bairro"])[0].title() or "Sede"
            a = agg.setdefault(kk, dict(aptos=0, rural=p["rural"], nome=nome)); a["aptos"] += p["aptos"]
    rotulados = set()  # cada nome aparece uma vez só no mapa
    for (la, lo), a in agg.items():
        s = rad(a["aptos"]) + 2
        o.append(f'<polygon points="{tri(X(lo), Y(la), s)}" fill="#3fa34d" fill-opacity="{.45 if a["rural"] else .7}" stroke="#3fa34d"/>')
        if a["rural"] and a["aptos"] >= 700 and a["nome"] not in rotulados:
            rotulados.add(a["nome"])
            o.append(f'<text x="{X(lo):.1f}" y="{Y(la) + s + 11:.1f}" text-anchor="middle" fill="#5c5c57">{esc(a["nome"].replace("Sítio ", ""))}</text>')
    usados = []
    for l in sorted(precisam, key=lambda l: -l["km_local"]):
        x, y = X(l["lon"]), Y(l["lat"])
        op = ".45" if l["situacao"] == "perto" else "1"
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="#2f6fd6" fill-opacity="{op}"/>')
        txt = f'{l["nome"]} ~{km(l["km_local"])} km (fluvial)' if l.get("fluvial") else f'{l["nome"]} {km(l["km_local"])} km'
        w = len(txt) * 6.2
        dir_ = x > 560
        tx = x - 7 - w if dir_ else x + 7
        ty = y - 5
        if any(abs(ty - uy) < 12 and tx < ux + uw and ux < tx + w for ux, uy, uw in usados):
            ty = y + 15
            if any(abs(ty - uy) < 12 and tx < ux + uw and ux < tx + w for ux, uy, uw in usados):
                continue  # sem espaço: fica só o ponto (o nome está nas tabelas)
        usados.append((tx, ty, w))
        o.append(f'<text x="{tx:.1f}" y="{ty:.1f}" fill="#2f6fd6" fill-opacity="{".8" if op != "1" else "1"}" font-weight="600">{esc(txt)}</text>')
    sx, sy = X(R["sede"][1]), Y(R["sede"][0])
    o.append(f'<rect x="{sx - 5:.1f}" y="{sy - 5:.1f}" width="10" height="10" fill="#1d1d1b"/><text x="{sx + 9:.1f}" y="{sy + 18:.1f}" font-weight="600" fill="#1d1d1b">Sede de {esc(MUN)}</text>')
    h = H
    o.append(f'<line x1="35" x2="{35 + k * 5 / 111:.1f}" y1="{h + 110:.1f}" y2="{h + 110:.1f}" stroke="#8a8a84" stroke-width="2"/><text x="35" y="{h + 124:.1f}" fill="#5c5c57">5 km</text>')
    leg = [(150, 101, "line", "#d1453b", "Rota do edital (pelas estradas)"), (428, 101, "tri", "#3fa34d", "Local de votação com seções (tamanho = eleitores)"),
           (157, 124, "sq", "#1d1d1b", "Sede"), (248, 124, "dot", "#2f6fd6", "Localidade distante, sem rota (mais de 2 km)"),
           (162, 147, "small", "#b9b9b2", "Outra localidade rural"), (428, 147, "dotl", "#2f6fd6", "Rota passa a 1–2 km"),
           (150, 170, "dash", "#2f6fd6", "Rota nova ou parada extra proposta ao Juiz Eleitoral (pelas estradas)")] + \
          ([(150, 193, "lim", "#1d1d1b", "Limite do município (IBGE)")] if aneis else [])
    for x, dy, t, c, txt in leg:
        y = h + dy
        if t == "line": o.append(f'<line x1="{x}" x2="{x + 24}" y1="{y}" y2="{y}" stroke="{c}" stroke-width="2.2"/>'); tx = x + 32
        elif t == "lim": o.append(f'<line x1="{x}" x2="{x + 24}" y1="{y}" y2="{y}" stroke="{c}" stroke-width="1.2" stroke-dasharray="5 3"/>'); tx = x + 32
        elif t == "dash": o.append(f'<line x1="{x}" x2="{x + 24}" y1="{y}" y2="{y}" stroke="{c}" stroke-width="2.4" stroke-dasharray="6 4"/>'); tx = x + 32
        elif t == "tri": o.append(f'<polygon points="{tri(x, y, 7)}" fill="{c}" fill-opacity=".6" stroke="{c}"/>'); tx = x + 14
        elif t == "sq": o.append(f'<rect x="{x}" y="{y - 5}" width="10" height="10" fill="{c}"/>'); tx = 182
        elif t == "small": o.append(f'<circle cx="{x}" cy="{y}" r="2.2" fill="{c}"/>'); tx = 182
        elif t == "dotl": o.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{c}" fill-opacity=".45"/>'); tx = x + 14
        else: o.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{c}"/>'); tx = x + 10
        o.append(f'<text x="{tx}" y="{y + 4}" fill="#1d1d1b">{esc(txt)}</text>')
    o.append("</svg>")
    return "\n".join(o), H + 212

svg, svg_h = svg_mapa()
open(os.path.join(OUT, "mapa.svg"), "w").write(svg)

# ---------- texto ----------
def tabela(cab, linhas):
    return ("<table><thead><tr>" + "".join(f"<th>{c}</th>" for c in cab) + "</tr></thead><tbody>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in l) + "</tr>" for l in linhas) + "</tbody></table>")


nome_local = lambda p: p["osm"] or p["endereco"].title()
txt_longe = lista([esc(nome_local(p)) + " (" + km(p["km_sede"]) + " km)" for p in longe[:3]])
txt_sem = lista([esc(l["nome"]) + (" (sem estrada no município; provável acesso fluvial, ~" + km(l["km_local"]) + " km em linha reta)" if l.get("fluvial")
                  else " (" + km(l["km_local"]) + " km do local de votação)") for l in sem])
txt_perto = lista([esc(l["nome"]) for l in perto])
txt_semcoord = lista([esc(p["endereco"].title()) for p in sem_coord])
n_fora = sum(len(v) for v in fora.values())
txt_fora = lista([esc(s_) + " (" + lista(r_) + ")" for s_, r_ in fora.items()])
li_longe = ("<li>%d locais rurais ficam a 10 km ou mais da sede, com %s eleitores. Os mais distantes: %s.</li>" % (len(longe), num(sum(p["aptos"] for p in longe)), txt_longe)) if longe else ""
li_sem = ("<li><strong>Sem rota</strong> (mais de 2 km do percurso): %s.</li>" % txt_sem) if sem else ""
li_perto = ("<li><strong>Rota passa perto</strong> (1–2 km): %s.</li>" % txt_perto) if perto else ""
frase_semcoord = (" %d locais não foram encontrados nas duas bases: %s, com %s eleitores." % (len(sem_coord), txt_semcoord, num(sum(p["aptos"] for p in sem_coord)))) if sem_coord else ""
frase_fora = ("%d das %d paradas do edital não estão em nenhuma das duas bases e ficaram fora do traçado: %s. " % (n_fora, n_paradas, txt_fora)) if n_fora else ""
# edital_pendente: o quadro de percursos ainda não foi encontrado no DJE (não se afirma que não há rotas)
# sem rotas: ou o edital ainda não foi localizado (pendente), ou a Justiça Eleitoral dispensou o transporte (portaria)
# sem_dje: nenhuma rota publicada no DJE para o município (nem quadro, nem dispensa): todas as rotas são sugestão nossa
SEM_DJE = bool(E.get("sem_dje"))
SEM_TRANSPORTE = not E["rotas"] and not E.get("edital_pendente") and not SEM_DJE
SEM_ROTAS = ("O quadro de percursos deste município ainda não foi incorporado a este levantamento" if E.get("edital_pendente") else
             f"Não há rotas de transporte de eleitores publicadas no Diário da Justiça Eleitoral (DJE/{TRE}) para {MUN}" if SEM_DJE else
             "A Justiça Eleitoral dispensou o transporte gratuito de eleitores neste município nas Eleições 2026")
frase_rotas = (("Traçamos pelas estradas o percurso das %d rotas %s %s. %d localidades rurais distantes ficam a mais de 2 km do caminho de qualquer veículo, e outras %d ficam a 1–2 km." % (len(C["rotas"]), "da" if ATO.lower().startswith("portaria") else "do", esc(ATO), len(sem), len(perto)))
               if C["rotas"] else ("<strong>%s</strong>%s. As %d localidades rurais a 3 km ou mais do local de votação ficam sem nenhum ônibus." % (SEM_ROTAS, "" if SEM_DJE or not (E.get("observacao") or E.get("fonte")) else " (%s)" % esc(E.get("observacao") or E["fonte"]), len(sem))))
resumo = f"""<h2>Resumo</h2>
<p>Propomos ao Juiz Eleitoral da {esc(E['zona_nome'])} <strong>{desc_propostas()}</strong> no transporte gratuito de {esc(MUN)}.
{frase_rotas}</p>
<ul>
<li>{esc(MUN)} tem {num(tot)} eleitores aptos em {len(P)} locais de votação e {sum(p['secoes'] for p in P)} seções. São {len(rur)} locais rurais, com {num(aptos_rur)} eleitores ({round(100 * aptos_rur / tot)}% do total).</li>
{li_longe}
{li_sem}
{li_perto}
<li>Todas as rotas do edital são mantidas. As propostas só acrescentam percurso.</li>
</ul>"""

metodo = f"""<h2>Como a carência foi calculada</h2>
<p>Uma localidade tem carência quando fica longe do local de votação <strong>e</strong> longe do percurso dos veículos do edital. O cálculo seguiu quatro passos:</p>
<ol>
<li><strong>Localidades:</strong> usamos as {len(C['locs'])} localidades rurais de {esc(MUN)} que estão no OpenStreetMap e na base Localidades do Brasil 2022, do IBGE.</li>
<li><strong>Locais de votação:</strong> usamos {LISTA_LOCAIS} (dados abertos do eleitorado por local de votação, 2026). Onde o TSE não traz a posição, o local foi posto no ponto do sítio ou distrito do seu endereço.{frase_semcoord}</li>
<li><strong>Distância ao local de votação:</strong> calculamos a distância por estrada (OSRM) de cada localidade até o local de votação mais próximo. Analisamos as que ficam a mais de 3 km.</li>
<li><strong>Distância ao veículo:</strong> traçamos cada rota do edital pelas estradas, passando pelas paradas localizadas, e medimos a distância da localidade até o percurso mais próximo. Se a localidade aparece pelo nome como parada no edital, ela conta como atendida.</li>
</ol>
{tabela(["Localidade", "Até o local de votação (km, estrada)", "Rota mais próxima", "Até o percurso da rota (km)", "Situação"],
        [[esc(l["nome"]), km(l["km_local"]) + (" (linha reta – sem estrada; provável acesso fluvial)" if l.get("fluvial") else "")] + (([esc(l["rota_prox"]), km(l["km_rota"])] if l["km_rota"] < 1e5 else ["—", "—"]) + [SIT[l["situacao"]]] if C["rotas"] else
          ["—", "—", "Sem rota conhecida (edital ainda não incorporado)" if E.get("edital_pendente") else "Sem rota publicada no DJE" if SEM_DJE else "Sem rota (transporte dispensado pela Justiça Eleitoral)"]) for l in L3])}
<p>{frase_fora}O percurso real pode passar por mais localidades do que o traçado mostra.</p>"""

mais5 = [l["nome"] for l in C["locs"] if l["km_local"] > 5]
de3a5 = [l["nome"] for l in C["locs"] if 3 <= l["km_local"] <= 5]
ate3 = sorted(l["nome"] for l in C["locs"] if l["km_local"] < 3)
mapa_sec = f"""<h2>Mapa e localidades rurais</h2>
<p>O mapa mostra {len(C['locs'])} localidades rurais de {esc(MUN)}, o percurso das rotas do edital (vermelho) e as rotas propostas (azul tracejado).</p>
<figure>{svg}<figcaption>Locais de votação: {FONTE_LOCAIS} · localidades: OpenStreetMap e IBGE 2022 · rotas: {esc(ATO)} · distâncias por estrada: OSRM</figcaption></figure>
<p>As localidades estão agrupadas pela distância, por estrada, até o local de votação mais próximo:</p>
<ul>
<li><strong>Mais de 5 km ({len(mais5)}):</strong> {esc(lista(mais5)) or "nenhuma"}.</li>
<li><strong>De 3 a 5 km ({len(de3a5)}):</strong> {esc(lista(de3a5)) or "nenhuma"}.</li>
<li><strong>Até 3 km ou com local de votação na própria localidade ({len(ate3)}):</strong> {esc(lista(ate3))}.</li>
</ul>"""

edital_sec = (f"""<h2>Rotas da Justiça Eleitoral</h2>
<p><strong>{SEM_ROTAS}.</strong> Pesquisamos todas as edições do DJE/{TRE} publicadas desde o fim de julho de 2026. As rotas do mapa e da seção de propostas são sugestões deste levantamento.</p>""" if SEM_DJE else "") or f"""<h2>Rotas do {esc(ATO)}</h2>
<p>O edital tem {len(E['rotas'])} rotas para {esc(MUN)}. Horários: {esc(E.get('horarios', 'não informados'))}. Veículos: {esc(E.get('veiculos', 'ver edital'))}.</p>
{tabela(["Rota", "Percurso (na ordem do edital)"], [[esc(n[-2:]), esc(" – ".join(s))] for n, s in E["rotas"].items()]) if E["rotas"] else "<p><strong>" + SEM_ROTAS + ".</strong> " + esc(E.get("observacao", "")) + "</p>"}
{"<p><strong>Atenção:</strong> " + esc(E["nota_publica"]) + "</p>" if E.get("nota_publica") else ""}
<p>Fonte: {esc(E['fonte'])}.</p>"""

linhas_prop = []
for n in N:
    if n["tipo"] == "nova":
        linhas_prop.append([f"<strong>{esc(n['rota'])}</strong>", esc(" – ".join(n["seq"])), esc(", ".join(n["localidades"])), f"{km(n['km'])} km (ida e volta)", hm(n["min"])])
    else:
        linhas_prop.append([f"<strong>{esc(n['rota'])}</strong>", "desvio pelo caminho atual: " + esc(" – ".join(n["seq"])), esc(", ".join(n["localidades"])), f"+{km(n['km'])} km", "+" + hm(n["min"]).replace("~", "")])
TAB_PROP = tabela(["Proposta", "Percurso", "Localidades atendidas", "Extensão", "Tempo"], linhas_prop) if linhas_prop else ""
open(os.path.join(OUT, "propostas.html"), "w").write(TAB_PROP)  # vai também como anexo das minutas (site e Word)
prop_sec = f"""<h2>Rotas propostas</h2>
<p>As propostas atendem as {len(precisam)} localidades com carência. Onde o ônibus já passa a 1–2 km, basta uma parada extra ou um desvio na rota existente. Onde não há rota, propomos uma rota nova saindo do local de votação mais próximo. As distâncias são por estrada.</p>
{tabela(["Proposta", "Percurso", "Localidades atendidas", "Extensão", "Tempo"], linhas_prop) if linhas_prop else "<p>Nenhuma localidade precisa de rota nova.</p>"}
<p>Para as rotas novas, sugerimos os mesmos horários do edital. @@VEICULOS@@ Todas as propostas só acrescentam percurso, e nenhuma rota do edital é reduzida ou removida.</p>"""

# prefeito(a) eleito(a) em 2024 (dados abertos do TSE; eleição suplementar, quando houve, prevalece): fontes/tse/prefeitos_2024.json
_pref = {}
_pj = os.path.join(RAIZ, "fontes", "tse", "prefeitos_2024.json")
if os.path.exists(_pj):
    _sl = lambda x: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()).strip("-")
    _d = json.load(open(_pj)).get(UF, {})
    _pref = _d.get(SLUG) or _d.get(_sl(MUN)) or _d.get(_sl(E.get("nome_ibge", "") or "")) or {}
PREF_NOME = _pref.get("nome") or "[nome do(a) Prefeito(a)]"
PREF_CARGO = "Prefeita" if _pref.get("genero") == "FEMININO" else "Prefeito" if _pref else "Prefeito(a)"
sig = "".join(w[0] for w in re.findall(r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ][a-záéíóúâêôãõç]+", MUN) if w.lower() not in ("de", "do", "da"))
# tratamento: "neutro" quando não se sabe se é juiz ou juíza (minutas geradas a partir do índice de juízes)
TRAT = {"juiza": ("À Excelentíssima Senhora", "Juíza Eleitoral", "Excelentíssima Senhora Juíza"),
        "neutro": ("Ao(À) Excelentíssimo(a) Senhor(a)", "Juiz(a) Eleitoral", "Excelentíssimo(a) Senhor(a) Juiz(a)")}.get(
    E.get("tratamento"), ("Ao Excelentíssimo Senhor", "Juiz Eleitoral", "Excelentíssimo Senhor Juiz"))
if SEM_TRANSPORTE:
    ASSUNTO = f"Pedido de reconsideração da dispensa do transporte gratuito de eleitores ({E['edital']})"
    ABERTURA = (f"levantamento de localidades rurais distantes do local de votação que, com a dispensa do transporte gratuito "
                f"determinada pela {E['edital']}, ficam sem nenhum meio de transporte da Justiça Eleitoral para votar")
    PEDIDO = ("Sugerimos, respeitosamente, que Vossa Excelência reconsidere a dispensa ao menos para essas localidades, "
              "com a criação das seguintes rotas:")
    FECHO = "As rotas sugeridas atendem só as localidades mais distantes, que hoje não têm como chegar ao local de votação."
elif SEM_DJE:  # nada publicado no DJE: pede que o Juízo institua o transporte com as rotas sugeridas
    ASSUNTO = "Sugestão de rotas de transporte gratuito de eleitores da zona rural"
    ABERTURA = (f"levantamento das localidades rurais distantes do local de votação, para as quais não localizamos no Diário da "
                f"Justiça Eleitoral (DJE/{TRE}) quadro de percursos nem ato sobre o transporte de eleitores")
    PEDIDO = ("Sugerimos, respeitosamente, que Vossa Excelência avalie instituir o transporte gratuito de eleitores no 2º turno, "
              "com as seguintes rotas:")
    FECHO = ("As rotas sugeridas atendem as localidades mais distantes. Caso esse Juízo já tenha definido rotas, pedimos que "
             "estas sugestões sejam consideradas naquilo que ainda não estiver contemplado.")
elif not E["rotas"]:  # edital ainda não localizado: o pedido vale para o que ainda não estiver no quadro de percursos
    ASSUNTO = f"Sugestão de rotas para o quadro de percursos ({ATO})"
    ABERTURA = "levantamento de localidades rurais distantes do local de votação"
    PEDIDO = "Sugerimos, respeitosamente, que, naquilo que ainda não estiver contemplado no quadro de percursos, sejam incluídas:"
    FECHO = "Todas as sugestões acrescentam percurso. Nenhuma rota já definida por esse Juízo deve ser reduzida ou removida."
else:
    PEDIDO = "Sugerimos, respeitosamente:"
    FECHO = f"Todas as sugestões acrescentam percurso. Nenhuma rota do {ATO} deve ser reduzida ou removida."
    ASSUNTO = f"Sugestão de inclusão de rotas no quadro de percursos ({ATO})"
    ABERTURA = f"levantamento de localidades rurais distantes do local de votação e do percurso das rotas do {ATO}"
# veículos: extensão/parada extra usa o próprio veículo da rota do edital; rota nova usa os reservas do edital (se houver)
# ou veículos da frota municipal que a Prefeitura indicar
_reservas = [re.split(r"(?i)reservas?[^:;]*:", x)[-1].strip(" .") if re.search(r"(?i)reservas?[^:;]*:", x) else x.strip(" .")
             for x in re.split(r";|\n", E.get("veiculos") or "") if re.search(r"(?i)reserva", x)]
_frota = "o Município põe à disposição desse Juízo os seguintes veículos da frota municipal, abastecidos e com motorista: [listar modelo, placa e motorista]"
_vs = []
if E["rotas"] and len(N) > novas_n:
    _vs.append(f"As extensões e paradas extras sugeridas são feitas pelos próprios veículos das rotas do {ATO}.")
# veículos reserva com placa, um a um ("ônibus HWF5097, OCM7984" = 2 ônibus), e o porte de cada um
_PLACA = re.compile(r"\b[A-Z]{3}[- ]?\d[A-Z0-9]\d{2}\b")
def _porte(t):
    t = t.lower()
    return (1 if re.search(r"micro|volare|volary|sprinter|master|iveco", t) else 0 if re.search(r"[ôo]nibus|m\. ?benz|mercedes|\bof\b", t)
            else 2 if re.search(r"van|kombi|doblo|doblô|spin|topic", t) else 3 if re.search(r"carro|uno|logan|polo|gol\b|palio|onix|hilux|s10|pick", t) else 1)
_veics = []
for r in _reservas:
    tipo = ""
    for parte in re.split(r",|\s+e\s+", r):
        parte = parte.strip(" .")
        if not _PLACA.search(parte):
            continue
        if re.search(r"[A-Za-zÀ-ú]{3,}", _PLACA.sub("", parte)):
            tipo = re.split(r"\s*\d|\s+[A-Z]{3}", parte)[0].strip() or tipo
            _veics.append(parte)
        else:
            _veics.append(f"{tipo} {parte}".strip())
_veics.sort(key=_porte)
_novas = sorted([n for n in N if n["tipo"] == "nova"], key=lambda n: -len(n["localidades"]))
VEIC_ROTA = {n["rota"]: v for n, v in zip(_novas, _veics)}  # o maior veículo para a rota que atende mais localidades
if novas_n and VEIC_ROTA:
    falta = novas_n - len(VEIC_ROTA)
    _vs.append(f"Para as rotas novas, indicamos os veículos reserva já convocados no {ATO}, um por rota, como consta em cada item acima."
               + (f" Para as outras {falta} rota{'s' if falta > 1 else ''} nova{'s' if falta > 1 else ''}, {_frota}." if falta > 0 else ""))
elif novas_n and _reservas:
    _vs.append(f"Para as rotas novas, sugerimos os veículos reserva já convocados no {ATO}: {'; '.join(_reservas)}. "
               f"Se forem necessários outros, {_frota}.")
elif novas_n or not E["rotas"]:
    _vs.append(f"Para {'as rotas novas' if E['rotas'] else 'essas rotas'}, {_frota}.")
VEICULOS = "\n\n".join(_vs) if _vs else f"Para essas rotas, {_frota}."
# veículo de cada rota do edital ("Rota 1: ônibus SBM 9E34", "01 Ônibus Mercedes-Benz PKP-9141 (Fulano)", "04 e 05 Ônibus ..."),
# para citar nas extensões e paradas extras; só itens com placa e sem a palavra "reserva"
VEIC_EDITAL = {}
for x in re.split(r";|\n", E.get("veiculos") or ""):
    x = x.strip(" .")
    if not x or re.search(r"(?i)reserva", x) or not _PLACA.search(x):
        continue
    m = re.match(r"(?i)^\s*(?:rotas?\s*)?((?:0*\d+)(?:\s*(?:e|,|/|a)\s*0*\d+)*)\s*(?:[:=\-–)]|\s)\s*(.+)$", x)
    if not m:
        continue
    for k in re.findall(r"\d+", m.group(1)):
        VEIC_EDITAL.setdefault(int(k), re.sub(r"(?i)^(=\s*)?c[óo]digo\s+\S+\s+\S*:\s*", "", m.group(2)).strip())
def _veic_da(rota):
    k = re.search(r"\d+", rota or "")
    return VEIC_EDITAL.get(int(k.group())) if k else None
itens = []
for n in N:
    if n["tipo"] == "nova":
        itens.append(f"a criação da {n['rota']} ({' – '.join(n['seq'])})" + (f", com o veículo reserva {VEIC_ROTA[n['rota']]}" if n["rota"] in VEIC_ROTA else ""))
    else:
        _v = _veic_da(n.get("rota_edital"))
        itens.append(f"a inclusão de parada{'s' if len(n['localidades']) > 1 else ''} em {lista(n['localidades'])} na {n['rota_edital']}, mantido todo o percurso atual"
                     + (f", feita pelo próprio veículo da rota: {_v}" if _v else ""))
# no relatório, o mesmo texto da minuta (veículos dos editais), na 3ª pessoa: "a Prefeitura pode pôr à disposição"
prop_sec = prop_sec.replace("@@VEICULOS@@", esc(" ".join(_vs) if _vs else "Para essas rotas, " + _frota + ".").replace(
    "o Município põe à disposição desse Juízo", "a Prefeitura pode pôr à disposição da Justiça Eleitoral").replace(
    "[listar modelo, placa e motorista]", "a definir pela Prefeitura"))
minuta = f"""**OFÍCIO Nº ___/2026 – GAB/PM{sig.upper()}**

{MUN}/{UF}, ___ de {['janeiro','fevereiro','março','abril','maio','junho','julho','agosto','setembro','outubro','novembro','dezembro'][HOJE.month - 1]} de {HOJE.year}.

{TRAT[0]}
**{E['juiz']}**
{TRAT[1]} da {E['zona_nome']} – {E['sede_zona']}/{UF}

**Assunto:** {ASSUNTO} – 2º turno das Eleições Gerais 2026.

{TRAT[2]},

O Município de {MUN}, com fundamento na Lei nº 6.091/1974, apresenta a Vossa Excelência, para avaliação, {ABERTURA}: {lista([l['nome'] for l in precisam])}.

{PEDIDO}

""" + "\n".join(f"{i}. {t}{';' if i < len(itens) else '.'}" for i, t in enumerate(itens, 1)) + f"""

{FECHO}

{VEICULOS}

Segue anexo o levantamento completo, com distâncias e mapa.

Respeitosamente,

______________________________
{PREF_NOME}
{PREF_CARGO} Municipal de {MUN}
"""
from anonimizar import anon  # sem nomes de motoristas no material publicado
minuta = anon(minuta)
open(os.path.join(OUT, "minuta.txt"), "w").write(minuta)
minuta_html = "".join(
    ("<ol>" + "".join("<li>" + re.sub(r"^\d+\.\s", "", esc(x)) + "</li>" for x in b.split("\n")) + "</ol>") if re.match(r"\d+\.\s", b)
    else "<p>" + "<br>".join(re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(x)) for x in b.split("\n")) + "</p>"
    for b in minuta.strip().split("\n\n"))
legal = f"""<h2>Base legal e minuta do ofício</h2>
<p>A Lei nº 6.091/1974 põe os veículos dos municípios à disposição da Justiça Eleitoral para o transporte gratuito de eleitores da zona rural. Quem define percursos e horários é o Juiz Eleitoral (art. 4º). A mesma lei proíbe qualquer outro transporte de eleitores no dia da eleição (art. 5º) e define como crime fazê-lo fora dessas regras (art. 11). Por isso a Prefeitura deve se limitar a sugerir rotas e oferecer veículos. Os veículos só rodam se a Justiça Eleitoral aprovar, sob a coordenação do Cartório.</p>
<p>Antes de enviar, a assessoria jurídica do município deve revisar o texto.</p>
<blockquote>{minuta_html}</blockquote>
<p class="fontes">Fontes: {FONTE_LOCAIS}, Locais de Votação de {esc(MUN)}; {esc(E['fonte'])}; IBGE, Localidades do Brasil 2022; OpenStreetMap (localidades) e OSRM (distâncias por estrada).</p>"""

titulo = f"Transporte de Eleitores – {MUN} ({E['zona_nome'].replace(' Zona Eleitoral', ' ZE')}): proposta de novas rotas"
doc = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{esc(titulo)}</title>
<style>
@page {{ size: A4; margin: 18mm 16mm; }}
body {{ font: 10.5pt/1.5 -apple-system, Helvetica, Arial, sans-serif; color:#1d1d1b; }}
h1 {{ font: 600 20pt/1.2 Georgia, serif; margin:0 0 4px; }} .data {{ color:#5c5c57; margin:0 0 16px; }}
h2 {{ font: 600 14pt/1.3 Georgia, serif; margin:22px 0 8px; break-after:avoid; }}
table {{ border-collapse:collapse; width:100%; margin:8px 0 10px; font-size:9pt; }} th, td {{ border:1px solid #8a8a85; padding:4px 6px; text-align:left; vertical-align:top; }}
th {{ background:#f3f3ef; }} tr {{ break-inside:avoid; }}
figure {{ margin:8px 0; break-inside:avoid; }} figure svg {{ width:100%; height:auto; }} figcaption {{ color:#5c5c57; font-size:8.5pt; }}
blockquote {{ border-left:3px solid #e3e3de; margin:10px 0; padding:2px 14px; font-family: Georgia, serif; }}
.fontes {{ color:#5c5c57; font-size:8.5pt; }}
</style></head><body>
<h1>{esc(titulo)}</h1><p class="data">{HOJE.strftime('%d/%m/%Y')}</p>
{resumo}{metodo}{mapa_sec}{edital_sec}{prop_sec}{legal}
</body></html>"""
html_p = os.path.join(OUT, "relatorio.html")
doc = anon(doc)
open(html_p, "w").write(doc)

pdf = os.path.join(OUT, f"Relatorio_Transporte_Eleitores_{ARQ}.pdf")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + html_p], capture_output=True)
mapa_html = os.path.join(OUT, "mapa.html")
open(mapa_html, "w").write('<!doctype html><html><body style="margin:0">' + svg.replace("<svg ", '<svg width="1344" ', 1) + '</body></html>')
png = os.path.join(OUT, f"Mapa_{ARQ}.png")
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--screenshot={png}", f"--window-size=1344,{int(svg_h * 1344 / 760) + 2}", "file://" + mapa_html], capture_output=True)
os.remove(mapa_html)

alvo = max(sem or perto or [{"nome": "-", "km_local": 0}], key=lambda l: l["km_local"])
_nl, _np = len(sem_coord), sum(len(v) for v in fora.values())
PRELIM = " e ".join(x for x in [(f"{_nl} local de votação" if _nl == 1 else f"{_nl} locais de votação") if _nl else "",
                                 (f"{_np} parada do edital" if _np == 1 else f"{_np} paradas do edital") if _np else ""] if x)
json.dump(dict(municipio=MUN, slug=SLUG, zona=E["zona_nome"], edital=ATO, eleitores=tot, locais=len(P),
               secoes=sum(p["secoes"] for p in P), precisam=len(precisam),
               destaque=(f"{alvo['nome']} fica a {km(alvo['km_local'])} km do local de votação mais próximo e fora de qualquer rota." if sem else
                         f"As localidades que precisam de transporte já têm uma rota passando a 1–2 km." if precisam else
                         f"Nenhuma localidade rural de {MUN} fica a 3 km ou mais, por estrada, do local de votação mais próximo."),
               propostas=desc_propostas(), status="preliminar" if (E.get("edital_pendente") or sem_coord or len(sum(fora.values(), [])) > n_paradas * 0.2) else "pronto",
               atualizado=HOJE.isoformat(), vale_2turno=E.get("vale_2turno"), nota_publica=E.get("nota_publica"), sem_transporte=(E.get("observacao") if SEM_TRANSPORTE else None),
               **({"aviso": "Versão preliminar: " + PRELIM + " ainda não foram localizados no mapa."}
                  if (sem_coord or len(sum(fora.values(), [])) > n_paradas * 0.2) else
                  {"aviso": f"Versão preliminar: o quadro de percursos do edital de transporte (DJE/{TRE}) ainda não foi incorporado a este levantamento; a análise considera apenas a distância até o local de votação."} if E.get("edital_pendente") else
                  {"aviso": f"Não há rotas de transporte de eleitores publicadas no DJE/{TRE} para este município: todas as rotas do mapa são sugestões deste levantamento."} if SEM_DJE else {}), sem_dje=SEM_DJE),
          open(os.path.join(OUT, "resumo.json"), "w"), ensure_ascii=False, indent=1)
print(f"{MUN}: {len(precisam)} precisam, {len(N)} propostas -> {os.path.basename(pdf)}, {os.path.basename(png)}")
