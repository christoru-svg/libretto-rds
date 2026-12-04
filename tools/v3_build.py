import sys
import csv, difflib, os, re, sys, unicodedata
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3_rules import *

src, lot1_csv, out = sys.argv[1], sys.argv[2], sys.argv[3]
PT, IT = 'Texte portugais (» = chœur)', 'Traduction italienne (» = chœur)'

wb = openpyxl.load_workbook(src)
ws = wb['Base']
H = [c.value for c in ws[1]]
ROWS = {}
ROWIDX = {}
for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
    if r[0]:
        ROWS[r[0]] = dict(zip(H, r))
        ROWIDX[r[0]] = i

def txt(v):
    return str(v).strip() if v else ''

# Lot 1 (corrected PT / IT, titles, authors)
LOT1 = {r['ID']: r for r in csv.DictReader(open(lot1_csv, encoding='utf-8'))}

def norm(l):
    l = unicodedata.normalize('NFD', l.lower())
    l = ''.join(c for c in l if unicodedata.category(c) != 'Mn')
    l = re.sub(r'[^a-z ]', ' ', l)
    l = re.sub(r'\b(ie|e|o|a|camara|ai|oi|mas|mais)\b', ' ', l)
    return ' '.join(l.split())

def sortkey(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]', '', t)

def present(line, lines):
    n = norm(line)
    if len(n) < 12:
        return True  # interjections, fragments
    return any(difflib.SequenceMatcher(None, n, norm(x)).ratio() >= 0.7 for x in lines)

OTHER_LINES = {}
def optional_block(main, sec, k_main=None):
    mlines = main.splitlines()
    sl = sec.splitlines()
    add = []
    i = 0
    while i < len(sl):
        l = sl[i]
        if not l.lstrip().startswith('»') and not present(l, mlines) and not present(l, OTHER_LINES.get(k_main, [])):
            add.append(l)
            if i + 1 < len(sl) and sl[i + 1].lstrip().startswith('»'):
                add.append(sl[i + 1]); i += 1
        i += 1
    return add

# Texts for each kept row
def base_texts(k):
    if k in LOT1:
        return LOT1[k]['Testo portoghese (» = coro)'], LOT1[k]['Traduzione italiana (» = coro)']
    d = ROWS[k]
    return txt(d[PT]), txt(d[IT])

def clean_title(k):
    if k in LOT1:
        return LOT1[k]['Titolo']
    if k in TITLES:
        return TITLES[k]
    d = ROWS[k]
    t = txt(d['Titre du texte (PT)']) or txt(d['Titre (liste 2020)'])
    t = re.sub(r'\s*-\s*Versione\s*(\d)', r' (\1)', t)
    t = t.strip(' -')
    if t.isupper():
        t = t.capitalize()
    return t[:1].upper() + t[1:]

def section(k):
    if k in SECTION_OVERRIDE:
        return SECTION_OVERRIDE[k]
    if k.startswith('L'):
        return 'Ladainhas e chulas'
    if k.startswith('A'):
        return 'Fuori roda'
    return 'Canti di roda'

