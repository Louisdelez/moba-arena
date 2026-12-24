MOBA ARENA SERVER
=================

STARTING
  Start the server.bat           matches: 3v3, 5v5, one lane, Domination, battle royale,
                                 the Lists (8 teams of 2) and the Swarm (1 to 4 players against the horde)
  Start the survival world.bat   a shared world that stays open, like a Minecraft server
  Closing the server window stops it. The survival world is saved at that moment.

  You need 64-bit Windows, and no graphics card. One server per port.

JOINING
  In the game: Servers page, then pick the server in the list
  or type its IP address or domain name, for example 203.0.113.20 or game.example.com:7780.
  Each player sees the game in their own language.

  The server appears in everyone's list, even outside your home, and there is no port to open.
  To stay at home only, empty the "central" line (below). To open it to others yourself instead:
  1. allow the program when Windows asks (firewall);
  2. on a home router, forward UDP port 7780 to this machine;
     on a rented machine, open UDP port 7780 in its control panel;
  3. give them your internet address and the port.

SETTINGS: serveur.json and serveur-survie.json, with Notepad
  The names on the left are French words; do not translate them.
  nom                 server name, what players read in the list
  port                7780 by default
  cartes              maps, one or several: BoisTordu (3v3), Val (5v5), Pont (one lane),
                      Cratere (Domination), Ile (battle royale, 50 places), Lice (8 teams of 2),
                      Nuee (1 to 4 players against the horde), or a map from a mod.
                      Several maps: they take turns from one game to the next.
                      Terres (survival) always stays on its own.
  par_equipe          players per team; 0: the number planned by the map
                      Nuee: the number of places, from 1 to 4
  difficulte          0, 1 or 2: strength of the computers that fill empty places
  terre               Nuee only: 1 to 4 for a given ground, 0 for a random one
  depart              "auto": the game starts on its own; "hote": the first person to arrive decides
  minimum             people needed for an automatic start
  attente             seconds to wait before that start
  mods                folders of the Mods folder to turn on, for example ["exemple-champion"]
                      Players receive them on their own when they connect.
  central             address of the shared service, already filled in; empty: no service
  cle_central         key given by the person who runs the service; empty: ordinary server
  parties_auto        true: the server waits for matches from the automatic search;
                      false: it stays open in the list

  For the survival world:
  monde               name of the save; another name creates another world
  graine              seed: a word or a number; the same one always gives the same world; empty: random
  places              from 1 to 50
  garder_inventaire   true: you keep your bag when you die
  foyers_proteges     true: nobody builds or breaks around someone else's hearth

WHO CAN JOIN
  A server is public: anyone can join it.
  To play only with your friends, open a private game from the game, on the Servers page.

SAVING A WORLD
  Copy the MobaArena\Saved\Mondes folder while the server is stopped.
  The server also keeps three copies of each world: monde_avant.bin, monde_avant2.bin
  (at least a day old) and monde_avant3.bin (at least a week old). If monde.bin is damaged,
  it goes back to the most recent one it can read. A world opens in only one game at a time.

MAKING A MOD
  Open Mods\GUIDE-EN.html.
