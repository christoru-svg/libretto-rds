# Rules for building the songbook list (base v3) from base v2 + decisions of 3/12/2026.
# Each value: (action, target, reason). Actions:
#   'fusion'  -> merged into target (target keeps the song)
#   'retrait' -> removed from the songbook
#   'sequence'-> pot-pourri: goes to the « Sequenze » page, no text in the songbook
#   'sans_texte' -> no text found: listed to be found again
ROW_ACTIONS = {
    'C033': None,  # kept, receives C060
    'C060': ('fusion', 'C033', 'Décision 11 : même chanson (même enregistrement).'),
    'C095': ('fusion', 'C122', 'Décision 13 : deuxième version d’Idalina ; couplets manquants ajoutés en facultatif.'),
    'C108': ('fusion', 'C231', 'Décision 14 : même chanson que Sou angoleiro.'),
    'C100': ('retrait', 'C099', 'Décision 15 : une seule Ê Paraná.'),
    'C258': ('fusion', 'C259', 'Décision 16 : même chanson (ligne sans texte).'),
    'C260': ('fusion', 'C259', 'Décision 16 : même chanson.'),
    'P330': ('fusion', 'C259', 'Décision 16 : même chanson (version de l’appli).'),
    'C106': ('retrait', 'C075', 'Décision 17 : doublon de Cobra verde (déjà noté en 2020).'),
    'C109': ('retrait', 'C153', 'Décision 17 : identique à Mercado modelo (1) (déjà noté en 2020).'),
    'C186': ('retrait', 'C181', 'Décision 17 : doublon de Ô me dá meu dinheiro (déjà noté en 2020).'),
    'C187': ('retrait', 'C183', 'Décision 17 : doublon de Ó nega que vende aí (déjà noté en 2020).'),
    'C267': ('retrait', '', 'Décision du 3/12/2026 : retirée, aucun texte ni enregistrement trouvé.'),
    'A313': ('retrait', '', 'Décision du 3/12/2026 : retirée, c’est le « Joyeux anniversaire » brésilien, pas un chant de capoeira (déjà proposé en 2020).'),
    'C174': ('retrait', '', 'Décision 18 : No mercado modelo retirée (ni enregistrement ni usage).'),
    'C241': ('fusion', 'C244', 'Décision 23 : Tim lá vai viola fusionnée dans Tim tim tim lá vai viola (2).'),
    'P328': ('fusion', 'C244', 'Décision 23 : le texte de l’appli devient celui de Tim tim tim lá vai viola (2).'),
    'C253': ('fusion', 'C254', 'Décision 9 : version Rueda de Sol en encadré sous la version traditionnelle (ligne sans texte).'),
    'P329': ('fusion', 'C254', 'Décision 9 : version Rueda de Sol en encadré sous la version traditionnelle.'),
    'P325': ('fusion', 'C191', 'Décision 35 : Onde vai caiman = Onde vai caimão.'),
    'P327': ('fusion', 'C017', 'Décision 35 : version courte de São Bento me chama.'),
    'C273': ('fusion', 'C182', 'Décision du 3/12/2026 : couplet de O menino é bom recopié sans les marques de chœur (même refrain « Bate palma pra ele ») ; ajouté à la fin de C182.'),
    'C225': ('fusion', 'C224', 'Décision du 3/12/2026 : même chanson que Sereia (1), version sans enregistrement ; ses 2 couplets propres ajoutés en facultatif.'),
    'C220': ('fusion', 'C017', 'Décision du 3/12/2026 : même chanson que Ai, ai, ai, ai, São Bento me chama (même refrain) ; couplets en plus ajoutés en facultatif.'),
    'P320': ('fusion', 'C013', 'Validé le 3/12/2026 : version courte de l’appli d’Abalou Capoeira, aucun couplet en plus.'),
    'P324': ('fusion', 'C061', 'Validé le 3/12/2026 : même chanson que Capoeira é defesa, ataque.'),
    'C078': ('sequence', '', 'Décision 3 : enchaînement → page « Sequenze ».'),
    'C079': ('sequence', '', 'Décision 3 : enchaînement → page « Sequenze ».'),
    'C206': ('sequence', '', 'Décision 3 : enchaînement → page « Sequenze ».'),
    'P321': ('sequence', '', 'Décision 3 : enchaînement → page « Sequenze ».'),
    'P322': ('sequence', '', 'Décision 3 : enchaînement → page « Sequenze ».'),
    'P326': ('sequence', '', 'Décision 3 : enchaînement → page « Sequenze ».'),
    'P323': ('sequence', '', 'Validé le 3/12/2026 : Da da da no Neo enchaîne Dà dà dà no nego, Eu pisei na folha seca et Idalina → page « Sequenze » (et non une fusion avec C082 comme prévu en décision 35).'),
}

