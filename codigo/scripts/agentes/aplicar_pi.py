import json, glob, os, sys, re
sys.path.insert(0, os.path.dirname(__file__))
import dje_pi_data as D
from dje_pi_lib import fix_case

BASE = './zonas'
SCR = os.path.dirname(os.path.abspath(__file__))
DRY = '--dry' in sys.argv
ORDER = ['municipio', 'zona', 'uf', 'fonte', 'edital', 'edital_pendente', 'pendencia', 'zona_nome', 'sede_zona', 'juiz', 'tratamento', 'dje',
         'vale_2turno', 'trecho_2turno', 'observacao', 'horarios', 'veiculos', 'rotas', 'rotas_inforotas']
SKIP = {'teresina'}  # municipio com varias zonas: quadros parciais por zona
NAO_PUBLICADO = {'parnaiba', 'ilha-grande', 'sigefredo-pacheco', 'buriti-dos-montes', 'castelo-do-piaui', 'juazeiro-do-piaui', 'santana-do-piaui'}
DJE191 = 'DJE/TRE-PI nº 191/2026 (disp. 18/09/2026), PDF da edição'
PEND_OBS = 'ainda não foi incorporado a este levantamento'

entries = {}
# 1) agentes (edição 191)
for f in sorted(glob.glob(os.path.join(SCR, 'out', 'z*.json'))):
    d = json.load(open(f))
    z = d['zona'].zfill(3)
    for m in d['municipios']:
        e = dict(z=z, slug=m['slug'], status=m['status'], rotas=m.get('rotas') or {}, edital=m.get('edital'),
                 dje=DJE191, fonte=f"{m.get('edital')}, {DJE191}", juiz=m.get('juiz'), sede=m.get('sede_zona'),
                 trat=m.get('tratamento') or 'neutro', horarios=m.get('horarios'), veiculos=m.get('veiculos'),
                 vale=m.get('vale_2turno'), trecho=m.get('trecho_2turno'), obs=m.get('observacao'), nota=m.get('nota'))
        entries[e['slug']] = e
# 2) textos (sobrepoem)
for m in D.M:
    e = dict(m); e['status'] = 'rotas'
    entries[m['slug']] = e

# ajustes pontuais
if 'miguel-alves' in entries:
    entries['miguel-alves']['fonte'] += '; rotas já definidas na Ata nº 3/2026 da 17ª ZE (audiência de instalação da Comissão Especial de Transporte, homologada pelo juiz), DJE/TRE-PI nº 175/2026, disp. 04/09/2026, ID_MATERIA 6089449, que cita "os dias 410/2026 (1º Turno) e 25/10/2026 (2º Turno)"'
if 'capitao-de-campos' in entries:
    e = entries['capitao-de-campos']
    e['fonte'] += '; veículos das Rotas 1, 2, 3 e 7 alterados pelo Edital nº 40/2026 - TRE/71ª ZONA, DJE/TRE-PI nº 210/2026, disp. 03/10/2026, ID_MATERIA 6155105'
    e['veiculos'] = ('Após o Edital nº 40/2026: Rota 1: ônibus VW/Neobus TH Midi E RSL3G02; Rota 2: ônibus VW/Mpolo 15/190 OUA5791; Rota 3: Marcopolo/Volare V8L ESC NID-7877; '
                     'Rota 7: Renault/Master Minibus L3 RPS7H81. Do Edital nº 31/2026: Rotas 4 e 5: VW/Neobus TH Midi E RSL3G02; Rota 6: Fiat/Strada RSK4B20; mobilidade reduzida: Renault/Master SLR0F76')
    e['obs'] = (e.get('obs') or '') + ' O Edital nº 40/2026 (alteração por adequação da frota) mantém os itinerários das Rotas 1, 2, 3 e 7.'
if 'esperantina' in entries:
    e = entries['esperantina']
    e['fonte'] += '; motorista da Rota 03 alterado pelo Edital nº 69/2026 - TRE/41ª ZONA (Idelbrando Sampaio Sousa, ônibus QRW5D76), DJE/TRE-PI nº 206/2026, disp. 30/09/2026, ID_MATERIA 6144635'

