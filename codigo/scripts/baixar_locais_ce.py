"""Descobre a(s) zona(s) eleitoral(is) de cada município do Ceará e baixa os locais de votação do TRE-CE.

Uso: /usr/bin/python3 scripts/baixar_locais_ce.py
Saída: fontes/tre-ce/locais/<codigo_tse>_<slug>.csv (uma linha por local, com a coluna zona)
       fontes/tre-ce/municipios_zonas.json  {codigo_tse: {municipio, slug, zonas: [..], locais, eleitores}}
Retoma de onde parou: municípios já baixados são pulados.
"""
import csv, html, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(RAIZ, "fontes", "tre-ce", "locais")
os.makedirs(OUT, exist_ok=True)
URL = "https://apps.tre-ce.jus.br/CartorioEleitoral/LocaisMunicipioController.do?municipio={cod}&zona={z}&nomeMunicipio={nome}"
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()).strip("-")


def baixa(cod, nome, z):
    u = URL.format(cod=cod, z=z, nome=urllib.parse.quote(nome))
    for _ in range(3):
        try:
            t = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read().decode("latin1")
            break
        except Exception:
            time.sleep(2)
    else:
        return None
    linhas = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        c = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", "", x))).strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
        if len(c) >= 7 and c[0].isdigit():
            linhas.append(c[:7] + [str(z)])
    return linhas


def municipio(row):
    cod, nome = row["codigo_tse"], row["nome_municipio"]
    arq = os.path.join(OUT, f"{cod}_{slug(nome)}.csv")
    if os.path.exists(arq):
        return cod, None
    achou, zonas = [], []
    grande = ELEITORES.get(cod, 0) > 100000  # cidades grandes têm várias zonas: varre todas
    for z in range(1, 126):
        l = baixa(cod, nome, z)
        if l:
            achou += l; zonas.append(z)
        elif zonas and not grande and z > zonas[-1] + 2:
            break  # município pequeno: a zona já foi achada (confere as 2 seguintes e para)
    w = csv.writer(open(arq, "w"))
    w.writerow(["cod", "local", "endereco", "bairro", "cep", "aptos", "secoes", "zona"])
    w.writerows(achou)
    return cod, dict(municipio=nome, slug=slug(nome), zonas=zonas, locais=len(achou), eleitores=sum(int(x[5]) for x in achou))


_rp = os.path.join(RAIZ, "fontes", "tse", "presidente_1t_2026_ce.json")
ELEITORES = {k: v["eleitores"] for k, v in json.load(open(_rp)).items()} if os.path.exists(_rp) else {}
rows = [r for r in csv.DictReader(open(os.path.join(RAIZ, "fontes", "tse", "municipios_tse.csv"))) if r["uf"] == "CE"]
idx_p = os.path.join(RAIZ, "fontes", "tre-ce", "municipios_zonas.json")
idx = json.load(open(idx_p)) if os.path.exists(idx_p) else {}
with ThreadPoolExecutor(max_workers=20) as ex:
    for n, (cod, info) in enumerate(ex.map(municipio, rows), 1):
        if info:
            idx[cod] = info
            json.dump(idx, open(idx_p, "w"), ensure_ascii=False, indent=1)
            print(f"{n}/{len(rows)} {info['municipio']}: zonas {info['zonas']}, {info['locais']} locais", flush=True)
print("fim:", len(idx), "municípios no índice")
