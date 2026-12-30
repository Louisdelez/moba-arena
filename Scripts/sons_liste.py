"""La liste de tout ce qui s'entend dans Moba Arena, hors des voix (sons_voix.py) et des sorts (sons_sorts.py).

Chaque ligne : nom : (duree en secondes, nombre de variantes, ce que le modele doit fabriquer).
Le nom est celui que le code du jeu demande. Son prefixe decide du reglage de volume qui le commande :
U_ interface, A_ ambiance, M_ musique, tout le reste : effets. Lu par sons_bruits.py, sons_musiques.py et sons_table.py.
"""

# ---------------------------------------------------------------------------------------------------------------------
#  Matieres : ce qu'un sort fait entendre apres son depart. mat : (elan L_, touche I_, eclat B_, trait d'attaque T_)
# ---------------------------------------------------------------------------------------------------------------------
MATIERES = {
    "acier": ("steel blade drawn quickly with a short ring", "sword blade hitting leather and flesh, sharp steel cut", "massive steel blade impact with a deep boom and ringing metal", None),
    "nature": ("tree branches creaking and leaves rustling, quick", "tree branch breaking, wood crack", "huge roots and trunks bursting from the ground, wood cracking", "small thorn dart flying, light leafy whoosh"),
    "feu": ("quick flame ignition whoosh", "small fire burst impact with crackling embers", "large fiery explosion with a deep roar", "small flame dart thrown, short fire whoosh"),
    "pierre": ("stones grinding and lifting", "heavy rock hitting the ground, dry stone crack", "massive boulder smashing the earth, deep rumble and debris", "small stone thrown, short whoosh and a stone tap"),
    "ombre": ("dark airy whisper whoosh", "muffled dark impact with a low shadowy breath", "deep dark energy implosion with a cold rumble", "small dark energy dart, soft shadowy whoosh"),
    "lune": ("soft silvery magical chime whoosh", "crystal glass chime hit, bright sparkle", "bright moonlight burst, large resonant crystal bell and deep shimmer", "small moonlight orb thrown, soft glassy whoosh"),
    "fil": ("thread pulled fast through fabric", "needle piercing cloth with a tight thread snap", "large fabric ripping open violently with many threads snapping", "thin needle thrown, tiny whistle and thread zip"),
    "etoile": ("magic sparkle, shimmering chimes rising", "magic spell impact with sparkling chimes", "large cosmic explosion, deep space boom with glittering particles", "small star shard thrown, light cosmic whoosh"),
    "metal": ("gears and springs starting, metallic clicks", "scrap metal clang and rattle", "pile of heavy metal crashing down, huge clang", "metal ping, small steel ricochet"),
    "neant": ("alien reversed suction whoosh", "wet alien impact with a void crackle", "deep void implosion, unsettling alien roar", "small void bolt, wet alien zap"),
    "arcane": ("clean magical energy charge, bright and short", "magical energy impact, crisp zap and sparkle", "large arcane energy explosion, bright blast with a deep pulse", "small arcane energy bolt, clean short zap"),
    "verre": ("wet finger rubbing a wine glass, ringing tone", "glass pane cracking, sharp crystal shards", "huge stained glass window shattering, many shards falling", "small glass shard thrown, thin crystal whistle"),
    "glas": ("ghost whispering, eerie breath", "church bell hit once, muted, with a dark thud", "cracked church bell toll with a massive ghostly burst", "small ghostly wisp thrown, hollow airy moan"),
    "encre": ("wet brush stroke swish on paper", "ink splash on paper, wet splat", "big wave of ink crashing, thick liquid splatter and tearing paper", None),
    "vent": ("wind gust blowing past, whoosh", "wind burst impact, air slap", "violent storm gust explosion, howling air", "small sharp wind blade, quick air slice"),
    "poudre": ("fuse lit and sizzling", "small gunpowder explosion, dry pop", "big gunpowder explosion with debris", "small firecracker thrown and popping"),
    "sable": ("sand swirling quickly, hissing", "sand burst impact, dry gravel hit", "huge sand eruption, heavy dune collapsing", "small jet of sand and pebble, gritty whoosh"),
    "venin": ("toxic bubbling and a short hiss", "acid splash sizzling", "large toxic gas burst, wet and pressurized", None),
    "glace": ("frost forming quickly, icy crackle", "ice shard impact, crisp frozen crack", "massive ice block shattering, deep frozen boom", "small ice shard thrown, thin frozen whistle"),
    "plume": ("bird wings flapping quickly", "pillow hit with feathers, soft thump and wings flapping", "huge flock of birds bursting out, many wings beating", "light quick whoosh with a wing flutter"),
    "eau": ("water swirl rising, fluid splash", "water splash impact", "huge wave crashing, deep water burst", "small water bubble shot, short watery bloop"),
    "musique": ("short bright harp strum", "single plucked lute string with a warm resonant pulse", "powerful orchestral harp and horn chord hit", "single light harp note plucked, short"),
    "temps": ("clock ticking fast, gears spinning up", "loud clock tick with a metal spring twang", "giant clock bell strike with gears and a deep time warp", "small clockwork gear thrown, tick and whoosh"),
    "foudre": ("electric charge crackling up", "electric shock impact, sharp zap", "thunderbolt striking close, massive thunder crack", "small electric spark shot, short zap"),
    "bete": ("fierce animal growl, short", "claws and teeth hitting flesh, savage snarl", "enormous beast slam on the ground with a roar", None),
    "essaim": ("bees buzzing up suddenly", "angry wasps buzzing loudly, short burst", "huge bee swarm explosion, deep powerful buzzing", "a few bees shot forward, quick buzz passing"),
    "reve": ("dreamy floating chime swirl", "soft dream bubble popping with a small bell", "large dreamy resonant pulse, deep soft gong with sleepy chimes", "small dream bubble thrown, soft wobble chime"),
    "lumiere": ("bright angelic shimmer, rising chimes", "bright holy light impact, bell and flash", "radiant explosion of light, majestic bells and deep pulse", "small light ray thrown, short bright shimmer"),
}

