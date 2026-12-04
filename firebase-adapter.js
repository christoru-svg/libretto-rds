// Adaptateur Firebase pour la page du livret.
// La page parle à ses données par window.claude.use('db') et window.claude.use('user').
// Ce module fournit la même interface, branchée sur Firebase Authentication (Google) et Cloud Firestore.
import { initializeApp } from 'https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js';
import { getAuth, GoogleAuthProvider, onAuthStateChanged, signInWithPopup, signInWithRedirect, signOut, deleteUser, reauthenticateWithPopup } from 'https://www.gstatic.com/firebasejs/10.12.2/firebase-auth.js';
import { initializeFirestore, persistentLocalCache, persistentMultipleTabManager, collection, doc, onSnapshot, setDoc, deleteDoc, getDoc, getDocs, query, where } from 'https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js';

const app = initializeApp(window.FIREBASE_CONFIG);
const auth = getAuth(app);
// Copie locale de Firestore (IndexedDB) : le livret s'ouvre aussi sans réseau, une fois chargé une première fois.
let fs;
try { fs = initializeFirestore(app, { ignoreUndefinedProperties: true, localCache: persistentLocalCache({ tabManager: persistentMultipleTabManager() }) }); }
catch (e) { fs = initializeFirestore(app, { ignoreUndefinedProperties: true }); }

// Une écriture refusée par les règles rend la page « lecture seule », comme dans l'artifact.
const mapErr = e => { if (e && e.code === 'permission-denied') { const x = new Error(e.message); x.code = 'invalid_argument'; throw x; } throw e; };

const db = {
  collection: name => ({
    onSnapshot: (cb, onErr) => onSnapshot(collection(fs, name),
      s => cb({ metadata: { fromCache: s.metadata.fromCache }, docs: s.docs.map(d => ({ id: d.id, data: () => d.data() })) }),
      e => { console.error('Firestore', name, e.code || e); if (onErr) onErr(e); })
  }),
  doc: path => ({
    set: v => setDoc(doc(fs, path), v).catch(mapErr),
    delete: () => deleteDoc(doc(fs, path)).catch(mapErr)
  })
};

const user = {
  id: async () => auth.currentUser ? auth.currentUser.uid : '',
  isOwner: async () => false, // les admins sont dans la collection « roles »
  can: async () => true,      // ce que chacun peut écrire est décidé par les règles Firestore
  profiles: async ids => {
    const out = {};
    await Promise.all(ids.map(async id => {
      try { const s = await getDoc(doc(fs, 'people', id)); if (s.exists()) out[id] = { name: s.data().n || '' }; } catch (e) {}
    }));
    return out;
  },
  search: async q => {
    const s = await getDocs(collection(fs, 'people')), k = q.toLowerCase();
    return s.docs.map(d => ({ id: d.id, name: d.data().n || '' })).filter(p => p.name.toLowerCase().includes(k)).slice(0, 10);
  }
};

// Base du livret (l'ancien data.json), rangée dans Firestore en morceaux de texte :
// base/meta = {parts, date, at} et base/p0, base/p1… = {d: morceau du JSON}.
// Seuls les membres connectés peuvent la lire.
async function base() {
  const m = await getDoc(doc(fs, 'base', 'meta'));
  if (!m.exists()) { notice(); throw new Error('base absente'); }
  const n = m.data().parts | 0, parts = await Promise.all([...Array(n)].map((_, i) => getDoc(doc(fs, 'base', 'p' + i))));
  return JSON.parse(parts.map(p => p.exists() ? p.data().d : '').join(''));
}
const NB = {
  fr: ['La base des chansons n’est pas encore dans Firestore.', 'Un admin doit l’importer une fois depuis la page d’import.', 'Ouvrir la page d’import'],
  it: ['La base delle canzoni non è ancora in Firestore.', 'Un admin deve importarla una volta dalla pagina di importazione.', 'Apri la pagina di importazione'],
  es: ['La base de canciones aún no está en Firestore.', 'Un admin debe importarla una vez desde la página de importación.', 'Abrir la página de importación']
};
function notice() {
  const t = NB[lang()], d = document.createElement('div');
  d.className = 'fbgate';
  d.innerHTML = `<style>.fbgate{position:fixed;inset:0;z-index:100;display:grid;place-items:center;padding:20px;background:var(--bg,#faf7f2)}.fbgate .box{width:min(420px,100%);background:var(--card,#fff);border-radius:20px;box-shadow:var(--lift,0 6px 18px -12px #0004);padding:28px;display:grid;gap:12px;text-align:center}.fbgate a{display:block;padding:12px;border-radius:14px;background:var(--ink,#1d1a16);color:var(--bg,#fff);font-weight:700;text-decoration:none}</style>
    <main class="box"><h1 style="margin:0;font-size:22px">${t[0]}</h1><p style="margin:0">${t[1]}</p><a href="import.html">${t[2]}</a></main>`;
  for (const el of document.body.children) el.inert = true;
  document.body.appendChild(d);
}

