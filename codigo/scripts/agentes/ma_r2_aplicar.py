"""Rodada 2 MA: aplica fontes/coleta_agentes/rodada2/MA/staging/<slug>.json nos arquivos zonas/MA-*/edital/rotas_<slug>.json
e atualiza fontes/editais_web/MA/MA-<zzz>.json. Uso: python3 ma_r2_aplicar.py [--seco]"""
import json, glob, os, sys, re, subprocess, time, collections
R = './'
ST = R + 'fontes/coleta_agentes/rodada2/MA/staging/'
seco = '--seco' in sys.argv
MUN = {re.search(r'rotas_(.+)\.json', f).group(1): f for f in glob.glob(R + 'zonas/MA-*/edital/rotas_*.json')}
GEN = [r'O quadro de percursos do transporte de eleitores \(edital da zona no DJE/TRE-MA\) ainda não foi incorporado a este levantamento\.?',
       r'A análise considera apenas a distância até o local de votação\.?']
if not seco:
    subprocess.run(f"cd {R} && tar czf outros/backup_zonas_MA_edital_r2_{time.strftime('%Y%m%d_%H%M%S')}.tgz zonas/MA-*/edital", shell=True, check=True)
log = []; porzona = collections.defaultdict(list)
for f in sorted(glob.glob(ST + '*.json')):
    s = json.load(open(f)); slug = s['slug']; path = MUN[slug]; d = json.load(open(path))
    antes_pend = bool(d.get('edital_pendente'))
    v = s.get('vale_2turno', 'NÃO DIZ')
    old_obs = d.get('observacao') or ''
    for g in GEN: old_obs = re.sub(g, '', old_obs)
    old_obs = re.sub(r'\s+', ' ', old_obs).strip(' .\n')
    if s['situacao'] == 'NOTA':
        d['edital_pendente'] = True; d['pendencia'] = s['pendencia']
        if s.get('juiz') and (not d.get('juiz') or d['juiz'].startswith('[')): d['juiz'] = s['juiz']
        if s.get('tratamento') and d.get('tratamento') == 'neutro': d['tratamento'] = s['tratamento']
        d['observacao'] = (old_obs + ' | ' if old_obs else '') + s['observacao_add']
    elif s['situacao'] == 'CONFIRMA_2T':
        if not (d.get('rotas') or {}):
            print('CONFIRMA_2T sem rotas, ignorado', slug); continue
        d['vale_2turno'] = v; d['trecho_2turno'] = s['trecho_2turno']
        d['observacao'] = (old_obs + ' | ' if old_obs else '') + s['observacao_add']
        if v in ('SIM-expresso', 'NÃO DIZ'):
            d.pop('edital_pendente', None); d.pop('pendencia', None)
    else:
        antigas = d.get('rotas') or {}
        novas = s.get('rotas') or {}
        if antigas:
            rot = dict(antigas)
            for k, ps in novas.items():
                if k not in rot: rot[k] = ps
                else: rot[k] = rot[k] + [p for p in ps if p not in rot[k]]
        else:
            rot = novas
        for k in ('fonte', 'edital', 'dje', 'juiz', 'sede_zona', 'tratamento', 'horarios', 'veiculos'):
            if s.get(k): d[k] = s[k]
        d['vale_2turno'] = v; d['trecho_2turno'] = s.get('trecho_2turno', '')
        ob = s.get('observacao', '')
        if old_obs: ob = (ob + ' | ' if ob else '') + 'Registro anterior: ' + old_obs
        d['observacao'] = ob
        d.pop('edital_pendente', None); d.pop('pendencia', None)
        if v == 'NÃO':
            d['edital_pendente'] = True; d['pendencia'] = 'Rotas publicadas só para o 1º turno'
        d.pop('rotas', None); d['rotas'] = rot
    depois_pend = bool(d.get('edital_pendente'))
    log.append(dict(slug=slug, arquivo=path.replace(R, ''), zona=d['zona'], municipio=d['municipio'], vale_2turno=d.get('vale_2turno'),
                    rotas=len(d.get('rotas') or {}), antes_pendente=antes_pend, depois_pendente=depois_pend))
    if s['situacao'] != 'NOTA': porzona[d['zona']].append((d, s))
    if not seco: json.dump(d, open(path, 'w'), ensure_ascii=False, indent=1)
# rodada 1: fontes/editais_web/MA/MA-zzz.json
for z, itens in porzona.items():
    n = int(z.split('-')[1]); f = R + f'fontes/editais_web/MA/MA-{n:03d}.json'
    e = json.load(open(f)) if os.path.exists(f) else {'uf': 'MA', 'zona': n}
    rot = e.get('rotas') or {}
    atos = []; pubs = []; fontes = list(e.get('fontes') or []); vs = []
    for d, s in itens:
        if d.get('rotas'): rot[d['municipio']] = d['rotas']
        if d.get('edital'): atos.append(f"{d['municipio']}: {d['edital']}")
        if d.get('dje'): pubs.append(f"{d['municipio']}: {d['dje']}")
        for u in re.findall(r'https?://[^\s;)]+', d.get('fonte') or ''):
            if u not in fontes: fontes.append(u)
        vs.append(d.get('vale_2turno'))
    e.update({'situacao': 'ROTAS' if rot else e.get('situacao', 'NAO_ENCONTRADO'), 'rotas': rot,
              'vale_2turno': 'SIM-expresso' if all(x == 'SIM-expresso' for x in vs) else ('NÃO' if 'NÃO' in vs else 'NÃO DIZ'),
              'trecho_2turno': itens[0][0].get('trecho_2turno'), 'ato': '; '.join(atos), 'publicacao': '; '.join(pubs), 'fontes': fontes,
              'juiz': itens[0][0].get('juiz'), 'observacao_r2': 'Rodada 2 (17/10/2026): quadros de percursos lidos nas edições inteiras do DJE/TRE-MA (ago-out/2026).'})
    if not seco: json.dump(e, open(f, 'w'), ensure_ascii=False, indent=1)
json.dump(log, open(R + 'fontes/coleta_agentes/rodada2/MA/aplicacao_log.json', 'w'), ensure_ascii=False, indent=1)
sai = [x for x in log if x['antes_pendente'] and not x['depois_pendente']]
print(len(log), 'aplicados;', len(sai), 'saíram de pendente')
for x in log: print(x['zona'], x['slug'], x['vale_2turno'], x['rotas'], 'pend:', x['antes_pendente'], '->', x['depois_pendente'])