def find_file(z, slug):
    p = os.path.join(BASE, f'PI-{z}', 'edital', f'rotas_{slug}.json')
    if os.path.exists(p): return p
    fs = glob.glob(os.path.join(BASE, 'PI-*', 'edital', f'rotas_{slug}.json'))
    return fs[0] if fs else None

def norm_juiz(j):
    if not j: return None
    j = j.strip()
    letters = [c for c in j if c.isalpha()]
    if letters and sum(c.isupper() for c in letters) / len(letters) > 0.7:
        j = fix_case(j)
    return j

def ordered(d):
    out = {k: d[k] for k in ORDER if k in d}
    for k, v in d.items():
        if k not in out: out[k] = v
    return out

log = {'pendente->rotas': [], 'pendente->1turno': [], 'info->dje': [], 'anexo': [], 'semarquivo': [], 'skip': [], 'outros': []}
for slug, e in sorted(entries.items(), key=lambda x: (x[1]['z'], x[0])):
    if slug in SKIP or slug in NAO_PUBLICADO:
        log['skip'].append((e['z'], slug)); continue
    if e['status'] != 'rotas' or not e['rotas']:
        log['anexo'].append((e['z'], slug, e['status'], e.get('nota') or e.get('obs'))); continue
    p = find_file(e['z'], slug)
    if not p:
        log['semarquivo'].append((e['z'], slug)); continue
    d = json.load(open(p))
    juiz = norm_juiz(e.get('juiz'))
    pend = bool(d.get('edital_pendente'))
    old_fonte = d.get('fonte', '')
    if pend:
        d['rotas'] = e['rotas']
        d['fonte'] = e['fonte']
        d.pop('edital_pendente', None); d.pop('pendencia', None)
        if e['vale'] == 'NÃO':
            d['edital_pendente'] = True
            d['pendencia'] = 'Rotas publicadas só para o 1º turno'
            log['pendente->1turno'].append((e['z'], slug, len(e['rotas'])))
        else:
            log['pendente->rotas'].append((e['z'], slug, len(e['rotas']), e['vale']))
        if PEND_OBS in (d.get('observacao') or ''):
            d.pop('observacao', None)
    elif 'INFO ROTAS' in old_fonte:
        if d.get('rotas'):
            d['rotas_inforotas'] = d['rotas']
        d['rotas'] = e['rotas']
        d['fonte'] = f"{e['fonte']}; fonte complementar: {old_fonte}" + (' (rotas do INFO ROTAS preservadas em "rotas_inforotas")' if d.get('rotas_inforotas') else '')
        log['info->dje'].append((e['z'], slug, len(e['rotas']), e['vale'], len(d.get('rotas_inforotas') or {})))
    else:
        log['outros'].append((e['z'], slug, old_fonte[:80])); continue
    d['edital'] = e['edital']
    d['dje'] = e['dje']
    d['vale_2turno'] = e['vale']
    d['trecho_2turno'] = e['trecho']
    if juiz: d['juiz'] = juiz
    if e.get('sede'): d['sede_zona'] = e['sede']
    if juiz:
        d['tratamento'] = 'juiza' if e.get('trat') == 'juiza' else ('juiz' if e.get('trat') == 'juiz' else d.get('tratamento', 'neutro'))
    if e.get('horarios') and e['horarios'] != 'não informados no edital' or pend:
        d['horarios'] = e.get('horarios') or 'não informados no edital'
    if e.get('veiculos') and e['veiculos'] != 'não informados no edital' or pend:
        d['veiculos'] = e.get('veiculos') or 'não informados no edital'
    if e.get('obs'):
        prev = d.get('observacao')
        d['observacao'] = e['obs'].strip() if not prev or pend else f"{prev}. {e['obs'].strip()}"
    if not DRY:
        with open(p, 'w', encoding='utf-8') as fh:
            json.dump(ordered(d), fh, ensure_ascii=False, indent=1)
json.dump(log, open(os.path.join(SCR, 'log_aplicar.json'), 'w'), ensure_ascii=False, indent=1)
for k, v in log.items():
    print(k, len(v))
    for x in v: print('   ', x)
