import json, sys, html, re, os
data = json.load(open(sys.argv[1], encoding='utf-8')); out = sys.argv[2]
SECS = ['Ladainhas e chulas', 'Canti di roda', 'Fuori roda']
songs = [s for sec in SECS for s in data['songs'] if s['sec'] == sec]
E = html.escape
def lyr(t):
    o = []
    for l in (t or '').split('\n'):
        if not l.strip(): o.append('<div class="g"></div>')
        elif re.fullmatch(r'\[.*\]', l.strip()): o.append(f'<div class="h">{E(l.strip()[1:-1])}</div>')
        elif l.startswith('»'): o.append(f'<div class="c">{E(l.lstrip("» ").strip())}</div>')
        else: o.append(f'<div>{E(l)}</div>')
    return ''.join(o)
BASECSS = """
*{box-sizing:border-box}body{margin:0;font:10.5pt/1.42 Georgia,serif;color:#111}
h1,h2,h3{font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;margin:0}
.cover{height:100vh;display:flex;flex-direction:column;justify-content:center;page-break-after:always}
.cover .k{font:700 11pt 'Helvetica Neue',sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#a77c00}
.cover h1{font-size:34pt;line-height:1.05;margin:8px 0 14px}.cover p{max-width:32em;color:#444}
.sec{page-break-before:always}.sec>h2{font-size:22pt;border-bottom:3px solid #f6b500;padding-bottom:6px;margin-bottom:14px}
.song{break-inside:avoid-page;margin:0 0 18px}
.song h3{font-size:12.5pt}.song .m{font:8.5pt 'Helvetica Neue',sans-serif;color:#666;margin:1px 0 6px}
.c{font-weight:700}.c::before{content:"» ";color:#a77c00}.h{font-weight:700;color:#2b2f86;margin-top:6px}.g{height:.55em}
.idx{columns:2;column-gap:24px;font-size:9.5pt}.idx div{break-inside:avoid;display:flex;gap:6px}.idx b{width:2.4em;text-align:right;color:#a77c00;flex:none}
.idxh{page-break-before:always}
"""
def page(title, css, body):
    return f'<!DOCTYPE html><html lang="pt"><head><meta charset="utf-8"><title>{E(title)}</title><style>{BASECSS}{css}</style></head><body>{body}</body></html>'
def cover(kicker, title, sub):
    return f'<section class="cover"><div class="k">{E(kicker)}</div><h1>{E(title)}</h1><p>{E(sub)}</p><p style="margin-top:30px;font:9pt Helvetica,sans-serif;color:#777">Rueda de Sol · version de travail du 3 décembre 2026 (base v3) · {len(songs)} chansons</p></section>'
def index(nums):
    rows = sorted(((s['t'], nums[s['id']]) for s in songs), key=lambda x: x[0].lower())
    return '<section class="idxh"><h2 style="font-size:20pt;margin-bottom:12px">Indice</h2><div class="idx">' + ''.join(f'<div><b>{n}</b><span>{E(t)}</span></div>' for t, n in rows) + '</div></section>'
nums = {s['id']: i + 1 for i, s in enumerate(songs)}
# 1. full PT + IT, A4
body = cover('Libretto dei canti', 'Livret Rueda de Sol 2026', 'Toutes les chansons du livret, en portugais avec la traduction italienne en face. Version de travail à relire avec les Mestres.')
for sec in SECS:
    body += f'<section class="sec"><h2>{E(sec)}</h2>'
    for s in [x for x in songs if x['sec'] == sec]:
        body += f'''<article class="song"><h3>{nums[s['id']]}. {E(s['t'])}</h3><div class="m">{E(s['ti'] or '')}{' · ' + E(s['au']) if s['au'] else ''} · {E(s['id'])}</div>
        <div class="two"><div>{lyr(s['pt'])}</div><div class="it">{lyr(s['it']) if s['it'] else '<i style="color:#888">—</i>'}</div></div></article>'''
    body += '</section>'
body += index(nums)
open(os.path.join(out, 'full.html'), 'w', encoding='utf-8').write(page('Livret Rueda de Sol 2026 — PT + IT',
  "@page{size:A4;margin:16mm 15mm 18mm;@bottom-center{content:counter(page);font:8pt Helvetica,sans-serif;color:#888}}.two{display:grid;grid-template-columns:1fr 1fr;gap:0 18px}.it{color:#333;font-style:italic}", body))
# 2. roda PT only, A5
body = cover('Livreto da roda', 'Livret de roda', 'Les paroles en portugais seulement, en format poche (A5), pour chanter en roda.')
for sec in SECS:
    body += f'<section class="sec"><h2>{E(sec)}</h2>'
    for s in [x for x in songs if x['sec'] == sec]:
        body += f'<article class="song"><h3>{nums[s["id"]]}. {E(s["t"])}</h3><div class="m">{E(s["id"])}</div>{lyr(s["pt"])}</article>'
    body += '</section>'
body += index(nums)
open(os.path.join(out, 'roda.html'), 'w', encoding='utf-8').write(page('Livret de roda — PT',
  "@page{size:A5;margin:12mm 11mm 14mm;@bottom-center{content:counter(page);font:7.5pt Helvetica,sans-serif;color:#888}}body{font-size:10pt}.cover h1{font-size:26pt}.sec>h2{font-size:17pt}", body))
# 3. decisions for the Mestres
qs = data['questions']
body = cover('Réunion avec les Mestres', 'Décisions à prendre', f'{len(qs)} questions ouvertes au 3 décembre 2026, avec une case pour noter la décision.')
body += '<table><thead><tr><th>Chanson</th><th>Question</th><th style="width:30%">Décision</th></tr></thead><tbody>'
for q in qs:
    body += f'<tr><td><b>{E(q["t"])}</b><br><span class="m">{E(q["id"])} · {"Équipe" if q["who"]=="Toi" else "Mestres"}</span></td><td>{E(q["q"])}</td><td><div class="box">☐ Validée &nbsp; ☐ En attente &nbsp; ☐ Refusée</div></td></tr>'
body += '</tbody></table>'
open(os.path.join(out, 'decisions.html'), 'w', encoding='utf-8').write(page('Décisions à prendre — Mestres',
  "@page{size:A4;margin:16mm 14mm 18mm;@bottom-center{content:counter(page);font:8pt Helvetica,sans-serif;color:#888}}table{border-collapse:collapse;width:100%;font:9.5pt/1.4 'Helvetica Neue',sans-serif}th{text-align:left;border-bottom:2px solid #111;padding:6px}td{border-bottom:1px solid #ccc;padding:8px 6px;vertical-align:top}tr{break-inside:avoid}.m{color:#666;font-size:8.5pt}.box{font-size:8.5pt;color:#444;min-height:70px}", body))
print(len(songs), len(qs))