# ---------------------------------------------------------------------------------------------------------------------
#  Armes : l'attaque de base des champions (F_). Trois variantes, courtes : c'est ce qu'on entend le plus.
# ---------------------------------------------------------------------------------------------------------------------
ARMES = {
    "epee": "sword slash hitting an armored opponent, quick steel cut",
    "aiguille": "large sewing needle stabbing through cloth, thin metallic prick with a thread snap",
    "arbalete": "crossbow shot, string snap and a short bolt whistle",
    "poing": "heavy fist punch hitting a body, solid thump",
    "dague": "quick dagger stab, short thin blade cut",
    "pistolet": "small flintlock pistol shot, short and dry",
    "crochet": "chain rattling and a metal hook hitting",
    "javelot": "javelin thrown and hitting a wooden shield, short whoosh and thunk",
    "canon": "small hand cannon shot, deep powder thump",
    "disque": "bladed metal ring thrown, spinning ringing whoosh",
    "souffle": "blowgun dart shot, short puff of air",
    "hache": "heavy axe chop hitting armor, deep steel impact",
    "lance": "spear thrust hitting, wooden shaft whoosh and a sharp stab",
    "pelle": "iron shovel hitting a body, dull metal thud",
    "bouclier": "shield bash, heavy wood and iron thud",
    "bois": "big wooden branch arm hitting, dull wooden thump",
    "fusil": "long musket rifle shot, sharp crack, short",
    "arc": "arrow shot from a bow, twang and whoosh",
    "mitraille": "short burst of a heavy machine gun, three quick shots",
    "eventail": "metal war fan slashing, silk and thin blades snapping",
    "elastique": "rubber band snapping, twang",
    "griffe": "animal claw swipe hitting, short savage slash",
    "cartes": "razor playing card thrown, quick paper snap whistle",
    "marteau": "war hammer hitting armor, heavy metallic blow",
    "faux": "scythe slash, long curved blade swish and a cut",
    "lames": "floating sword blade striking, ringing steel swish",
    "ancre": "heavy ship anchor swung and hitting, deep iron thud",
    "tonneau": "wooden barrel mug hitting, hollow wood knock with a small splash",
    "masse": "spiked iron mace hitting armor, heavy hollow clang",
    "fleau": "iron flail ball hitting, chain rattle and a heavy thud",
    "poele": "cast iron frying pan hitting a head, short metallic bong",
}

