"""Rodada 2 BA: aplica fontes/coleta_agentes/rodada2/BA/staging/<slug>.json nos arquivos zonas/BA-*/edital/rotas_<slug>.json
e grava fontes/editais_web/BA/BA-<zzz>.json. Uso: python3 ba_r2_aplicar.py [--seco]"""
import json, glob, os, sys, collections, subprocess, time
R = './'
ST = R + 'fontes/coleta_agentes/rodada2/BA/staging/'
MUN = json.load(open(R + 'fontes/coleta_agentes/rodada2/BA/municipios_ba.json'))
seco = '--seco' in sys.argv
if not seco:
    subprocess.run(f"cd {R} && tar czf outros/backup_zonas_BA_edital_r2_{time.strftime('%Y%m%d_%H%M%S')}.tgz zonas/BA-*/edital", shell=True, check=True)
porzona = collections.defaultdict(list); log = []
for f in sorted(glob.glob(ST + '*.json')):
    s = json.load(open(f)); slug = s['slug']
    if slug not in MUN: print('SLUG DESCONHECIDO', slug); continue
    path = R + MUN[slug]['arquivo']; d = json.load(open(path))
    sit = s['situacao']; v = s.get('vale_2turno', 'NÃO DIZ')
    if sit == 'SO_PISTA' and (d.get('rotas') or {}) and not d.get('edital_pendente'):
        # município que já tem rotas: só registra a confirmação do 2º turno, sem reabrir pendência nem mexer nas rotas
        if v == 'SIM-expresso' and d.get('vale_2turno') != 'SIM-expresso':
            d['vale_2turno'] = v; d['trecho_2turno'] = s.get('trecho_2turno', '')
            d['observacao'] = ((d.get('observacao') or '') + ' | 2º turno confirmado por ' + s.get('edital', '') + ' (' + s.get('dje', '') + '): "' + s.get('trecho_2turno', '') + '"').strip(' |')
        log.append((MUN[slug]['arquivo'], 'SO_PISTA(já tinha rotas)', d.get('vale_2turno'), len(d['rotas']), False))
        if not seco: json.dump(d, open(path, 'w'), ensure_ascii=False, indent=1)
        porzona[s['zona']].append(s); continue
    if sit == 'SO_PISTA':
        if s.get('juiz'): d['juiz'] = s['juiz']
        if s.get('sede_zona'): d['sede_zona'] = s['sede_zona']
        if s.get('tratamento'): d['tratamento'] = s['tratamento']
        d['edital_pendente'] = True
        ob = (s.get('observacao') or '').strip()
        d['pendencia'] = ('Quadro de percursos não publicado no DJE/TRE-BA (só referência): ' + (s.get('edital') or '') + (' — ' + ob if ob else ''))[:900]
        if s.get('fonte') and not (d.get('rotas') or {}): d['fonte_referencia'] = s['fonte']
        log.append((MUN[slug]['arquivo'], sit, v, len(d.get('rotas') or {}), True))
        if not seco: json.dump(d, open(path, 'w'), ensure_ascii=False, indent=1)
        porzona[s['zona']].append(s); continue
    antigas = d.get('rotas') or {}
    novas = s.get('rotas') or {}
    if antigas:  # só acrescenta
        rot = dict(antigas)
        for k, paradas in novas.items():
            if k not in rot: rot[k] = paradas
            else:
                rot[k] = rot[k] + [p for p in paradas if p not in rot[k]]
    else:
        rot = novas
    campos = dict(fonte=s['fonte'], edital=s['edital'], dje=s['dje'], juiz=s.get('juiz') or d.get('juiz'),
                  sede_zona=s.get('sede_zona') or d.get('sede_zona'), tratamento=s.get('tratamento') or d.get('tratamento', 'neutro'),
                  vale_2turno=v, trecho_2turno=s.get('trecho_2turno', ''),
                  horarios=s.get('horarios') or 'não informados', veiculos=s.get('veiculos') or 'não informados')
    if s.get('observacao'): campos['observacao'] = s['observacao']
    if not antigas or sit != 'SEM_TRANSPORTE':
        d.update(campos)
    for k in ('edital_pendente', 'pendencia'): d.pop(k, None)
    if sit == 'ROTAS':
        if v == 'NÃO':
            d['edital_pendente'] = True; d['pendencia'] = 'Rotas publicadas só para o 1º turno'
    elif sit == 'SEM_TRANSPORTE':
        if v != 'SIM-expresso':
            d['edital_pendente'] = True; d['pendencia'] = 'Aguardando confirmação para o 2º turno'
    d.pop('rotas', None); d['rotas'] = rot
    log.append((MUN[slug]['arquivo'], sit, v, len(rot), d.get('edital_pendente', False)))
    if not seco: json.dump(d, open(path, 'w'), ensure_ascii=False, indent=1)
    porzona[s['zona']].append(s)
for l in log: print(*l)
# fontes/editais_web/BA/BA-zzz.json
for z, ss in porzona.items():
    out = R + f'fontes/editais_web/BA/BA-{z:03d}.json'
    old = json.load(open(out)) if os.path.exists(out) else {}
    ok = [s for s in ss if s['situacao'] != 'SO_PISTA']
    rotas = dict(old.get('rotas', {}))
    for s in ok:
        if s.get('rotas'): rotas[s['municipio']] = s['rotas']
    sits = {s['situacao'] for s in ok}
    vs = {s.get('vale_2turno', 'NÃO DIZ') for s in ok}
    j = dict(uf='BA', zona=z, sede_zona=(ok or ss)[0].get('sede_zona', ''), juiz=(ok or ss)[0].get('juiz', ''),
             municipios=sorted({s['municipio'] for s in ss} | set(old.get('municipios', []))),
             situacao='ROTAS' if 'ROTAS' in sits else ('SEM_TRANSPORTE' if sits else old.get('situacao', 'NAO_ENCONTRADO')),
             vale_2turno=('SIM-expresso' if vs == {'SIM-expresso'} else ('NÃO' if vs == {'NÃO'} else ('NÃO DIZ' if vs == {'NÃO DIZ'} else '; '.join(f"{s['municipio']}: {s.get('vale_2turno')}" for s in ok)))) if ok else old.get('vale_2turno', 'NÃO DIZ'),
             trecho_2turno=' | '.join(f"{s['municipio']}: {s.get('trecho_2turno','')}" for s in ok if s.get('trecho_2turno')),
             ato=' | '.join(f"{s['municipio']}: {s['edital']}" for s in ok), publicacao=' | '.join(sorted({s['dje'] for s in ok})),
             fontes=sorted({s['link'] for s in ss if s.get('link')} | set(old.get('fontes', []))),
             rotas=rotas, veiculos_horarios=' | '.join(f"{s['municipio']}: {s.get('horarios','')}" for s in ok if s.get('horarios')),
             texto='\n\n'.join(s.get('texto', '') for s in ss if s.get('texto')) or old.get('texto', ''),
             rodada=2)
    if not seco: json.dump(j, open(out, 'w'), ensure_ascii=False, indent=1)
print(len(log), 'arquivos de município;', len(porzona), 'zonas')
