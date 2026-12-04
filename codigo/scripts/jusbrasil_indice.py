"""Mapeia, pela busca pública de Diários do JusBrasil (sem login, sem captcha), em quais edições do DJE de cada TRE
saíram os editais de transporte de eleitores, para baixar só essas edições no DJE (1 captcha por edição).

Uso: /usr/bin/python3 scripts/jusbrasil_indice.py [UF ...]   (padrão: os 9 do Nordeste)
Precisa de rede sem VPN (o JusBrasil e os sites .jus.br bloqueiam acesso de fora do Brasil) e do Google Chrome.
Saída: fontes/dje-indice/<uf>.json  {"<data>": {"paginas": [..], "titulos": [..], "consultas": [..]}}
       fontes/dje-indice/RESUMO.md  (edições a baixar, por tribunal)
Ritmo: uma página a cada ~4 s, para não sobrecarregar o site.
"""
import html, json, os, re, subprocess, sys, time, urllib.parse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RAIZ, "fontes", "dje-indice")
os.makedirs(OUT, exist_ok=True)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
UFS = [u.upper() for u in sys.argv[1:]] or ["CE", "RN", "PB", "PE", "AL", "SE", "BA", "PI", "MA"]
TERMOS = ['"quadro geral de percursos"', '"transporte de eleitores"', '"transporte de eleitores" "segundo turno"',
          '"transporte gratuito" eleitores "zona rural"', '"6.091" transporte eleitores']


def pagina(url):
    r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-agent={UA}", "--virtual-time-budget=9000",
                        "--dump-dom", url], capture_output=True, text=True, timeout=120)
    time.sleep(4)
    return r.stdout


def texto(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
    return re.sub(r"\n\s*\n+", "\n", html.unescape(re.sub(r"<[^>]+>", "\n", s)))


for uf in UFS:
    uf_l = uf.lower()
    arq = os.path.join(OUT, f"{uf_l}.json")
    idx = json.load(open(arq)) if os.path.exists(arq) else {}
    for termo in TERMOS:
        q = f'{termo} 2026 "TRE-{uf}"'
        for p in range(1, 6):  # até 5 páginas de resultado por consulta
            url = "https://www.jusbrasil.com.br/diarios/busca?" + urllib.parse.urlencode({"q": q, "p": p})
            s = pagina(url)
            achou = sorted(set(re.findall(r"/diarios/(\d+)/(tre-[a-z]{2})(?:-eleitoral)?-(\d{2})-(\d{2})-(2026)-pg-(\d+)", s)))
            novos = 0
            for _id, trib, d, m, a, pg in achou:
                if trib != f"tre-{uf_l}":
                    continue
                data = f"{a}-{m}-{d}"
                e = idx.setdefault(data, {"paginas": [], "ids": [], "titulos": [], "consultas": []})
                if int(pg) not in e["paginas"]:
                    e["paginas"].append(int(pg)); e["ids"].append(_id); novos += 1
                if termo not in e["consultas"]:
                    e["consultas"].append(termo)
            print(f"{uf} p{p} {termo}: {len(achou)} resultados, {novos} páginas novas", flush=True)
            if not achou:
                break
    # títulos das matérias de cada edição (índice da página do diário, visível sem login)
    for data, e in sorted(idx.items()):
        if e["titulos"]:
            continue
        s = texto(pagina(f"https://www.jusbrasil.com.br/diarios/{e['ids'][0]}/x"))
        i = s.find("Matérias com publicação em")
        if i >= 0:
            bloco = s[i:s.find("Voltar ao topo", i)]
            e["titulos"] = [l.strip() for l in bloco.split("\n")[1:] if l.strip()][:400]
        json.dump(idx, open(arq, "w"), ensure_ascii=False, indent=1)
    json.dump(idx, open(arq, "w"), ensure_ascii=False, indent=1)
    print(uf, len(idx), "edições com editais de transporte", flush=True)

# resumo para o download manual
linhas = ["# Edições do DJE com editais de transporte de eleitores (mapeadas pelo JusBrasil)", ""]
for uf in UFS:
    arq = os.path.join(OUT, f"{uf.lower()}.json")
    if not os.path.exists(arq):
        continue
    idx = json.load(open(arq))
    linhas.append(f"## TRE-{uf}: {len(idx)} edições")
    for data, e in sorted(idx.items()):
        rel = [t for t in e["titulos"] if re.search(r"(?i)percurso|transporte|rota|6\.091|itiner", t)]
        linhas.append(f"- **{data[8:]}/{data[5:7]}/{data[:4]}** – páginas {', '.join(map(str, sorted(e['paginas'])))}; "
                      f"{len(rel)} matérias de transporte no índice" + (f" (ex.: {rel[0][:90]})" if rel else ""))
    linhas.append("")
open(os.path.join(OUT, "RESUMO.md"), "w").write("\n".join(linhas))
print("ok")