# ---------------------------------------------------------------------------------------------------------------------
#  Interface
# ---------------------------------------------------------------------------------------------------------------------
INTERFACE = {
    "U_survol": (0.3, 2, "very soft tiny wooden tick, subtle interface hover sound"),
    "U_clic": (0.4, 3, "soft wooden and leather button click, warm fantasy game interface"),
    "U_onglet": (0.6, 2, "parchment page turning quickly, soft paper flick"),
    "U_valide": (1.0, 1, "confirm button in a fantasy game, soft metal seal pressed into wax with a warm low chime"),
    "U_retour": (0.5, 1, "soft low wooden knock, going back in a menu"),
    "U_ouvre": (0.8, 1, "small wooden drawer sliding open with a leather creak"),
    "U_ferme": (0.7, 1, "wooden drawer closing"),
    "U_erreur": (0.6, 1, "dull muted low wooden double knock, action refused"),
    "U_choisi": (1.0, 1, "heavy coin placed on a wooden table with a soft metallic shimmer"),
    "U_verrou": (2.0, 1, "champion locked in, heavy iron lock closing with a deep epic drum hit and a metallic shimmer"),
    "U_tour": (1.5, 1, "it is your turn, two warm low bell notes, calm and clear"),
    "U_cherche": (1.5, 1, "soft clockwork winding up, then a gentle bell"),
    "U_trouvee": (3.0, 1, "match found, bold war horn with a deep drum and a bright metal ring, short and exciting"),
    "U_accepte": (1.2, 1, "match accepted, solid shield clank with a warm confirming tone"),
    "U_lance": (2.5, 1, "game about to start, deep rising whoosh ending on one big drum hit"),
    "U_boutique": (1.2, 1, "merchant tent opened, cloth flap, wood creak and a few coins"),
    "U_achat": (0.8, 2, "buying an item, leather pouch of coins dropped on a wooden counter"),
    "U_vente": (0.9, 1, "selling an item, handful of coins poured into a hand"),
    "U_annule": (0.8, 1, "handful of coins sliding on a table"),
    "U_rang": (1.0, 1, "skill upgraded, quick ascending metallic shimmer with a soft forge tap"),
    "U_message": (0.7, 1, "new message received, soft double drop of a small wooden bell"),
    "U_ami": (1.0, 1, "a friend invites you, friendly small two note bell"),
    "U_relance": (0.9, 1, "wooden dice shaken and rolled on a table, short"),
    "U_carte": (1.0, 1, "large card flipped and placed on a table, crisp paper with a light magical shimmer"),
    "U_prend": (0.35, 1, "leather pouch rustle, short"),
    "U_pose": (0.35, 1, "small thud on leather, short"),
    "U_debloque": (2.5, 1, "new reward unlocked, wooden chest opening with a warm golden shimmer"),
    "U_honneur": (2.0, 1, "honor given to a player, one noble soft bell with a warm swell"),
    "U_compte": (0.4, 1, "single low countdown tick, muted drum tap"),
}

