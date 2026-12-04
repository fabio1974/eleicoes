"""Rodada 2 BA: separa as matérias de transporte de eleitores das edições do DJE/TRE-BA baixadas.
Uso: python3 ba_r2_indexar.py  -> fontes/coleta_agentes/rodada2/BA/dje/materias/*.txt + indice.json"""
import re, glob, os, json, subprocess, csv
D = './fontes/coleta_agentes/rodada2/BA/dje'
OUT = D + '/materias'; os.makedirs(OUT, exist_ok=True)
ed = {r['idEdicao']: r for r in csv.DictReader(open(D + '/edicoes_ba.csv'))}
CH = re.compile(r'transporte (gratuito )?d[eo]s? eleitor|percursos?|comiss[aã]o especial de transporte|lei n?[º°o.]* ?6\.?091', re.I)
FOOT = re.compile(r'\n[^\n]*Diário da Justiça Eletrônico do Tribunal Regional Eleitoral da Bahia \(DJE/TRE-BA\)\. Documento assinado.{0,700}?\nAno 2026 - n\. \d+[^\n]*\n', re.S)
idx = []
for f in sorted(glob.glob(D + '/ed_*.pdf')):
    iid = re.search(r'ed_(\d+)', f).group(1)
    tf = f[:-4] + '.txt'
    if not os.path.exists(tf):
        subprocess.run(['pdftotext', '-layout', f, tf])
    t = open(tf, errors='ignore').read().replace('\f', '\n')
    t = FOOT.sub('\n', t)
    c = t.rfind('\nÍNDICE DE PROCESSOS')
    if c > len(t) // 2: t = t[:c]
    num = re.search(r'Ano: 2026, nº (\d+)', t); num = num.group(1) if num else ed.get(iid, {}).get('numero')
    disp = ed.get(iid, {}).get('disponibilizacao', '')
    secs = re.split(r'\n\s*(\d{3})ª ZONA ELEITORAL - ([^\n]+)\n', t)
    for i in range(1, len(secs), 3):
        z, sede, corpo = int(secs[i]), secs[i + 1].strip(), secs[i + 2]
        # matérias: corta antes do título que precede "PUBLICAÇÃO EM"
        pos = [m.start() for m in re.finditer(r'\nPUBLICA[ÇC][ÃA]O EM ?:', corpo)]
        starts = []
        for p in pos:
            # volta até 3 linhas para pegar o título
            q = p
            for _ in range(3):
                r = corpo.rfind('\n', 0, q)
                if r <= 0: break
                q = r
            starts.append(q)
        starts = sorted(set([0] + starts))
        for k, s in enumerate(starts):
            e = starts[k + 1] if k + 1 < len(starts) else len(corpo)
            m = corpo[s:e].strip()
            if len(m) < 50 or not CH.search(m): continue
            ato = re.search(r'(EDITAL|PORTARIA|DECIS[ÃA]O|ATO|DESPACHO|PROVIMENTO)[^\n]{0,15}ZE-\d+[^\n]*', m)
            ato = ato.group(0).strip() if ato else m.split('\n')[0][:120]
            nome = f'{z:03d}_ed{num}_{k:02d}.txt'
            open(os.path.join(OUT, nome), 'w').write(f'# DJE/TRE-BA nº {num}, disponibilização {disp}, idEdicao {iid} (https://dje.tse.jus.br/dje/pdf/v1/edicao/{iid})\n# {z}ª ZE - {sede}\n# {ato}\n\n{m}\n')
            quadro = bool(re.search(r'ROTA|ROTEIRO|PERCURSO|ITINER', m)) and bool(re.search(r'quadro|anexo|rota', m, re.I))
            idx.append(dict(zona=z, sede=sede, edicao=num, disp=disp, idEdicao=iid, ato=ato, arquivo=nome, tam=len(m), quadro=quadro,
                            seg_turno=bool(re.search(r'2º turno|segundo turno|25 de outubro|25/10', m, re.I))))
json.dump(idx, open(D + '/indice.json', 'w'), ensure_ascii=False, indent=1)
zs = sorted({x['zona'] for x in idx})
print(len(idx), 'matérias;', len(zs), 'zonas:', zs)
