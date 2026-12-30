# Le montage de la bande-annonce, cale sur la musique : 120 battements par minute, premier temps des mesures a x,52 s.
#   0 - 19,52 calme | 19,52 explosion | 67,52 accalmie | 99,52 bataille | 131,52 montee | 147,52 silence | 149,52 final | 165,52 derniere note
P = 'E:/Moba Arena/Art/affiches/apres/'
S = 'E:/Moba Arena/Saved/Art/site/'
MUSIQUE = 'D:/Film/musique/choisie.wav'

# fond, sujet detoure, couleur des braises, sens, graine, force du vent, cadre (echelle, x, y), visage (x, y, rayon calme)
PEINTURES = {
    'kaldor': (P + '00_kaldor_paysage.png', S + '00_paysage.png', (255, 170, 80), 1, 1, 1.0, (1.05, 0, 0), (0.70, 0.18, 0.30)),
    'sylve': (P + '01_sylve_paysage.png', S + '01_paysage.png', (120, 255, 190), -1, 2, 1.0, (1.05, 0, 0), (0.75, 0.32, 0.26)),
    'ignara': (P + '02_ignara_paysage.png', S + '02_paysage.png', (255, 130, 60), 1, 3, 1.1, (1.05, 0, 0), (0.67, 0.25, 0.26)),
    'gorn': (P + '03_gorn_paysage.png', S + '03_paysage.png', (255, 205, 110), -1, 4, 0.8, (1.05, 0, 0), (0.66, 0.22, 0.28)),
    'vesper': (P + '04_vesper_paysage.png', S + '04_paysage.png', (205, 130, 255), 1, 5, 1.0, (1.05, 0, 0), (0.71, 0.27, 0.26)),
    'elwen': (P + '05_elwen_paysage.png', S + '05_paysage.png', (150, 200, 255), -1, 6, 1.0, (1.05, 0, 0), (0.65, 0.24, 0.26)),
    'groupe': ('E:/Moba Arena/Saved/Art/T_UI_Accueil.png', 'E:/Moba Arena/Saved/Art/T_UI_Equipe.png', (255, 180, 90), 1, 7, 0.8, (1.14, -0.055, -0.065), (0.69, 0.55, 0.40), True),
}
DECORS = {'logo': ('E:/Moba Arena/Saved/Art/T_UI_Accueil.png', (255, 180, 90), 8, 0.30, (1.08, -0.02, 0))}

pl = lambda n, d, **o: ('plan', n, d, o)
pe = lambda n, d, **o: ('peinture', n, d, o)
CHOC = dict(eclair=0.75, choc=1)