# ---------------------------------------------------------------------------------------------------------------------
#  Partie : tours, bases, evenements, sorts d'invocateur, objets
# ---------------------------------------------------------------------------------------------------------------------
PARTIE = {
    "J_debut": (4.0, 1, "deep distant war horn echoing over a battlefield, one long solemn note"),
    "J_vague": (2.0, 1, "small troop of armored soldiers starting to march, a short drum roll"),
    "J_tour": (0.9, 3, "stone tower shooting a heavy bolt of energy, deep short charge and release"),
    "J_alerte": (0.8, 1, "danger warning, tense low metallic pulse, short"),
    "J_tour_tombe": (4.5, 1, "large stone tower collapsing, rocks breaking and tumbling, dust falling"),
    "J_inhibiteur": (4.0, 1, "large magical crystal shattering with a deep energy release and falling shards"),
    "J_nexus": (6.0, 1, "colossal magical core cracking then exploding, immense deep blast and long falling debris"),
    "J_fontaine": (0.8, 1, "violent beam of energy zapping an intruder, short"),
    "J_autel": (2.5, 1, "ancient stone altar awakening, deep warm resonance and rising light"),
    "J_soin": (1.2, 1, "healing relic picked up, soft warm shimmer and a breath of relief"),
    "J_meurtre": (1.8, 1, "epic kill confirmation hit, one deep war drum with a sharp steel ring"),
    "J_mort": (2.5, 1, "hero defeated, heavy body falling in armor with a dark fading low drone"),
    "J_retour": (2.2, 1, "magical revive spell, rising shimmering chimes and a warm whoosh"),
    "J_niveau": (1.8, 1, "level up, quick rising golden shimmer ending with a bright noble bell"),
    "J_or": (0.5, 2, "few small gold coins clinking, short and light"),
    "J_rappel": (8.0, 1, "teleportation channel slowly building up, soft magical hum rising steadily with airy shimmer"),
    "J_rappel_fin": (1.2, 1, "teleportation completed, quick bright whoosh upward and a soft pop"),
    "J_eclair": (0.8, 1, "instant blink teleport, sharp short flash with an air snap"),
    "J_soigne": (1.4, 1, "strong healing spell, warm bright bells and a soft glow"),
    "J_fantome": (1.4, 1, "ghostly speed boost, airy rushing whoosh"),
    "J_barriere": (1.2, 1, "magical shield barrier appearing, short glassy energy dome"),
    "J_embrase": (1.3, 1, "setting an enemy on fire, sharp ignition and burning flesh sizzle"),
    "J_epuise": (1.3, 1, "exhaustion curse, heavy low draining whoosh, energy failing"),
    "J_purge": (1.0, 1, "cleansing magic, quick clear water-like swirl and a bright ping"),
    "J_chatie": (1.5, 1, "divine smite, heavy lightning-like strike with a deep impact"),
    "J_passage": (4.0, 1, "long magical teleport channel, spinning energy rising"),
    "J_marque": (0.8, 1, "enchanted snowball or bolt thrown, quick soft whoosh"),
    "J_potion": (1.0, 1, "drinking a potion quickly, cork pop, two gulps and a small magical bubble"),
    "J_balise": (0.9, 1, "small wooden totem planted in the ground with a soft magical spark"),
    "J_stase": (1.8, 1, "time frozen golden stasis, metallic crystal freeze and a held shimmering tone"),
    "J_objet": (1.0, 1, "enchanted item activated, short metallic magical burst"),
    "J_bouclier": (1.0, 1, "protective aura spreading over allies, deep warm shield pulse"),
    "J_lame": (0.8, 1, "enchanted blade sweeping around quickly, wide steel whoosh"),
    "J_cor": (2.2, 1, "small battle horn blown to encourage allies, energetic"),
    "J_elan": (0.6, 4, "fast body dash, short airy whoosh with cloth movement"),
    "J_taille": (0.6, 4, "blade swing through the air, quick sharp swish"),
    "J_capture": (2.5, 1, "stone tower captured, deep mechanism locking and a rising proud tone"),
    "J_perte": (2.0, 1, "stone tower lost, mechanism unwinding with a falling low tone"),
    "J_belier": (3.0, 1, "giant wooden war ram awakening, enormous wood creak, iron chains and a deep horn bellow"),
    "J_pas": (0.8, 2, "very heavy giant footstep shaking the ground"),
}