# Sources to merge as optional verses into the kept song (main, [secondaries])
MERGE_OPTIONAL = {
    'C033': ['C060'],
    'C122': ['C095'],
    'C231': ['C108'],
    'C259': ['C260', 'P330'],
    'C191': ['P325'],
    'C017': ['C220', 'P327'],
    'C224': ['C225'],
}

# Optional verses taken as whole line ranges (1-based, inclusive) instead of the automatic filter
OPTIONAL_RANGES = {'C224': {'C225': [(17, 22), (25, 30)]}}

# Exact text replacements in the main text: list of (PT old, PT new, IT old, IT new)
# Text taken from block n (0-based, blocks separated by a blank line) of another row, first line (title) dropped
SPLIT_FROM = {'C252': ('C251', 1)}

TEXT_REPLACE = {
  'C252': [('com o\ncorpo', 'com o corpo', 'con il\ncorpo', 'con il corpo'),
           ('me chamo Carolina', 'me chamo [nome]', 'mi chiamo Carolina', 'mi chiamo [nome]')],
  'C179': [(
    'Pintor é ligeiro\n» Paraná\nE Caçapa é ligeiro\n» Paraná',
    'Montanha é ligeiro\n» Paraná\nLa Puma é ligeira\n» Paraná\nEl Puma é ligeiro\n» Paraná',
    'Pintor è ligeiro\n» Paraná\nE Caçapa è ligeiro\n» Paraná',
    'Montanha è ligeiro\n» Paraná\nLa Puma è ligeira\n» Paraná\nEl Puma è ligeiro\n» Paraná')]}

# Verses appended to the main text (PT, IT)
APPEND_VERSES = {'C182': ('Um dois três\n» Bate palma pra ele', 'Uno due tre\n» Fagli un applauso')}

# Text replaced by another row's text
TEXT_FROM = {'C244': 'P328'}

# Box appended under the main text (decision 9)
BOX = {'C254': ('P329', 'Versione Rueda de Sol (da approvare dai Mestres)')}

# Cuts: keep only the first N lines / up to the first blank line
CUT_FIRST_BLOCK = {
    'C251': 'Décision du 3/12/2026 : la 2e partie de la fiche était une autre chanson, « Vai ter brincadeira », remise à sa place (C252).',
    'C058': 'Décision 25 : la 2e partie (« Quem vem lá sou eu ») est la chanson C211 de Mestre Suassuna, déjà dans la liste : retirée d’ici.',
    'L286': 'Décision du 3/12/2026 : « Ê ê ê, zum zum zum » devient une chanson à part (N001).',
}
CUT_LINES = {'C176': (16, 'Décision 28 : gardée seulement la 1re partie avec son refrain ; « Você precisa conhecer a pedra preta… » et « Cajueiro » sont d’autres chansons.')}

