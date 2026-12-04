import json, sys, time, urllib.request
D = sys.argv[1]
R = json.load(open(f"{D}/resultado.json"))
F = {"Cachoeira@W": (-3.8818405, -41.0146283), "Tabocas": (-3.81964, -40.96467)}
def c(m, n):
    if n == "SEDE": return tuple(R[m]["sede"])
    if n in F: return F[n]
    for l in R[m]["locs"]:
        if l["nome"] == n: return (l["lat"], l["lon"])
    raise KeyError(n)
PROP = {
 "Ubajara": {
  "Rota 08 (nova)": ["Cachoeira@W", "Japtaraca", "Ingazeira", "Queimadas"],
  "Rota 09 (nova)": ["Chapada", "Alquebra", "Pé do Morro", "Sambaíba", "Acaraúbas", "Fornalhão"],
  "Extensão da Rota 04": ["Itaperalima", "Gavião", "Catarina", "São Félix", "São Luís"],
  "Parada extra na Rota 03": ["Laranjeiras", "Catarina"],
  "Parada extra na Rota 07": ["Fornalhão", "Timbaúba", "Araticum"],
  "Desvio da Rota 05": ["Nova Veneza", "Japtaraca", "Ingazeira", "Jatobá"]},
 "Ibiapina": {
  "Rota A – Sertão oeste": ["Santo Antônio da Pindoba", "Algodões", "Cajueirinho", "Pavuna", "Monte", "Nazaré", "Santo Antônio da Pindoba"],
  "Rota B – Sul / Centro-oeste": ["Alto Lindo", "Angelim", "Alagoinha", "Januário", "Cacimbas", "Sítio Jurema Norte"],
  "Rota C – Leste": ["SEDE", "Morro da Onça", "Boa Vista", "Jatiraíde", "Carnaubal", "Barro Vermelho", "Flechado", "Caiçara", "SEDE"],
  "Rota D – Norte": ["SEDE", "Pernambuquinho", "Benedito", "Boa Água", "São Francisco", "Lavagem", "São Domingos", "SEDE"]},
}
out = {}
for m, rs in PROP.items():
    out[m] = []
    for nome, seq in rs.items():
        pts = [c(m, n) for n in seq]
        u = "https://router.project-osrm.org/route/v1/driving/" + ";".join(f"{p[1]},{p[0]}" for p in pts) + "?overview=full&geometries=geojson"
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "claude-transport-analysis"}), timeout=60))
        r = d["routes"][0]; line = r["geometry"]["coordinates"]
        sp = [line[0]]
        for q in line[1:]:
            if abs(q[0] - sp[-1][0]) + abs(q[1] - sp[-1][1]) > 0.004: sp.append(q)
        sp.append(line[-1])
        out[m].append({"rota": nome, "km": round(r["distance"] / 1000, 1), "pts": " ".join(f"{lat:.4f},{lon:.4f}" for lon, lat in sp)})
        print(m, nome, out[m][-1]["km"], len(sp)); time.sleep(1)
json.dump(out, open(f"{D}/novas_rotas.json", "w"), ensure_ascii=False)
for m in out:
    open(f"{D}/novas_{m}.js", "w").write(json.dumps(out[m], ensure_ascii=False).replace('"', "'"))