# ---------------------------------------------------------------------------------------------------------------------
#  Sbires, monstres et betes : K_nom_a l'attaque (2), K_nom_c le cri (1), K_nom_m la mort (1)
# ---------------------------------------------------------------------------------------------------------------------
CREATURES = {
    "sbire": ("small armored soldier hitting with a short sword, light clank", None, "man grunting in pain and armor falling on the ground"),
    "mage": ("small magic bolt shot by an apprentice mage, light zap", None, "small robed mage dissolving, short sigh and a puff"),
    "siege": ("small siege cannon firing, muffled thump", None, "small wooden siege cart breaking apart"),
    "super": ("big armored brute hitting with a heavy shield, solid clang", "big armored brute war grunt, metal and breath", "big armored brute collapsing, heavy metal crash"),
    "loup": ("wolf bite, quick savage snarl", "wolf growling then a short howl", "wolf dying, short whimper"),
    "golem": ("stone golem punch, heavy rock impact", "stone golem awakening, rocks grinding with a deep groan", "stone golem crumbling into rubble"),
    "follet": ("ghostly wisp magic spit, airy spectral zap", "eerie wisp flying around, ghostly shimmering hum", "small ghost wailing, fading away"),
    "filandre": ("giant spider leg stab, sharp chitin strike", "giant spider screech, chittering and hissing, terrifying", "giant spider dying, long shriek and legs curling, chitin crackles"),
    "gardeau": ("giant made of river stones and mud punching, wet heavy stone impact", "river stone giant roaring with a watery deep voice", "river stone giant collapsing, stones and mud falling in water"),
    "roncier": ("bramble beast striking, thorny branches whipping and wood thud", "bramble beast roaring, deep growl with creaking wood", "bramble beast dying, dry branches collapsing"),
    "crapaud": ("giant toad tongue slap, wet snap", "giant toad croak, very deep and wet", "giant toad dying, deflating wet croak"),
    "rapace": ("eagle screech with wings flapping", "angry raptor bird screech, sharp", "raptor bird dying, short falling screech and feathers"),
    "crabe": ("big river crab pincer snap", "river crab clicking its pincers and bubbling", "crab shell cracking open"),
    "vouivre": ("dragon-like serpent bite with a burst of breath", "huge serpent dragon roar, majestic and wild", "huge serpent dragon dying, long fading roar and a massive body falling"),
    "silure": ("colossal catfish monster tail slam in water", "colossal river monster bellow, extremely deep underwater roar", "colossal river monster dying, immense watery groan and a wave"),
    "meulier": ("golem made of millstones striking, heavy grinding stone", "millstone golem rumbling, stone wheels grinding", "millstone golem splitting in two, huge stone crack"),
    "vasard": ("mud creature bite, squelching wet snap", "mud creature gurgling growl", "mud creature melting into a puddle, wet squelch"),
    "belier": ("giant wooden battering ram creature charging into a wall, massive wood impact", "giant wooden ram creature bellowing, wood creak and deep horn", "giant wooden ram creature breaking into planks and chains"),
    "lainier": (None, "woolly sheep-like animal bleating softly", "sheep-like animal short distressed bleat"),
    "cornebrousse": (None, "large deer-cow animal lowing in the distance", "large deer-cow animal short groan and falling"),
    "caquet": (None, "plump hen-like bird clucking", "hen-like bird short squawk"),
    "fouisson": (None, "small spiny boar grunting and digging the soil", "small boar short squeal"),
    "levraut": (None, "small hare nibbling and quick hops in grass", "small hare tiny squeak"),
    "decousu": ("ragged cloth zombie hitting, torn fabric and a dull thump", "ragged undead rag doll moaning, dry muffled groan with ripping cloth", "ragged undead rag doll falling apart, cloth tearing and straw falling"),
    "flecheur": ("skeletal archer shooting a bow, dry string snap", "skeletal rag archer rattling breath", "skeletal rag archer collapsing, wood sticks and cloth"),
    "tisserelle": ("spider with knitting needle legs stabbing, thin metallic pricks", "knitting spider chittering with clicking metal needles", "small spider dying, needles clattering on stone"),
    "suintant": ("slime creature slapping, wet gelatinous hit", "slime creature wobbling and bubbling", "slime creature bursting, wet splat"),
    "nocturin": ("bat dive attack, leathery wings and a scratch", "large bat screeching, leathery wings", "bat dying, short screech falling"),
    "taupard": ("mole man digging claw strike, pickaxe-like scrape", "mole man grumbling and sniffing underground", "mole man dying, low groan and falling tools"),
    "colosse": ("colossal stone giant ground slam, enormous", "colossal stone giant roar, grinding millstones and thunder", "colossal stone giant collapsing, avalanche of rocks"),
    "ravaudeur": ("giant sewing needle spear thrust, huge metal whoosh and a deep impact", "ancient giant tailor demon roaring under a veil, layered whispers and tearing cloth, terrifying", "ancient giant falling to its knees, huge needle clanging down, a long last breath"),
}

