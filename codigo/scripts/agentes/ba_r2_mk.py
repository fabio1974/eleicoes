"""Auxiliar da rodada 2 BA: grava staging/<slug>__<zona>.json a partir de rotas transcritas à mão.
Uso (import): mk(slug, zona, sede, materia, rotas_txt, edital, juiz, trat, vale, trecho, horarios, veiculos, obs, extra_dje='')
rotas_txt: lista de strings 'A - B - C' (paradas na ordem, separador ' - ')."""
import json, re
B = './fontes/coleta_agentes/rodada2/BA/'
MUN = json.load(open(B + 'municipios_ba.json'))
MES = dict(Aug='08', Sep='09', Oct='10')
SMALL = {'de', 'do', 'da', 'dos', 'das', 'e', "d'"}
def tc(s):
    s = s.strip()
    if s.upper() in ('SEDE', 'CENTRO', 'CIDADE'): return 'Sede'
    if s != s.upper(): return s
    out = []
    for i, w in enumerate(s.split()):
        lw = w.lower()
        if i > 0 and lw in SMALL: out.append(lw)
        elif re.fullmatch(r'[IVX]+', w): out.append(w)
        else: out.append(lw[:1].upper() + lw[1:])
    return ' '.join(out)
def cab(materia):
    h = open(B + 'dje/materias/' + materia + '.txt').readline()
    m = re.search(r'nº (\d+), disponibilização (\w+) (\d+), 2026.*idEdicao (\d+)', h)
    n, mes, dia, iid = m.groups()
    return n, f'{int(dia):02d}/{MES[mes]}/2026', iid
def mk(slug, zona, sede, materia, rotas_txt, edital, juiz, trat, vale, trecho='', horarios='', veiculos='', obs='', extra_dje='', sit='ROTAS', prefixo='Rota'):
    n, disp, iid = cab(materia)
    link = f'https://dje.tse.jus.br/dje/pdf/v1/edicao/{iid}'
    rotas = {}
    for i, r in enumerate(rotas_txt, 1):
        k = r[0] if isinstance(r, tuple) else f'{prefixo} {i:02d}'
        txt = r[1] if isinstance(r, tuple) else r
        rotas[k] = [tc(p) for p in txt.split(' - ') if p.strip()]
    dje = f'DJE/TRE-BA nº {n}, disponibilizado em {disp}' + (f'; {extra_dje}' if extra_dje else '')
    s = dict(slug=slug, municipio=MUN[slug]['municipio'], zona=zona, sede_zona=sede, situacao=sit, rotas=rotas if sit == 'ROTAS' else {},
             edital=edital, dje=dje, fonte=f'{edital}, {zona}ª ZE/BA ({sede}); DJE/TRE-BA nº {n}, disp. {disp} ({link})', link=link,
             juiz=juiz, tratamento=trat, vale_2turno=vale, trecho_2turno=trecho, horarios=horarios, veiculos=veiculos, observacao=obs,
             texto='\n'.join(f'{k}: {" - ".join(v)}' for k, v in rotas.items()))
    f = B + f'staging/{slug}__{zona}.json'
    json.dump(s, open(f, 'w'), ensure_ascii=False, indent=1); print(f.split('/')[-1], sit, vale, len(rotas))
