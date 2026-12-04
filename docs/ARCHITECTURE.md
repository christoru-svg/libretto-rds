# Livret capoeira — passage à une application Firebase multi-groupes

*Plan préparé le 4/12/2026, à partir de la page « Livret Rueda de Sol » (artifact claude.ai). À mettre dans le dépôt Git du projet (`docs/ARCHITECTURE.md`).*

## 1. Objectif

Donner à tous les instructeurs des groupes, partout dans le monde, une interface commune pour construire **une seule base de connaissance** de chansons de capoeira : textes, traductions, contexte, décisions. Chaque groupe garde sa propre vue (son répertoire, ses décisions), mais tout le monde contribue à la même base.

Ce que la page actuelle fait déjà, et qui doit rester :

- liste des chansons, filtres, fiche en panneau latéral ;
- statut par chanson (À relire, En attente, Validée, Refusée) ;
- décisions à trancher, avec statut, commentaire et historique ;
- ajout et modification de chansons, avec historique des versions ;
- groupes qui chantent chaque chanson ;
- commentaires par chanson et par décision ;
- fil d'activité ;
- interface en FR, IT, ES.

## 2. Pile technique recommandée

| Besoin | Choix | Pourquoi |
|---|---|---|
| Connexion | Firebase Authentication, fournisseur Google | Demandé ; les instructeurs ont presque tous un compte Google. On pourra ajouter e-mail + lien magique plus tard. |
| Données | Cloud Firestore | Temps réel (comme la page actuelle), règles de sécurité par document, hors ligne. |
| Hébergement | Firebase Hosting | Déploiement depuis Git (GitHub Actions). |
| Logique serveur | Cloud Functions | Rôles (custom claims), invitations, exports, compteurs, modération. |
| Front | Vite + TypeScript, sans gros framework au départ | Le code actuel est en JavaScript « vanilla » : on le découpe en modules sans tout réécrire. Passage à un framework (Svelte, React) possible plus tard. |
| Traductions de l'interface | fichiers JSON par langue (`fr`, `it`, `es`, `pt`, `en`) | Les textes de l'interface sont déjà séparés par langue dans la page. |

## 3. Modèle d'accès

### 3.1 Rôles

Deux niveaux : la **base commune** et chaque **groupe**.

**Rôles sur la base commune** (stockés en *custom claims* Firebase, posés par une Cloud Function) :

| Rôle | Peut |
|---|---|
| `reader` | lire les chansons validées |
| `contributor` (instructeur) | tout lire ; proposer une chanson, une modification, une traduction ; commenter ; répondre aux décisions de son groupe |
| `curator` | valider ou refuser les propositions ; changer le statut d'une chanson ; fusionner ou retirer des chansons |
| `admin` | gérer les rôles, les groupes, les paramètres de la base |

**Rôles dans un groupe** (document `groups/{groupId}/members/{uid}`) :

| Rôle | Peut |
|---|---|
| `member` | voir le répertoire et les décisions du groupe |
| `instructor` | modifier le répertoire du groupe, trancher ses décisions |
| `groupAdmin` | inviter et retirer des membres, nommer des instructeurs, régler le groupe |

Un même compte peut appartenir à plusieurs groupes.

### 3.2 Arrivée d'un nouvel utilisateur

1. Connexion avec Google.
2. Premier passage : création de `users/{uid}` (nom affiché, photo, langue du navigateur), rôle `reader`.
3. Pour contribuer, deux chemins :
   - **lien d'invitation** envoyé par l'admin d'un groupe (jeton à usage limité, vérifié par une Cloud Function) ;
   - **demande d'adhésion** à un groupe, validée par son admin.
4. Un instructeur validé dans un groupe reçoit le rôle `contributor` sur la base commune.

## 4. Données (Firestore)

Le schéma reprend les collections de la page actuelle (`songs`, `answers`, `groups`, `comments`), en les rendant multi-groupes.