# ---------------------------------------------------------------------------------------------------------------------
#  Les Terres Decousues (survie), l'Ile Recousue (battle royale), la Lice (arene), la Nuee
# ---------------------------------------------------------------------------------------------------------------------
MODES = {
    "Te_bois": (0.6, 4, "axe chopping into a tree trunk, one solid wooden chop"),
    "Te_pierre": (0.6, 4, "pickaxe hitting rock, one sharp stone strike"),
    "Te_minerai": (0.7, 3, "pickaxe hitting metal ore, stone strike with a bright metallic ring"),
    "Te_plante": (0.6, 3, "leaves rustling and a twig snapping"),
    "Te_arbre": (3.0, 2, "tree cracking then falling to the ground, leaves and heavy thud"),
    "Te_casse": (1.0, 2, "rock breaking apart, stone crumbling"),
    "Te_creuse": (0.7, 3, "shovel digging into dirt"),
    "Te_construit": (0.7, 3, "hammer hitting a nail in wood, one hit"),
    "Te_demolit": (1.2, 2, "wooden structure broken, planks splintering"),
    "Te_porte": (0.9, 2, "wooden door opening with a small creak and latch"),
    "Te_coffre": (1.0, 1, "wooden chest opening, hinges and lid"),
    "Te_sac": (0.6, 1, "leather backpack opened, buckle and leather"),
    "Te_mange": (1.0, 2, "eating a crunchy bite and chewing quickly"),
    "Te_boit": (1.1, 1, "drinking water from a flask, two gulps"),
    "Te_ramasse": (0.5, 3, "soft pop with a cloth rustle"),
    "Te_fabrique": (1.4, 2, "crafting on a workbench, wood, small hammer taps and leather"),
    "Te_forge": (1.4, 2, "blacksmith hammer hitting hot metal on an anvil, twice"),
    "Te_marmite": (1.6, 1, "stew bubbling in a cooking pot, spoon stirring"),
    "Te_seme": (0.8, 2, "seeds dropped in soft tilled soil and covered"),
    "Te_recolte": (0.8, 2, "wheat harvested with a sickle, dry stalks cut"),
    "Te_tond": (0.9, 1, "shears cutting wool, two snips"),
    "Te_trait": (1.2, 1, "milk squirting into a metal bucket"),
    "Te_nourrit": (1.0, 1, "animal happily munching hay"),
    "Te_apprivoise": (1.6, 1, "horse snorting softly, then a small bell"),
    "Te_monte": (1.0, 1, "rider jumping in a leather saddle, animal snort"),
    "Te_portail": (2.5, 1, "stepping through a magical cave portal, deep airy suction and echo"),
    "Te_foyer": (2.0, 1, "campfire hearth being lit, sparks and a warm rising flame"),
    "Te_jour": (4.0, 1, "sunrise, rooster far away, first birds and a soft warm swell"),
    "Te_nuit": (4.0, 1, "night falling, distant owl, low wind and an uneasy dark swell"),
    "Te_nuit_rouge": (5.0, 1, "a cursed night begins, distant torn moans, ripping cloth in the sky and a dark horn"),
    "Te_tresor": (2.0, 1, "treasure chest opened, gold and gems glittering"),
    "Te_baliste": (0.9, 2, "wooden defensive ballista shooting, rope snap and heavy bolt"),
    "Il_saute": (2.0, 1, "person falling through the sky, strong rushing wind and flapping clothes"),
    "Il_atterrit": (1.0, 1, "heavy landing on grass after a long fall, body and gear"),
    "Il_coffre": (1.8, 2, "wooden loot chest breaking open, lid, coins and a magical shimmer"),
    "Il_largage": (4.0, 1, "supply crate falling from the sky with cloth sails flapping then hitting the ground"),
    "Il_monture": (1.4, 1, "horse galloping away and a snort"),
    "Il_toile": (3.0, 1, "ropes creaking under tension with a deep dark drone"),
    "Il_brule": (0.8, 2, "skin burned by a magical storm, tight thread cut and sizzling"),
    "Il_etal": (1.0, 1, "merchant stall bell ringing once, coins and wood"),
    "Il_releve": (1.8, 1, "helping a wounded ally to stand up, bandage and relief breath"),
    "Li_manche": (2.5, 1, "arena round starting, crowd rising roar and one big gong"),
    "Li_gagne": (3.0, 1, "arena crowd cheering loudly after a victory, applause"),
    "Li_perd": (2.5, 1, "large crowd booing and groaning in a stadium"),
    "Li_marche": (1.6, 1, "heavy theater curtain opening on a market, bells and cloth"),
    "Li_decret": (2.0, 1, "short medieval trumpet fanfare"),
    "Li_anneau": (2.0, 1, "electric energy field humming, rising in pitch"),
    "Li_lave": (1.5, 1, "lava bursting through the floor"),
    "Li_piston": (1.5, 1, "giant battering ram sweeping through the arena, heavy wood and chains"),
    "Li_rosee": (0.9, 1, "healing dew flower bursting, small fresh water shimmer"),
    "Nu_lame": (0.4, 4, "small throwing knife released, tiny quick swish"),
    "Nu_trait": (0.5, 4, "small magical spear shot, light energy whoosh"),
    "Nu_retour": (0.6, 3, "spinning crescent blade thrown, light whirl"),
    "Nu_corbeau": (0.6, 3, "single loud crow caw"),
    "Nu_foudre": (0.7, 4, "small lightning strike, short electric crack"),
    "Nu_ronces": (0.8, 3, "thorny vines bursting from the ground, light"),
    "Nu_automate": (0.7, 2, "small clockwork turret deployed, clicks and a spring"),
    "Nu_faux": (0.6, 4, "wide blade sweep, soft swish"),
    "Nu_rayon": (1.0, 2, "laser beam firing, bright electric hum"),
    "Nu_onde": (0.8, 3, "bronze bell struck, short shockwave"),
    "Nu_bombe": (0.8, 4, "small clay fire pot breaking and bursting into flames"),
    "Nu_encre": (1.0, 2, "ink well imploding, wet suction and splash"),
    "Nu_perle": (0.25, 4, "tiny glass pearl collected, very short soft ping"),
    "Nu_piece": (0.35, 3, "single gold coin collected, short bright clink"),
    "Nu_soin": (0.9, 1, "healing item collected, warm gulp and soft shimmer"),
    "Nu_aimant": (1.4, 1, "magnet pulling hundreds of small glass pearls, rising glittering rush"),
    "Nu_faveur": (1.4, 1, "powerful blessing collected, bold rising energy with a deep pulse"),
    "Nu_caisse": (0.7, 3, "small wooden crate smashed"),
    "Nu_niveau": (1.6, 1, "power up, quick rising harp-like shimmer with a strong drum hit"),
    "Nu_evolue": (3.0, 1, "legendary weapon evolution, huge golden forge strike, rising choir and bells"),
    "Nu_nuee": (3.0, 1, "hundreds of monsters screaming and running in the distance, getting closer"),
    "Nu_meneur": (3.0, 1, "a monstrous leader approaches, deep horn and heavy steps"),
    "Nu_maitre": (5.0, 1, "the final boss awakens, colossal roar, thunder and a dark choir"),
    "Nu_defi": (1.4, 1, "one deep taiko drum hit with a tense low string"),
    "Nu_defi_ok": (1.6, 1, "challenge completed, short triumphant bell and drum"),
    "Nu_porte": (1.6, 1, "ancient rune trap activated, stone switch and energy surge"),
}

