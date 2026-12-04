# Outils : fabriquer la base du livret

Ces scripts transforment le fichier Excel de travail en base du livret.

```
sources/v2.xlsx  ──v3_build.py──▶  sources/v3.xlsx  ──export_json.py──▶  page/data.json
```

| Script | Rôle |
|---|---|
| `v3_rules.py` | Toutes les décisions appliquées à la base : fusions, retraits, titres, auteurs, notes, sections, mots à traduire (par exemple raça → lignaggio). C'est le fichier à modifier quand une décision est prise. |
| `v3_build.py` | Construit l'Excel du livret (onglets Livret, Sequenze, Retirées et fusionnées, Questions ouvertes) en appliquant `v3_rules.py`. |
| `export_json.py` | Transforme l'Excel en `page/data.json`, avec les traductions IT/ES des notes. |
| `make_pdf_html.py` | Prépare les pages à imprimer (livret complet, livret de roda, décisions). |
| `rebuild_base.sh` | Enchaîne tout, puis `build.py`. |

## Fichiers sources (hors dépôt)

Le dossier `sources/` reste en local, il est exclu par `.gitignore`. Il contient les paroles et les traductions :

- `v2.xlsx` : la base de départ ;
- `lotto1.csv` : les ladainhas corrigées ;
- `fr_strings.json` et `tr_it_es.json` : les notes en français et leurs traductions ;
- les scripts du lot 1 (`corrections.py`, `lotto1.py`), qui contiennent des traductions complètes.

## Après une décision

1. Modifier `tools/v3_rules.py`.
2. Lancer `sh tools/rebuild_base.sh`.
3. Sur le site, réimporter `import/livret-import.json` depuis `import.html`, **sans cocher** « travail de l'artifact ».
4. Commit et push de `tools/`. Le site n'est à republier que si la page elle-même a changé.

Les décisions prises sur le site (réponses, statuts, groupes, ajouts de chansons) sont dans Firestore. Pour les reporter dans la base, il faut les lire, les écrire dans `v3_rules.py`, puis reconstruire.
