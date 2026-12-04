"""Juiz(a) e sede de cada zona eleitoral, pelos atos do DJE (fontes/dje/<UF>/*.txt), para todos os estados.

Formatos aceitos:
  NOME EM MAIÚSCULAS\\nJuíza Eleitoral da 032ª ZE            (assinatura; a cidade vem da linha "Cidade, dd de mês de aaaa.")
  Dr(a). Nome, Juiz(a) Eleitoral da 132ª Zona Eleitoral, Município de Cidade/UF
Fica o ato mais recente (edições em ordem numérica).

Uso: /usr/bin/python3 scripts/juizes_dje.py
Saída: fontes/contatos/juizes.json  {"BA-032": {"nome", "genero": "F"|"M", "sede", "fonte"}}
"""
import glob, json, os, re

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN = {"de", "da", "do", "dos", "das", "e"}
ASSIN = re.compile(r"(?:^|\n)([A-ZÀ-Ü][A-ZÀ-Ü' .]{6,80})\n\s*(Ju[ií]za?)\s+Eleitoral\s+(?:da|-|–)?\s*0*(\d{1,3})[ªa]?\s*(?:ZE|Zona)", re.M)
CIDADE = re.compile(r"\n([A-ZÀ-Üa-zà-ü' -]{3,40}),\s*\d{1,2}\s+de\s+[a-zç]+\s+de\s+20\d\d\.?\s*$")
TEXTO = re.compile(r"Dr[a]?\.?\s+([A-ZÀ-Ü][\wÀ-ü' .]{5,80}?),\s*(Ju[ií]za?)\s+Eleitoral\s+da\s+0*(\d{1,3})[ªa]\s+Zona\s+Eleitoral"
                   r"(?:,?\s*(?:Munic[ií]pio\s+de\s+|de\s+)?([A-ZÀ-Ü][\wÀ-ü' -]{2,40})\s*/\s*[A-Z]{2})?")


def titulo(n):
    return " ".join(w.lower() if w.lower() in MIN else w.capitalize() for w in n.split())


def main():
    res = {}
    for d in sorted(glob.glob(os.path.join(RAIZ, "fontes", "dje", "*"))):
        uf = os.path.basename(d)
        if len(uf) != 2:
            continue
        for f in sorted(glob.glob(os.path.join(d, "*.txt")), key=lambda x: int(re.sub(r"\D", "", os.path.basename(x)) or 0)):
            t = open(f, errors="ignore").read()
            for m in ASSIN.finditer(t):
                nome = m.group(1).strip()
                if len(nome.split()) < 2 or re.search(r"ZONA|ELEITORAL|CART|EDITAL|PORTARIA", nome):
                    continue
                antes = CIDADE.search(t[max(0, m.start() - 120):m.start() + 1])
                res[f"{uf}-{int(m.group(3)):03d}"] = dict(nome=titulo(nome), genero="F" if m.group(2).lower().endswith("a") else "M",
                                                          sede=antes.group(1).strip() if antes else None, fonte=f"DJE {uf} {os.path.basename(f)}")
            for m in TEXTO.finditer(t):
                k = f"{uf}-{int(m.group(3)):03d}"
                velho = res.get(k, {})
                res[k] = dict(nome=titulo(m.group(1).strip()), genero="F" if m.group(2).lower().endswith("a") else "M",
                              sede=(m.group(4) or "").strip() or velho.get("sede"), fonte=f"DJE {uf} {os.path.basename(f)}")
    json.dump(res, open(os.path.join(RAIZ, "fontes", "contatos", "juizes.json"), "w"), ensure_ascii=False, indent=1)
    print(len(res), "zonas com juiz identificado")


if __name__ == "__main__":
    main()