COUPES = [
    # Acte 1 : la nuit
    pl('a01_survol', 5.52, de=0.6),
    pl('a02_voie', 4, de=0.5, fondu=0.7),
    pl('a04_gardien', 4, de=1.5, fondu=0.7),
    pl('a05_autel', 3, de=0.5, fondu=0.5),
    pl('a06_yeux', 2.75, de=3.6, fondu=0.5),
    ('noir', '', 0.25, {}),
    # Acte 2 : les six
    pe('kaldor', 3, **CHOC), pl('k01_charge', 2.5, de=0.2), pl('k02_jugement', 2.5, de=0.1),
    pe('sylve', 3, **CHOC), pl('s01_vise', 2, de=0.4), pl('s02_fleche', 3, de=0.2),
    pe('ignara', 3, **CHOC), pl('i01_braise', 2, de=2.0), pl('i02_meteore', 3, de=1.1),
    pe('gorn', 3, **CHOC), pl('g01_marche', 2, de=0.3), pl('g03_seisme', 3, de=0.1),
    pe('vesper', 3, **CHOC), pl('v01_ombre', 2.5, de=0.1), pl('v02_pas', 2.5, de=0.4),
    pe('elwen', 3, **CHOC), pl('e01_lune', 2.5, de=0), pl('e02_clair', 2.5, de=0.4),
    # Acte 3 : la foret, puis la Tisseuse
    pl('b06_autel', 4, de=1.9, eclair=0.3),
    pl('b04_golems', 3, de=0.3), pl('b05_loups', 3, de=0.1),
    pl('t01_entree', 5, de=0.2, fondu=0.4),
    pl('t02_reveil', 4, de=0.4),
    pl('t03_combat', 5.5, de=0.1), pl('t04_pattes', 3, de=0.2), pl('t05_mort', 4.5, de=0),
    # La bataille : des plans de 2 a 4 secondes, a la vitesse du jeu
    pl('b01_vagues', 4, de=0.5, **CHOC), pl('b02_choc', 4, de=0.3),
    pl('c01_face', 3, de=0.75), pl('c02_melee', 3, de=0.2, eclair=0.3), pl('c03_melee_bas', 2, de=0.2),
    pl('s03_pluie', 2, de=0.2), pl('k03_tournoie', 3, de=0.1, eclair=0.3), pl('g02_grappin', 3, de=0.2),
    pl('b07_tour_tire', 2, de=0.2), pl('b08_tour_tombe', 3, de=0.1), pl('c04_ultimes', 3, de=0.2),
    # L'assaut
    pl('n01_assaut', 4, de=0.2, **CHOC), pl('n02_inhibiteur', 3, de=0.1), pl('n03_nexus', 4, de=0.4),
    pl('i03_nova', 1, de=0.2), pl('v03_dagues', 1, de=0.2), pl('e01_lune', 1, de=0.2),
    pl('n04_victoire', 2, de=1.0),
    ('noir', '', 2.0, {}),
    pl('n04_victoire', 4, de=3.03, eclair=1.4, choc=1.5),
    pl('k02_jugement', 2, de=0.5), pl('i02_meteore', 2, de=1.9), pl('s02_fleche', 2, de=1.0), pl('c04_ultimes', 2, de=2.6),
    pe('groupe', 4, **CHOC),
    ('decor', 'logo', 14.48, dict(eclair=1.0)),
]

TITRES = [
    dict(t0=1.2, t1=5.0, lignes=['Il y a mille ans,', 'la nuit est tombée sur une forêt.'], tailles=[120, 150], voile=0.62),
    dict(t0=6.0, t1=9.3, lignes=['Elle ne s’est jamais relevée.'], tailles=[150], voile=0.62),
    dict(t0=13.9, t1=18.6, lignes=['Celui qui tient le Bois', 'décide où mènent les fils.'], tailles=[150, 150], voile=0.62),
]
for i, (n, q) in enumerate((('Kaldor', 'la Lame du Crépuscule'), ('Sylve', 'l’Arbalétrière des Brumes'), ('Ignara', 'la Dernière Braise'), ('Gorn', 'le Gardien de Granit'), ('Vesper', 'l’Ombre de Minuit'), ('Elwen', 'la Veilleuse de Lune'))):
    TITRES.append(dict(t0=19.52 + 8 * i + 0.12, t1=19.52 + 8 * i + 3.0, lignes=[n, q], tailles=[230, 98], x=0.255, y=0.76, entre=0.3, sort=0.12, ech=0.05))
TITRES.append(dict(t0=168.0, t1=177.6, lignes=['Le Bois-sans-Aube', 'Trois contre trois'], tailles=[110, 72], y=0.80, entre=1.0, sort=1.4, ech=0.02))
LOGOS = [dict(t0=165.52, t1=180, f='E:/Moba Arena/Saved/Art/T_UI_Logo.png', larg=0.62, y=0.40)]


def _r(t, a, b):
    u = min(1, max(0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def BANDES(t):
    """Bandes noires de cinema : pleines au debut, elles s'ouvrent quand la musique explose, reviennent dans l'antre."""
    return 1 - _r(t, 19.3, 19.7) + _r(t, 77.3, 78.3) * (1 - _r(t, 99.3, 99.7)) + _r(t, 146.5, 147.4) * (1 - _r(t, 149.4, 149.7))


def NOIR(t):
    return _r(t, 0, 2.0) * (1 - _r(t, 178.2, 179.6))