livret, removed, notext, changes = [], [], [], []
for k, d in ROWS.items():
    act = ROW_ACTIONS.get(k)
    has_text = bool(txt(d[PT])) or k in TEXT_FROM or k in SPLIT_FROM
    if act:
        removed.append([k, clean_title(k) if (txt(d['Titre du texte (PT)']) or k in TITLES) else txt(d['Titre (liste 2020)']),
                        {'fusion': 'Fusionnée', 'retrait': 'Retirée', 'sequence': 'Page « Sequenze »'}[act[0]],
                        act[1], act[2]])
        continue
    if not has_text:
        notext.append([k, txt(d['Titre (liste 2020)']), NO_TEXT_NOTES.get(k, '')])
        continue
    pt, it = base_texts(k)
    if k in TEXT_FROM:
        s = ROWS[TEXT_FROM[k]]
        pt, it = txt(s[PT]), txt(s[IT])
    if k in SPLIT_FROM:
        src, n = SPLIT_FROM[k]
        pt = '\n'.join(txt(ROWS[src][PT]).split('\n\n')[n].strip().splitlines()[1:])
        it = '\n'.join(txt(ROWS[src][IT]).split('\n\n')[n].strip().splitlines()[1:])
    note = [NOTES[k]] if NOTES.get(k) else []
    if k in CUT_FIRST_BLOCK:
        pt0, it0 = pt, it
        pt = pt.split('\n\n')[0].strip()
        if it.count('\n\n') >= 1:
            it = it.split('\n\n')[0].strip()
        if pt != pt0:
            note.append(CUT_FIRST_BLOCK[k])
    if k in CUT_LINES:
        n, why = CUT_LINES[k]
        pt = '\n'.join(pt.splitlines()[:n])
        itl = it.splitlines()
        if len(itl) >= n:
            it = '\n'.join(itl[:n])
        note.append(why)
    for sec in MERGE_OPTIONAL.get(k, []):
        OTHER_LINES[k] = [l for kk, dd in ROWS.items() if kk not in (k, sec) and not ROW_ACTIONS.get(kk)
                          for l in txt(dd[PT]).splitlines()]
        rng = OPTIONAL_RANGES.get(k, {}).get(sec)
        if rng:
            spl, sil = txt(ROWS[sec][PT]).splitlines(), txt(ROWS[sec][IT]).splitlines()
            if len(spl) != len(sil):
                sys.exit(f'{sec}: PT/IT line counts differ')
            pt += '\n\n[Strofe facoltative]\n' + '\n\n'.join('\n'.join(spl[a-1:b]) for a, b in rng)
            it += '\n\n[Strofe facoltative]\n' + '\n\n'.join('\n'.join(sil[a-1:b]) for a, b in rng)
            note.append(f'Couplets de {sec} ajoutés en facultatif, avec leur traduction (révisée en 2026, à valider).')
            continue
        add = optional_block(pt, txt(ROWS[sec][PT]), k)
        if add:
            pt += '\n\n[Strofe facoltative]\n' + '\n'.join(add)
            note.append(f'Couplets de {sec} ajoutés en facultatif (à relire ; traduction à faire).')
        else:
            note.append(f'{sec} fusionnée : aucun couplet en plus.')
    for po, pn, io, inew in TEXT_REPLACE.get(k, []):
        if po not in pt or io not in it:
            sys.exit(f'{k}: text to replace not found')
        pt, it = pt.replace(po, pn), it.replace(io, inew)
    for o, n in IT_WORDS:
        it = it.replace(o, n)
    if re.search(r'\b[Rr]azz[ae]\b', it):
        sys.exit(f'{k}: « razza » left in IT')
    if k in APPEND_VERSES:
        pt += '\n' + APPEND_VERSES[k][0]
        if it:
            it += '\n' + APPEND_VERSES[k][1]
    if k in BOX:
        sec, label = BOX[k]
        pt += f'\n\n[{label}]\n' + txt(ROWS[sec][PT])
        if txt(ROWS[sec][IT]):
            it += f'\n\n[{label}]\n' + txt(ROWS[sec][IT])
    sources = [k] + [x for x, a in ROW_ACTIONS.items() if a and a[0] == 'fusion' and a[1] == k]
    livret.append({'ID': k, 'Sources': ', '.join(sources), 'Section': section(k), 'Titre': clean_title(k),
                   'Auteur': (LOT1[k]['Autore'] if k in LOT1 else AUTHORS.get(k, '')),
                   'Titre italien': (LOT1[k]['Titolo italiano'] if k in LOT1 else txt(d['Titre italien'])),
                   'PT': pt, 'IT': it, 'Notes': '\n'.join(note)})

# New song split from L286
l286 = ROWS['L286']
pt_tail = txt(l286[PT]).split('\n\n', 1)[1].strip()
it_tail = txt(l286[IT]).split('\n\n', 1)[1].strip()
livret.append({'ID': 'N001', 'Sources': 'L286 (fin)', 'Section': 'Canti di roda', 'Titre': 'Ê ê ê, zum zum zum',
               'Auteur': '', 'Titre italien': '', 'PT': pt_tail, 'IT': it_tail,
               'Notes': 'Validée le 3/12/2026 : chanson à part, séparée de Na Lagoa do Abaeté (L286). Traduction de 2021, à relire avec les autres traductions.'})

