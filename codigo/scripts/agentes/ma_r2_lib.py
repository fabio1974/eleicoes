"""Rodada 2 MA: utilitários para gravar o staging (fontes/coleta_agentes/rodada2/MA/staging/<slug>.json)."""
import json, os, re, glob
R = './'
ST = R + 'fontes/coleta_agentes/rodada2/MA/staging/'
os.makedirs(ST, exist_ok=True)
MUN = {}
for f in glob.glob(R + 'zonas/MA-*/edital/rotas_*.json'):
    slug = re.search(r'rotas_(.+)\.json', f).group(1)
    MUN[slug] = f
PEQ = {'de', 'da', 'do', 'das', 'dos', 'e', 'a', 'o', 'em', 'na', 'no', "d'", 'ao'}

def tc(s):
    """Converte CAIXA ALTA para Título, sem mudar a grafia."""
    s = re.sub(r'\s+', ' ', s).strip(' .;,-')
    if s != s.upper():
        return s
    out = []
    for i, w in enumerate(s.lower().split(' ')):
        out.append(w if (i > 0 and w in PEQ) else w[:1].upper() + w[1:])
    r = re.sub(r'\((\w)', lambda m: '(' + m.group(1).upper(), ' '.join(out))
    return re.sub(r'\b(Ii|Iii|Iv|Vi|Vii)\b', lambda m: m.group(1).upper(), r)

def sede(s, nomes):
    """Troca o nome da sede do município por 'Sede'."""
    t = tc(s)
    low = t.lower()
    if low in [n.lower() for n in nomes] or low in ('sede', 'centro', 'cidade') or low.startswith('sede '):
        return 'Sede'
    return t

def paradas(txt, nomes, sep=r'\s*[-–]\s+|\s+[-–]\s*|\s*/\s*|,\s*|;\s*'):
    out = []
    for p in re.split(sep, txt):
        p = p.strip(' .;')
        if not p: continue
        p = sede(p, nomes)
        if out and out[-1] == p: continue
        out.append(p)
    return out

def grava(slug, **kw):
    assert slug in MUN, slug
    kw['slug'] = slug
    kw.setdefault('tratamento', 'neutro')
    json.dump(kw, open(ST + slug + '.json', 'w'), ensure_ascii=False, indent=1)
    print('staging', slug, kw.get('situacao'), kw.get('vale_2turno'), len(kw.get('rotas') or {}))
