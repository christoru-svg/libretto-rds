# Libretto RDS : le livret sur Firebase

C'est la page « Livret Rueda de Sol » (l'artifact claude.ai), branchée sur le projet Firebase `libretto-rds` :

- connexion avec un compte Google (Firebase Authentication) ;
- données partagées dans Cloud Firestore : réponses aux décisions, chansons modifiées ou ajoutées, groupes, commentaires, rôles, profils.

## Fichiers

| Fichier | Rôle |
|---|---|
| `src/firebase-config.js` | Configuration du projet. Elle n'est pas secrète. |
| `src/firebase-adapter.js` | Connexion Google et accès à Firestore. Il donne à la page la même interface que l'artifact. |
| `page/` | La page du livret (la même que l'artifact claude.ai) et son logo. `page/data.json` (paroles) reste en local, hors du dépôt. |
| `src/import.html`, `src/import.js` | Page d'import, réservée aux admins : met la base dans Firestore. |
| `build.py` | Construit `public/` (le site) et `import/livret-import.json` (le fichier à importer, local seulement). |
| `firestore.rules` | Règles de sécurité : qui peut lire et écrire quoi. |
| `firebase.json` | Réglages pour un futur déploiement sur Firebase Hosting. |
| `tools/` | Scripts qui fabriquent la base à partir de l'Excel (voir `tools/README.md`). Leurs fichiers sources (`sources/`) restent en local. |
| `public/` | Le site à mettre en ligne. Il est généré par `build.py` : ne pas le modifier à la main. |

La page reste une seule source (`page/index.html`). Toute modification se fait là, puis on relance `python3 build.py`.

## Mise en route, dans la console Firebase

À faire une seule fois sur https://console.firebase.google.com, projet **libretto-rds**.

1. **Authentication**
   - Cliquer sur « Commencer ».
   - Dans l'onglet « Méthode de connexion », activer **Google** et choisir l'e-mail d'assistance.
2. **Firestore Database**
   - Cliquer sur « Créer une base de données ».
   - Emplacement : **europe-west** (par exemple `europe-west1`), pour le RGPD. Il ne pourra plus être changé ensuite.
   - Mode : **production**.
3. **Règles Firestore**
   - Dans Firestore, onglet « Règles », remplacer le contenu par celui de `firestore.rules`.
   - Cliquer sur « Publier ».
4. **Devenir admin**
   - Ouvrir `import.html` et se connecter avec Google : la page affiche ton uid, avec un bouton Copier.
   - Dans Firestore, créer la collection `roles`, avec un document dont l'identifiant est cet uid et un champ `r` (chaîne) = `admin`.
   - Recharger `import.html` : elle indique « Tu es admin ».
5. **Importer la base**
   - Ouvrir `import.html` sur le site (ou en local), se connecter, puis choisir `import/livret-import.json`.
   - La première fois, cocher « Importer aussi le travail fait dans l'artifact » : décisions, Dandara et Nega io io, groupes.
   - À refaire, sans cocher, chaque fois que la base est régénérée depuis le fichier Excel.
6. **Domaines autorisés**
   - Authentication, onglet « Paramètres », « Domaines autorisés ».
   - Ajouter le domaine où le site sera en ligne, par exemple `christoru-svg.github.io`.
   - `localhost` y est déjà.

## Rôles

- **Sans rôle** : lecture seule.
- **Contributeur** : modifie et ajoute des chansons, répond aux décisions, commente.
- **Curateur** : comme Contributeur, et peut supprimer les commentaires des autres.
- **Admin** : gère les rôles, depuis « Membres et accès ».

Les règles Firestore appliquent ces droits côté serveur : la page seule ne suffit pas à les contourner.

## Mise en ligne

**GitHub Pages**, comme l'appli chansons RDS. Adresse : https://christoru-svg.github.io/libretto-rds/

- Le site est la branche `gh-pages`, qui contient seulement le dossier `public/`.
- Réglage à faire une fois sur GitHub : Settings > Pages > Source : **Deploy from a branch**, branche `gh-pages`, dossier `/ (root)`.
- Domaine à autoriser dans Firebase (étape 6) : `christoru-svg.github.io`.
- Après une modification de la page : `python3 build.py`, commit et push sur `main`, puis mise à jour du site :

```bash
git subtree push --prefix public origin gh-pages
```

**Firebase Hosting** se fait plus tard, avec l'outil `firebase` (il demande Node.js) : `firebase deploy`.

## Points d'attention

- **Paroles.** Elles sont dans Firestore (collection `base`), lisibles seulement par les membres connectés. `page/data.json` et `import/` sont exclus du dépôt par `.gitignore` : le dépôt est public.
- **Google Analytics.** Il n'est pas activé : il faudrait d'abord un bandeau de consentement (RGPD).
