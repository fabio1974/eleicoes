#!/bin/zsh
# uso: ba_r2_fetch.sh <url> <arquivo_saida>
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --user-agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36" --virtual-time-budget=8000 --dump-dom "$1" > "$2" 2>/dev/null
sleep 3
