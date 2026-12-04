#!/bin/sh
# Consulta o INFO ROTAS (TRE-PI) e, se o número de rotas ou de municípios com rotas mudar, guarda uma cópia nova datada.
# Uso: sh scripts/vigiar_inforotas.sh   (imprime uma linha quando houver mudança)
cd "$(dirname "$0")/.." || exit 1
D=fontes/tre-pi; H=$(date +%Y-%m-%d_%H%M)
curl -s -m 60 -A "Mozilla/5.0" "https://inforotas.tre-pi.jus.br/api/rotas?municipioId=" -o "$D/.rotas_tmp.json" || exit 0
novo=$(/usr/bin/python3 -I -c "import json;d=json.load(open('$D/.rotas_tmp.json'));print(d['total'], len({r['municipio']['nome'] for r in d['rotas']}))" 2>/dev/null) || exit 0
ult=$(ls $D/inforotas_rotas_*.json | tail -1)
velho=$(/usr/bin/python3 -I -c "import json;d=json.load(open('$ult'));print(d['total'], len({r['municipio']['nome'] for r in d['rotas']}))")
if [ "$novo" != "$velho" ]; then mv "$D/.rotas_tmp.json" "$D/inforotas_rotas_$H.json"; echo "INFO ROTAS mudou: antes $velho, agora $novo (rotas, municípios) -> $D/inforotas_rotas_$H.json"; else rm -f "$D/.rotas_tmp.json"; fi
