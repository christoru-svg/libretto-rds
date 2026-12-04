"""Construit le site Firebase (dossier public/) à partir de la page du livret.

La page source est page/index.html (la même que l'artifact claude.ai).
On y ajoute seulement, avant son script principal :
  - la configuration Firebase,
  - une petite cale qui fait attendre la page jusqu'à la connexion Google,
  - l'adaptateur Firebase (connexion + Firestore).

Usage : python3 build.py
"""
import json, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent
PAGE = ROOT / 'page'
OUT = ROOT / 'public'

SHIM = """<script src="firebase-config.js"></script>
<script>
// La page appelle window.claude.use(...) : on lui répond une fois la personne connectée.
(() => { let ok; const ready = new Promise(r => ok = r); window.__fbResolve = ok;
  window.claude = { use: n => ready.then(api => api[n]), signOut: () => window.__fbSignOut && window.__fbSignOut(),
    deleteAccount: () => window.__fbDeleteAccount() };
  window.LIVRET_BASE = () => ready.then(api => api.base()); })();
</script>
<script type="module" src="firebase-adapter.js"></script>
"""

def main():
    html = (PAGE / 'index.html').read_text(encoding='utf-8')
    if html.count('<script>') != 1:
        sys.exit('index.html : il faut exactement un <script> principal')
    html = html.replace('<script>', SHIM + '<script>', 1)
    OUT.mkdir(exist_ok=True)
    (OUT / 'index.html').write_text(html, encoding='utf-8')
    # data.json (paroles) n'est PAS publié : la base est dans Firestore, réservée aux membres connectés.
    (OUT / 'data.json').unlink(missing_ok=True)
    shutil.copy2(PAGE / 'icon.png', OUT / 'icon.png')
    (OUT / '.nojekyll').touch()  # GitHub Pages : servir les fichiers tels quels
    for f in ('firebase-config.js', 'firebase-adapter.js', 'import.html', 'import.js'):
        shutil.copy2(ROOT / 'src' / f, OUT / f)
    print('public/ construit :', ', '.join(sorted(p.name for p in OUT.iterdir())))
    # Fichier à importer (local seulement, jamais dans le dépôt) : base + travail de l'artifact
    imp = ROOT / 'import'
    base = json.loads((PAGE / 'data.json').read_text(encoding='utf-8'))
    exp = imp / 'artifact-export.json'
    seed = json.loads(exp.read_text(encoding='utf-8')) if exp.exists() else {'docs': {}, 'claudeIds': []}
    (imp / 'livret-import.json').write_text(json.dumps({'base': base, **seed}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('import/livret-import.json prêt')

if __name__ == '__main__':
    main()
