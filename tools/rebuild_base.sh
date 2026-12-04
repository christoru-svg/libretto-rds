#!/bin/sh
# Reconstruit la base du livret à partir des fichiers de sources/ (locaux, hors dépôt) :
#   sources/v2.xlsx  ->  sources/v3.xlsx (Excel du livret)  ->  page/data.json (base de la page)
# puis le site (public/) et le fichier à importer (import/livret-import.json).
# Usage, depuis la racine du dépôt : sh tools/rebuild_base.sh
set -e
cd "$(dirname "$0")/.."
PY=.venv/bin/python
[ -x "$PY" ] || { python3 -m venv .venv && .venv/bin/pip -q install openpyxl; }
(cd tools && ../$PY v3_build.py ../sources/v2.xlsx ../sources/lotto1.csv ../sources/v3.xlsx)
(cd tools && ../$PY export_json.py ../sources/v3.xlsx ../sources/lotto1.csv ../page/data.json ../sources/fr_strings.json ../sources/tr_it_es.json)
python3 build.py
echo "Fait. Excel : sources/v3.xlsx ; à importer sur le site : import/livret-import.json"
