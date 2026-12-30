"""Le son de chaque sort, champion par champion. Lu par Scripts/sons.py.

numero : (matiere, arme, [un texte par sort, dans l'ordre du jeu])
- matiere : ce qu'on entend quand le sort touche ou eclate (MATIERES dans sons_liste.py) ;
- arme : l'attaque de base (ARMES dans sons_liste.py) ; "@" : un petit trait fait de sa matiere ;
- texte : ce que le modele doit fabriquer, en anglais, la seule langue qu'il lit avec le chinois.
"""

SORTS = {
    0: ("acier", "epee", [
        "heavy two-handed sword spinning in a full circle, sharp steel blade whoosh slicing the air twice",
        "a glowing metal shield rising, deep warm hum and one solid armored clank",
        "armored knight dashing forward, fast heavy metal footsteps and a rushing whoosh, ending in a blade strike",
        "huge leaping sword slam into the ground, burning blade impact, deep explosion and falling rock debris"]),
    1: ("nature", "arbalete", [
        "powerful crossbow shot, string snap and a long piercing bolt whistle flying away",
        "quick crossbow reloading, fast ratchet clicks and an energetic rising shimmer",
        "a volley of many arrows falling from the sky, whistling down and thudding into the soil",
        "giant ballista bolt launch, massive string release, roaring golden comet flying into the distance"]),
    2: ("feu", "@", [
        "fireball cast, sudden ignition and a roaring flame projectile flying away",
        "a pillar of fire erupting from the ground, rumbling ignition then a tall roaring flame burst",
        "circular wave of embers and heat bursting outward, deep fiery whoosh with crackling sparks",
        "a burning meteor falling from the sky, growing roar, then a colossal fiery impact explosion"]),
    3: ("pierre", "poing", [
        "a stone hand on a chain launched forward, grinding rock and rattling heavy chain, ending in a grab",
        "heavy rocks grinding and sliding against each other, stone blocks locking with a thud",
        "giant stone fist hitting the ground, deep thud and cracking earth shockwave",
        "violent earthquake, ground splitting open, deep rumble with huge rocks breaking apart"]),
    4: ("ombre", "dague", [
        "three throwing daggers released in a fan, quick metallic flicks and sharp whistles",
        "a figure dissolving into shadow, dark airy whoosh fading to a muffled hush",
        "ghostly fast dash through the dark, airy whoosh with a thin blade swish",
        "assassin leaping strike, silent rush then a brutal deep blade stab with dark resonance"]),
    5: ("lune", "@", [
        "small moon shard projectile, crystalline chime and a soft magical whoosh flying away",
        "magic healing spell, soft bells and rising chimes",
        "tree roots bursting out of the ground, wood creaking and cracking, soil breaking",
        "vast moonlight blessing, slow majestic crystalline swell with deep soft choir-like shimmer"]),
    6: ("fil", "aiguille", [
        "throwing knife flying past, thin metallic whoosh and a sharp stab",
        "a handful of metal pins thrown in a spray, dozens of tiny metallic tinkles and whistles",
        "metal thimble ringing like a small bell, protective cloth wrapping swish",
        "a giant stuffed bear landing from the sky, heavy soft thud, tearing fabric and a deep fierce bear roar"]),
    7: ("etoile", "@", [
        "a small star falling from the sky, descending glittering tone and a soft cosmic impact",
        "low sci-fi force field hum rising, then a fast heavy whoosh",
        "solar wind blowing outward, wide cosmic gust with glittering particles",
        "many stars converging and striking one target, rapid cosmic whooshes and heavy sparkling impacts"]),
    8: ("metal", "pistolet", [
        "deploying a scrap metal turret, ratchets, springs and metal plates clanking into place",
        "five small rockets made of scrap fired in quick succession, sputtering whooshes and rattling bolts",
        "metal spring boing, then a small metal ball bouncing on the floor",
        "steam engine overheating, rising boiler pressure, frantic gears and a loud steam whistle burst"]),
    9: ("neant", "@", [
        "two dimensional rifts opening and slamming shut, alien reverse suction then a deep void clap",
        "wet alien eggs hatching, sticky membranes tearing and small creatures chittering",
        "a hungry swarm of tiny alien insects gnawing, wet buzzing and crackling",
        "monstrous alien creature devouring its prey, deep wet growling and long unsettling suction drain"]),
    10: ("arcane", "pistolet", [
        "magic energy bolt, fast zap and whoosh",
        "a glowing mark thrown on a target, bright magical ping with a coin-like ring",
        "instant teleportation, short electric blip, air pop and a quick energy shot",
        "enormous energy wave charging then released, deep rising charge and a gigantic sweeping energy beam roar"]),
    11: ("verre", "@", [
        "lead and stained glass bindings snapping shut, glassy ring and metal clasp",
        "spinning whoosh with a ringing crystal glass tone",
        "glass harmonica note ringing, bright crystal glass resonance",
        "gigantic beam of sunlight through glass, bright rising glass tone then a blinding searing light blast"]),
    12: ("glas", "crochet", [
        "an old ship anchor thrown on a long rusty chain, heavy chain rattling and a hook catching",
        "a ghostly lantern set down, metal handle creak and an eerie soft glowing hum",
        "a long boat pole sweeping through water and air, heavy low whoosh with splashing",
        "huge ocean wave rising and crashing, deep roaring water"]),
    13: ("lune", "javelot", [
        "spear thrown, strong whoosh and a hard wooden impact",
        "a snare trap being set in foliage, rope tightening, twigs and leaves rustling",
        "soft wind chimes and a gentle female choir pad, calm magical healing",
        "a woman transforming into a lynx, bones and fur shifting, magical whoosh ending in a big cat growl",
        "wild cat growl and a fierce snarl, big cat attack bite",
        "a big cat pouncing, short growl, fast leap through leaves and claws landing",
        "big cat claws slashing three times very fast, fierce snarl"]),
    14: ("encre", "dague", [
        "a feather quill blade flying, paper-thin sharp whistle with a wet ink splash",
        "a blot of ink bursting and sliding quickly on the floor, wet liquid splatter whoosh",
        "circular slash of ink blades, wet slicing swish and paper tearing",
        "a quill signing violently on parchment, fast scratching then a heavy dark ink splash and silence"]),
    15: ("acier", "epee", [
        "a fast rapier thrust, thin steel blade hissing through the air",
        "large bird wings opening and flapping, feathers rustling in the wind",
        "fast sword dash, quick whoosh followed by a sharp steel blade slash",
        "a flurry of many quick rapier strikes in the air, whirlwind and ringing steel"]),
    16: ("pierre", "@", [
        "heavy stone slab sliding on a stone floor, loud scraping",
        "a heavy marble chess pawn set down firmly on a stone board, solid clack",
        "two stone pieces swapping places, clockwork click, marble slide and a magical pop",
        "a row of giant stone towers advancing, thunderous stone grinding and marching impacts"]),
    17: ("vent", "@", [
        "hawk screech and fast bird wings flapping",
        "powerful wing flaps creating a gust of wind, big feathers beating the air",
        "bird wings flapping and landing, small bell jingle",
        "a cyclone sucking everything in, howling wind building up then a sudden violent burst"]),
    18: ("poudre", "canon", [
        "mechanical weapon switching, heavy gun parts sliding, a cannon barrel locking into place",
        "a long range musket shot, sharp gunpowder crack and a fast zipping bullet",
        "steel traps snapping, heavy metal jaws clanking three times",
        "a giant cannonball fired from a ship cannon, enormous powder blast and screaming projectile"]),
    19: ("acier", "arbalete", [
        "a short combat roll, leather coat swish on gravel and a crossbow click",
        "crossbow being loaded, ratchet and metal clicks, then a small bright bell",
        "a very heavy crossbow shot pushing the target back, thick string slam and a blunt impact",
        "twilight empowerment, a dark low bell toll and a rising shadowy whoosh with silver shimmer"]),
    20: ("sable", "disque", [
        "a large bladed ring thrown, spinning metal whistle going away and coming back",
        "a spinning blade bouncing between metal targets, quick ringing ricochets",
        "a magical silk veil deployed, cloth snap and a soft glassy shield shimmer",
        "a desert hunting horn call, short and energetic, followed by a rushing sand wind"]),
    21: ("venin", "souffle", [
        "a creature vanishing into swamp plants, wet leaves rustling and a sly fading whoosh",
        "a gourd full of poison bursting on the ground, clay cracking and acid bubbling",
        "poison erupting from many wounds, toxic wet pops and sizzling acid",
        "a deep monstrous inhale then a long violent toxic spit spray"]),
    22: ("glace", "hache", [
        "a huge axe spinning once in a full circle, heavy low whoosh with an icy blade ring",
        "a brutal axe chop at the legs, cracking ice and a meaty hit",
        "heavy metal axe scraping along ice, harsh metal dragging",
        "an executioner axe leap, long heavy whoosh then a devastating ice shattering chop"]),
    23: ("plume", "lance", [
        "three very quick spear stabs, light wooden shaft whooshes, the last one stronger",
        "a long spear thrust with a gust of wind and fluttering feathers",
        "a warrior diving from above, falling air whoosh and a spear landing impact",
        "a wide circular spear sweep, blazing sun energy burst and a deep drum-like shockwave"]),
    24: ("glas", "pelle", [
        "metal shovel hitting hard dirt, heavy clang and gravel thrown",
        "gravestones bursting from the ground in a circle, stone scraping and earth cracking",
        "a ball of mist thrown, hollow ghostly wind with faint whispers",
        "a great ghost rising from a grave, cracked funeral bell toll and a long mournful spectral wail"]),
    25: ("eau", "bouclier", [
        "ocean wave rushing and crashing on the shore, big splash",
        "water splash followed by a heavy metal shield clang",
        "a huge mother-of-pearl door raised as a shield, heavy shell thud and water dripping",
        "a gigantic tidal wave rushing forward, deep ocean roar and crashing water"]),
    26: ("nature", "bois", [
        "a tree trunk slamming the ground, massive wooden thud and roots cracking",
        "roots racing underground, earth tearing and wood creaking, then a sudden grab",
        "a big acorn thrown, wooden knock, small sprout creaking and tiny excited wooden steps",
        "a whole forest of roots advancing slowly, immense wood groaning, soil breaking and leaves shaking"]),
    27: ("acier", "dague", [
        "three metallic ricochets, blade bouncing on metal",
        "knife spinning in the air, repeated metallic whoosh, then caught with a clink",
        "a magician's instant teleport, cloth flap, small puff and a blade swipe",
        "a spinning storm of dozens of thrown daggers, continuous fast blade whistles"]),
    28: ("lune", "@", [
        "a small glowing moon orb thrown and returning, soft hollow magical whoosh with bell tones",
        "three fireflies released, fast fluttering tiny wings and little sparkling chimes",
        "a seductive magical charm, warm shimmering kiss of light with a soft moth wing flutter",
        "a swift nocturnal flight, big soft moth wings and three glittering sparks launched"]),
    29: ("musique", "@", [
        "a brave harp chord strummed strongly with a warm resonant pulse",
        "a gentle lullaby harp arpeggio, soft healing resonance",
        "a fast joyful harp glissando going up with a light breeze",
        "epic loud horn blast with a harp glissando"]),
    30: ("temps", "@", [
        "a time bomb being placed, fast clock ticking and a magnetic click",
        "winding up a big clockwork spring, ratchet clicks accelerating, then a bright chime",
        "time distortion, clock ticking slowing down then speeding up, warped whoosh",
        "a grand clock striking, giant gears reversing and time flowing backwards with a deep bell"]),
    31: ("plume", "@", [
        "a swarm of crow beaks and claws attacking, frantic wings and sharp pecks",
        "a single crow diving from very high, long descending caw and a fast wing swoosh",
        "a flock of crows flying straight and coming back, many wings beating and cawing",
        "large flock of crows cawing loudly and flapping wings, dark ominous rumble"]),
    32: ("vent", "@", [
        "a small whirlwind forming and spinning on the spot, growing wind whistle",
        "a wall of solid wind rising, thick continuous air pressure and flapping paper kite",
        "a kite pulling someone away, cord zipping and paper snapping in the wind",
        "a typhoon inhaling everything then blasting outward, massive howling storm wind burst"]),
    33: ("foudre", "@", [
        "a lightning arc jumping between four targets, crackling electric snaps",
        "a static electric shield charging, buzzing crackle ending in a discharge",
        "a person turning into lightning, sharp zap, short silence, and a thunderbolt landing",
        "a dark thundercloud gathering, rolling thunder and repeated lightning strikes"]),
    34: ("ombre", "@", [
        "a group of shadow puppets rushing forward, whispering rush and wooden stage steps",
        "dark ghostly whoosh rising, low breathy wind",
        "large curtain pulled fast, fabric whoosh",
        "a row of giant shadows sweeping the stage, heavy curtain falling, deep dark rushing roar"]),
    35: ("eau", "@", [
        "a glass pearl shot through water, crystal ping and bubbling trail",
        "three playful bubbles released, watery bloops and a light sparkle",
        "a big sleepy bubble floating, soft underwater wobble and dreamy tone",
        "diving into a magical water portal, splash in, muffled underwater, splash out"]),
    36: ("venin", "souffle", [
        "a puff of blinding mushroom spores, soft powdery burst and a cough-like hiss",
        "burrowing quickly under the soil, fungal roots spreading and dirt shuffling",
        "wet mold growing quickly, squishy organic bubbling",
        "a mushroom planted in the ground, a squeaky organic pop and a low menacing toxic hum"]),
    37: ("poudre", "@", [
        "a firecracker bouncing three times, fuse hissing and three small explosions",
        "a rocket fuse igniting on the back then a sudden blast launching away",
        "nine small firecrackers scattered on the ground, fuses sizzling and little pops",
        "a gigantic royal firework rocket launched far away, screaming ascent then an enormous crackling explosion"]),
    38: ("glace", "@", [
        "ice spell projectile, fast icy whoosh with cracking ice and a sharp frozen impact",
        "a wall of ice growing from the ground, thick ice cracking and rising",
        "a sharp ice shard thrown, crisp glassy ice snap",
        "a blizzard storm forming, howling frozen wind with swirling ice crystals"]),
    39: ("fil", "@", [
        "a wooden puppet darting forward, wooden joints clacking and strings whipping",
        "a wooden marionette spinning quickly, blades of wood whirling and rattling joints",
        "rope being pulled and tightened, creaking, ending in a wooden clack",
        "loud string instrument snapping, violent metallic twang and a big whoosh"]),
    40: ("sable", "@", [
        "five stones fired rapidly in a row, gravelly whooshes and rock clicks",
        "the ground bursting upward under someone, sand eruption and a stone slab thrust",
        "many stones scattered on sand, gravel rolling and settling with a low magical hum",
        "an immense wall of sand rising along a long line, roaring desert sand avalanche"]),
    41: ("verre", "@", [
        "a mirror shard thrown, thin glass whistle and a delicate magical mark ping",
        "magic portal whoosh with glass chimes shimmering",
        "a chain made of mirror links thrown and locking, glass chain tinkling",
        "a face being stolen by a mirror, eerie reversed glass whisper then a shattering shimmer"]),
    42: ("poudre", "fusil", [
        "a very heavy sniper rifle shot, deep powder boom and a long echoing crack",
        "a steel rail trap set on the ground, ratchet and heavy metal jaw click",
        "a net fired from a gun, pneumatic thump and ropes unfolding, recoil slide",
        "a long distance sniper aiming, tense mechanical cocking, then a tremendous rifle shot with train whistle echo"]),
    43: ("verre", "arc", [
        "a glass bow being drawn, concentrated crystalline tension rising",
        "a wide volley of glass arrows released together, multiple bowstrings and crystal whistles",
        "bird wings flapping away with small glass chimes tinkling",
        "powerful bow shot, arrow whoosh, then a large glass window shattering"]),
    44: ("poudre", "mitraille", [
        "a heavy machine gun converting into a mortar, clunking metal barrels and hydraulic hiss",
        "sustained rotary machine gun fire, fast mechanical hammering",
        "metal bear trap snapping shut, loud spring clank",
        "a mortar shell fired upward, hollow thump, long falling whistle and a heavy bell-like explosion"]),
    45: ("acier", "eventail", [
        "two metal war fans thrown, rapid fluttering blades slicing air",
        "hand fan snapping open, quick paper flutter and swish",
        "many thin blades flying back to the hand, converging metallic whistles and a final clack",
        "many knives falling and hitting a wooden floor, rapid metal blade impacts"]),
    46: ("nature", "souffle", [
        "many metal spikes shooting out, sharp metallic burst",
        "a spiky creature rolling into a ball, fast rolling and rattling quills",
        "many arrows hitting the ground one after another, rapid sharp thuds",
        "a huge hedgehog digging itself in and bristling, heavy earth thud and a long rattling of giant quills"]),
    47: ("arcane", "pistolet", [
        "laser gun shot, bright sci-fi zap",
        "a cross-shaped burst of aurora light, sharp shot then a sparkling spread",
        "a light quick sidestep dash, short airy whoosh with a gun click",
        "a continuous barrage of twin light pistols, very fast alternating bright shots"]),
    48: ("foudre", "javelot", [
        "electric lightning bolt thrown, whoosh with loud electric crackling and zap",
        "an oath binding two warriors, deep drum hit and an electric link humming",
        "many javelins ripped out at once, tearing metal and electric snaps",
        "a warrior called back through a spirit link then hurled forward, deep horn-like whoosh and thunder"]),
    49: ("glas", "fusil", [
        "a haunted long gun fired, hollow bone crack and a ghostly echoing shot",
        "a heavy revolver-like cylinder rotating, bone clicks and a dark chime",
        "a coffin lid slamming shut, sliding through earth, then creaking open",
        "a red moon orb launched, ominous low hum growing then a deep spectral burst"]),
    50: ("poudre", "elastique", [
        "a rubber slingshot stretching repeatedly very fast, energetic twangs",
        "a person launched by a catapult, wooden release, funny long whoosh and a landing bump",
        "a sticky explosive marble stuck on a target, squelch and a fizzing fuse",
        "a huge heavy marble fired from a slingshot, enormous rubber twang and a big rolling boom"]),
    51: ("sable", "dague", [
        "a short fan of blades thrown, sandy swish and quick steel",
        "a sandstorm cloud swirling around, hissing sand and muffled wind",
        "cloth whoosh of a jump and a throwing knife released",
        "a lethal desert blade dash through a target, sand rush and one long cutting steel slice"]),
    52: ("ombre", "dague", [
        "ninja shurikens thrown, fast metallic whooshes",
        "fast dark whoosh and light running footsteps fading away",
        "a low sweeping scythe-like slash around, dark airy blade whoosh",
        "two deep heartbeats then a heavy bloody sword slash"]),
    53: ("fil", "aiguille", [
        "a silk needle bouncing between four targets, thin threads zipping",
        "a long silk ribbon thrown up in the air, flowing silk swish",
        "a silk thread pulled tight, quick zip line and a small cut",
        "several fast sword slashes in a spin, repeated blade whooshes"]),
    54: ("ombre", "dague", [
        "quick magic disappearing poof, short airy smoke burst with a light whoosh",
        "a jack-in-the-box being hidden, small crank music box clicks and a lid closing",
        "a poisoned dagger slipped quickly, thin sneaky blade throw",
        "smoke bomb explosion, then a creepy music box melody"]),
    55: ("acier", "epee", [
        "a swordswoman vanishing and striking four times at blinding speed, thin katana cuts",
        "a deep calm meditation breath, a small temple bowl ringing softly",
        "a perfect katana drawn slowly from its scabbard, pure steel ring",
        "quick soft wind gust, cloth rustle and one small bell ding"]),
    56: ("bete", "griffe", [
        "three fast claw scratches, sharp ripping slashes",
        "a loud angry cat hiss and yowl",
        "grappling hook shot, metal launch click, rope zipping fast and a metal hook clank",
        "a prowling cat in the night, low purring growl, dark hush and one soft leap"]),
    57: ("venin", "dague", [
        "a body turning into toxic vapor, quick steamy hiss and rushing gas",
        "a glass vial smashing, acid puddle bubbling and spreading",
        "poison purged violently from bodies, wet toxic burst with a sucking breath",
        "a long trail of poison gas released while running, continuous pressurized hiss"]),
    58: ("ombre", "dague", [
        "a stage blade thrown with a dark whispering trail",
        "wooden trapdoor slamming shut, hollow thud",
        "a nightmare tether, distorted heartbeat and shivering breath rising",
        "all theater lights going out one after another, big switches clunking, then a dark rushing void"]),
    59: ("arcane", "cartes", [
        "three razor playing cards thrown in a fan, quick paper snaps and whistles",
        "dice rolling and spinning on a wooden table, a lucky magical chime",
        "a poker chip flipped and caught, a quick shuffle of cards",
        "a mystical roulette wheel spinning and stopping, then a deep teleport whoosh with a golden chime"]),
    60: ("acier", "hache", [
        "an executioner lifting then smashing a giant axe on the ground, heavy chop and shockwave",
        "a brutal axe cut at the knees, thick steel hit",
        "a hooked chain thrown and dragged back, heavy iron links scraping",
        "a giant execution blade falling from above, guillotine slide and a tremendous final chop"]),
    61: ("acier", "bouclier", [
        "heavy wooden shield slam, strong thud with a metal rattle",
        "sword blows hitting a metal shield, three heavy clangs",
        "soldier armor rattling, metal shield and leather gear moving",
        "a powerful viking war cry from a group of warriors beating their shields"]),
    62: ("bete", "poing", [
        "a boxer dashing in with two heavy gloved punches ready, leather squeak and fast footwork",
        "a boxer absorbing hits then releasing one enormous straight punch, air blast",
        "two heavy punches and a hollow wooden knock, body falling with a thud",
        "heavy body slam on the ground, big deep impact and debris"]),
    63: ("vent", "poing", [
        "a mystic sound wave thrown by a monk, focused chi whoosh with a bowl resonance",
        "a monk leaping to an ally, light cloth whoosh and a warm protective gong",
        "deep bass shockwave, single powerful ground hit",
        "a devastating flying kick, martial cry-like whoosh and a mountain gong impact"]),
    64: ("acier", "epee", [
        "a bullfighter's quick rapier lunge, short stamp and thin blade",
        "a heavy cape swirled elegantly, thick fabric whoosh and a parry ring",
        "two decorated darts planted very fast, two sharp stabs",
        "a grand bullfighting finale, stamping heels, cape flourish and four resonant blade strikes"]),
    65: ("nature", "lance", [
        "horse hooves stomping and a wide heavy weapon whoosh",
        "wood creaking and branches growing slowly, leaves rustling with a low hum",
        "a stag galloping faster and faster, strong hooves on grass",
        "a herd of ghostly stags charging, thundering hooves and spectral deer bellows"]),
    66: ("foudre", "marteau", [
        "a leap with a huge forge hammer, heavy landing and ringing anvil",
        "an electric field switched on around a machine, humming coils and sparks",
        "a massive hammer blow sending someone flying, electric metal clang",
        "a hammer unfolding into a cannon, big mechanical transformation, pistons and locks",
        "a ball of molten steel fired from a cannon, electric thump and a burning flight",
        "three overcharged cannon shots ready, capacitor whine and quick reload clacks",
        "a gate of glowing metal deployed, electric accelerator humming"]),
    67: ("feu", "lance", [
        "a quick spear jab then a bronze spear throw, sharp whoosh",
        "a leap with a bronze shield bash, resonant bronze clang",
        "a phalanx shield wall with many rapid spear stabs, bronze and wood",
        "a warrior falling from the sky like a burning sunset comet, long roar and a fiery landing trail"]),
    68: ("ombre", "faux", [
        "a wide scythe swing cutting wheat, long curved blade swish",
        "a straw rope chain thrown and tightened, dry straw crackling and a yank",
        "a short dash through a wheat field, dry stalks rustling",
        "a giant phantom scythe awakening, dark deep blade hum and a night wind over wheat"]),
    69: ("feu", "griffe", [
        "a double dragon bite, two quick crunching snaps",
        "blue flames igniting around a body, intense gas flame roar",
        "a long dragon fire breath, sustained roaring blaze",
        "a man transforming into a huge dragon and taking off, monstrous roar, big wings and fire"]),
    70: ("acier", "lames", [
        "a lightning fast blade dash, floating swords humming and slicing",
        "several swords swinging in a circle, ringing steel blade whooshes",
        "two swords stabbed into the ground, metal ringing, then an electric beam hum",
        "many swords clashing and slashing rapidly, intense metal blade storm"]),
    71: ("eau", "ancre", [
        "an underwater harpoon gun fired with a chain, pneumatic thump, bubbles and a pull",
        "compressed air hissing from a valve, metal creaking",
        "three underwater shockwaves growing outward, deep watery pulses",
        "a torpedo running underground, deep propeller hum approaching and a water geyser explosion"]),
    72: ("bete", "griffe", [
        "a big bear charging, heavy paws and a grunt",
        "a massive bear bite, deep growl and crunch",
        "a long terrifying bear roar",
        "a thunder bear awakening, colossal roar mixed with rolling thunder and electric crackles"]),
    73: ("eau", "tonneau", [
        "a wooden barrel rolling on the ground, sloshing beer and iron hoops",
        "drinking from a big mug, happy gulps, a satisfied burp and foam",
        "a fat belly charge, bouncy run and a heavy soft collision",
        "a giant beer keg thrown and exploding, wood bursting and a huge splash of foam"]),
    74: ("metal", "masse", [
        "an empty suit of armor smashing a giant mace, hollow metallic crash",
        "heavy metal plates slamming shut, hollow iron clang",
        "metal scraping loudly, then a strong suction whoosh",
        "a huge iron arena gate slamming shut, hollow armor echo and a dark ghostly hum"]),
    75: ("feu", "poing", [
        "a burning boulder rolling fast, stones crackling with lava",
        "a volcano grumbling deep underground, rocks trembling",
        "a stone and lava fist pounding the ground, dull volcanic thud",
        "a volcano erupting, unstoppable rumbling charge then a massive lava explosion"]),
    76: ("pierre", "bouclier", [
        "a chunk of stone wall thrown, heavy whoosh and a rock slab planting in the ground",
        "a heavy armored leap landing in front of an ally, iron door thud",
        "a massive fortress door planted and barred, giant wood and iron slam",
        "the earth splitting in a long line, deep crack opening and rocks breaking"]),
    77: ("glace", "fleau", [
        "a wild boar charging, furious squeal, hooves and a heavy crash",
        "an iron flail swung around, chain rattling and big circular whooshes",
        "frost suddenly freezing a body, acorns cracking and ice locking",
        "a massive iron ball on a chain thrown far, chain unrolling and an icy crash"]),
    78: ("foudre", "poing", [
        "a woolly ram rolling faster and faster, electric rumbling roll",
        "wool charged with static electricity, thick buzzing armor and sparks",
        "a war drum challenge, two huge drum hits and a taunting rumble",
        "a ram leaping and slamming four times, four massive thunder drum impacts"]),
    79: ("eau", "bouclier", [
        "a wave full of seashells rushing in a line, water and rattling shells",
        "a giant tortoise withdrawing into its shell, hollow shell thud and a water bubble",
        "a soft marine current swirling around, flowing water and tiny shells",
        "a dome of mother-of-pearl rising from the sea, deep water swell and a huge shell resonance"]),
    80: ("plume", "@", [
        "a scarecrow scream of terror, dry straw and a sudden frightening screech",
        "dark wind sucking inwards, dry straw rustling",
        "metal rake scraping the ground, quick sweep",
        "a long eerie silence then a huge flock of crows bursting out screaming, wings everywhere"]),
    81: ("essaim", "@", [
        "a swarm of bees sent forward, aggressive buzzing passing by",
        "thick liquid dripping slowly with soft healing chimes",
        "soft crackling and a gentle low buzzing hum",
        "a queen bee landing, deep powerful royal buzz with a warm resonant pulse"]),
    82: ("metal", "poele", [
        "a cast iron frying pan hitting a head, loud funny metallic bong",
        "a hot meal served on a plate set on the ground, sizzling food and cutlery",
        "hot chili pepper thrown, fiery spicy whoosh and sizzling",
        "a big banquet table set down, wood thud, plates, mugs and a cheerful dinner bell"]),
    83: ("reve", "@", [
        "bubble floating, soft wobbling synth and a small chime",
        "soft pillow hit, then a music box playing two gentle notes",
        "a light energetic sparkle, happy quick bells going up",
        "deep soft gong pulses with gentle bells, dreamy magic"]),
    84: ("musique", "@", [
        "a lively lute note thrown like a projectile, plucked string with a marching beat",
        "a tender lute arpeggio jumping three times, warm and healing",
        "a fast medieval jig flourish with lute and tambourine",
        "a huge irresistible folk dance chord, crowd-like stomp, lute and drums bursting outward"]),
    85: ("feu", "@", [
        "a small flame hopping between four targets, four quick soft ignitions",
        "a warm glowing ember placed on a shield, gentle fire crackle then a soft burst",
        "a trail of gentle fire lighting up along a path, continuous soft ignition",
        "a dead fire being rekindled, one breath, a spark, then a majestic rising bonfire and heartbeat"]),
    86: ("nature", "@", [
        "deadly thorns bursting out of the soil, plants tearing the ground",
        "a seed planted in soft earth, small organic pop and a sprout",
        "wood cracking and dirt rumbling, moving fast",
        "a huge bush of brambles growing and closing violently, thick vines whipping and creaking"]),
    87: ("ombre", "@", [
        "deep dark energy pulse, low wobbling bass and a chain rattle",
        "a black magical shield forming, low dark hum with a metallic lock",
        "ghosts moaning in a dungeon and metal chains rattling",
        "many heavy chains shooting out and locking on people, prison doors and iron links"]),
    88: ("eau", "@", [
        "a big water bubble falling and trapping someone, splash and a bubbling hum",
        "a wave bouncing three times, three fluid splashes with a soft chime",
        "a sea blessing, gentle water swirl and a shell chime",
        "a colossal slow tidal wave advancing, deep ocean rumble growing and crashing foam"]),
    89: ("lumiere", "epee", [
        "a soft holy light healing around, warm bell and airy glow",
        "bright magic chime with a warm shield hum",
        "holy magic charging up with a rising tone, then a bright explosion",
        "majestic magical swell with bells, ending in a bright explosion"]),
}
