"""Baixa as edições do DJE dos TREs do Nordeste (link público de download, sem captcha) e extrai o texto.

Uso: /usr/bin/python3 scripts/baixar_dje.py [UF ...]      (padrão: os 9 do Nordeste)
Saída: fontes/dje/<UF>/<nº>.pdf e <nº>.txt (pdftotext -layout); fontes/dje/<UF>/novas.txt lista as baixadas nesta rodada.
Começa na edição 130/2026 (fim de julho) e para depois de 3 números seguidos sem edição além da última conhecida.
Um pedido por vez, com pausa de 1 s.
"""
import os, subprocess, sys, time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UFS = [u.upper() for u in sys.argv[1:]] or ["CE", "RN", "PB", "PE", "AL", "SE", "BA", "PI", "MA"]
URL = "https://dje-rest.tse.jus.br/dje/rest/downloadDiario?tribunal={uf}&numDiario={n}&anoDiario=2026"
INICIO, FOLGA = 130, 3

for uf in UFS:
    pasta = os.path.join(RAIZ, "fontes", "dje", uf)
    os.makedirs(pasta, exist_ok=True)
    tem = {int(f[:-4]) for f in os.listdir(pasta) if f.endswith(".pdf")}
    novas, vazias, n = [], 0, INICIO
    while vazias < FOLGA or n <= max(tem | {0}):
        pdf = os.path.join(pasta, f"{n}.pdf")
        if n in tem:
            vazias = 0
        else:
            tmp = pdf + ".part"
            r = subprocess.run(["curl", "-s", "-m", "120", "-o", tmp, "-w", "%{http_code}", URL.format(uf=uf, n=n)],
                               capture_output=True, text=True)
            ok = r.stdout == "200" and os.path.exists(tmp) and os.path.getsize(tmp) > 1000
            if ok:
                os.rename(tmp, pdf)
                subprocess.run(["pdftotext", "-layout", pdf, pdf[:-4] + ".txt"], capture_output=True)
                novas.append(n); vazias = 0
            else:
                if os.path.exists(tmp):
                    os.remove(tmp)
                if n > max(tem | {0}):
                    vazias += 1
            time.sleep(1)
        n += 1
    with open(os.path.join(pasta, "novas.txt"), "w") as f:
        f.write("\n".join(map(str, novas)))
    print(f"{uf}: {len(novas)} edições novas" + (f" ({novas[0]}–{novas[-1]})" if novas else ""), flush=True)
