#!/bin/sh
# Processa todos os municípios de um estado em N processos paralelos (servidor de rotas local, se estiver no ar).
# Uso: sh scripts/rodar_estado.sh <UF> [N=6] [todos|rotas]   — "todos" refaz também os que já têm relatório;
#      "rotas" refaz só os que têm edital (os pendentes não vão ao ar);
#      "novos" refaz só os que têm edital novo ou alterado desde o último relatório
cd "$(dirname "$0")/.."
UF=$(echo "$1" | tr a-z A-Z); N=${2:-6}
L=logs/proc_${UF}_lista.txt
for f in zonas/$UF-*/edital/rotas_*.json; do
  s=$(basename "$f" .json); s=${s#rotas_}
  [ "$s" = "extraidas" ] && continue
  if [ "$3" = "rotas" ]; then grep -q '"edital_pendente": true' "$f" || echo "$s"; continue; fi
  if [ "$3" = "novos" ]; then  # com edital e sem relatório, ou com relatório mais velho que o edital
    grep -q '"edital_pendente": true' "$f" && continue
    case "$UF:$s" in CE:ubajara|CE:ibiapina|CE:tiangua) continue;; esac  # manuais: nunca reprocessar
    r=$(ls zonas/$UF-*/$s/relatorio/resumo.json 2>/dev/null | head -1)
    if [ -z "$r" ] || [ "$f" -nt "$r" ]; then echo "$s"; fi
    continue
  fi
  if [ "$3" = "todos" ] || ! ls zonas/$UF-*/$s/relatorio/resumo.json >/dev/null 2>&1; then echo "$s"; fi
done | sort -u > "$L"
echo "$UF: $(wc -l < "$L" | tr -d ' ') municípios em $N processos"
k=0
while [ $k -lt $N ]; do
  awk -v n=$N -v k=$k 'NR % n == k' "$L" | xargs /usr/bin/python3 scripts/processar.py --uf=$UF > logs/proc_${UF}_$k.log 2>&1 &
  k=$((k+1))
done
wait
grep -h "^ERRO\|processados" logs/proc_${UF}_*.log