TITLES = {
    'C252': 'Vai ter brincadeira',
    'C001': 'A arte de Carybé', 'C005': 'A gente leva rasteira', 'C006': 'A hora é essa',
    'C013': 'Abalou Capoeira', 'C017': 'São Bento me chama', 'C029': 'Angola ê ê, Angola',
    'C033': 'Auê auê auê (Capoeira é da nossa cor)', 'C038': 'Salvador da Bahia', 'C043': 'Bem mansinho',
    'C062': 'Capoeira é luta e dança', 'C065': 'Capoeira me chama eu vou', 'C067': 'Capoeira não pode parar',
    'C068': 'Capoeira que pula moita', 'C071': 'Chamado de Angola', 'C074': 'La chula',
    'C077': 'Cordão de ouro é Besouro Mangangá', 'C082': 'Dá dá dá no nego', 'C086': 'De madeira boa (Cordão de ouro)',
    'C108': 'Sou angoleiro', 'C114': 'Fogo de palha', 'C117': 'Ginga', 'C121': 'Iaiá ioiô',
    'C125': 'Joga aí que eu quero ver', 'C128': 'Jogo de Angola', 'C141': 'Luta de mandingueiro',
    'C144': 'Maior que Deus ninguém', 'C150': 'Meia lua inteira', 'C153': 'Mercado modelo (1)',
    'C154': 'Mercado modelo (2)', 'C161': 'Mulher na roda', 'C165': 'Na beira do cais',
    'C171': 'Nego pega balaio de café', 'C182': 'O menino é bom', 'C183': 'Ó nega que vende aí',
    'C184': 'O que é o berimbau', 'C211': 'Quem vem lá? Sou eu', 'C218': 'Santa Bárbara',
    'C219': 'Santa Maria, mãe de Deus', 'C224': 'Sereia',
    'C228': 'Só vale quem tem', 'C229': 'Solta mandinga (1)', 'C230': 'Solta mandinga (2)',
    'C234': 'Sou eu Maitá, sou eu', 'C236': 'Tá falando mal de mim', 'C244': 'Tim tim tim lá vai viola (2)',
    'C243': 'Tim tim tim lá vai viola (1)', 'C246': 'Topei quero ver cair', 'C254': 'Vamos jogar Capoeira (enquanto a polícia não vem)',
    'C256': 'Vamos jogar Capoeira, vamos tocar berimbau', 'C259': 'Vim lá da Bahia pra lhe ver',
    'C263': 'Vou cantar pra você', 'C265': 'Vou girar o mundo (2)', 'C269': 'Zum zum zum',
    'C270': 'Zum zum zum, Besouro Mangangá', 'C271': 'Zum zum zum, Capoeira mata um',
    'C063': 'Capoeira está de luto', 'C160': 'Moleque é tu',
    'A309': 'Hoje é dia de Nossa Senhora', 'A313': 'Parabéns pra você', 'A318': 'Suíte dos pescadores (puxada de rede)',
    'P331': 'Vou girar o mundo (1)', 'C092': 'Ê baianinha', 'C098': 'E o mar vai virar sertão',
    'C090': 'Dona Maria, como vai você', 'C261': 'Você não sabe o valor que a Capoeira tem',
    'C034': 'Ave Maria, meu Deus', 'C203': 'Princesa Isabel, princesa Isabel', 'C037': 'Bahia axé',
    'C046': 'Besouro Mangangá', 'C198': 'Pisa no massapê escorrega', 'C157': 'Meu mundo', 'C158': 'Meu orgulho',
    'C159': 'Mirar jogar', 'C166': 'Na beira do mar, na areia', 'C074': 'La chula', 'C023': 'Alma libre', 'C214': 'Rueda de Sol',
}

AUTHORS = {
    'C023': 'Groove', 'C117': 'Baobab',
    'C005': 'Instrutor Grilo', 'C006': 'Carolina Soares', 'C062': 'Mestre Barrão', 'C065': 'Mestre Marcos',
    'C067': 'Carolina Soares', 'C114': 'Mestre Fanho', 'C121': 'Edson Show', 'C125': 'Mestre Boa Gente',
    'C141': 'Mestre Barrão', 'C144': 'Mestre Barrão', 'C165': 'Mestre Fanho', 'C211': 'Mestre Suassuna',
    'C236': 'Mestre Ray', 'C261': 'Mestre Burguês', 'L284': 'Mestre Toni Vargas', 'L294': 'Mestre Camisa', 'L297': 'Professor Cravo',
}

SECTION_OVERRIDE = {
    'L298': 'Canti di roda',   # décision 32
    'C074': 'Ladainhas e chulas',  # décision 2
    'C221': 'Ladainhas e chulas',  # note 2020 « ladainha », validé 3/12/2026
    'C227': 'Ladainhas e chulas',  # note 2020 « laidainha », validé 3/12/2026
    'C128': 'Fuori roda',  # décision 7 (samba)
    'C150': 'Fuori roda',  # décision 7 (samba)
}