ORDER = ['Ladainhas e chulas', 'Canti di roda', 'Fuori roda']
livret.sort(key=lambda x: (ORDER.index(x['Section']), 0 if x['ID'] == 'C074' else 1, sortkey(x['Titre'])))

# Sequences: identify the songs inside each pot-pourri
index = []
for s in livret:
    for l in s['PT'].splitlines():
        n = norm(l)
        if len(n) > 8:
            index.append((n, s))
seqs = []
for k in [x for x, a in ROW_ACTIONS.items() if a and a[0] == 'sequence']:
    found, unknown = [], []
    for l in txt(ROWS[k][PT]).splitlines():
        n = norm(l)
        if len(n) <= 8:
            continue
        exact = [s for m, s in index if m == n]
        if exact:
            best = (1, exact[0])
        else:
            cands = [(m, s) for m, s in index if m[:4] == n[:4]]
            best = max(((difflib.SequenceMatcher(None, n, m).ratio(), s) for m, s in cands), key=lambda x: x[0], default=(0, None))
        if best[0] >= 0.85:
            name = f"{best[1]['Titre']} ({best[1]['ID']})"
            if name not in found:
                found.append(name)
        elif l.strip() and not unknown or (unknown and l.strip() not in unknown and len(unknown) < 6):
            unknown.append(l.strip())
    title = clean_title(k) if k not in ('C078', 'C079') else {'C078': 'Corridos de Angola', 'C079': 'Corridos de Regional'}[k]
    seqs.append([k, title, '\n'.join(found), '\n'.join(unknown)])

# ---- Questions
questions = []
for s in livret:
    for line in s['Notes'].splitlines():
        if s['ID'] in TODO or 'Mestres' in line:
            who = 'Mestres'
        elif any(w in line for w in ['NOUVEAU', 'NOUVELLE', 'à trancher', 'à confirmer', '?', 'à faire', 'À garder']):
            who = 'Toi'
        else:
            continue
        questions.append([who, s['ID'], s['Titre'], line])
for r in removed:
    if 'NOUVEAU' in r[4]:
        questions.append(['Toi', r[0], r[1], r[4]])
for r in notext:
    questions.append(['Mestres' if r[0] in TODO else 'Toi', r[0], r[1], 'Texte à retrouver. ' + r[2]])
questions.sort(key=lambda q: (q[0] != 'Toi', q[1]))

# ---- Write workbook
dark = PatternFill('solid', fgColor='1F2A24')
def sheet(name, header, rows, widths, wrap=True):
    if name in wb.sheetnames:
        del wb[name]
    s = wb.create_sheet(name)
    s.append(header)
    for r in rows:
        s.append(r)
    for j, w in enumerate(widths, 1):
        s.column_dimensions[openpyxl.utils.get_column_letter(j)].width = w
    for row in s.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=wrap, vertical='top')
    for c in s[1]:
        c.font = Font(bold=True, color='F6F1E7'); c.fill = dark
    s.freeze_panes = 'A2'
    s.auto_filter.ref = s.dimensions
    return s

counts = {sec: sum(1 for s in livret if s['Section'] == sec) for sec in ORDER}
num = {sec: 0 for sec in ORDER}
lrows = []
for s in livret:
    num[s['Section']] += 1
    lrows.append([s['Section'], num[s['Section']], s['Titre'], s['Auteur'], s['Titre italien'], s['ID'], s['Sources'],
                  s['PT'], s['IT'], s['Notes']])
sheet('Livret', ['Section', 'N°', 'Titre', 'Auteur', 'Titre italien', 'ID', 'Lignes de la base', 'Texte portugais (» = chœur)',
                 'Traduction italienne (» = chœur)', 'Notes et décisions'], lrows, [18, 5, 34, 18, 28, 7, 14, 50, 50, 50])
