"""Índice de juízes e sedes das zonas eleitorais do Ceará, a partir dos DJEs baixados (fontes/dje-tre-ce/*.pdf).
Procura a fórmula dos editais: "Dr(a) NOME, Juiz(Juíza) da Nª Zona Eleitoral, CIDADE/CE" e fica com a mais recente.

Uso: /usr/bin/python3 scripts/indexar_juizes.py
Saída: fontes/tre-ce/juizes_zonas.json  {zona: {juiz, sede, dje}}
"""
import glob, json, os, re, subprocess

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAT = re.compile(r"Dr\(a\)\s+([A-ZÀ-Ü][A-ZÀ-Ü' .]+?)\s*,\s*Juiz\(Ju[ií]za\)\s+da\s+0?(\d{1,3})ª\s+Zona\s+Eleitoral\s*,\s*([A-ZÀ-Üa-zà-ü' ]+?)\s*/\s*CE", re.S)
import csv, unicodedata
chave = lambda x: re.sub(r"[^a-z]", "", unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower())
MUNS = {chave(r["nome_municipio"]): r["nome_municipio"] for r in csv.DictReader(open(os.path.join(RAIZ, "fontes", "tse", "municipios_tse.csv"))) if r["uf"] == "CE"}
MIN = {"de", "da", "do", "dos", "das", "e"}


def titulo(nome):
    return " ".join(w.lower() if w.lower() in MIN else w.capitalize() for w in nome.split())


def sede_ok(x):  # "S Obral" -> "Sobral", "Juazeiro D Norte" -> "Juazeiro do Norte" (pelo nome oficial do TSE)
    k = chave(x)
    if k in MUNS:
        return titulo(MUNS[k].title())
    k2 = next((m for m in MUNS if m.replace("do", "d") == k.replace("do", "d")), None)
    return titulo(MUNS[k2].title()) if k2 else x


def nome_ok(x):  # "Joyce S Ampaio" -> "Joyce Sampaio"; tira o "Dr" repetido
    x = re.sub(r"(?i)^Dr\.?\s+", "", x.strip())
    x = re.sub(r"\b([A-ZÀ-Ü]) ([A-ZÀ-Ü]{2,})\b", lambda m: m.group(1) + m.group(2) if m.group(1) != "E" else m.group(0), x)
    return titulo(x)


idx = {}
for f in sorted(glob.glob(os.path.join(RAIZ, "fontes", "dje-tre-ce", "dje_tre-ce_*.pdf"))):
    t = re.sub(r"\s+", " ", subprocess.run(["pdftotext", f, "-"], capture_output=True, text=True).stdout)
    for nome, z, sede in PAT.findall(t):
        nome, sede = nome_ok(nome), sede_ok(sede)
        idx[str(int(z))] = dict(juiz=nome, sede=sede, dje=os.path.basename(f))  # arquivos em ordem de edição: fica o mais recente
json.dump(idx, open(os.path.join(RAIZ, "fontes", "tre-ce", "juizes_zonas.json"), "w"), ensure_ascii=False, indent=1)
print(len(idx), "zonas com juiz identificado")
for z in sorted(idx, key=int):
    print(f"{z:>4}ª {idx[z]['juiz']:<45} {idx[z]['sede']}")