// Écran de connexion
const T = {
  fr: { sub: 'Connecte-toi avec ton compte Google pour lire le livret et y contribuer.', btn: 'Continuer avec Google', err: 'La connexion n’a pas abouti. Réessaie ; si ça bloque encore, autorise les fenêtres pop-up pour ce site.', note: 'Ton nom et ta photo Google sont visibles des autres membres connectés.' },
  it: { sub: 'Accedi con il tuo account Google per leggere il libretto e contribuire.', btn: 'Continua con Google', err: 'Accesso non riuscito. Riprova; se si blocca ancora, consenti le finestre pop-up per questo sito.', note: 'Il tuo nome e la tua foto Google sono visibili agli altri membri connessi.' },
  es: { sub: 'Inicia sesión con tu cuenta de Google para leer el cancionero y contribuir.', btn: 'Continuar con Google', err: 'No se pudo iniciar sesión. Vuelve a intentarlo; si sigue fallando, permite las ventanas emergentes para este sitio.', note: 'Tu nombre y tu foto de Google son visibles para los demás miembros conectados.' }
};
export const lang = () => { try { const s = JSON.parse(localStorage.getItem('livret-v4') || '{}').lang; if (T[s]) return s; } catch (e) {} const n = (navigator.language || 'fr').slice(0, 2); return T[n] ? n : 'fr'; };

let gate = null;
function showGate() {
  if (gate) return;
  const t = T[lang()];
  gate = document.createElement('div');
  gate.className = 'fbgate';
  gate.innerHTML = `<style>
    .fbgate{position:fixed;inset:0;z-index:100;display:grid;place-items:center;padding:20px;background:var(--bg,#faf7f2)}
    .fbgate .box{width:min(400px,100%);background:var(--card,#fff);border-radius:20px;box-shadow:var(--lift,0 6px 18px -12px #0004);padding:28px;display:grid;gap:14px;text-align:center;justify-items:center}
    .fbgate img{width:64px;height:64px;border-radius:14px}
    .fbgate h1{margin:0;font:800 30px/1.05 "Big Shoulders Display","Arial Narrow",sans-serif;text-transform:uppercase}
    .fbgate p{margin:0;color:var(--mut,#6b6358)}
    .fbgate button{width:100%;min-height:48px;border:0;border-radius:14px;background:var(--ink,#1d1a16);color:var(--bg,#fff);font:inherit;font-weight:700;cursor:pointer}
    .fbgate .err{color:var(--red,#b8200f)}
    .fbgate small{color:var(--mut,#6b6358);font-size:13px}
  </style>
  <main class="box" aria-labelledby="fbg-h">
    <img src="icon.png" alt="" width="64" height="64">
    <h1 id="fbg-h">Rueda de Sol</h1>
    <p>${t.sub}</p>
    <button type="button" id="fbg-go">${t.btn}</button>
    <p class="err" id="fbg-err" role="alert"></p>
    <small>${t.note}</small>
  </main>`;
  for (const el of document.body.children) el.inert = true; // la page derrière n'est pas utilisable avant la connexion
  document.body.appendChild(gate);
  const btn = gate.querySelector('#fbg-go');
  btn.focus();
  btn.addEventListener('click', async () => {
    gate.querySelector('#fbg-err').textContent = '';
    const p = new GoogleAuthProvider();
    p.setCustomParameters({ prompt: 'select_account' });
    try { await signInWithPopup(auth, p); }
    catch (e) {
      if (e && (e.code === 'auth/popup-blocked' || e.code === 'auth/operation-not-supported-in-this-environment')) { try { await signInWithRedirect(auth, p); return; } catch (e2) {} }
      if (e && e.code === 'auth/popup-closed-by-user') return;
      console.error('Auth', e && e.code);
      gate.querySelector('#fbg-err').textContent = t.err;
    }
  });
}

let started = false;
onAuthStateChanged(auth, async u => {
  if (!u) { if (started) location.reload(); else showGate(); return; }
  if (started) return;
  started = true;
  if (gate) { gate.remove(); gate = null; for (const el of document.body.children) el.inert = false; }
  // Fiche publique minimale (nom et photo Google) pour afficher les auteurs et chercher des membres.
  // Sans attendre la réponse du serveur : hors ligne, l'écriture part plus tard.
  setDoc(doc(fs, 'people', u.uid), { n: (u.displayName || '').slice(0, 80), p: u.photoURL || '', at: new Date().toISOString() }, { merge: true }).catch(e => console.error('people', e.code || e));
  window.__fbResolve({ db, user, base });
});

window.__fbSignOut = () => signOut(auth);

// Suppression du compte : commentaires, profil, fiche Google et rôle, puis le compte Firebase.
// Les modifications de chansons et les réponses aux décisions restent (travail commun), sans nom.
window.__fbDeleteAccount = async () => {
  const u = auth.currentUser; if (!u) return;
  const cs = await getDocs(query(collection(fs, 'comments'), where('by', '==', u.uid)));
  for (const d of cs.docs) await deleteDoc(d.ref);
  await deleteDoc(doc(fs, 'users', u.uid));
  await deleteDoc(doc(fs, 'people', u.uid));
  await deleteDoc(doc(fs, 'roles', u.uid));
  try { await deleteUser(u); }
  catch (e) {
    if (e && e.code === 'auth/requires-recent-login') { await reauthenticateWithPopup(u, new GoogleAuthProvider()); await deleteUser(u); }
    else throw e;
  }
  location.reload();
};
