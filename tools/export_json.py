SEQ_NAMES = [('age « Sequenze »', 'age « Enchaînements »'), ('ágina «Sequenze»', 'ágina «Secuencias»')]
import csv, json, re, sys
import openpyxl
v3, lot, out = sys.argv[1:4]
wb = openpyxl.load_workbook(v3)
def rows(name):
    ws = wb[name]; h = [c.value for c in ws[1]]
    return [dict(zip(h, r)) for r in ws.iter_rows(min_row=2, values_only=True) if any(r)]
base = {r['ID']: r for r in rows('Base')}
lot1 = {r['ID'] for r in csv.DictReader(open(lot, encoding='utf-8'))}
qs = rows('Questions ouvertes')
qby = {}
for q in qs:
    qby.setdefault(q['ID'], []).append({'who': q['Qui décide'], 'q': q['Question']})
S = lambda x: '' if x is None else str(x).strip()
songs = []
for r in rows('Livret'):
    k = r['ID']; b = base.get(k, {})
    pt, it, notes = S(r['Texte portugais (» = chœur)']), S(r['Traduction italienne (» = chœur)']), S(r['Notes et décisions'])
    chk = S(b.get('À vérifier'))
    link = S(b.get('Lien d’écoute'))
    links = re.findall(r'https?://\S+', link)
    f = []
    who = {q['who'] for q in qby.get(k, [])}
    if 'Toi' in who: f.append('toi')
    if 'Mestres' in who: f.append('mestres')
    if k in lot1: f.append('lot1')
    if not it: f.append('notrad')
    elif k != 'N001' and (k in lot1 or 'révisé 2026' in chk): f.append('trad26')
    else: f.append('trad21')
    if 'plusieurs morceaux' in chk: f.append('morceaux')
    if ',' in S(r['Lignes de la base']): f.append('fusion')
    if '[Strofe facoltative]' in pt or '[Versione' in pt: f.append('facolt')
    if '3/12/2026' in notes: f.append('dec3')
    if re.search('raciste|sessista|sexiste|délicat', notes, re.I): f.append('delicat')
    if '[nome]' in pt or k == 'C179': f.append('nome')
    if not links: f.append('nolink')
    songs.append({'id': k, 'sec': r['Section'], 'n': r['N°'], 't': S(r['Titre']), 'ti': S(r['Titre italien']),
                  'au': S(r['Auteur']), 'src': S(r['Lignes de la base']), 'pt': pt, 'it': it, 'notes': notes,
                  'links': links, 'linknote': '' if links else link, 'rem': S(b.get('Remarques de la révision 2026')),
                  'n20': S(b.get('Notes de l’équipe (2020)')), 'q': qby.get(k, []), 'f': f})
seq = [{'id': r['ID'], 't': S(r['Enchaînement']), 'songs': S(r['Chansons reconnues (dans l’ordre)']).splitlines(),
        'unk': S(r['Vers non reconnus (début)']).splitlines()} for r in rows('Sequenze')]
def remdet(k):
    b = base.get(k, {})
    return {'ti': S(b.get('Titre italien')), 'osec': S(b.get('Section')), 'src': S(b.get('Source')),
            'links': list(dict.fromkeys(re.findall(r'https?://\S+', S(b.get('Lien d’écoute'))))),
            'n20': S(b.get('Notes de l’équipe (2020)')), 'rem': S(b.get('Remarques de la révision 2026')),
            'pt': S(b.get('Texte portugais (» = chœur)')), 'it': S(b.get('Traduction italienne (» = chœur)'))}
rem = [dict({'id': r['ID'], 't': S(r['Titre']), 'what': S(r['Ce qui change']), 'see': S(r['Voir']), 'why': S(r['Pourquoi'])}, **remdet(r['ID']))
       for r in rows('Retirées et fusionnées')]
nt = []
for q in qs:
    if q['Question'].startswith('Texte à retrouver'):
        b = base.get(q['ID'], {})
        nt.append({'id': q['ID'], 't': S(q['Titre']), 'who': q['Qui décide'], 'q': q['Question'],
                   'links': re.findall(r'https?://\S+', S(b.get('Lien d’écoute')) + ' ' + q['Question'])})
trmap = {}
if len(sys.argv) > 5:
    trmap = dict(zip(json.load(open(sys.argv[4], encoding='utf-8')), json.load(open(sys.argv[5], encoding='utf-8'))))
_txt = json.dumps({'tr': trmap, 'date': '3 dicembre 2026', 'songs': songs, 'seq': seq, 'removed': rem, 'notext': nt,
           'questions': [{'who': q['Qui décide'], 'id': q['ID'], 't': S(q['Titre']), 'q': q['Question']} for q in qs]},
          ensure_ascii=False, separators=(',', ':'))
# Nom de la page des pots-pourris dans chaque langue (l'onglet Excel garde « Sequenze »)
for _a, _b in SEQ_NAMES: _txt = _txt.replace(_a, _b)
open(out, 'w', encoding='utf-8').write(_txt)
from collections import Counter
print(len(songs), Counter(x for s in songs for x in s['f']), len(seq), len(rem), len(nt), len(qs))