```
users/{uid}
  displayName, photoURL, lang, uiLangs[], createdAt, lastSeenAt
  notif: { comments: bool, decisions: bool, digest: 'off'|'daily'|'weekly' }

groups/{groupId}
  name, city, country, lineage?, logoURL, createdAt, createdBy
  settings: { defaultLang, sections[], visibility: 'private'|'listed' }
groups/{groupId}/members/{uid}
  role: 'member'|'instructor'|'groupAdmin', joinedAt, invitedBy
groups/{groupId}/repertoire/{songId}
  addedAt, addedBy, notes            ← remplace le champ « Groupes » actuel
groups/{groupId}/invites/{token}
  role, expiresAt, maxUses, uses

songs/{songId}
  title, titleTr{it,es,fr,en}, section, author, links[]
  lyrics: { pt, es?, it? }           ← langue d'origine + texte
  status: 'todo'|'wait'|'ok'|'no'
  tags[], createdAt, createdBy, updatedAt, updatedBy
songs/{songId}/translations/{lang}
  text, status, by, updatedAt
songs/{songId}/revisions/{revId}
  fields[], before{}, after{}, by, at  ← l'historique « Ancienne version » actuel
songs/{songId}/proposals/{propId}
  kind: 'edit'|'translation'|'merge', changes{}, by, at, status, reviewedBy

decisions/{decisionId}
  songId?, groupId?, question, who, status, comment, history[]
comments/{commentId}
  target: 'song:{id}'|'decision:{id}', text, by, at, editedAt?
activity/{eventId}
  kind, target, by, at, summary       ← écrit par Cloud Functions, lecture seule
settings/base
  languages[], sections[], tags[]
```

Points importants :

- **Propositions plutôt qu'écriture directe.** Un `contributor` crée une `proposal` ; un `curator` l'applique. La page actuelle écrit directement : on garde ce mode pour les curateurs.
- **Activité calculée côté serveur** (Cloud Function sur chaque écriture) : on ne peut pas la falsifier depuis le navigateur.
- **Compteurs** (commentaires, propositions en attente) tenus par Cloud Functions, pour ne pas relire des collections entières.

## 5. Règles de sécurité (esquisse)

```
rules_version = '2';
service cloud.firestore {
  match /databases/{db}/documents {
    function signedIn() { return request.auth != null; }
    function role() { return request.auth.token.role; }
    function isCurator() { return role() in ['curator', 'admin']; }
    function isContributor() { return role() in ['contributor', 'curator', 'admin']; }
    function groupRole(g) { return get(/databases/$(db)/documents/groups/$(g)/members/$(request.auth.uid)).data.role; }

    match /users/{uid} {
      allow read: if signedIn();
      allow write: if request.auth.uid == uid
        && !request.resource.data.diff(resource.data).affectedKeys().hasAny(['role']);
    }
    match /songs/{id} {
      allow read: if signedIn();
      allow write: if isCurator();
      match /proposals/{p} {
        allow read: if signedIn();
        allow create: if isContributor() && request.resource.data.by == request.auth.uid;
        allow update: if isCurator();
      }
      match /revisions/{r} { allow read: if signedIn(); allow write: if false; }
    }
    match /comments/{c} {
      allow read: if signedIn();
      allow create: if isContributor() && request.resource.data.by == request.auth.uid;
      allow update, delete: if resource.data.by == request.auth.uid || isCurator();
    }
    match /groups/{g} {
      allow read: if signedIn();
      allow update: if groupRole(g) == 'groupAdmin';
      match /members/{uid} {
        allow read: if signedIn();
        allow write: if groupRole(g) == 'groupAdmin';
      }
      match /repertoire/{s} {
        allow read: if groupRole(g) != null;
        allow write: if groupRole(g) in ['instructor', 'groupAdmin'];
      }
    }
    match /activity/{e} { allow read: if signedIn(); allow write: if false; }
  }
}
```

À tester avec l'émulateur Firebase avant toute mise en ligne.

## 6. Pages

**Existantes, à garder :** Tableau de bord, Chansons, Décisions, Activité, Sequenze, Retirées et fusionnées, Ressources.

**Nouvelles :**

