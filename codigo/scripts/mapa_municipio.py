"""Gera o código do mapa (widget claude.Visualize) no modelo aprovado.

Uso: /usr/bin/python3 mapa_municipio.py <resultado.json> <cobertura.json> <novas_rotas.json> <edital (ex.: 26/2026)> <saida.js>
Rotas do edital em vermelho, propostas em azul tracejado, locais de votação em triângulos verdes, sede em quadrado,
localidades sem rota em azul, rota a 1–2 km em azul claro, legenda no rodapé.
"""
import json, sys

RES, COB, NOV, EDITAL, OUT = sys.argv[1:6]
R, C, N = json.load(open(RES)), json.load(open(COB)), json.load(open(NOV))
MUN = R["municipio"]


def simpl(line, tol=0.009):
    sp = [line[0]]
    for q in line[1:]:
        if abs(q[0] - sp[-1][0]) + abs(q[1] - sp[-1][1]) > tol:
            sp.append(q)
    sp.append(line[-1])
    return " ".join(f"{la:.3f},{lo:.3f}" for lo, la in sp)


rows, agg = [], {}
for p in R["places"]:
    if not p["coord"]:
        continue
    k = (round(p["coord"][0], 4), round(p["coord"][1], 4))
    a = agg.setdefault(k, dict(kind="local", lat=k[0], lon=k[1], aptos=0, n=0, secoes=0, rural=p["rural"],
                               nome=(p["osm"] or (p["endereco"].title() + " (aprox.)" if p["rural"] else "Sede"))))
    a["aptos"] += p["aptos"]; a["n"] += 1; a["secoes"] += p["secoes"]
for a in agg.values():
    a["rot"] = a["nome"].replace(" (aprox.)", "").replace("Sítio ", "") if a["rural"] and a["aptos"] >= 700 else ""
    a["id"] = f"pp{len(rows)}"
    rows.append(a)
for l in C["locs"]:
    if l["km_local"] == 0:
        continue
    precisa = l["km_local"] >= 3 and l["situacao"] != "atendida"
    kind = ("gap" if l["situacao"] == "sem rota" else "prox") if precisa else "loc"
    r = dict(kind=kind, nome=l["nome"].replace("'", "’"), lat=round(l["lat"], 4), lon=round(l["lon"], 4), km=l["km_local"],
             rota=l["rota_prox"], kmr=l["km_rota"], id=f"l{len(rows)}")
    if kind != "loc":
        r["lab"] = 1 if (kind == "gap" or l["km_local"] >= 5) else 0
    rows.append(r)
