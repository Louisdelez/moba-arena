-- Moba Arena : base du service central (PostgreSQL 14 ou plus recent).
-- Les fichiers de ce dossier sont joues dans l'ordre, une seule fois chacun, au demarrage du service.

-- ------------------------------------------------------------------ Comptes
create table comptes (
	id            bigint generated always as identity primary key,
	identifiant   text not null unique,              -- pour se connecter ; jamais montre aux autres
	pseudo        text not null,                     -- ce que les autres voient
	pseudo_cle    text not null unique,              -- le pseudo sans accents, espaces ni majuscules : deux noms trop proches sont le meme
	mot_de_passe  text not null,                     -- argon2id, jamais le mot de passe lui-meme
	secours       text not null,                     -- code de secours, argon2id lui aussi
	cree          timestamptz not null default now(),
	vu            timestamptz not null default now(),
	banni_jusqua  timestamptz,
	banni_motif   text not null default ''
);

create table sessions (
	jeton    bytea primary key,                      -- sha-256 du jeton : une copie de la base n'ouvre aucun compte
	compte   bigint not null references comptes on delete cascade,
	cree     timestamptz not null default now(),
	expire   timestamptz not null
);
create index sessions_compte on sessions (compte);

-- ------------------------------------------------------------------ Progression
create table profils (
	compte          bigint primary key references comptes on delete cascade,
	niveau          int not null default 1 check (niveau >= 1),
	xp              int not null default 0 check (xp >= 0),
	essence         int not null default 600 check (essence >= 0),
	icone           int not null default 0,
	statut          text not null default '',        -- la phrase que lisent les amis
	victoires       int not null default 0,
	defaites        int not null default 0,
	premiere_jour   date,                            -- derniere « premiere victoire du jour »
	prefs           jsonb not null default '{}',     -- choix du joueur : runes, sorts, tenues portees, atelier de la Nuee
	-- Honneur, de 1 a 5 ; tout le monde commence a 3
	honneur         int not null default 3 check (honneur between 1 and 5),
	honneur_points  int not null default 0,
	honneur_dettes  int not null default 0,          -- parties propres a jouer avant de remonter a 3
	votes           int not null default 1,          -- voix a donner apres la prochaine partie
	honore          boolean not null default false,  -- a recu une voix a la partie precedente
	-- Sanctions
	esquives        int not null default 0,          -- palier d'esquive, redescend d'un cran par jour
	esquive_quand   timestamptz,
	refus           int not null default 0,
	refus_quand     timestamptz,
	abandons        int not null default 0,          -- palier d'abandon, redescend d'un cran par semaine
	abandon_quand   timestamptz,
	lente_minutes   int not null default 0,          -- file lente : minutes d'attente ajoutees
	lente_parties   int not null default 0,          -- et pour combien de parties encore
	bloque_jusqua   timestamptz,                     -- pas de recherche avant cette heure
	-- Hebergement
	hebergees       int not null default 0,
	interrompues    int not null default 0
);

create table tenues (compte bigint not null references comptes on delete cascade, hero int not null, chroma int not null, primary key (compte, hero, chroma));
create table icones (compte bigint not null references comptes on delete cascade, icone int not null, primary key (compte, icone));

create table maitrises (
	compte   bigint not null references comptes on delete cascade,
	hero     int not null,
	points   bigint not null default 0,
	niveau   int not null default 1,
	marques  int not null default 0,                 -- demandees a partir du niveau 5
	etape    int not null default 0,                 -- etapes de la saison deja franchies
	saison   int not null default 1,
	meilleure text not null default '',
	jouees   int not null default 0,
	gagnees  int not null default 0,
	vu       timestamptz not null default now(),
	primary key (compte, hero)
);

