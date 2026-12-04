"""Baixa o contorno (malha municipal) de cada município de um estado (padrão: CE) pela API do IBGE.

Uso: /usr/bin/python3 scripts/baixar_malhas.py [UF]
Saída: fontes/ibge/malhas/<UF>/<Nome IBGE>.geojson (qualidade intermediária)
"""
import os, sqlite3, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UF = (sys.argv[1] if len(sys.argv) > 1 else "CE").upper()
OUT = os.path.join(RAIZ, "fontes", "ibge", "malhas", UF)
os.makedirs(OUT, exist_ok=True)
URL = "https://servicodados.ibge.gov.br/api/v3/malhas/municipios/{}?formato=application/vnd.geo%2Bjson&qualidade=intermediaria"
con = sqlite3.connect(os.path.join(RAIZ, "fontes", "ibge", UF, f"{UF}_localidades_2022.gpkg"))
muns = con.execute(f"select distinct NM_MUN, CD_MUN from {UF}_localidades_2022").fetchall()


def baixa(m):
    nome, cd = m
    arq = os.path.join(OUT, f"{nome}.geojson")
    if not os.path.exists(arq):
        r = subprocess.run(["curl", "-s", "-f", "-m", "60", "--retry", "3", "-o", arq, URL.format(cd)])
        if r.returncode:
            return f"falhou {nome}"
    return None


erros = [e for e in ThreadPoolExecutor(8).map(baixa, muns) if e]
print(len(muns) - len(erros), "contornos baixados;", erros)
