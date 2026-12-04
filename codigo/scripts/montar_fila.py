"""Fila de envio dos e-mails aos prefeitos: relatórios prontos primeiro (50+ localidades sem rota, depois 20+, depois o resto),
os preliminares por último. Fica de fora quem não tem o que pedir (0 localidades), e-mail da prefeitura ou do cartório.

Uso: /usr/bin/python3 scripts/montar_fila.py
Saída: logs/fila_envio.txt  (uma linha por município: "UF/slug  localidades  status")
"""
import glob, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import enviar_prefeitos as ep

CAPITAIS = {"salvador", "fortaleza", "recife", "sao-luis", "teresina", "joao-pessoa", "natal", "maceio", "aracaju"}
fila, fora = [], {"sem localidades": 0, "sem e-mail da prefeitura": 0, "sem e-mail do cartório": 0}
for f in glob.glob(os.path.join(ep.RAIZ, "zonas", "*", "*", "relatorio", "resumo.json")):
    partes = f.split(os.sep)
    alvo = f"{partes[-4][:2]}/{partes[-3]}"
    r = json.load(open(f))
    n = r.get("precisam") or 0
    if r.get("fora_escopo") or partes[-3] in CAPITAIS:
        fora["capital"] = fora.get("capital", 0) + 1; continue
    if not n:
        fora["sem localidades"] += 1; continue
    m = ep.municipio(alvo)
    if not ep.destinatarios(m["emails"])[0]:
        fora["sem e-mail da prefeitura"] += 1; continue
    if not (m["cartorio"] or {}).get("email"):
        fora["sem e-mail do cartório"] += 1; continue
    faixa = 0 if n >= 50 else 1 if n >= 20 else 2
    fila.append(((r["status"] != "pronto", faixa, -n, alvo), f"{alvo}  {n}  {r['status']}"))
fila.sort()
open(os.path.join(ep.RAIZ, "logs", "fila_envio.txt"), "w").write("\n".join(l for _, l in fila) + "\n")
print(len(fila), "na fila;", fora)
