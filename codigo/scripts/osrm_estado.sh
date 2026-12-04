#!/bin/sh
# Monta, para um estado, o recorte do mapa do Nordeste, o servidor de rotas OSRM local e as localidades do OSM.
# Uso: sh scripts/osrm_estado.sh <UF>      (precisa de fontes/ibge/malhas/<UF>/ e fontes/osm/nordeste-latest.osm.pbf)
# Saída: fontes/osm/<uf>/<uf>.osm.pbf, <uf>.osrm*, fontes/osm/<uf>/localidades.json
#        e o contêiner osrm-<uf> respondendo em http://localhost:<porta> (porta em fontes/osm/portas.txt)
set -e
UF=$(echo "$1" | tr a-z A-Z); uf=$(echo "$UF" | tr A-Z a-z)
cd "$(dirname "$0")/.."
D=fontes/osm/$uf; mkdir -p "$D"
PORTA=$(grep "^$UF " fontes/osm/portas.txt | cut -d' ' -f2)
BBOX=$(/usr/bin/python3 -I -c "
import json, glob
xs, ys = [], []
for f in glob.glob('fontes/ibge/malhas/$UF/*.geojson'):
    for ft in json.load(open(f))['features']:
        g = ft['geometry']
        for p in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
            for x, y in p[0]: xs.append(x); ys.append(y)
m = 0.25  # ~25 km de folga: estradas que passam pelo estado vizinho
print(f'{min(xs)-m:.3f},{min(ys)-m:.3f},{max(xs)+m:.3f},{max(ys)+m:.3f}')")
I=ghcr.io/project-osrm/osrm-backend:v5.27.1
echo "$UF bbox $BBOX porta $PORTA"
docker run --rm -v "$PWD/fontes/osm:/data" debian:bookworm-slim sh -c \
  "apt-get -qq update >/dev/null && apt-get -qq install -y osmium-tool >/dev/null && osmium extract -b $BBOX /data/nordeste-latest.osm.pbf -o /data/$uf/$uf.osm.pbf --overwrite"
docker run --rm -v "$PWD/$D:/data" $I osrm-extract -p /opt/car.lua /data/$uf.osm.pbf > "$D/build.log" 2>&1
docker run --rm -v "$PWD/$D:/data" $I osrm-partition /data/$uf.osrm >> "$D/build.log" 2>&1
docker run --rm -v "$PWD/$D:/data" $I osrm-customize /data/$uf.osrm >> "$D/build.log" 2>&1
docker rm -f "osrm-$uf" >/dev/null 2>&1 || true
docker run -d --name "osrm-$uf" --restart unless-stopped -p "$PORTA:5000" -v "$PWD/$D:/data" $I \
  osrm-routed --algorithm mld --max-table-size 10000 /data/$uf.osrm >/dev/null
docker run --rm -v "$PWD:/w" -w /w python:3.11-slim sh -c \
  "apt-get -qq update >/dev/null && apt-get -qq install -y libexpat1 >/dev/null && pip -q install osmium 2>/dev/null && python scripts/osm_localidades.py $D/$uf.osm.pbf $D/localidades.json"
echo "$UF pronto: http://localhost:$PORTA"
