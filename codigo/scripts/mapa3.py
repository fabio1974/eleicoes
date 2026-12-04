import json, sys

S, mun = sys.argv[1], sys.argv[2]
R = json.load(open(f"{S}/resultado.json"))[mun]
C = json.load(open(f"{S}/cobertura.json"))[mun]

FIX = {"Stio Pitanga": "Sítio Pitanga", "Stio Santa Luzia": "Sítio Santa Luzia", "Stio Itaperacema": "Sítio Itaperacema",
       "Stio Amazonas": "Sítio Amazonas", "Stio Paus Altos": "Sítio Paus Altos", "Furnalho - Distrito De Araticum": "Furnalhão (Araticum)",
       "Sitio Moitinga": "Sítio Moitinga", "Sitio Torre": "Sítio Torre", "Sitio Taboca": "Sítio Taboca"}
ROT = {"Ubajara": {"Distrito Araticum": "Araticum", "Furnalhão (Araticum)": "Furnalhão", "Chapada": "Chapada", "Sítio Torre": "Sítio Torre",
                   "Cachoeira Do Boi Morto": "Cachoeira do Boi Morto", "Distrito Jaburuna": "Jaburuna", "Distrito Nova Veneza": "Nova Veneza", "Sítio Taboca": "Taboca"},
       "Ibiapina": {"Distrito De Santo Antonio Da Pindoba": "Sto. Antônio da Pindoba", "Distrito De Alto Lindo": "Alto Lindo",
                    "Distrito De Betânia": "Betânia", "Sitio Caiçara": "Caiçara", "Sítio Santa Teresa": "Santa Teresa"}}[mun]
CLS = {"Ubajara": {"gap": {"Queimadas", "Sambaíba", "Pé do Morro", "Acaraúbas", "Alquebra"},
                   "prox": {"Ingazeira", "Japtaraca", "Catarina", "Timbaúba"}},
       "Ibiapina": {"gap": {"Cajueirinho", "Pavuna", "Monte", "Nazaré", "Morro da Onça", "Cacimbas", "Boa Vista", "São Francisco",
                            "Carnaubal", "Januário", "Algodões", "Jatiraíde", "Boa Água", "Pernambuquinho", "Benedito", "Lavagem"}, "prox": set()}}[mun]
POS = {"Ubajara": {"Catarina": "l", "Alquebra": "lb", "Timbaúba": "r", "Japtaraca": "rb", "Ingazeira": "r"},
       "Ibiapina": {"Cajueirinho": "rb", "Pavuna": "r", "Monte": "r", "Nazaré": "r", "Morro da Onça": "lb", "Cacimbas": "lb",
                    "São Francisco": "r", "Januário": "l", "Algodões": "l"}}[mun]
LABEL = {"Ubajara": lambda n, km: True,
         "Ibiapina": lambda n, km: km >= 6}[mun]

rows = []
agg = {}
for p in R["places"]:
    if not p["coord"]:
        continue
    k = (round(p["coord"][0], 4), round(p["coord"][1], 4))
    nome = FIX.get(p["bairro"].title(), p["bairro"].title())
    a = agg.setdefault(k, dict(kind="local", lat=k[0], lon=k[1], aptos=0, n=0, rural=p["rural"], nome=nome))
    a["aptos"] += p["aptos"]; a["n"] += 1
for a in agg.values():
    a["rot"] = ROT.get(a["nome"], "")
    a["id"] = f"pp{len(rows)}"
    rows.append(a)
cov = {l["nome"]: l for l in C["locs"]}
for l in R["locs"]:
    if l["km_local"] == 0:
        continue
    n = l["nome"]
    kind = "gap" if n in CLS["gap"] else "prox" if n in CLS["prox"] else "loc"
    r = dict(kind=kind, nome=n.replace("'", "’"), lat=round(l["lat"], 4), lon=round(l["lon"], 4), km=l["km_local"],
             rota=cov[n]["rota_prox"], kmr=cov[n]["km_rota"], id=f"l{len(rows)}")
    if kind != "loc":
        r["at"] = 1 if cov[n]["atendida"] else 0
        r["lab"] = 1 if LABEL(n, l["km_local"]) else 0
        if n in POS:
            r["pos"] = POS[n]
    rows.append(r)