-- ------------------------------------------------------------------ Classement
-- Une ligne par echelle. « 3v3 » et « 5v5 » sont les files classees ; les autres ne servent qu'a former des equipes de force egale.
create table classements (
	compte       bigint not null references comptes on delete cascade,
	echelle      text not null,
	saison       int not null,
	mmr          double precision not null default 1200,
	parties      int not null default 0,
	palier       int not null default -1,            -- -1 : pas encore classe ; 0 Fer ... 6 Diamant, 7 Maitre, 8 Grand Maitre, 9 Challenger
	division     int not null default 4,             -- 4 a 1 ; 1 au-dessus de Diamant
	lp           int not null default 0,
	placements   int not null default 5,             -- parties de placement restantes
	bouclier     int not null default 0,             -- parties pendant lesquelles on ne peut pas changer de palier vers le bas
	victoires    int not null default 0,
	defaites     int not null default 0,
	reserve      int not null default 0,             -- jours sans jouer avant de perdre des points (Diamant et plus)
	sommet       int not null default -1,            -- meilleur palier de la saison
	derniere     timestamptz,
	primary key (compte, echelle, saison)
);
create index classements_ordre on classements (echelle, saison, palier desc, division, lp desc);

-- ------------------------------------------------------------------ Amis
create table amis (
	compte   bigint not null references comptes on delete cascade,
	ami      bigint not null references comptes on delete cascade,
	dossier  text not null default '',
	note     text not null default '',
	depuis   timestamptz not null default now(),
	primary key (compte, ami), check (compte <> ami)
);
create table demandes (
	de     bigint not null references comptes on delete cascade,
	vers   bigint not null references comptes on delete cascade,
	quand  timestamptz not null default now(),
	primary key (de, vers), check (de <> vers)
);
create index demandes_vers on demandes (vers);
create table dossiers (compte bigint not null references comptes on delete cascade, nom text not null, rang int not null default 0, primary key (compte, nom));
create table bloques (compte bigint not null references comptes on delete cascade, bloque bigint not null references comptes on delete cascade, primary key (compte, bloque));
create table messages (
	id     bigint generated always as identity primary key,
	de     bigint not null references comptes on delete cascade,
	vers   bigint not null references comptes on delete cascade,
	texte  text not null,
	quand  timestamptz not null default now(),
	lu     boolean not null default false
);
create index messages_paire on messages (least(de, vers), greatest(de, vers), id desc);
create index messages_non_lus on messages (vers) where not lu;

-- ------------------------------------------------------------------ Parties
create table parties (
	id          bigint primary key,                  -- donne par le service
	file        text not null,
	carte       text not null,
	saison      int not null,
	etat        text not null default 'preparation', -- preparation, choix, jeu, finie, annulee, interrompue, litige
	hote        bigint references comptes on delete set null,
	serveur     text not null default '',
	cree        timestamptz not null default now(),
	debut       timestamptz,
	fin         timestamptz,
	duree       int not null default 0,
	vainqueur   int not null default -1
);
create index parties_vives on parties (etat) where etat in ('preparation', 'choix', 'jeu');

create table partie_joueurs (
	partie     bigint not null references parties on delete cascade,
	compte     bigint not null references comptes on delete cascade,
	siege      int not null,
	equipe     int not null,
	groupe     bigint not null default 0,
	poste      int not null default -1,
	hero       int not null default -1,
	k int not null default 0, d int not null default 0, a int not null default 0, cs int not null default 0, gold int not null default 0, degats int not null default 0, soins int not null default 0,
	niveau     int not null default 0,
	objets     int[] not null default '{}',
	place      int not null default 0,
	gagne      boolean not null default false,
	abandon    boolean not null default false,
	note       text not null default '',
	xp int not null default 0, essence int not null default 0, maitrise int not null default 0,
	lp int not null default 0,                       -- points gagnes ou perdus
	palier int not null default -1, division int not null default 4, lp_apres int not null default 0,
	primary key (partie, compte)
);
create index partie_joueurs_compte on partie_joueurs (compte, partie desc);

create table honneurs (
	partie  bigint not null references parties on delete cascade,
	de      bigint not null references comptes on delete cascade,
	vers    bigint not null references comptes on delete cascade,
	quand   timestamptz not null default now(),
	primary key (partie, de, vers), check (de <> vers)
);

-- ------------------------------------------------------------------ Serveurs reconnus par la personne qui tient le service
create table cles_serveurs (cle bytea primary key, nom text not null, officiel boolean not null default true, cree timestamptz not null default now());

-- Divers : cle « saison », date du dernier entretien...
create table reglages (cle text primary key, valeur text not null);