sheet('Sequenze', ['ID', 'Enchaînement', 'Chansons reconnues (dans l’ordre)', 'Vers non reconnus (début)'], seqs, [7, 30, 50, 50])
sheet('Retirées et fusionnées', ['ID', 'Titre', 'Ce qui change', 'Voir', 'Pourquoi'], removed, [7, 34, 18, 8, 80])
sheet('Questions ouvertes', ['Qui décide', 'ID', 'Titre', 'Question'], questions, [12, 7, 34, 90])

# Base: corrected lot 1 texts, new columns, new row
ncol = ws.max_column
newh = ['Livret 2026 : section', 'Livret 2026 : titre', 'Livret 2026 : ce qui change']
for j, h in enumerate(newh, 1):
    c = ws.cell(row=1, column=ncol + j, value=h)
    c.font = Font(bold=True)
byid = {s['ID']: s for s in livret}
for k, i in ROWIDX.items():
    if k in byid:
        s = byid[k]
        vals = [s['Section'], s['Titre'], s['Notes'].splitlines()[0] if s['Notes'] else 'Gardée']
    elif k in ROW_ACTIONS and ROW_ACTIONS[k]:
        a = ROW_ACTIONS[k]
        vals = ['', '', {'fusion': f'Fusionnée dans {a[1]}', 'retrait': 'Retirée', 'sequence': 'Page « Sequenze »'}[a[0]] + ' — ' + a[2]]
    else:
        vals = ['', '', 'Texte à retrouver']
    for j, v in enumerate(vals, 1):
        ws.cell(row=i, column=ncol + j, value=v).alignment = Alignment(wrap_text=True, vertical='top')
    if k in LOT1:
        ws.cell(row=i, column=H.index(PT) + 1, value=LOT1[k]['Testo portoghese (» = coro)'])
        ws.cell(row=i, column=H.index(IT) + 1, value=LOT1[k]['Traduzione italiana (» = coro)'])
        if k == 'L286':
            ws.cell(row=i, column=H.index('Titre italien') + 1, value='Al lago di Abaeté')
nr = ws.max_row + 1
newrow = {'ID': 'N001', 'Section': 'Chansons de capoeira', 'Titre du texte (PT)': 'Ê ê ê, zum zum zum',
          'Source': 'Séparée de L286 (Na Lagoa do Abaeté) le 3/12/2026', PT: pt_tail, IT: it_tail,
          'À vérifier': 'révisé 2026, à valider'}
for j, h in enumerate(H, 1):
    if h in newrow:
        ws.cell(row=nr, column=j, value=newrow[h])
for j, v in enumerate(['Canti di roda', 'Ê ê ê, zum zum zum', 'Nouvelle ligne'], 1):
    ws.cell(row=nr, column=ncol + j, value=v)

# Résumé
rs = wb['Résumé']
rs['A1'] = 'Base du livret — état au 3 décembre 2026 (v3 : liste du livret)'
r0 = rs.max_row + 2
lines = [('Liste du livret (onglet Livret)', None)] + [(sec, counts[sec]) for sec in ORDER] + [
    ('Total des chansons du livret', len(livret)),
    ('Enchaînements (onglet Sequenze)', len(seqs)),
    ('Lignes fusionnées ou retirées', sum(1 for r in removed if r[2] != 'Page « Sequenze »')),
    ('Lignes sans texte (à retrouver)', len(notext)),
    ('Questions ouvertes pour toi', sum(1 for q in questions if q[0] == 'Toi')),
    ('Questions ouvertes pour les Mestres', sum(1 for q in questions if q[0] == 'Mestres')),
]
for i, (a, b) in enumerate(lines):
    rs.cell(row=r0 + i, column=1, value=a).font = Font(bold=(b is None))
    if b is not None:
        rs.cell(row=r0 + i, column=2, value=b)

wb.move_sheet('Livret', offset=-(len(wb.sheetnames) - 1))
wb.active = 0
wb.save(out)
print(counts, 'total', len(livret), 'seq', len(seqs), 'removed', len(removed), 'notext', len(notext),
      'questions', len(questions))