# ---------------------------------------------------------------------------------------------------------------------
#  Ambiances : des boucles de 30 secondes, tres basses, sans musique ni voix
# ---------------------------------------------------------------------------------------------------------------------
AMBIANCES = {
    "A_bois": "dark ancient forest at night, soft wind in twisted trees, distant owl, creaking branches, faint insects, calm and eerie ambience",
    "A_val": "quiet river valley at dusk, gentle flowing river, light wind in the reeds, few distant birds and frogs, natural ambience",
    "A_pont": "frozen stone bridge above a deep abyss, cold howling wind, faint ice creaking, snow blowing, ambience",
    "A_cratere": "inside a huge crater with a fallen star, low mysterious cosmic hum, light wind, small stones rolling, faint crystal resonance",
    "A_ile": "wild island coast, sea waves far away, strong wind in the grass, a few seagulls, natural ambience",
    "A_lice": "large open arena with a distant quiet murmuring crowd, flags flapping in the wind, ambience",
    "A_prairie": "green meadow in the morning, light breeze in tall grass, small birds singing, a few bees, peaceful natural ambience",
    "A_foret": "deep forest by day, leaves rustling, woodpecker far away, birds, natural ambience",
    "A_marais": "swamp ambience, frogs croaking, insects buzzing, water bubbling, humid and still",
    "A_lande": "windy moorland, dry heather rustling, lonely wind, distant raven, ambience",
    "A_givre": "snowy land ambience, cold soft wind, snow falling, distant ice cracking, very quiet",
    "A_sables": "hot desert ambience, dry wind blowing sand over dunes, very sparse",
    "A_cendres": "volcanic ash land ambience, low distant rumble, crackling embers, hot wind",
    "A_effiloche": "strange unraveling world ambience, threads vibrating softly in the wind like distant strings, unsettling airy hum",
    "A_grotte": "underground cave ambience, water drops echoing, low airy rumble, distant falling pebbles",
    "A_nuit": "countryside at night, crickets, soft wind, distant owl, quiet ambience",
    "A_nuee": "haunted battlefield ambience, low dark wind, distant monster growls, faint thunder, tense",
}

