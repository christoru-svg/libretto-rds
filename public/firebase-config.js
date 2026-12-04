// Configuration du projet Firebase « libretto-rds ».
// Ces valeurs identifient le projet : elles ne sont pas secrètes et peuvent être publiques.
// La sécurité vient des règles Firestore (firestore.rules) et des domaines autorisés dans Firebase Authentication.
window.FIREBASE_CONFIG = {
  apiKey: "AIzaSyAYAbl29CTSqT06EEXlEMND_iuMam7-1bI",
  authDomain: "libretto-rds.firebaseapp.com",
  projectId: "libretto-rds",
  storageBucket: "libretto-rds.firebasestorage.app",
  messagingSenderId: "305429399197",
  appId: "1:305429399197:web:79d01a9a97383982eab674"
};

// Rôle d'une personne connectée qui n'a pas encore de rôle : lecture seule.
// Un admin lui donne ensuite le rôle Contributeur dans « Membres et accès ».
window.LIVRET_DEFAULT_ROLE = 'reader';