| Page | Contenu |
|---|---|
| Connexion | Bouton « Continuer avec Google », choix de langue, lien vers la charte. |
| Mon compte | Photo et nom affiché (modifiable), e-mail (lecture seule), groupes et rôle dans chacun, mes contributions (propositions, commentaires), export de mes données, suppression du compte. |
| Paramètres | Langue de l'interface, langues de traduction affichées, thème clair/sombre, notifications (commentaires sur mes chansons, décisions de mes groupes, résumé quotidien ou hebdomadaire). |
| Mon groupe | Infos du groupe, répertoire, membres, invitations (pour `groupAdmin`). |
| Propositions | File des propositions à relire (pour `curator`), avec avant/après comme dans « Retirées et fusionnées ». |
| Administration | Rôles globaux, liste des groupes, paramètres de la base (sections, langues, tags). |

Dans la navigation de gauche : **Mon compte** et **Paramètres** en bas, à côté de Ressources et de la langue ; **Administration** visible seulement pour les admins.

## 7. Migration depuis la page actuelle

1. Exporter les données de la page : `data.json` (297 chansons, décisions, sequenze, retirées) et les collections `songs`, `answers`, `groups`, `comments` (lecture par Claude avec les outils de la page).
2. Script d'import Node (`firebase-admin`) :
   - `data.json` + docs `songs` → `songs/{id}` (les modifications de la page appliquées par-dessus la base) ;
   - historique `log` → `songs/{id}/revisions` ;
   - `answers` → `decisions` ;
   - `groups` + champ `g` des chansons → `groups/{id}` et `groups/{id}/repertoire` ;
   - `comments` → `comments`.
3. Les auteurs de la page actuelle sont des identifiants claude.ai : on les rattache aux comptes Google à la main (petite table de correspondance), sinon « Importé ».
4. Créer le groupe Rueda de Sol et ses admins.

## 8. Avant d'ouvrir au monde entier

- **Droits sur les paroles.** Beaucoup de chansons ont des auteurs connus (par exemple Dandara, enregistrée par Carolina Soares). Une base publique de paroles complètes pose un problème de droits d'auteur. À prévoir : accès réservé aux membres connectés, auteur et source affichés, procédure de retrait sur demande, et avis juridique avant une ouverture publique.
- **Données personnelles (RGPD).** Politique de confidentialité, consentement, export et suppression du compte (prévus dans Mon compte), hébergement des données en région UE (`europe-west`).
- **Modération.** Signalement d'un commentaire ou d'une proposition, retrait par les curateurs, charte de contribution.
- **Langues.** Ajouter `pt` et `en` à l'interface : beaucoup d'instructeurs hors Europe lisent le portugais ou l'anglais.
- **Coûts.** Firestore facture les lectures : pagination de la liste des chansons et compteurs dénormalisés dès le départ. Le niveau gratuit suffit pour les premiers groupes.
- **Sauvegardes.** Export Firestore planifié vers Cloud Storage.

## 9. Étapes proposées

1. **Dépôt Git** : découper `index.html` en modules (Vite + TypeScript), avec une couche d'accès aux données unique (`data/`) pour passer de la base de l'artifact à Firestore sans toucher aux vues.
2. **Firebase** : projet, Auth Google, Firestore en région UE, règles de la section 5, émulateurs en local.
3. **Connexion, Mon compte, Paramètres.**
4. **Migration** des données de la page (section 7).
5. **Groupes et invitations**, puis Mon groupe.
6. **Propositions et curation**, puis Administration.
7. **Pilote** avec 2 ou 3 groupes avant l'ouverture large.

## 10. Questions à trancher

- Qui sont les premiers curateurs de la base commune : les Mestres de Rueda de Sol, ou un comité de plusieurs groupes ?
- Un instructeur peut-il modifier directement une chanson, ou toujours passer par une proposition ?
- La base est-elle visible sans compte (lecture seule), ou réservée aux membres connectés ? (Voir les droits sur les paroles, section 8.)
- Le répertoire d'un groupe est-il visible des autres groupes ?