# Open points per song: (who decides, text)
TODO = {
    'C021': 'Mestres', 'C041': 'Mestres', 'C046': 'Mestres', 'C123': 'Mestres', 'C210': 'Mestres',
    'C217': 'Mestres', 'C057': 'Mestres', 'L279': 'Mestres', 'L278': 'Mestres', 'A309': 'Mestres',
}
NOTES = {
    'C021': 'Décision 6 : quelqu’un sait-il la chanter ? Sinon retirée.',
    'C041': 'Décision 6 : quelqu’un sait-il la chanter ? Sinon retirée.',
    'C046': 'Décision 6 : quelqu’un sait-il la chanter ? Sinon retirée.',
    'C123': 'Décision 6 : quelqu’un sait-il la chanter ? Sinon retirée.',
    'C210': 'Décision 6 : quelqu’un sait-il la chanter ? Sinon retirée.',
    'C217': 'Décision 6 : quelqu’un sait-il la chanter ? Sinon retirée.',
    'L278': 'Décision 20 : gardée en (2). Décision 6 : une des deux versions « non trouvée » en 2020.',
    'L279': 'Décision 20 : gardée en (1). Décision 6 : une des deux versions « non trouvée » en 2020.',
    'C224': 'Décision du 3/12/2026 : fusion de Sereia (1) (C224, base, version des enregistrements) et Sereia (2) (C225, aucune version écoutable trouvée en 2020). Variantes de C225 non reprises : « Cantando leva eles pra lá », « obrigado a falar ».',
    'C254': 'Décision 9 : version traditionnelle + encadré « versione Rueda de Sol » si les Mestres l’acceptent.',
    'C064': 'Décision 10 : gardée avec une note de contexte dans le glossaire ; on choisira de la chanter ou non en roda.',
    'C134': 'Décision 10, validée le 3/12/2026 : gardée avec une note de contexte dans le glossaire (la note 2020 se demandait si elle était sexiste).',
    'C015': 'Décision 22 : renvoi vers Boa viagem (même refrain, couplets différents).',
    'C047': 'Décision 22 : renvoi vers Adeus (Boa viagem).',
    'C045': 'Décision 21 : renvoi vers Roda maravilhosa.',
    'C213': 'Décision 21 : renvoi vers Bem-te-vi voou.',
    'C063': 'Décision 32 : Canti di roda, avec une note sur son usage (chant pour les funérailles).',
    'C215': 'Décision 33 : note « passaggio al maculelê ».',
    'C218': 'Décision 7 : chant de candomblé, gardé seulement s’il est chanté en roda, avec une note sur son origine.',
    'C131': 'Décision 7 : chant de candomblé ?, gardé seulement s’il est chanté en roda, avec une note sur son origine.',
    'A309': 'Décision 34 : gardée si les Mestres la chantent, sinon retirée.',
    'C223': 'Décision 30 : à garder seulement si les Mestres reconnaissent notre texte.',
    'C245': 'Décision 30 : à garder seulement si les Mestres reconnaissent notre texte.',
    'C247': 'Décision 30 : à garder seulement si les Mestres reconnaissent notre texte.',
    'C152': 'Décision du 3/12/2026 : texte gardé tel qu’il est chanté ; « (menino novo) » entre parenthèses = relance du soliste avant le chœur (à expliquer dans la légende du livret).',
    'C252': 'Décision du 3/12/2026 : texte retrouvé dans la fiche C251 (Uma volta só), où il était collé par erreur. Corrigé : vers « com o / corpo » recollé, dernière ligne « Vamos jogar Capoeira » (renvoi à un autre chant) retirée, « me chamo Carolina » (nom de la chanteuse) → « me chamo [nome] » : le soliste dit son propre nom (idée de 2020 : « inserendo nomi »). Note 2020 : « un po\' lunga ».',
    'C179': 'Décision du 3/12/2026 : « Pintor » et « Caçapa » remplacés par Montanha, La Puma et El Puma (nos maîtres). Le soliste peut y citer d’autres capoeiristas de la roda.',
    'C082': 'Décision 29 : texte 2020 gardé (version longue avec intro).',
    'C087': 'Décision 29 : texte 2020 gardé ; couplets en plus facultatifs.',
    'C096': 'Décision 29 : version de Barrão gardée.',
    'C240': 'Décision 29 : version de Suassuna gardée.',
    'C029': 'Décision 24 : renommée « Angola ê ê, Angola ». Décision 29 : texte 2020 gardé.',
    'C028': 'Décision 24 : garde le titre « Angola ê ».',
    'C038': 'Décision 12 : renommée « Salvador da Bahia ».',
    'C039': 'Décision 12 : garde le titre « Bahia Bahia ».',
    'C153': 'Décision 18.', 'C154': 'Décision 18.',
    'C243': 'Décision 23.', 'C242': 'Décision 23 : reste à part.',
    'C023': 'Chanson créée par Groove (membre du groupe), en espagnol, gardée.',
    'C117': 'Chanson créée par Baobab (membre du groupe), en italien, gardée. Note 2020 : « ritmo strano, difficile da fare in roda ».',
    'L300': 'Vers à caractère raciste gardés avec une note dans le glossaire.',
    'A303': 'Vers à caractère raciste gardés avec une note dans le glossaire.',
    'C121': 'Décision 37 : texte rattaché ici (il était sur la ligne Nega io io, C169).',
    'C014': 'Note 2020 : « decidere come fare il coro ».',
    'C035': 'Note 2020 : « ci sono varie canzoni dentro senza titolo, da vedere insieme ». Un couplet est aussi dans Capoeira de São Salvador.',
    'C052': 'Note 2020 : « c’è anche Oi sim sim sim, alla fine ha un doppio coro ».',
    'C066': 'Note 2020 : chanson d’un autre groupe.',
    'C235': 'Note 2020 : parle d’un autre groupe (Axé Capoeira).',
    'C228': 'Note 2020 : texte et traduction mélangés → à vérifier à l’étape des traductions.',
    'C234': 'Note 2020 : traduction et notes dans le texte d’origine → à vérifier à l’étape des traductions.',
    'C204': 'Note 2020 : seulement la partie avant Canarinho da Alemanha.',
    'C004': 'Note 2020 : « ladainha », mais le texte n’en a pas la forme : laissée dans les Canti di roda.',
    'C221': 'Note 2020 : « ladainha » → mise dans les Ladainhas (validé le 3/12/2026).',
    'C227': 'Note 2020 : « laidainha » → mise dans les Ladainhas (validé le 3/12/2026).',
    'C272': 'Décision du 3/12/2026 : chanson à part (refrain « Ô lá, ô laí »). Partage seulement le vers « Topei quero ver cair » avec Topei quero ver cair (C246, refrain « Oa, oaê »).',
    'C182': 'Décision du 3/12/2026 : ajout du couplet « Um dois três / » Bate palma pra ele » (ancienne ligne C273).',
    'C017': 'Décision du 3/12/2026 : fusion de « Ai, ai, ai, ai, São Bento me chama » (C017) et « São Bento me chama » (C220, P327).',
    'C229': 'Deux versions de Solta mandinga gardées en (1) et (2).',
    'C230': 'Deux versions de Solta mandinga gardées en (1) et (2).',
    'C058': 'Décision 25.',
    'C176': 'Décision 28.',
    'L302': 'Décision 26 : seulement la ladainha et sa chula.',
    'L286': 'Décision 27 : titre « Na Lagoa do Abaeté », la fin reste attachée comme chula.',
    'L292': 'Décision 32 : reste dans les Ladainhas.',
    'L298': 'Décision 32 : passe dans les Canti di roda.',
    'C074': 'Décision 2 : page « La chula » en tête de la section Ladainhas.',
    'C092': 'Décision 8 : orthographe « Candomblé ».',
    'C054': 'Décision 8 : orthographe « Camugerê ».',
    'C254+': '',
}