# ---------------------------------------------------------------------------------------------------------------------
#  Musiques (ACE-Step 1.5, sans aucune voix). nom : (duree, boucle, tempo, style)
# ---------------------------------------------------------------------------------------------------------------------
_M = "instrumental, no vocals, no choir words, cinematic video game soundtrack, high quality recording, "
MUSIQUES = {
    "M_accueil": (170, True, 72, _M + "main theme, noble and mysterious, solo cello and duduk melody, low strings, soft frame drum, hurdy-gurdy drone, slow build to a full orchestra, dark fantasy"),
    "M_choix": (120, True, 96, _M + "suspenseful film score, repeating low string ostinato, soft taiko drums, plucked hammered dulcimer, tension slowly building, dark fantasy"),
    "M_bois": (180, True, 78, _M + "dark enchanted forest, sparse low strings, bass clarinet, soft hand drums, nyckelharpa phrases, mysterious, restrained background music"),
    "M_val": (180, True, 84, _M + "vast river valley at dusk, wooden flute, warm strings, light bodhran, celtic harp, adventurous but calm background music"),
    "M_pont": (170, True, 100, _M + "dark nordic folk music, driving frame drums, bowed lyre, deep horn, cold wind atmosphere, tense viking battle music"),
    "M_cratere": (170, True, 92, _M + "mysterious cosmic film score, glass harmonica, pulsing low synthesizer, ticking percussion, tense strings, outer space"),
    "M_ile": (180, True, 88, _M + "wild island survival, low drones, sparse percussion, distant horn, nervous strings, suspenseful background music"),
    "M_ile_fin": (150, True, 126, _M + "intense action film score, fast war drums, aggressive staccato strings, loud brass hits, final battle"),
    "M_terres_jour": (180, True, 70, _M + "peaceful fantasy countryside, acoustic guitar, celesta, soft clarinet, warm cello, gentle and cozy exploration"),
    "M_terres_nuit": (170, True, 60, _M + "uneasy night in a torn world, low bowed strings, detuned music box, soft heartbeat drum, dark ambient"),
    "M_grotte": (160, True, 64, _M + "deep underground cave, echoing marimba and bowed vibraphone, dark drones, lonely and mysterious"),
    "M_lice": (160, True, 128, _M + "fierce flamenco guitar duel, fast spanish guitar strumming, castanets, hand claps, pounding drums, dramatic strings"),
    "M_marche": (120, True, 104, _M + "colorful fantasy market between two fights, accordion, pizzicato strings, tambourine, playful and light"),
    "M_nuee": (180, True, 132, _M + "dark hybrid action music, relentless pounding percussion, distorted cello riff, low brass, driving hypnotic rhythm"),
    "M_maitre": (170, True, 140, _M + "epic boss battle, huge drums, full orchestra, menacing low brass, frantic strings, organ"),
    "M_victoire": (32, False, 90, _M + "short victory fanfare, noble brass, rising strings, big drums, proud ending with a final chord"),
    "M_defaite": (32, False, 60, _M + "short defeat theme, solo cello lament, soft low strings, resigned and dignified, slow fade out"),
}


def tout():
    """Tous les bruitages : nom -> (duree, variantes, texte). Les ambiances et musiques ont leur propre fabrication."""
    from sons_sorts import SORTS
    r = {}
    for h, (_, _, textes) in SORTS.items():
        for i, t in enumerate(textes):
            r["C%d_%d" % (h, i)] = (3.5 if i == 3 else 2.4, 1, t)
    for m, (elan, touche, eclat, trait) in MATIERES.items():
        r["L_" + m] = (1.0, 2, elan)
        r["I_" + m] = (0.9, 3, touche)
        r["B_" + m] = (2.2, 2, eclat)
        if trait:
            r["T_" + m] = (0.7, 3, trait)
    for a, t in ARMES.items():
        r["F_" + a] = (0.7, 3, t)
    r.update(INTERFACE)
    r.update(PARTIE)
    for c, (attaque, cri, mort) in CREATURES.items():
        grand = c in ("filandre", "vouivre", "silure", "colosse", "ravaudeur", "belier")
        if attaque:
            r["K_%s_a" % c] = (1.0 if grand else 0.7, 2, attaque)
        if cri:
            r["K_%s_c" % c] = (3.0 if grand else 1.4, 1, cri)
        if mort:
            r["K_%s_m" % c] = (3.5 if grand else 1.4, 1, mort)
    r.update(MODES)
    return r


if __name__ == "__main__":
    t = tout()
    print("%d bruitages, %d fichiers, %d ambiances, %d musiques" % (len(t), sum(v[1] for v in t.values()), len(AMBIANCES), len(MUSIQUES)))
