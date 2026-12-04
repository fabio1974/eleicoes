"""Rodada 2 MA: separa as matérias de transporte de eleitores das edições do DJE/TRE-MA baixadas.
Uso: python3 ma_r2_indexar.py  -> fontes/coleta_agentes/rodada2/MA/dje/materias/*.txt + indice.json"""
import re, glob, os, json, subprocess, csv
D = './fontes/coleta_agentes/rodada2/MA/dje'
OUT = D + '/materias'; os.makedirs(OUT, exist_ok=True)
ed = {r['idEdicao']: r for r in csv.DictReader(open(D + '/edicoes_ma.csv'))}
CH = re.compile(r'transporte (gratuito )?d[eo]s? eleitor|percursos?|comiss[aã]o especial de transporte|comiss[aã]o de transporte|lei n?[º°o.]* ?6\.?091', re.I)
idx = []
for f in sorted(glob.glob(D + '/ed_*.pdf')):
    iid = re.search(r'ed_(\d+)', f).group(1)
    tf = f[:-4] + '.txt'
    if not os.path.exists(tf) or os.path.getsize(tf) == 0:
        subprocess.run(['pdftotext', '-layout', f, tf])
    t = open(tf, errors='ignore').read().replace('\f', '\n')
    num = ed.get(iid, {}).get('numero'); disp = ed.get(iid, {}).get('disponibilizacao', '')
    secs = re.split(r'\n[ \t]*(\d{1,3})ª ZONA ELEITORAL[ \t]*\n', '\n' + t)
    for i in range(1, len(secs), 2):
        z, corpo = int(secs[i]), secs[i + 1]
        pos = [m.start() for m in re.finditer(r'\nPUBLICA[ÇC][ÃA]O EM ?:', corpo)]
        starts = []
        for p in pos:
            q = p
            for _ in range(4):
                r = corpo.rfind('\n', 0, q)
                if r <= 0: break
                q = r
            starts.append(q)
        starts = sorted(set([0] + starts))
        for k, s in enumerate(starts):
            e = starts[k + 1] if k + 1 < len(starts) else len(corpo)
            m = corpo[s:e].strip()
            if len(m) < 50 or not CH.search(m): continue
            ato = re.search(r'(EDITAL|PORTARIA|DECIS[ÃA]O|ATO|DESPACHO)[^\n]{0,60}', m)
            ato = ato.group(0).strip() if ato else m.split('\n')[0][:120]
            nome = f'{z:03d}_ed{num}_{iid}_{k:02d}.txt'
            open(os.path.join(OUT, nome), 'w').write(f'# DJE/TRE-MA nº {num}, disponibilização {disp}, idEdicao {iid} (https://dje.tse.jus.br/dje/pdf/v1/edicao/{iid})\n# {z}ª ZE\n# {ato}\n\n{m}\n')
            idx.append(dict(zona=z, edicao=num, disp=disp, idEdicao=iid, ato=ato, arquivo=nome, tam=len(m),
                            quadro=bool(re.search(r'ROTA|ROTEIRO|PERCURSO|ITINER', m)),
                            seg_turno=bool(re.search(r'2º turno|2° turno|segundo turno|25 de outubro|25/10', m, re.I))))
json.dump(idx, open(D + '/indice.json', 'w'), ensure_ascii=False, indent=1)
zs = sorted({x['zona'] for x in idx})
print(len(idx), 'matérias;', len(zs), 'zonas:', zs)