NO_TEXT_NOTES = {
    'C057': 'Capela — note 2020 : « che genere la consideriamo? la mettiamo? ». Décision du 3/12/2026 : question pour les Mestres (la garder ? dans quelle section ?). Écoute : https://www.youtube.com/watch?v=-YUPxtYTM4c',
    'C084': 'Dandara — décision du 3/12/2026 : on la garde ; texte à transcrire (fichier Dandara.docx introuvable). Version de référence : https://open.spotify.com/track/1D1xFmAsq3dgiKGcPAoKeX ; vidéo aussi valable : https://www.youtube.com/watch?v=88Nxi4IuRaI',
    'C169': 'Nega io io — le texte qui était ici est celui de Iaiá ioiô (C121). Lien confirmé le 3/12/2026 (« Nega nega nega ia ia ») : https://youtu.be/84vGlEcyK60 ; texte à transcrire.',
}

# 4/12/2026 : « razza » (raciste) remplacé par « lignaggio » dans toutes les traductions IT
# (équivalents pour les futures traductions : FR « lignée », ES « linaje »).
IT_WORDS = [
  ('della razza brasiliana', 'del lignaggio brasiliano'),
  ('di una razza nobile', 'di un lignaggio nobile'),
  ('di una razza guerriera', 'di un lignaggio guerriero'),
  ('della razza Nera', 'del lignaggio nero'),
  ('quella razza', 'quel lignaggio'),
  ('Razza africana', 'Lignaggio africano'),
  ('Razza baiana', 'Lignaggio baiano'),
  ('Fusione di razza e di colore', 'Fusione di lignaggio e di colore'),
]
