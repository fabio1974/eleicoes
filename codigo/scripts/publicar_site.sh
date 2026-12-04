#!/bin/sh
# Reconstrói o site a partir de zonas/*/*/relatorio/ e publica em https://fabio1974.github.io/eleicoes/
# Uso: sh scripts/publicar_site.sh "mensagem do commit" [zerar]
#      "zerar" troca o histórico do repositório por um commit único com o site atual (o repositório não passa de 1 GB)
# Só uma publicação por vez (trava em logs/.publicando); se outra estiver rodando, esta desiste.
set -e
cd "$(dirname "$0")/.."
TRAVA="$PWD/logs/.publicando"
mkdir "$TRAVA" 2>/dev/null || { echo "Outra publicação em andamento; esta foi ignorada."; exit 0; }
trap 'rmdir "$TRAVA"' EXIT
/usr/bin/python3 -I scripts/montar_site.py
cd site
if [ "$2" = "zerar" ]; then
  git checkout -q --orphan novo
  git add -A
  git commit -q -m "${1:-Site atual}"
  git branch -D main -q
  git branch -m main
  git -c http.postBuffer=524288000 push -q -f origin main
  git reflog expire --expire=now --all && git gc -q --prune=now
else
  git add -A
  git commit -q -m "${1:-Atualiza relatórios}" || true
  # envia também o que ficou para trás num envio que falhou (rede)
  if [ -z "$(git log --oneline origin/main..main 2>/dev/null)" ]; then echo "Nada mudou no site."; exit 0; fi
  git -c http.postBuffer=524288000 push -q origin main
fi
echo "Publicado. O GitHub Pages leva cerca de 1 minuto para atualizar: https://fabio1974.github.io/eleicoes/"
