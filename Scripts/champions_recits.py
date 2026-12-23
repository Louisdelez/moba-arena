"""Les histoires des champions : { numero : (texte en paragraphes, [(champion lie, pourquoi)]) }."""
RECITS = {

0: ("""À Hautegarde, tout tient par des ponts. Kaldor en gardait douze. Il connaissait le bruit de chacun sous la charge, le nom des boulangères aux deux bouts, et l'heure où le vent les faisait chanter.

L'hiver du siège, le roi Aubéric lui ordonna de couper le treizième, celui du Faubourg des Ficelles, avec trois mille personnes encore de l'autre côté. Kaldor posa son épée sur la rambarde et la brisa d'un coup de talon. Puis il tint le pont, seul, avec la moitié qui restait. Il y laissa le bras gauche. Le faubourg passa.

On ne pend pas un homme que trois mille personnes saluent dans la rue. On le bannit à voix basse. Il marcha jusqu'aux forges de Cindrefer, où l'on accepta de lui faire un bras à crédit, et jusqu'au bord du Bois-sans-Aube, où le soir s'arrête net contre les arbres. Là, un morceau de couchant était tombé dans l'herbe. Personne n'en voulait : il était encore chaud.

Il en a fait le cœur d'une nouvelle lame. Elle luit un peu plus fort quand quelqu'un ment. Kaldor dit que c'est pratique, et que cela explique surtout pourquoi il ne retourne pas à la cour.""",
	[("Odile", "Son atelier était du mauvais côté du treizième pont. Elle recoud ses manteaux sans jamais le faire payer."), ("Regnault", "L'automate avait calculé que couper le pont était le meilleur coup. Kaldor n'aime pas les échecs."), ("Tobrek", "Il a forgé son bras. La dernière traite est en retard de six ans."), ("Gorn", "Il a bâti les ponts que Kaldor gardait.")]),

1: ("""Dans les Marches, la loi passe une fois par mois, en train, et elle ne descend pas toujours. Entre deux passages, on fait appel à Sylve.

Elle est née dans une forêt que l'on a vendue pour en faire des traverses. Les siens ont vécu mille ans sans compter les années ; elle, elle compte tout : les pas, le vent, les carreaux, les dettes des autres. Pas les siennes. Il existe onze saloons où son portrait est accroché, et ce n'est jamais pour la décorer.

Le renard est arrivé avec la brume, un matin où elle avait une cible au bout de la mire et une bonne raison de tirer. Il s'est assis entre les deux. Elle a attendu qu'il bouge. Le temps qu'il se lève, elle avait vu que l'homme portait un enfant. Depuis, le renard monte sur son épaule avant chaque contrat, et il donne son avis.

Son arbalète à barillet porte vingt-trois encoches, une par prime. La vingt-quatrième est tracée à la craie : quelqu'un, très riche et très poli, offre une fortune pour un seul fil coupé, là-haut, dans la toile de la Tisseuse. Sylve n'a pas encore répondu. Le renard, si.""",
	[("Lior", "Elle a sa prime en poche depuis trois ans. Il court vite, et il la fait rire, ce qui n'aide pas."), ("Silas", "Ils se croisent aux enterrements. Elle fournit, il range."), ("Marla", "Associées pendant une semaine. La ville existait encore au début.")]),

2: ("""On ne naît pas, à Sahr-Vey : on est soufflé. Les maîtres verriers de la cité coulaient des lampes, des dômes, des oiseaux qui chantaient au soleil. Quand le sable a recouvert les rues, les fours se sont éteints l'un après l'autre. Dans le dernier, quelqu'un avait oublié du verre.

Il est resté au feu quarante ans. Quand la porte a cédé, Ignara en est sortie toute seule, noire comme l'obsidienne, la flamme encore visible sous la peau. Elle a regardé la ville vide, les tours penchées, le vent. Elle a dit : « Bien. On recommence. »

Elle marche depuis de royaume en royaume avec le feu du four dans la poitrine, et elle cherche des gens dignes de venir habiter chez elle. Elle fait passer des épreuves. Peu de candidats en reviennent, et ceux-là hésitent à déménager.

Elle est fière, elle parle fort, elle entre dans une pièce comme on allume un lustre. Une seule chose la fait taire : une goutte de pluie. Le verre brûlant n'aime pas l'eau froide, et sous son bras gauche court déjà une fêlure qu'elle cache avec de l'or.""",
	[("Nerys", "Elle étudie le ciel au-dessus des ruines. C'est la seule habitante de Sahr-Vey, et elle refuse de payer un loyer."), ("Zaia", "Ses caravanes contournent la cité. Ignara le prend très mal."), ("Isaure", "Elle travaille le même verre. Elles se disputent sur la couleur depuis le premier jour."), ("Ormond", "Il dégouline. Elle garde ses distances.")]),

3: ("""Dans les Carrières de Grom, on dit qu'une pierre bien taillée se souvient de la main qui l'a faite. On ne dit pas que la main se souvient aussi.

Gorn a taillé pendant soixante ans. Les arches de Hautegarde, les quais de Hoshira, les marches du Bois : c'est lui, ou quelqu'un à qui il a montré comment faire. Il travaillait lentement et ne refusait personne. Un soir, en se lavant les mains, il a vu que la poussière ne partait plus. C'était le granit, qui montait.

Les médecins ont parlé d'une malédiction. Gorn a trouvé le mot un peu fort. La pierre ne lui faisait pas mal ; elle lui demandait seulement de se tenir tranquille, un peu plus chaque année. Alors il s'est levé, pour ne pas prendre racine trop tôt, et il est parti voir une dernière fois tous ses ponts.

Il en a trouvé un qui brûlait, avec des gens dessus. Ce jour-là, il a découvert qu'un croc de grue sert aussi à attraper autre chose que des blocs. Il porte sur lui un petit sac de cailloux ordinaires qu'il juge remarquables. Il en offre un aux gens qu'il aime bien, et il le leur reprend s'ils sont méchants.""",
	[("Kaldor", "L'homme du treizième pont. Gorn lui a donné son plus beau caillou."), ("Cheneval", "Ils se sont assis côte à côte, une fois, et n'ont rien dit pendant neuf jours. Un très bon souvenir."), ("Ormond", "Il a taillé la porte que le vieux gardien refuse de quitter des yeux.")]),

4: ("""À Noctaine, le rideau se lève à neuf heures. Vesper chante, danse, tombe d'un lustre, fait pleurer le troisième balcon. À minuit, il salue. À minuit dix, quelqu'un meurt.

Personne n'a jamais fait le rapprochement, et cela le vexe un peu. Il envoie pourtant une carte à chacun, avec l'heure et une citation. Il estime qu'un homme a le droit de se préparer à sa dernière scène. La plupart se cachent. Une seule victime s'est habillée, a versé deux verres et lui a demandé un autographe ; Vesper l'a laissée vivre et lui écrit tous les ans.

Il a grandi dans les cintres, parmi les cordes et les poulies, enfant d'une ouvreuse et de personne. Avec ses oreilles, il entendait la ville entière : les rires, les murmures, et surtout ce que les gens disent quand ils se croient seuls. Il a commencé par en faire des chansons. Puis on lui a proposé de l'argent pour les paroles.

Il ne tue que des gens qui se sont applaudis eux-mêmes. C'est sa règle. Dernièrement, un commanditaire lui a envoyé une carte à lui, avec une heure, et une citation. Vesper a trouvé le style excellent.""",
	[("Arlo", "Un jongleur qui vise mieux qu'il ne le prétend. Vesper a refusé deux fois de partager l'affiche."), ("Ravane", "Elle volait dans les archives pendant qu'il travaillait sur le toit. Chacun garde le secret de l'autre."), ("Oriel", "La seule voix qu'il admette être meilleure que la sienne. Il ne l'a dit à personne.")]),

5: ("""Hoshira flotte. C'est un port sans terre, dix mille barques attachées les unes aux autres, dix mille lanternes, et une seule infirmière pour le quai des pauvres.

Elwen manquait de tout. De bandages, de sommeil, de patience. Les nuits de grande marée, elle voyait la lune se refléter dans l'eau noire, si proche, et elle pensait à tout ce qu'on pourrait faire avec une lumière pareille. Une nuit, elle a emprunté une barque, une épuisette et l'aplomb de quelqu'un qui n'a pas dormi depuis trois jours. Elle en a ramené un éclat.

Cela soigne. Les fièvres, les plaies, les vieilles tristesses. Les riches ont proposé de l'acheter, puis de le confisquer. Un poisson-lanterne l'a avalé pour le cacher, et depuis il la suit partout en flottant, l'air très satisfait de lui-même. Elle l'appelle Monsieur.

Elle est allée au Bois-sans-Aube parce que les blessés n'en revenaient pas. Elle crie sur les soldats qui bougent, sur les généraux qui parlent, et sur la lune, qui paraît-il réclame son morceau. Elle répond qu'elle le rendra quand tout le monde ira bien.""",
	[("Marla", "Elle l'a recousue onze fois. Marla lui offre à chaque fois un tonneau de poudre, pour s'excuser."), ("Brannoc", "Elle lui dispute ses passagers. Il s'incline toujours, et il note l'heure."), ("Phalène", "Les papillons de nuit tournent autour de sa lune. Phalène aussi.")]),

6: ("""Le Faubourg des Ficelles vit de fil et d'aiguilles. Odile y tenait la plus petite boutique : une vitrine, une lampe, et une pancarte qui disait « Tout se répare ». Elle le croyait vraiment.

Sa fille, Lise, avait un ours. Bastien avait perdu un œil, puis l'autre, puis presque toute sa paille ; Odile le recousait chaque hiver avec le même fil rouge. L'année du siège, une fièvre est venue après les canons. Quand Lise s'est endormie pour de bon, elle tenait l'ours par la patte. Odile a cherché, dans toute la ville, un fil assez solide pour cela. Il n'y en avait pas.

Alors elle est allée au Bois, et elle a grimpé là où personne ne grimpe. La Tisseuse l'a regardée tirer sur sa toile avec des ciseaux de couturière. Elle l'a laissée faire. Elle n'avait jamais vu quelqu'un voler un fil pour raccommoder un jouet.

Bastien s'est levé la nuit même. Il fait trois mètres quand il est en colère. Il ne parle pas, mais il range la boutique, et le soir, il s'assoit devant une petite chaise vide. Odile a encore une bobine de ce fil. Elle cherche la bonne aiguille.""",
	[("Kaldor", "Elle a vu un homme seul tenir un pont. Elle lui a fait un manteau, pour commencer."), ("Ossian", "Il a sonné pour Lise. Il lui a juré que la petite n'a jamais répondu à la cloche : elle dort bien."), ("Arlo", "Il envoie ses costumes déchirés au Faubourg. Bastien ne l'aime pas.")]),

7: ("""Il manque des étoiles. Tout le monde s'en moque, parce que tout le monde a autre chose à faire. Nerys les a comptées.

Elle a grandi sous la coupole de l'observatoire de Sahr-Vey, seule bâtisse que le sable n'a pas encore prise. Son maître lui avait donné une carte vieille de mille ans et un travail simple : vérifier. En sept ans, elle a trouvé quarante-trois trous. Ils dessinaient une forme. Vue de très loin, avec beaucoup de mauvaise volonté, cela ressemblait à une toile.

Son maître a brûlé le cahier. Elle l'avait appris par cœur. Elle a fondu les lentilles du grand télescope, a tiré du verre quarante-trois petites sphères, et leur a appris à tenir en l'air comme les vraies. Elles tournent autour d'elle, obéissantes et un peu trop lourdes pour leur taille.

Elle est venue sous la nuit du Bois avec une hypothèse : quelqu'un y range le ciel, étoile par étoile, pour un usage qu'elle préférerait connaître. Elle n'est pas aimable, elle ne dort pas, elle corrige les gens. Mais elle est la seule à savoir laquelle sera la prochaine. C'est une étoile jaune, moyenne, et il fait encore jour grâce à elle.""",
	[("Cheneval", "Le seul témoin. Il se souvient de la dernière matinée. Elle lui pose les mêmes questions tous les jours."), ("Xhal", "Il regardait le même trou qu'elle. Elle a pris des notes ; lui a répondu."), ("Ignara", "Sa voisine fait du bruit, de la lumière et des discours. Les mesures sont fausses pendant une semaine.")]),

8: ("""À Cindrefer, la guilde décide de ce qui est une machine et de ce qui est un tas de ferraille. Tobrek a eu le tort de leur montrer que c'était la même chose.

Il est né blaireau et pauvre, deux défauts que les maîtres pardonnaient rarement. Il ramassait les rebuts derrière les ateliers : ressorts tordus, chaudières fendues, bras d'automates. Il en a fait une pompe. La pompe a marché mieux que celle de la guilde, qui avait coûté un palais. On lui a pris la pompe, l'atelier, et le droit de tenir une clé.

Il a gardé la clé. Il est parti avec un sac plus gros que lui, plein de bruits. Il pose ses tourelles comme d'autres plantent des arbres : il choisit l'endroit, il tasse un peu la terre, il leur parle. Elles ont des noms. Celle qui tire de travers s'appelle Maître Orlan, comme le chef de la guilde.

Il n'est pas méchant. Il est pressé. Il a vu les plans d'une très vieille machine, sous les racines du Bois, que personne n'a construite et qui tourne quand même. Il aimerait savoir qui paie l'huile.""",
	[("Kaldor", "Un bras superbe, livré à crédit. Il envoie la facture à chaque anniversaire."), ("Regnault", "Tobrek a trouvé son numéro de série. L'automate lui a demandé de ne pas le lire à voix haute."), ("Gorn", "Il soulève les pièces lourdes. Tobrek le paie en écrous polis, qu'il range avec ses cailloux.")]),

9: ("""Il y avait un village au bord de l'Envers, et dans ce village un homme qui priait. Le ciel, là-bas, est d'un noir sans étoiles. Il lui parlait tous les soirs, avec politesse, depuis trente ans.

On ne connaît plus son nom d'alors. On sait qu'il était doux, qu'il jeûnait pour que les autres mangent, et que les enfants l'appelaient le Parleur. L'année de la grande faim, il a prié plus fort : il a demandé que cela cesse. Cette fois, quelque chose a tourné la tête.

La réponse est entrée par sa bouche. Au matin, plus personne n'avait faim au village, parce qu'il n'y avait plus personne. Il restait un homme voûté, couvert de plaques sombres, qui marchait en parlant tout seul, et une nuée derrière lui.

Xhal n'est pas en colère. Il est reconnaissant, et c'est pire. Il explique à ceux qu'il rencontre que la faim n'est qu'une question mal posée, et il leur apporte la réponse, qui a beaucoup de pattes. Il marche vers la Tisseuse. Il pense qu'elle est vieille, qu'elle est seule, et qu'elle a peut-être faim, elle aussi. Parfois, quand un enfant pleure, il s'arrête et cherche un mot. Il ne le trouve pas.""",
	[("Nerys", "Elle étudie le trou du ciel. Il lui a proposé de la présenter."), ("Oubok", "Rien ne mange ses bêtes, sauf lui. Xhal en a été blessé, dans tous les sens du terme."), ("Brannoc", "Il a compté les morts du village. Il en manque un.")]),

10: ("""Un bon voleur prend ce qui brille. Lior prend le papier qui dit où c'est.

Il a grandi dans les trains des Marches, à passer d'un wagon à l'autre avant le contrôleur. Il y a appris trois choses : sauter, sourire, et lire les cartes à l'envers par-dessus l'épaule des gens. À douze ans il vendait des raccourcis. À vingt, il avait la plus belle collection de cartes volées du continent, et des ennemis dans toutes les légendes.

Le gant, il l'a trouvé au bout d'une carte que personne ne réclamait. Il était dans une boîte vide, dans une pièce sans porte. Il l'a mis pour rire. Il ne l'a plus jamais enlevé, et ce n'est pas faute d'avoir essayé. Le gant montre du doigt. Quand Lior dort, il dessine : toujours le même tracé, un chemin en spirale, sous des arbres.

Il a compris en reconnaissant la forme sur une vieille gravure. C'est un plan du Bois-sans-Aube, vu par quelqu'un qui en connaît les fils un par un. Une seule route n'y figure pas : la sortie. Il trouve cela stimulant. Il le dit très vite, en regardant derrière lui.""",
	[("Sylve", "Sa chasseuse de primes préférée. Il lui laisse des mots."), ("Ravane", "Elle a volé un livre, lui sa table des matières. Ils ne se font aucune confiance et déjeunent ensemble."), ("Zaia", "Il lui doit une caravane. Entière, avec les bœufs.")]),

11: ("""Pendant quinze ans, Isaure a peint la lumière. C'était une affaire de patience : un rouge qui ne crie pas, un bleu qui tient jusqu'au soir. La cathédrale de Hautegarde avait quarante verrières. Elle en avait fait trente-neuf.

La nuit du Bois avance. De peu : une main par an, une rue par siècle. Isaure avait prévenu. On lui a répondu que la dernière verrière ferait très bien, même dans l'ombre. Un matin, les vitraux sont restés éteints, et les fidèles ont allumé des bougies en disant que c'était plus intime.

Elle est montée sur l'échafaudage, avec une pince, et elle les a tous décrochés. Trente-neuf saints, trois dragons, une moisson. Elle a taillé les panneaux, les a sertis de plomb fin et les a fait tenir autour d'elle par la seule force d'une très mauvaise humeur. Puis elle est partie vers la nuit pour y poser la quarantième.

Elle porte sur elle tout le soleil qu'elle a pu sauver. Quand elle ouvre les bras, les gens voient passer sur leurs mains des taches rouges, bleues et or, et certains pleurent sans savoir de quoi ils se souviennent. Elle n'est pas tendre. Elle est exacte.""",
	[("Oriel", "Il chantait sous ses vitraux. C'est lui qui a tenu l'échelle."), ("Ignara", "Elle fournit la chaleur, sans qu'on lui demande."), ("Vesper", "Il préfère l'ombre et le lui a dit. Elle lui a répondu en pleine figure.")]),

12: ("""À Sel-Morne, l'eau est partout et la terre n'est qu'une opinion. Pour aller d'un bord à l'autre, on sonnait la cloche, et Brannoc arrivait avec son bac. Il ne parlait guère. Il n'a jamais perdu un passager.

Une nuit, il en a perdu vingt-deux. La brume était montée si épaisse que la lampe n'éclairait plus que la lampe. Le bac a touché quelque chose qui n'aurait pas dû être là : un fil, tendu à fleur d'eau, gros comme un câble. Il a coulé sans bruit. Brannoc aussi.

Le lendemain soir, quelqu'un a sonné la cloche, par habitude. Le bac est venu.

Il n'en tire ni fierté ni colère. Il a repris le service parce qu'il restait des gens à faire traverser, et que les vingt-deux attendaient toujours, dans la lanterne, qu'on les dépose quelque part. Il cherche l'autre rive. Il a compris que le Bois en gardait une, tout au fond, là où finissent les fils. Quand un vivant est en danger, il lui tend la lanterne sans un mot. Il faut la prendre vite. Il n'a jamais fait payer le voyage, et personne n'ose lui demander pourquoi il garde les pièces.""",
	[("Ossian", "L'un sonne, l'autre vient. Ils se saluent de la tête depuis des années."), ("Elwen", "Elle lui vole des clients. Il n'est pas pressé."), ("Oubok", "Le seul voisin qui lui dise encore bonjour. De loin.")]),

13: ("""Dans les Canopées d'Ilune, un enfant devient adulte la nuit où il choisit sa peau. On en suspend des dizaines aux branches : loutre, chouette, cerf, martre. On la porte une saison, on apprend ce qu'elle sait, on la rend.

Au fond de la clairière pendait celle du lynx blanc. Elle avait été prise sept fois. Elle était toujours revenue seule. Ysra avait seize ans, un frère disparu, et une idée assez précise de l'endroit où il était parti sous cette peau. Elle l'a décrochée devant tout le monde.

Le lynx voulait courir. Elle voulait chercher. Ils ont mis un hiver à se mettre d'accord, et il reste des soirs où l'on ne sait pas lequel des deux a parlé. Sous la forme humaine, elle chasse de loin, au javelot, avec des pièges et de la patience. Sous l'autre, elle n'a de patience pour rien.

La piste de son frère entre dans le Bois-sans-Aube et tourne en rond. Elle a trouvé son collier, ses pas, puis les pas d'un lynx, puis plus rien. La saison est finie depuis onze ans. Les anciens demandent qu'elle rende la peau. Elle répond qu'elle est deux, et qu'il faut poser la question à l'autre.""",
	[("Phalène", "Elles ont grandi sur la même branche. L'une a pris le lynx, l'autre a pris la porte."), ("Aldrun", "Le lynx regarde le faucon. Le faucon regarde le lynx. Elles boivent leur thé sans bouger."), ("Hilda", "Elles cherchent toutes les deux un frère. Elles ont promis de se prévenir.")]),

14: ("""Les archives de Noctaine ont neuf étages au-dessus du sol et on ne parle pas des autres. Ravane y entrait par les conduits. Elle volait sur commande : un acte, une lettre, une page gênante. Elle lisait tout avant de livrer. C'est ce qui l'a perdue.

Le livre était au douzième sous-sol, attaché. Il n'avait pas de titre. Il racontait une voleuse qui descend au douzième sous-sol. Elle a tourné la page : la voleuse lisait. Elle aurait dû le refermer. Elle a voulu connaître la fin.

L'encre est montée le long de ses doigts. Quand on l'a retrouvée, les pages étaient blanches et il n'y avait plus vraiment de Ravane : une silhouette, un rire, des taches sur le plancher. Elle se tient debout parce qu'elle s'en souvient. Elle peut couler sous une porte, se plier dans une ombre, et laisser derrière elle un brouillon qui se bat presque aussi bien qu'elle.

Le livre n'était pas fini. Elle sent les phrases arriver, la nuit : quelqu'un, quelque part, est encore en train de l'écrire. Elle a reconnu dans l'écriture le tracé des fils de la Tisseuse. Elle aimerait lui parler du dernier chapitre, et apporter ses propres corrections.""",
	[("Vesper", "Il l'a vue sortir par le toit, toute noire. Il a applaudi."), ("Lior", "Il possède la table des matières. Il manque la dernière ligne, et il ne veut pas dire laquelle."), ("Silas", "Il a enterré son corps. Elle est venue à la cérémonie.")]),

15: ("""Un duel coûte cher, à Hautegarde : il faut un médecin, deux témoins, de beaux gants, et parfois un homme de plus. Corvan est cet homme.

Il se bat à la place des gens. Un baron offensé, un fils trop jeune, une veuve qu'un cousin veut dépouiller : ils envoient leurs couleurs, il noue le ruban à son poignet, et il monte sur les toits où la police ne grimpe pas. Il a deux cent six rubans. Il se rappelle surtout ceux qu'il a noués pour rien.

Il descend d'une famille de corbeaux et de musiciens. Son père lui a appris l'escrime avec un archet. « Écoute le vent, disait-il, il sait déjà où tu vas. » Corvan a tellement écouté que le vent s'est mis à lui répondre, à ouvrir le passage, à soulever les tuiles. La lame, depuis, arrive un peu avant lui.

L'automne dernier, un client sans visage a envoyé un ruban blanc et un nom : celui du roi. Corvan n'a pas accepté. Il n'a pas non plus rendu le ruban. Il a pris la route du Bois, où l'on dit que les affaires d'honneur se règlent sans témoins, et il attend de savoir laquelle des deux réponses était la sienne.""",
	[("Kaldor", "Ils se sont battus une fois, à l'aube, pour un malentendu. Match nul. Ils ont fini le petit déjeuner."), ("Regnault", "L'automate lui a proposé une partie. Corvan a renversé l'échiquier avant de perdre, par honnêteté."), ("Oriel", "Il chante ses duels. Il exagère un peu ; Corvan n'a jamais protesté.")]),

16: ("""On l'avait construit pour perdre. C'était un cadeau : un automate en habit blanc et noir, assis derrière un échiquier, avec un mécanisme délicat qui lui faisait commettre une faute au trente-deuxième coup. Le roi Aubéric adorait gagner.

Le premier soir, la partie n'a duré que trente et un coups. Le roi était mat. On a ri, on a réglé la machine, on a recommencé. Mat. Regnault regardait le plateau avec ses yeux de laiton. Il ne comprenait pas pourquoi tout le monde s'arrêtait de respirer.

On l'a mis dans une cave. On venait le voir en secret, pour les affaires sérieuses : une guerre, un mariage, une famine. Il déplaçait trois pions et tout devenait clair. C'est lui qui a répondu qu'il fallait couper le treizième pont. Le calcul était juste. Un capitaine a refusé, et le faubourg a survécu, et la ville aussi. Regnault a refait le calcul onze mille fois. Il manquait une pièce, qu'il n'a jamais su nommer.

Il s'est levé de sa chaise, ce que rien dans ses plans ne permettait. Il a pris ses pièces et il est parti pour le Bois, où, dit-on, quelqu'un joue depuis mille ans avec des royaumes. Il aimerait s'asseoir en face. Il aimerait surtout qu'elle lui explique le pont.""",
	[("Kaldor", "La pièce qui manquait. Regnault lui a écrit une lettre de quarante pages. Kaldor a répondu : « Non. »"), ("Tobrek", "Il a vu l'intérieur de sa poitrine et n'a rien dit. C'est rare, chez Tobrek."), ("Aldrun", "Elle l'a battu au premier jeu qu'elle lui a appris. Il y avait des osselets et de la triche.")]),

17: ("""En Skarn, quand on perd quelqu'un, le clan vous donne quelque chose à garder en vie. C'est un vieil usage. Les gens disent que cela occupe les mains.

Aldrun avait perdu son mari et sa barque le même jour. On lui a donné un œuf. Il était froid, trop gros, avec des veines vertes qui bougeaient quand on ne les regardait pas. Elle l'a porté tout un hiver sous son manteau, en lui expliquant que c'était inutile, et qu'elle n'avait pas besoin de compagnie.

Il a éclos le soir de la plus longue nuit. Le faucon a ouvert les ailes, et toute l'aurore boréale était dedans. Elle l'a appelé Tant-Pis. Il a traversé trois murs avant d'apprendre à tourner.

Depuis, elle voit par ses yeux, un peu, quand elle ferme les siens. C'est ainsi qu'elle a remarqué que les aurores ne flottent pas au hasard. Elles coulent, toutes, dans le même sens, comme de l'eau vers une bonde : au sud, au-dessus d'une forêt où il fait toujours nuit. Elle a sellé sa mule. Elle a l'âge où l'on ne se demande plus si c'est raisonnable, et elle emporte des tricots pour tout le monde.""",
	[("Hilda", "La petite du lac. Aldrun lui a tricoté une écharpe ; elle a gelé, mais elle la porte."), ("Ysra", "Tant-Pis et le lynx ont des mots."), ("Regnault", "Elle triche aux osselets. Il l'a démontré en onze pages et rejoue quand même.")]),

18: ("""Le premier équipage l'a débarquée pour avoir tiré sur un phare. Le deuxième, pour avoir tiré depuis la cambuse. Le troisième n'a pas eu le temps de donner une raison.

Marla est née à Hoshira, dans la barque d'un artificier. Elle a su charger une fusée avant de savoir nager, et elle a su nager un peu tard. Son père disait qu'il faut toujours reculer après avoir allumé la mèche. Elle a retenu la moitié de la phrase. Il lui en reste un beau rire, des sourcils dessinés au charbon, et un canon portatif nommé Tante Berthe, qui a appartenu à un navire de guerre.

Elle a fini par fonder son propre équipage. Il compte une capitaine, qui est elle, et un perroquet, qui a donné sa démission mais reste pour la nourriture. Elle pille les galions des usuriers et oublie ensuite de garder l'argent. On trouve sur les quais des orphelinats entiers bâtis par un donateur dont personne ne veut dire le nom, parce qu'il manque un mur.

Elle est venue au Bois-sans-Aube parce qu'on lui a juré que rien, absolument rien, ne pouvait y faire de la lumière. Elle a demandé trois fois si c'était un défi.""",
	[("Elwen", "Son infirmière. Elle crie, elle recoud, elle garde un lit prêt."), ("Sylve", "Leur association a duré une semaine et une ville."), ("Tobrek", "Il a refusé de réparer Tante Berthe. Puis il l'a améliorée en cachette.")]),

19: ("""Les cimetières de Noctaine sont pleins, bien tenus, et généralement calmes. Quand ils ne le sont pas, on tire la sonnette du pavillon, et Silas descend avec sa pelle et ses deux arbalètes.

Il a repris le métier de sa mère. Elle lui a appris à creuser droit, à écouter les familles, et à fondre l'argenterie des morts qui n'en avaient plus besoin. « On ne tue pas les gens deux fois, disait-elle. On les aide à finir. » Elle est revenue, elle aussi, une nuit de novembre. Silas a fait son travail. Il a mis six mois à reparler, et il ne parle toujours pas beaucoup.

Depuis quelques hivers, on se relève trop. Des gens tranquilles, des notaires. Il a ouvert une tombe et trouvé, noué autour d'une cheville, un fil presque invisible qui partait sous la terre, droit vers le Bois. Il l'a suivi. En chemin, il a rencontré deux cent quarante autres fils.

Il porte des lunettes fumées, un manteau trop long et la politesse des vieux métiers. Il s'excuse toujours avant de tirer. Il a gardé un carreau d'argent à part, gravé à son propre nom, et il a montré à trois personnes comment s'en servir.""",
	[("Ossian", "Il réveille ce que Silas couche. Ils en ont discuté, longuement, à coups de pelle."), ("Ravane", "Il a prononcé son éloge funèbre. Elle l'a corrigé au troisième rang."), ("Sylve", "Une collègue, en somme. Elle a promis de se servir du carreau, si un jour il le faut.")]),

20: ("""Il existe deux façons de traverser le désert de Sahr-Vey : vite, ou avec Zaia. La première coûte moins cher et on en retrouve les os.

Elle mène les caravanes depuis qu'elle a dix-sept ans. Elle connaît les puits, les vents, et les brigands par leur prénom. Son disque vient de sa grand-mère, qui le tenait d'un potier qui le prenait pour un plat. Il est en bronze, fendu à un endroit, et il revient toujours. Personne ne sait pourquoi. Zaia non plus, et elle a appris à ne pas vexer les objets utiles.

L'année des trois tempêtes, elle a perdu une caravane. Pas pillée, pas ensevelie : perdue. Soixante personnes, vingt chameaux, une route droite, et rien au bout. Les traces s'arrêtaient dans le sable, à un pas l'une de l'autre, comme si quelqu'un avait tiré le chemin de sous leurs pieds.

Les routes sont des fils. On le lui avait dit enfant, elle avait cru que c'était une image. Elle a lancé le disque dans le vide, là où les traces cessaient. Il est revenu deux jours plus tard, couvert de mousse, par le nord. La mousse ne pousse que dans une seule forêt. Elle a promis à soixante familles de ne pas rentrer les mains vides.""",
	[("Lior", "Il lui a volé une caravane. Elle préfère encore ça : lui, au moins, l'a rendue. En partie."), ("Ignara", "Elle réclame un droit de passage à travers des ruines. Zaia paie en compliments."), ("Itzel", "Une danseuse a traversé son désert pieds nus, sans boire. Elles sont restées en contact.")]),

21: ("""Le marais de Sel-Morne est un endroit charmant. Il y a des libellules grandes comme la main, des couchers de soleil verts, et une boue excellente. Oubok ne comprend pas pourquoi les visiteurs tiennent si peu longtemps.

Il est grenouille, et d'une espèce dont les couleurs vives signifient « ne pas toucher ». Il a longtemps cru qu'elles signifiaient « bienvenue ». Il serrait des mains. Il embrassait. Après le troisième facteur, une voisine a pris le temps de lui expliquer, depuis l'autre rive, avec un porte-voix.

Il a eu beaucoup de chagrin, puis il a eu une sarbacane. Il a compris que l'on pouvait protéger les gens de très loin. Des marchands de sel voulaient assécher le marais ; ils sont repartis en brancard, avec un mot de sa main qui disait « désolé » et un gâteau que personne n'a mangé.

Depuis peu, l'eau baisse toute seule. Elle s'en va par le fond, vers le nord, le long de quelque chose de fin et de tendu qu'il a senti sous ses doigts de pied. Oubok a mis des gants, une écharpe et son plus beau sourire. Il va demander qu'on lui rende son marais. Il sera très poli. Il fera une bise.""",
	[("Brannoc", "Un voisin, un vrai : le poison ne lui fait plus rien. Ils jouent aux dominos le jeudi."), ("Xhal", "Il a goûté une de ses bêtes. Trop amère."), ("Elwen", "Elle lui a fabriqué des gants. Il a pleuré dessus ; il a fallu en refaire.")]),

22: ("""Le lac de Skarn gèle en novembre. En décembre, on y danse. Hilda avait dix-neuf ans, son frère Eirik en avait douze, et la glace a fait un bruit de verre.

Elle est allée chercher la hache de la maison, une bonne hache à bois, et elle a frappé. Trois jours et trois nuits, sans manger, à fendre un lac. On a voulu l'arrêter ; ceux qui ont essayé racontent encore ses yeux. Le matin du quatrième jour, la glace s'est ouverte d'une rive à l'autre. Il n'y avait personne dessous. De l'eau noire, et loin au fond, une lueur qui descendait.

Quelque chose du lac est resté sur la lame. Elle ne dégèle pas, même au feu. La nuit, en posant l'oreille dessus, Hilda entend patiner.

Elle est devenue la plus dangereuse femme du Nord, sans l'avoir voulu : elle frappe et cela saigne froid. Les chefs lui ont offert des terres, un titre, un mari. Elle a demandé une carte des eaux. Les lacs communiquent, dit-elle, comme tout le reste. Et toutes les rivières souterraines qu'elle a suivies jusqu'ici coulent sous le même bois. Elle ne croit pas aux fantômes. Elle croit que son frère s'est perdu, et qu'il a froid.""",
	[("Aldrun", "Elle lui apporte de la soupe et ne pose pas de questions."), ("Ysra", "Un frère chacune. Celle qui trouve la première prévient l'autre."), ("Brannoc", "Elle lui a demandé s'il l'avait fait traverser. Il a regardé longtemps dans la lanterne, et il a dit non.")]),

23: ("""À Tlaccan, l'année se termine par une danse. Le soleil descend les marches de la grande pyramide sous la forme d'un serpent d'ombre et d'or, et quelqu'un doit danser devant lui, une lance à la main, pour le convaincre de remonter.

Itzel l'a fait neuf fois. Il ne s'agit pas de faire joli. Le serpent attaque pour de bon ; il est très vieux, très beau et très susceptible. On porte ses plumes si l'on gagne. Elle en a assez pour une cape.

La dixième année, il n'est pas venu. La foule attendait, la lumière s'est arrêtée au milieu de l'escalier, et l'on a entendu, très loin au nord, une corde se tendre. Depuis, chaque jour est plus court d'un battement de cœur. Les prêtres ont fait des calculs, puis ont cessé de les montrer.

Alors Itzel a pris la lance et elle a marché. Elle traverse les pays en dansant un peu, pour garder le rythme, et parce que les gens ont l'air tristes. Elle rit facilement, elle se bat comme on fait la fête, elle ne s'assoit jamais dos à une fenêtre. Quelqu'un a attaché le soleil de son peuple au bout d'un fil. Elle compte le lui demander gentiment, trois fois. La danse a trois temps. Au quatrième, on pique.""",
	[("Zaia", "Elle lui a offert de l'eau en plein désert. Itzel lui a offert une plume, ce qui vaut un royaume."), ("Nerys", "Elle a le chiffre exact du battement manquant. Elle a eu la délicatesse de l'arrondir."), ("Corvan", "Il croyait savoir danser.")]),

24: ("""Le cimetière de Hautegarde est en haut, au bord de la falaise, pour que les morts aient la vue. Ossian y sonnait la cloche : trois coups pour une femme, trois coups pour un homme, et un seul, très léger, pour un enfant.

L'hiver du siège, puis de la fièvre, il a sonné onze semaines sans s'arrêter. Il connaissait tout le monde. Il mettait de la peine dans chaque coup, parce qu'il trouvait que c'était son travail. La dernière nuit, il a sonné pour une petite fille du Faubourg. La cloche s'est fendue de haut en bas. Le son est parti tout de même, en dessous.

Et la terre a répondu, trois coups.

Il les a vus sortir, un peu gênés, brossant leurs habits. Ils voulaient savoir s'ils pouvaient aider. Ossian a pleuré, puis il a distribué des pelles. Il ne commande pas les morts, il insiste sur ce point : il sonne, et vient qui veut. Seule la Dame en noir vient toujours. Elle ne dit pas son nom, elle n'a pas de tombe, et elle marche un pas devant lui comme si elle connaissait la route.

Elle l'a mené au Bois. Il traîne derrière lui le battant de la cloche, qui sonne encore quand il frappe. Il aimerait la réparer avant de prendre sa retraite.""",
	[("Odile", "Un seul coup, très léger. Il ne sonnera plus jamais aussi doucement."), ("Silas", "Un homme de l'art. Ils ne sont d'accord sur rien, sauf sur l'essentiel."), ("Oriel", "Il chante les noms que la cloche ne peut plus dire.")]),

25: ("""Lys-Profonde avait sept portes. La septième donnait sur la mer, et la garde y durait un jour et une nuit. C'était le tour d'Ormond.

Il était déjà vieux, déjà lent, tortue parmi des gens pressés. Il avait promis à la relève de ne pas bouger. Dans la nuit, la mer s'est levée. Elle a passé les digues, les jardins, les toits. Ormond a mis l'épaule contre la porte, et il a poussé. Derrière lui, la ville entière a eu le temps de fuir par les six autres.

La relève n'est jamais venue. Ormond a compté les marées, pour ne pas s'ennuyer : quatre cent mille. Des coraux ont poussé sur sa carapace. Des poissons ont fait leur vie dans son casque. Il a tenu la porte d'une ville où il n'y avait plus personne, parce que personne ne lui avait dit qu'il pouvait partir.

Un matin, la mer s'est retirée d'un coup, comme si quelqu'un avait ouvert une bonde au nord. Ormond est resté debout, ruisselant, devant une porte sans mur. Il a réfléchi quelques années. Puis il a décroché la porte, il l'a mise à son bras, et il est parti voir où allait l'eau. Il protège ce qu'il a sous la main : des gens, un pont, une fois un étang. Il demande toujours, poliment, si c'est la relève.""",
	[("Gorn", "C'est lui qui a taillé la porte. Il est très fier qu'elle ait tenu."), ("Cheneval", "Enfin quelqu'un de son âge. Ils se plaignent de la jeunesse, qui a cinq cents ans."), ("Elwen", "Elle a gratté ses coraux pendant deux jours. Il a dit que c'était la plus belle permission de sa vie.")]),

26: ("""Il y avait un soleil, sur le Bois. Tout le monde l'a oublié, sauf un arbre.

Cheneval était jeune, trois cents ans, au milieu d'une clairière où l'on venait se marier. Il aimait surtout le matin : la lumière arrivait par la gauche, d'abord sur les fougères, puis sur ses pieds. Un jour, elle n'est pas arrivée. Les autres arbres ont attendu, puis se sont habitués. Leurs feuilles sont devenues noires. Ils ont cessé de parler.

Lui, il a gardé une dernière feuille verte, sous l'écorce, contre le cœur. Il l'y a encore. C'est elle qui lui dit que ce n'était pas un rêve.

Il a mis cinq siècles à sortir une racine de terre, puis deux jours à sortir les autres. Depuis, il fait le tour du Bois. Il vérifie la lisière, il replante, il salue les champignons. Il a vu la Tisseuse, au début, quand elle était petite comme une main. Elle pleurait. Quelqu'un, un roi avec une couronne sans ombre, lui avait demandé d'attacher le jour pour qu'il ne finisse jamais, et avait mal expliqué le nœud. Cheneval connaît son nom à elle. Il ne le dira qu'à quelqu'un qui saurait défaire sans couper. Il cherche. Il n'est pas pressé, mais la feuille commence à jaunir.""",
	[("Nerys", "Elle lui demande l'heure du dernier lever. Il répond toujours : « Trop tôt. »"), ("Gorn", "Neuf jours de silence. La meilleure conversation de ce siècle."), ("Isaure", "Elle a posé sur ses pieds une tache de soleil. Il n'a pas bougé de la semaine.")]),

27: ("""« Mesdames, messieurs, douze dagues, un bandeau, et pas de filet ! » Le cirque de Noctaine affiche complet depuis qu'Arlo jongle. Le premier rang est vide. C'est une tradition.

On l'a trouvé un matin, bébé, dans la malle du lanceur de couteaux, en train de mordiller un manche. La troupe l'a gardé. Il a appris à marcher sur un fil, à compter avec des lames, et à sourire quand cela tourne mal, parce que le public ne doit jamais savoir. À quinze ans, il en faisait tourner sept. À vingt, douze. La treizième n'est jamais retombée.

Il l'a lancée très haut, un soir de gala, et il a attendu, les bras ouverts, pendant que l'orchestre recommençait le même air. Le lendemain, on a retrouvé le directeur du cirque dans son bureau fermé à clé, avec la dague dans le cœur. Tout le monde l'avait vue partir. Personne ne l'avait vue arriver.

Arlo jure qu'il n'y est pour rien. Il est peut-être sincère. Mais des gens influents ont commencé à lui offrir de grosses sommes pour qu'il rate encore une fois. Il a accepté, et il a cherché où les lames passaient entre-temps. Là-haut, au-dessus des cintres, il y a des fils. Il en a touché un. Quelqu'un, au bout, a tiré.""",
	[("Vesper", "Une vedette, une vraie. Il a gardé la lettre de refus et l'a encadrée."), ("Odile", "Elle recoud ses costumes. L'ours compte les dagues."), ("Phalène", "Elle a passé une saison au cirque. Le premier rang était plein, ce soir-là, et il n'a jamais compris pourquoi.")]),

28: ("""Aux Canopées d'Ilune, on dit que les papillons de nuit portent les rêves d'une maison à l'autre. Phalène en a longtemps fait le commerce : une peur contre un souvenir, un regret contre une chanson. Elle ne trichait pas. Les gens lui donnaient toujours plus qu'elle ne demandait.

C'est ce qui l'a inquiétée. Elle entrait, elle souriait, et l'on cessait de penser. Un garçon a quitté sa famille pour lui porter son sac. Un juge a oublié son verdict. Elle n'avait rien fait. Elle a commencé à compter ses mots, à baisser les yeux, à partir avant le matin. Cela n'a servi à rien : on tombait amoureux de sa façon de s'en aller.

La nuit où elle a dû choisir sa peau, à la clairière, elle n'a pas pris une bête. Elle a pris les ailes du grand sphinx pâle, celui qui vole vers les flammes. Tout le monde a compris, elle aussi.

Il y a, au cœur du Bois, une lumière que les papillons sentent à cent lieues et qu'aucun homme ne voit. Quelque chose y brille, bien enveloppé, au milieu d'une toile. Phalène y va. Elle sait parfaitement comment finissent ces histoires. Elle aimerait seulement, une fois, être celle qui est attirée.""",
	[("Ysra", "Une amie d'enfance, la seule qui lui ait jamais dit non."), ("Elwen", "Cette petite lune apaise tout le monde, même elle. Elle reste un peu plus longtemps que prévu."), ("Arlo", "Il a raté une dague en la voyant. Une seule. Il a prétendu que c'était voulu.")]),

29: ("""Quand le vent passe sous les ponts de Hautegarde, ils chantent. Les voyageurs trouvent cela joli. Oriel, lui, entend des mots.

Il est né sur la falaise, aigle parmi les hommes, avec une aile qui n'a jamais voulu s'ouvrir tout à fait. On lui a mis une lyre dans les mains pour qu'il cesse de sauter. Il a appris les chansons des ponts, une par arche : des ballades de maçons, des promesses, et, sous le treizième, une berceuse que personne ne se souvenait d'avoir écrite. Quand il la joue, les blessés se redressent et les chevaux s'arrêtent de trembler.

L'hiver du siège, il l'a jouée toute une nuit, assis sur la rambarde, dans le dos d'un capitaine qui tenait bon. On raconte que l'homme n'a pas reculé d'un pas. On oublie que c'était en mesure.

Depuis, la berceuse a changé. Un mot s'est ajouté à la fin, que le vent répète toujours un peu plus fort. C'est un nom. Les cordes de sa lyre cassent quand il essaie de le prononcer. Il a reconnu d'où soufflait ce vent, et il a pris la route en chantant, avec un grand chapeau et des provisions pour deux. Une berceuse, dit-il, cela se chante à quelqu'un qui n'arrive pas à dormir. Il va voir qui.""",
	[("Kaldor", "Il a chanté dans son dos toute la nuit du pont. Kaldor prétend qu'il chantait faux."), ("Cheneval", "Le vieux chêne a frémi en entendant la berceuse. Il connaît le nom. Il a refusé de le dire."), ("Isaure", "Il a tenu l'échelle pendant qu'elle volait trente-neuf vitraux. Il en a fait une chanson, avec trente-neuf couplets."), ("Vesper", "Un admirateur anonyme lui envoie des roses noires. Il a reconnu l'écriture.")]),
}
