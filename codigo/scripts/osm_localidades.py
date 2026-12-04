"""Extrai do arquivo do OpenStreetMap (Geofabrik) as localidades e os pontos de referência usados na análise,
no mesmo formato da resposta do Overpass, para não depender do serviço público.

Uso (num contêiner com pyosmium, a partir da pasta do projeto):
  docker run --rm -v "$PWD:/w" -w /w python:3.11-slim sh -c "pip -q install osmium && python scripts/osm_localidades.py fontes/osm/nordeste-latest.osm.pbf fontes/osm/localidades_nordeste.json"
Saída: {"elements": [{type, id, lat, lon, tags}, ...]}  (áreas com o ponto médio dos nós em "center")
Filtro igual ao da consulta Overpass de processar.py: place=city|town|village|hamlet|isolated_dwelling|locality|neighbourhood|suburb|farm
(só nós) e amenity=school|clinic|community_centre com nome (nós, vias e relações com centro aproximado).
"""
import json, sys
import osmium

PBF, OUT = sys.argv[1], sys.argv[2]
PLACES = {"city", "town", "village", "hamlet", "isolated_dwelling", "locality", "neighbourhood", "suburb", "farm"}
AMEN = {"school", "clinic", "community_centre"}
GUARDA = ("name", "place", "amenity")


class H(osmium.SimpleHandler):
    def __init__(self):
        super().__init__()
        self.el = []

    def node(self, n):
        t = n.tags
        if t.get("place") in PLACES or (t.get("amenity") in AMEN and "name" in t):
            self.el.append(dict(type="node", id=n.id, lat=n.location.lat, lon=n.location.lon,
                                tags={k: t[k] for k in GUARDA if k in t}))

    def way(self, w):
        t = w.tags
        if t.get("amenity") in AMEN and "name" in t:
            pts = [(nd.lat, nd.lon) for nd in w.nodes if nd.location.valid()]
            if pts:
                self.el.append(dict(type="way", id=w.id, center=dict(lat=sum(p[0] for p in pts) / len(pts), lon=sum(p[1] for p in pts) / len(pts)),
                                    tags={k: t[k] for k in GUARDA if k in t}))


h = H()
h.apply_file(PBF, locations=True, idx="flex_mem")
json.dump({"elements": h.el}, open(OUT, "w"))
print(len(h.el), "elementos")
