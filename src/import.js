// Page d'import : met la base du livret (et, une fois, le travail fait dans l'artifact) dans Firestore.
import { initializeApp } from 'https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js';
import { getAuth, GoogleAuthProvider, onAuthStateChanged, signInWithPopup, signInWithRedirect } from 'https://www.gstatic.com/firebasejs/10.12.2/firebase-auth.js';
import { initializeFirestore, doc, getDoc, setDoc, writeBatch } from 'https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js';

const app = initializeApp(window.FIREBASE_CONFIG);
const auth = getAuth(app);
const fs = initializeFirestore(app, { ignoreUndefinedProperties: true });
const $ = s => document.querySelector(s);
const PART = 300000; // caractères par morceau : bien sous la limite de 1 Mio par document

let data = null;

$('#login').addEventListener('click', async () => {
  const p = new GoogleAuthProvider(); p.setCustomParameters({ prompt: 'select_account' });
  try { await signInWithPopup(auth, p); }
  catch (e) { if (e && e.code === 'auth/popup-blocked') await signInWithRedirect(auth, p); else $('#who').textContent = 'La connexion n’a pas abouti (' + (e && e.code) + ').'; }
});

onAuthStateChanged(auth, async u => {
  if (!u) return;
  $('#who').textContent = 'Connecté : ' + (u.displayName || 'compte Google');
  $('#login').hidden = true;
  $('#s-role').hidden = false;
  try { await setDoc(doc(fs, 'people', u.uid), { n: (u.displayName || '').slice(0, 80), p: u.photoURL || '', at: new Date().toISOString() }, { merge: true }); } catch (e) {}
  let r = '';
  try { const s = await getDoc(doc(fs, 'roles', u.uid)); r = s.exists() ? s.data().r : ''; }
  catch (e) { $('#role').innerHTML = '<span class="err">Lecture impossible (' + e.code + '). Les règles de firestore.rules sont-elles publiées ?</span>'; return; }
  if (r !== 'admin') {
    $('#role').textContent = r ? 'Ton rôle : ' + r + '. Il faut être admin pour importer.' : 'Tu n’as pas encore de rôle. Il faut être admin pour importer.';
    $('#uid').textContent = u.uid; $('#uidbox').hidden = false;
    $('#copy').onclick = () => navigator.clipboard.writeText(u.uid).then(() => { $('#copy').textContent = 'Copié'; });
    return;
  }
  $('#role').innerHTML = '<span class="ok">Tu es admin.</span>';
  $('#s-file').hidden = false;
});

$('#file').addEventListener('change', async e => {
  data = null; $('#go').disabled = true; $('#msg').textContent = '';
  const f = e.target.files[0]; if (!f) return;
  try {
    data = JSON.parse(await f.text());
    if (!data.base || !Array.isArray(data.base.songs)) throw new Error('pas de base');
    const d = data.docs || {}, n = k => Object.keys(d[k] || {}).length;
    $('#finfo').textContent = `Base : ${data.base.songs.length} chansons (état du ${data.base.date || '?'}). Travail de l’artifact : ${n('answers')} décisions, ${n('songs')} chansons, ${n('groups')} groupes, ${n('comments')} commentaires.`;
    $('#go').disabled = false;
  } catch (err) { $('#finfo').innerHTML = '<span class="err">Ce fichier n’est pas un livret-import.json valide.</span>'; }
});

// Les auteurs de l'artifact (ids claude.ai) deviennent la personne qui importe.
const remap = (v, ids, uid) => typeof v === 'string' ? (ids.includes(v) ? uid : v)
  : Array.isArray(v) ? v.map(x => remap(x, ids, uid))
  : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, remap(x, ids, uid)])) : v;

$('#go').addEventListener('click', async () => {
  if (!data) return;
  const go = $('#go'), msg = $('#msg'); go.disabled = true; msg.className = ''; msg.textContent = 'Import en cours…';
  try {
    const s = JSON.stringify(data.base), parts = [];
    for (let i = 0; i < s.length; i += PART) parts.push(s.slice(i, i + PART));
    for (let i = 0; i < parts.length; i++) await setDoc(doc(fs, 'base', 'p' + i), { d: parts[i] });
    await setDoc(doc(fs, 'base', 'meta'), { parts: parts.length, date: data.base.date || '', songs: data.base.songs.length, at: new Date().toISOString(), by: auth.currentUser.uid });
    let n = 0;
    if ($('#withdocs').checked && data.docs) {
      const ids = data.claudeIds || [], uid = auth.currentUser.uid;
      let b = writeBatch(fs), c = 0;
      for (const [col, docs] of Object.entries(data.docs)) for (const [id, v] of Object.entries(docs)) {
        b.set(doc(fs, col, id), remap(v, ids, uid)); n++;
        if (++c === 400) { await b.commit(); b = writeBatch(fs); c = 0; }
      }
      if (c) await b.commit();
    }
    msg.className = 'ok';
    msg.textContent = `C’est fait : base importée (${data.base.songs.length} chansons, ${parts.length} morceau${parts.length > 1 ? 'x' : ''})` + (n ? `, et ${n} documents de l’artifact.` : '.') + ' Tu peux ouvrir le livret.';
  } catch (e) {
    msg.className = 'err'; msg.textContent = 'L’import a échoué (' + (e.code || e.message) + '). Rien n’est perdu : tu peux relancer.';
  }
  go.disabled = false;
});
