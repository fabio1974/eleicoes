#!/bin/sh
# Copia o PDF de cada município publicável para relatorios/<UF>/ (para baixar e enviar às prefeituras).
# Município sem as rotas do edital ("edital_pendente") não entra, como no site.
cd "$(dirname "$0")/.." || exit 1
n=0
for f in zonas/*-*/*/relatorio/Relatorio_Transporte_Eleitores_*.pdf; do
  z=$(echo "$f" | cut -d/ -f2); uf=${z%%-*}; s=$(echo "$f" | cut -d/ -f3)
  e="zonas/$z/edital/rotas_$s.json"
  if [ -f "$e" ] && grep -q '"edital_pendente": true' "$e"; then continue; fi
  mkdir -p "relatorios/$uf" && cp "$f" "relatorios/$uf/" && n=$((n+1))
done
echo "$n relatórios em relatorios/<UF>/"