rotas = [dict(rota=n, km=r["km"], pts=simpl(r["linha"])) for n, r in C["rotas"].items() if r["km"] > 0]
novas = [dict(rota=n["rota"], km=n["km"], pts=simpl([[float(q.split(",")[1]), float(q.split(",")[0])] for q in n["pts"].split()])) for n in N]
n_prec = sum(1 for r in rows if r["kind"] in ("gap", "prox"))
title = f"{MUN}: {n_prec} localidades rurais precisam de transporte, e as rotas propostas para atendê-las"
sub = f"Rotas do Edital nº {EDITAL} e rotas propostas, com percursos e distâncias pelas estradas (OpenStreetMap / IBGE / OSRM)"
js = lambda o: json.dumps(o, ensure_ascii=False).replace('"', "'")
s = R["sede"]
code = ("export default () => <claude.Visualize data-claude-component='mapa-" + __import__("unicodedata").normalize("NFKD", MUN).encode("ascii", "ignore").decode().lower().replace(" ", "-") + "' sources={{rows:{kind:'data', data:" + js(rows)
 + "}, rotas:{kind:'data', data:" + js(rotas) + "}, novas:{kind:'data', data:" + js(novas)
 + "}, sede:{kind:'data', data:[{nome:'Sede de " + MUN + "', lat:" + str(s[0]) + ", lon:" + str(s[1]) + "}]}}}>"
 "{({rows, rotas, novas, sede, datum}) => { "
 "const rl = rotas.concat(novas).flatMap(t => t.pts.split(' ').map(q => q.split(',').map(Number))); const lats = rows.map(r => r.lat).concat(rl.map(q => q.at(0))), lons = rows.map(r => r.lon).concat(rl.map(q => q.at(1))); "
 "const la0 = Math.min(...lats), la1 = Math.max(...lats), lo0 = Math.min(...lons), lo1 = Math.max(...lons); "
 "const W = 690, x0 = 35, y0 = 80, k = W / (lo1 - lo0), H = (la1 - la0) * k; const X = lon => x0 + (lon - lo0) * k, Y = lat => y0 + (la1 - lat) * k; "
 "const pp = rows.filter(r => r.kind === 'local'), lc = rows.filter(r => r.kind === 'loc'), gp = rows.filter(r => r.kind === 'gap' || r.kind === 'prox'); "
 "const rad = a => 3 + Math.sqrt(a) / 6; const tri = (x, y, s) => `${x},${y - s} ${x - s * 0.95},${y + s * 0.75} ${x + s * 0.95},${y + s * 0.75}`; const sd = sede.at(0); "
 "const right = r => X(r.lon) > 560; const path = s => s.split(' ').map(q => q.split(',').map(Number)).map(q => `${X(q.at(1))},${Y(q.at(0))}`).join(' '); "
 "const tip = r => `${r.nome}: ${r.km} km do local de votação mais próximo; percurso da ${r.rota} a ${r.kmr} km`; "
 "return <svg viewBox={`0 0 760 ${Math.round(H + 190)}`} role='img' aria-label='" + title + "' fontSize='11'>"
 "<text data-claude-text-id='title' x='20' y='26' fontSize='15' fontWeight='600' fill='var(--cds-text-primary)'>" + title + "</text>"
 "<text data-claude-text-id='sub' x='20' y='46' fill='var(--cds-text-secondary)'>" + sub + "</text>"
 "<g data-claude-anchor='rotas'>{rotas.map(t => <polyline key={t.rota} points={path(t.pts)} fill='none' stroke='var(--cds-chart-status-critical)' strokeWidth='1.8' strokeOpacity='0.85' strokeLinejoin='round' {...datum(t)}><title>{`${t.rota}: ${t.km} km (percurso pelas paradas localizadas)`}</title></polyline>)}</g>"
 "<g data-claude-anchor='rotas-novas'>{novas.map(t => <polyline key={t.rota} points={path(t.pts)} fill='none' stroke='var(--cds-chart-categorical-1)' strokeWidth='2.4' strokeDasharray='6 4' strokeLinejoin='round' {...datum(t)}><title>{`${t.rota}: ${t.km} km (proposta)`}</title></polyline>)}</g>"
 "<g data-claude-anchor='localidades'>{lc.map(r => <circle key={r.id} cx={X(r.lon)} cy={Y(r.lat)} r='2.2' fill='var(--cds-chart-muted)' {...datum(r)}><title>{tip(r)}</title></circle>)}</g>"
 "<g data-claude-anchor='locais-votacao'>{pp.map(r => <g key={r.id}><polygon points={tri(X(r.lon), Y(r.lat), rad(r.aptos) + 2)} fill='var(--cds-chart-status-good)' fillOpacity={r.rural ? 0.45 : 0.7} stroke='var(--cds-chart-status-good)' strokeWidth='1' {...datum(r, 'aptos')}><title>{`${r.nome}: ${r.n} local(is), ${r.secoes} seções, ${r.aptos.toLocaleString('pt-BR')} eleitores`}</title></polygon>{r.rot ? <text x={X(r.lon)} y={Y(r.lat) + rad(r.aptos) + 13} textAnchor='middle' fill='var(--cds-text-secondary)'>{r.rot}</text> : null}</g>)}</g>"
 "<g data-claude-anchor='sem-atendimento'>{gp.map(r => <g key={r.id}><circle cx={X(r.lon)} cy={Y(r.lat)} r='4.5' fill='var(--cds-chart-categorical-1)' fillOpacity={r.kind === 'prox' ? 0.45 : 1} {...datum(r, 'km')}><title>{tip(r)}</title></circle>{r.lab ? <text x={right(r) ? X(r.lon) - 7 : X(r.lon) + 7} y={Y(r.lat) - 5} textAnchor={right(r) ? 'end' : 'start'} fill='var(--cds-chart-categorical-1)' fillOpacity={r.kind === 'prox' ? 0.75 : 1} fontWeight='600'>{`${r.nome} ${r.km.toLocaleString('pt-BR')} km`}</text> : null}</g>)}</g>"
 "<g data-claude-anchor='sede'><rect x={X(sd.lon) - 5} y={Y(sd.lat) - 5} width='10' height='10' fill='var(--cds-text-primary)' {...datum(sd)}><title>{sd.nome}</title></rect><text x={X(sd.lon) + 9} y={Y(sd.lat) + 18} fontWeight='600' fill='var(--cds-text-primary)'>{sd.nome}</text></g>"
 "<g data-claude-anchor='legenda'><line x1='150' x2='174' y1={H + 101} y2={H + 101} stroke='var(--cds-chart-status-critical)' strokeWidth='2.2'/><text data-claude-text-id='leg-rota' x='182' y={H + 105} fill='var(--cds-text-primary)'>Rota do edital (pelas estradas)</text>"
 "<polygon points={tri(428, H + 101, 7)} fill='var(--cds-chart-status-good)' fillOpacity='0.6' stroke='var(--cds-chart-status-good)' strokeWidth='1'/><text data-claude-text-id='leg-local' x='442' y={H + 105} fill='var(--cds-text-primary)'>Local de votação com seções (tamanho = eleitores)</text>"
 "<rect x='157' y={H + 119} width='10' height='10' fill='var(--cds-text-primary)'/><text data-claude-text-id='leg-sede' x='182' y={H + 128} fill='var(--cds-text-primary)'>Sede</text>"
 "<circle cx='248' cy={H + 124} r='4.5' fill='var(--cds-chart-categorical-1)'/><text data-claude-text-id='leg-gap' x='258' y={H + 128} fill='var(--cds-text-primary)'>Localidade distante, sem rota (mais de 2 km)</text>"
 "<circle cx='162' cy={H + 147} r='2.2' fill='var(--cds-chart-muted)'/><text data-claude-text-id='leg-loc' x='182' y={H + 151} fill='var(--cds-text-primary)'>Outra localidade rural</text>"
 "<circle cx='428' cy={H + 147} r='4.5' fill='var(--cds-chart-categorical-1)' fillOpacity='0.45'/><text data-claude-text-id='leg-prox' x='442' y={H + 151} fill='var(--cds-text-primary)'>Rota passa a 1–2 km</text>"
 "<line x1='150' x2='174' y1={H + 170} y2={H + 170} stroke='var(--cds-chart-categorical-1)' strokeWidth='2.4' strokeDasharray='6 4'/><text data-claude-text-id='leg-nova' x='182' y={H + 174} fill='var(--cds-text-primary)'>Rota, extensão ou parada proposta ao Juiz Eleitoral (pelas estradas)</text></g>"
 "<g data-claude-anchor='escala'><line x1='35' x2={35 + k * 5 / 111} y1={H + 110} y2={H + 110} stroke='var(--cds-chart-axis)' strokeWidth='2'/><text data-claude-text-id='escala' x='35' y={H + 124} fill='var(--cds-text-secondary)'>5 km</text></g>"
 "</svg>; }}</claude.Visualize>;")
open(OUT, "w").write(code)
print(len(code), "caracteres;", n_prec, "localidades precisam;", len(rotas), "rotas do edital;", len(novas), "propostas")