rotas = []
for nome, line in C["linhas"].items():
    sp = [line[0]]
    for q in line[1:]:
        if abs(q[0] - sp[-1][0]) + abs(q[1] - sp[-1][1]) > 0.003:
            sp.append(q)
    sp.append(line[-1])
    rotas.append(dict(rota=nome, km=C["rotas"][nome]["km"], pts=" ".join(f"{lat:.4f},{lon:.4f}" for lon, lat in sp)))

js = lambda o: json.dumps(o, ensure_ascii=False).replace('"', "'")
s = R["sede"]
title = {"Ubajara": "Ubajara: 5 localidades distantes ficam a mais de 2 km do percurso de qualquer rota do edital",
         "Ibiapina": "Ibiapina: 6 das 16 localidades a mais de 5 km de um local de votação seguem sem rota do edital"}[mun]
sub = {"Ubajara": "Linha: percurso das rotas do edital · círculo: local de votação · azul: sem rota · azul claro: rota passa a 1–2 km",
       "Ibiapina": "Linha: percurso das 10 rotas do Edital 33/2026 · círculo: local de votação · azul: a mais de 5 km, sem rota · anel: já atendida"}[mun]
code = ("export default () => <claude.Visualize data-claude-component='mapa-" + mun.lower() + "' sources={{rows:{kind:'data', data:" + js(rows)
 + "}, rotas:{kind:'data', data:" + js(rotas) + "}, sede:{kind:'data', data:[{nome:'Sede de " + mun + "', lat:" + str(s[0]) + ", lon:" + str(s[1]) + "}]}}}>"
 "{({rows, rotas, sede, datum}) => { "
 "const rl = rotas.flatMap(t => t.pts.split(' ').map(q => q.split(',').map(Number))); const lats = rows.map(r => r.lat).concat(rl.map(q => q.at(0))), lons = rows.map(r => r.lon).concat(rl.map(q => q.at(1))); const la0 = Math.min(...lats), la1 = Math.max(...lats), lo0 = Math.min(...lons), lo1 = Math.max(...lons); "
 "const W = 690, x0 = 35, y0 = 80, k = W / (lo1 - lo0), H = (la1 - la0) * k; const X = lon => x0 + (lon - lo0) * k, Y = lat => y0 + (la1 - lat) * k; "
 "const pp = rows.filter(r => r.kind === 'local'), lc = rows.filter(r => r.kind === 'loc'), gp = rows.filter(r => r.kind === 'gap' || r.kind === 'prox'); "
 "const rad = a => 3 + Math.sqrt(a) / 6; const sd = sede.at(0); const right = r => r.pos ? r.pos.startsWith('l') : X(r.lon) > 560; const below = r => r.pos === 'lb' || r.pos === 'rb'; "
 "const path = s => s.split(' ').map(q => q.split(',').map(Number)).map(q => `${X(q.at(1))},${Y(q.at(0))}`).join(' '); "
 "const tip = r => `${r.nome}: ${r.km} km do local de votação mais próximo; percurso da ${r.rota} a ${r.kmr} km`; "
 "return <svg viewBox={`0 0 760 ${Math.round(H + 130)}`} role='img' aria-label='" + title + "' fontSize='11'>"
 "<text data-claude-text-id='title' x='20' y='26' fontSize='15' fontWeight='600' fill='var(--cds-text-primary)'>" + title + "</text>"
 "<text data-claude-text-id='sub' x='20' y='46' fill='var(--cds-text-secondary)'>" + sub + "</text>"
 "<g data-claude-anchor='rotas'>{rotas.map(t => <polyline key={t.rota} points={path(t.pts)} fill='none' stroke='var(--cds-chart-reference)' strokeWidth='1.6' strokeOpacity='0.7' strokeLinejoin='round' {...datum(t)}><title>{`${t.rota}: ${t.km} km (percurso pelas paradas localizadas)`}</title></polyline>)}</g>"
 "<g data-claude-anchor='localidades'>{lc.map(r => <circle key={r.id} cx={X(r.lon)} cy={Y(r.lat)} r='2.2' fill='var(--cds-chart-muted)' {...datum(r)}><title>{tip(r)}</title></circle>)}</g>"
 "<g data-claude-anchor='locais-votacao'>{pp.map(r => <g key={r.id}><circle cx={X(r.lon)} cy={Y(r.lat)} r={rad(r.aptos)} fill='var(--cds-chart-muted)' fillOpacity={r.rural ? 0.35 : 0.6} stroke='var(--cds-chart-axis)' strokeWidth='0.8' {...datum(r, 'aptos')}><title>{`${r.nome}: ${r.n} local(is), ${r.aptos.toLocaleString('pt-BR')} eleitores`}</title></circle>{r.rot ? <text x={X(r.lon)} y={Y(r.lat) + rad(r.aptos) + 11} textAnchor='middle' fill='var(--cds-text-secondary)'>{r.rot}</text> : null}</g>)}</g>"
 "<g data-claude-anchor='sem-atendimento'>{gp.map(r => <g key={r.id}><circle cx={X(r.lon)} cy={Y(r.lat)} r='4.5' fill={r.at ? 'var(--cds-surface, white)' : 'var(--cds-chart-categorical-1)'} stroke='var(--cds-chart-categorical-1)' strokeWidth={r.at ? 1.8 : 0} fillOpacity={r.kind === 'prox' ? 0.45 : 1} {...datum(r, 'km')}><title>{tip(r)}</title></circle>{r.lab ? <text x={right(r) ? X(r.lon) - 7 : X(r.lon) + 7} y={below(r) ? Y(r.lat) + 15 : Y(r.lat) - 5} textAnchor={right(r) ? 'end' : 'start'} fill='var(--cds-chart-categorical-1)' fillOpacity={r.kind === 'prox' || r.at ? 0.7 : 1} fontWeight={r.at ? '400' : '600'}>{r.at ? `${r.nome} ${r.km.toLocaleString('pt-BR')} km · ${r.rota}` : `${r.nome} ${r.km.toLocaleString('pt-BR')} km`}</text> : null}</g>)}</g>"
 "<g data-claude-anchor='sede'><rect x={X(sd.lon) - 5} y={Y(sd.lat) - 5} width='10' height='10' fill='var(--cds-text-primary)' {...datum(sd)}><title>{sd.nome}</title></rect><text x={X(sd.lon) + 9} y={Y(sd.lat) + 18} fontWeight='600' fill='var(--cds-text-primary)'>{sd.nome}</text></g>"
 "<g data-claude-anchor='escala'><line x1='35' x2={35 + k * 5 / 111} y1={H + 110} y2={H + 110} stroke='var(--cds-chart-axis)' strokeWidth='2'/><text data-claude-text-id='escala' x='35' y={H + 124} fill='var(--cds-text-secondary)'>5 km</text></g>"
 "</svg>; }}</claude.Visualize>;")
open(f"{S}/mapa3_{mun}.js", "w").write(code)
print(mun, len(code), sum(len(r["pts"].split()) for r in rotas))

# mesmos dados em CSV (para anexar ao doc como blob quando o código inline fica grande demais)
import csv
COLS = ["kind", "nome", "lat", "lon", "aptos", "n", "rural", "rot", "id", "km", "rota", "kmr", "lab", "pos", "at"]
NUM = {"lat", "lon", "aptos", "n", "rural", "km", "kmr", "lab", "at"}
with open(f"{S}/mapa3_{mun}_rows.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(COLS)
    for r in rows:
        w.writerow([r.get(c, 0 if c in NUM else "") for c in COLS])
with open(f"{S}/mapa3_{mun}_rotas.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["rota", "km", "pts"])
    for r in rotas:
        w.writerow([r["rota"], r["km"], r["pts"]])
