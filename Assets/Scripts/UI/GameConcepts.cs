namespace NaturalHistory.UI
{
    // The Encyclopedia's game concepts: how the game works, one entry a topic, by category (the
    // column down the left). Each text is a few paragraphs, each its own Loc key. The tutorial's
    // tips (TutorialHints.Topics) and the loading screen's (LoadingScreen.Tips) say the same in brief.
    public static class GameConcepts
    {
        public static readonly (string category, string title, string[] text)[] Entries =
        {
            // ---------- Getting started ----------
            ("Getting started", "The aim of the game", new[]
            {
                "Natural History follows life on Earth through 600 million years, from the soft-bodied Ediacaran biota to the Ice Age. You guide a line of living things through thirteen geological periods: spread out, compete with rivals and the wild, and evolve into the animals of later and later periods.",
                "There is no single way to play. Some players race up the Evolution Tree towards dinosaurs or mammals, some hold a wide territory full of habitat centers and bioworks, and some hunt their rivals down. Evolution Points (EP) pay for nearly everything, so whatever brings them in, varied land, discoveries, kills or bioworks, keeps your line growing.",
                "The last period, the Quaternary, runs up to the present day. Your animals and territory carry on from one period to the next: nothing is reset when the world changes, though the world itself may force you to move.",
            }),
            ("Getting started", "Winning", new[]
            {
                "There are four ways to win. Supreme Wisdom: evolve Homo sapiens. Total Dominion: hold the cradle of every rival. Living Wonders: bring about ten biological wonders. Whole Earth: explore every tile in every layer. The first to get there wins, and the game can be played on.",
                "Biological wonders are life's great spectacles, from the first reefs to the river of hooves: eight coral reefs of yours side by side, each with a coral group of yours, make the Great Barrier Reef; five groups of synchronous fireflies on tiles side by side light up the Great Smoky Mountains. A wonder brought about stays yours for the game. Click your name in the list of players to see the wonders closest to hand and how far you are.",
                "Each biological wonder also gives its own reward for the rest of the game; the list of players shows what each one gives.",
                "Whole Earth counts the surface and the sky and the layer under them. What you have explored stays explored from one period to the next.",
                "The computer players aim for these too: they evolve toward Homo sapiens, raid their rivals' cradles, build toward wonders and explore the world. Homo sapiens comes from the Neanderthal, and only evolving it counts: a group taken over, tamed or brought back doesn't.",
                "Each computer player's exploring is kept the same way, from what its animals and territory see.",
            }),
            ("Getting started", "Starting a game", new[]
            {
                "On the New Game screen you choose your realm, the map's size and how much of it is land, the game's length, the difficulty, how often natural disasters strike and the period to start in. A larger map holds more players: from 4 on a tiny one to 16 on a huge one.",
                "Every game starts with three groups around your first habitat center. In the Ediacaran they are three single-celled founders, one from each great branch of life. Starting in a later period offers the animals nearest the root of the tree for that period instead.",
                "From the Cambrian on, only animals that feed themselves off their habitat, such as grazers, filter feeders and detritivores, are offered as starters: a hunter would need prey nearby from its first turn.",
                "Difficulty changes how many EP you start with, how much you earn each turn, and how hard your foes hit.",
            }),
            ("Getting started", "Turns and actions", new[]
            {
                "The game is played in turns. In each turn you give orders to your groups; when they have used their actions, press Next Turn (or Enter) and the computer players and the wild take their turns.",
                "Each group has a number of actions a turn. Sessile and drifting life mostly acts once a turn, walkers and swimmers twice, soaring fliers three times; fast animals get one more and slow ones one fewer. The unit panel shows how many an animal has left.",
                "Moving one tile costs an action, and so do most special actions. An attack needs an action left when the group arrives next to its foe, and uses up the rest of its actions. Young that have just been born, and a group that has just evolved, can't act until the next turn.",
                "Enter takes you to the next animal awaiting orders, or ends the turn when none is left; Shift+Enter ends the turn at once. Skip turn passes a group over for now; Station lets it rest and heal.",
            }),
            ("Getting started", "Evolution Points", new[]
            {
                "Evolution Points (EP) are the game's one currency, shared by all your species. They pay for evolving, reproducing, bringing species back with Reappear, and a few special actions.",
                "Your income comes mostly from your habitat centers, each of which earns EP every turn for the different landforms in its range. Bioworks, some Functions and Behaviors and some realm abilities add to it. One-off rewards come from wiping out foreign groups, from discoveries, from meeting rivals, from living through natural events and from the iconic animals of your realm.",
                "Prices grow with the periods: ×1 in the Ediacaran, ×1.5 in the Cambrian, ×2 in the Ordovician, then ×2.5, ×3, ×4, ×5, ×6.5, ×8, ×10.5, ×13, ×17 and ×21 in the Quaternary (a step along the Fibonacci numbers 1, 2, 3, 5, 8... every other period, halfway in between). Income and rewards grow the same way, so a period's prices weigh about as much as the Ediacaran's did.",
            }),

            // ---------- The map ----------
            ("The map", "Layers of the map", new[]
            {
                "Every tile has three layers: the sky, the surface, and below it the underground (under land) or the seabed and open water (under the sea). An animal lives in one layer at a time, and the map shows one layer at a time: switch with the buttons at the top, or press U for under and K for the sky.",
                "Each layer has its own territory, its own groups and its own fights. Holding the ground does not hold the sky above it or the burrows below; a group in the sky can't attack one underground.",
                "Fliers, burrowers and air-breathers of the water can change layer: Rise and Sink move them up or down, for an action, and only into a layer of the tile no foe holds. A flier up in the sky passes over any ground without harm, and a burrower underground is out of reach of the hunters above. Land animals that have learned Swimming can swim out onto the shallow sea along the coast and onto lakes; those that have learned Diving can sink to the bed of that water for a while, but one still down there when the turn ends drowns and loses all its HP.",
                "The sky layer opens in the Triassic, with the first pterosaurs: before it no animal reaches the open sky. Birds, pterosaurs, bats, gliders and insects that migrate on the high winds, such as the monarch butterfly, fly there freely. Other flying insects can rise into it too, but only drift: they can't move about up there. Animals without wings that glide or balloon up there must come down again: any of them still in the sky when the turn ends loses all its HP.",
            }),
            ("The map", "Niches", new[]
            {
                "A tile can hold several groups at once, each in its own niche, and a niche holds one group. Groups of different sides never share a niche; to take one from a foe your size, you have to fight for it.",
                "On land the surface has niches for herbivores, carnivores, scavengers and microbes, and from the Cretaceous one for pollinators where flowering plants grow. Mountain tiles have the same niches, for the animals of their slopes. Water tiles have the sea surface for floating animals.",
                "Under the sea there are niches for plankton, filter feeders, predators and seabed animals, and from the Jurassic one for grazers where large seaweeds grow. Under land is the underground. In the sky, every tile has the open air for fliers.",
            }),
            ("The map", "Vision and fog", new[]
            {
                "Each of your groups sees its own tile and two rings around it; big animals and fliers see further, and keen eyes, echolocation and electroreception add a ring. All of your territory is always in sight.",
                "The surface and the sky share one sight; the layer under them, the underground and the seabed, has its own. An animal on the ground sees what flies over it, but not what is burrowing beneath it.",
                "Tiles you have seen but can't see now are dimmed, and their animals are hidden: what you remember of a tile is its ground, not who lives there now. Tiles you have never seen lie under cloud.",
                "When a new period begins, what you have explored stays explored, though who lives there may have changed.",
            }),
            ("The map", "Terrain and habitats", new[]
            {
                "Each species lists the habitats it lives in: ground such as plains, forest, desert or tundra, fresh or salt water, reefs, caves. On its own ground it does well; anywhere else it suffers.",
                "Ground an animal isn't made for costs it part of its maximum HP at the end of each turn it ends there, and half as much for each such tile it only passes through: a fifth on ice, desert or tundra, three twentieths in the wrong kind of water, a tenth on other unsuited ground.",
                "Some places are out of reach altogether: mountains for all but mountain animals and fliers up in the sky, water for walkers, land for swimmers. On a habitat center's tile, anyone's, no animal suffers from unsuited ground, though swimmers still need water and walkers land.",
                "Some Functions and Behaviors make harsh ground no hardship: deserts for some, tundra, ice and mountains for others.",
            }),
            ("The map", "Climate", new[]
            {
                "The climate follows Earth's real history, turn by turn: each tile's temperature and humidity come from the world's average for the date and from its own latitude, altitude, distance to the sea, terrain and plants. The Geologic Time panel, opened from the period button at the top, shows the world's temperature and sea level now.",
                "As the climate changes, seas rise and fall, deserts spread and ice sheets grow and melt. When the sea, the ice or a desert takes a tile one of your animals stands on and it can't live there, it is moved to the nearest tile it can, and a notice tells you which ones had to move.",
                "Bioworks die off when the climate leaves their range: corals bleach in seas too hot.",
            }),
            ("The map", "Geological periods", new[]
            {
                "The game runs through thirteen periods, from the Ediacaran 635 million years ago to the Quaternary: Ediacaran, Cambrian, Ordovician, Silurian, Devonian, Carboniferous, Permian, Triassic, Jurassic, Cretaceous, Paleogene, Neogene and Quaternary. Each lasts a number of turns, and the date moves on smoothly through it.",
                "When a new period begins, the map, the climate and the wild animals change, new species can evolve, and the Geologic Time panel opens to show what is coming. Your animals and territory carry on.",
                "Each species belongs to the periods it lived in: it can only be evolved once its first period has begun. Later species are stronger: attack, defense and HP grow by a fifth for each period after the Ediacaran.",
            }),
            ("The map", "Natural disasters", new[]
            {
                "Now and then a natural event strikes: tornadoes, sandstorms, blizzards, floods, volcanic eruptions, tsunamis and earthquakes. How often depends on the setting chosen for the game.",
                "An event wipes out every group on the tile it strikes hardest, and takes half the maximum HP of the others it hits, three quarters in the layer it hits hardest. Storms hit fliers in the sky hardest, tsunamis what lives in the water, earthquakes what lives underground.",
                "Each of your groups that lives through a natural event earns EP: hard times drive evolution. The Encyclopedia's Natural disasters tab describes each one.",
            }),

            // ---------- Animals ----------
            ("Animals", "Groups", new[]
            {
                "An animal on the map is a group of one species: a colony, a herd, a school, a swarm. It has attack, defense, health (HP) and actions, all set by its species and grown with its period, and changed by the species' Functions and Behaviors and your realm's abilities.",
                "Click a group to select it; on a tile with several, click again or press Tab for the next one. Its card shows its numbers, what it eats and its actions. Space brings the camera back to it.",
                "A group at 0 HP is wiped out. A species you have lost every group of is gone from your side, though you can bring it back with Reappear.",
            }),
            ("Animals", "Moving", new[]
            {
                "Select a group and the tiles it can reach this turn turn green. Point at a tile to see the path and what it costs, then click to go there. A group ringed in red can be attacked.",
                "Click a tile beyond this turn's reach to give a longer order: the group goes as far as it can now and carries on along the way at the start of each turn. A gold marker shows where each turn's move will end. A group under a long order doesn't come up for orders; give it a new order to change its course.",
                "Moving brings discoveries: new kinds of ground, notable plants and animals and rivals that come into sight bring rewards. Wild animals never go onto a player's territory in their layer, but rival players' animals do.",
            }),
            ("Animals", "Reproducing", new[]
            {
                "Press Reproduce on a group, then pick a free neighbouring tile that suits the species: a new group is born there. It costs an action and EP by how strong the animal is, about the same share of your income in every period.",
                "A group that has reproduced can't do so again for three turns, two for prolific breeders. The young can't act until the next turn.",
                "More groups hold more territory, find more discoveries and give you more to evolve, but every group needs food. Point at a greyed-out Reproduce button to see what is missing.",
            }),
            ("Animals", "Healing and resting", new[]
            {
                "Only a resting group heals: press Station and let it sit the turn out, and it recovers a tenth of its maximum HP a turn. In the range of one of your habitat centers it heals more, the more plant species grow there, and on one of your bioworks faster still.",
                "Animals that can regenerate heal twice as fast. A group that can't heal doesn't, and a hungry one loses HP instead.",
                "Cull removes a group for good and gives back the EP reproducing it would cost, for a group in the wrong place or a species you no longer need.",
            }),
            ("Animals", "Food and hunger", new[]
            {
                "Every group needs food on its tile or next to it. Grazers and other plant eaters find it where their habitat grows; filter feeders and detritivores live off their surroundings; hunters need their prey, scavengers other animals, and parasites their hosts.",
                "A hunter only eats what its prey list names: open it in the Encyclopedia to see the whole food web. Omnivores get by on either plants or prey, so they go hungry less often.",
                "A group with no food within reach loses a quarter of its maximum HP each turn instead of healing, and can starve to death. Groups with no food come up first when the turn begins, so you can move them. Dormancy and blubber help an animal through hunger.",
                "On a habitat center's tile, anyone's, every animal is fed, wild ones too.",
            }),
            ("Animals", "Size", new[]
            {
                "Each species has a real body size, and size matters in a fight: damage grows with the attacker's size over the defender's.",
                "Animals more than ten times apart in size can't fight, unless the smaller is prey the bigger can swallow, or the attacker is a swarm, a blood feeder or a parasite. A whale doesn't notice a shrimp beside it, and a shrimp can't hurt a whale.",
                "Size also sets what a hunter can take: fish up to half its length, mammals up to one and a half times, most other prey up to its own. Pack hunting, venom and webs reach further. Big animals see further, too.",
            }),
            ("Animals", "Special actions", new[]
            {
                "The buttons with gold lettering on the unit panel are the animal's own actions: an ink cloud, a stun, a lunge feed, a bubble net, burrowing and many more. Each can be used once a turn, for an action or, for some, its attack. Point at one to see what it does.",
                "Some actions need a Function or Behavior before your groups can use them. Wild animals always have theirs, and wild animals and computer players use them when the moment suits them.",
                "Special actions don't kill: they leave a foe at 1 HP at least. The lunge feed and the bubble net are the exceptions, swallowing small prey whole.",
            }),

            // ---------- Combat ----------
            ("Combat", "Fighting", new[]
            {
                "Move next to a foe with an action left and click it to attack. Point at it first to see the damage both sides can expect, and how the fight should end.",
                "Damage grows with the attacker's attack over the defender's defense, and with the attacker's size over the defender's. A defender that survives strikes back, by its own defense over your attack and its size over yours.",
                "A group attacks at most once a turn, and attacking uses up the rest of its actions. The biggest foreign group in the attacker's layer of a tile defends first; the next only once it is wiped out.",
                "Wiping out a foreign group earns EP, more for a stronger one and more for one with special abilities.",
            }),
            ("Combat", "Hunting and swallowing", new[]
            {
                "A hunter swallows prey it can take whole and heals by the HP the prey had left. A shell or rolling up stops that; prey too big to swallow is fought like any other animal.",
                "A crushing bite swallows even shelled or rolled-up prey. Spines and placoid scales double an animal's counterattacks; otherwise abilities change no damage numbers: teeth, talons, tusks, clubs, a pack or a swarm give an animal's attacks their type, and the type decides how hard they land (see Attack and defense types).",
                "An ambusher that hasn't yet moved or acted this turn strikes without a counterattack, unless the target is vigilant; a camouflaged animal ambushes too.",
            }),
            ("Combat", "Defences", new[]
            {
                "Herds and schools with a friend next to them can't be singled out and swallowed whole. A burrower dives into its burrow when attacked and the attack misses, once a turn, unless the attacker has electric sense. Armour, a thick hide or a coat give defense types, not less damage.",
                "Camouflage hides an animal from its enemies in its own habitats. Echolocation and electroreception find camouflaged animals, and a burrow gives no protection against electroreception.",
                "An animal with an ink cloud slips away to a free neighbouring tile when attacked, once a turn, and the tile it left goes dark until the end of the next turn. An animal that can shed a limb survives one killing blow with 1 HP.",
            }),
            ("Combat", "Venom, stuns and parasites", new[]
            {
                "There are three ailments, each for one turn: held (a web, coils, a stun, glue, a threat: half its actions next turn), poisoned (venom, a poisonous body, stinging cells, germs: a fifth of its maximum HP lost when the turn ends; poisoned again before then, it is still the one loss) and unable to heal (insulin, a blood feeder's wound, a bombardier beetle's spray, a blister beetle's blood: no healing next turn).",
                "A spider web holds any other animal that enters its tile there for the rest of the turn.",
                "Parasites never eat their hosts: they take a share of the host's HP, and the host can't strike back at them. Swarms and blood feeders can attack animals of any bigger size.",
            }),
            ("Combat", "Attack and defense types", new[]
            {
                "Every special action, and every ability that hits another animal, has an attack type, shown by a round icon: light, acid, electricity, sound, water, shearing, blunt force, piercing, entangling, poison, heat, mind, mass attack, smoke and ink. An animal's body gives it defense types, shown by shield icons on the unit panel: spiny, hair, chitin, calcium or keratin armour, a toxic body, silica armour, insensitive, ultrasound, electric sense, a fat layer.",
                "Against a defense an attack type may be useless (it can't even be aimed at the animal), resisted (half damage, and its stun, hold or poison doesn't take hold) or strong (half again the damage). Acid eats lime shells, glass shatters under a blow, heat cooks chitin, an animal with no nerves ignores threats and flashes, and echoes and electric sense find their prey in ink. Hover over an icon to see how its type stands against the others.",
                "Abilities and special actions change no damage numbers (except spines and a shark's placoid scales, which double the counterattack): they give a type, or one of the three ailments. An animal's ordinary attacks and counterattacks are of the type its teeth, talons, tusks, club, pack or swarm give it (the one that does best against that foe); with none they have no type. Shots from a distance get no counterattack.",
            }),

            // ---------- Evolution ----------
            ("Evolution", "The Evolution Tree", new[]
            {
                "The Evolution Tree shows which species evolve from which: each species on the right evolves from those on its left. Its first tab has a tile for each major group of the classification; click one to open the tree at its first species, then click a species to open its branch. Back, at the top left, takes you to the page you were on before.",
                "The DNA button on a species you don't have yet evolves one of your animals into it: it glows gold when you can, and stays grey until you can (point at it to see what is missing). The book opens the species' Encyclopedia entry.",
            }),
            ("Evolution", "Evolving", new[]
            {
                "Each species lists what it needs: certain Functions and Behaviors of the species it comes from, its period, EP, and a tile on or next to your animal where it can live.",
                "Evolving changes only that one group, for good; your other groups of the species stay as they are. The new species keeps its ancestor's Functions and Behaviors, except any its new body can't have, and starts its own tasks from nothing.",
                "You can hold 12 species at once in the Ediacaran, and one more for each period after it (24 in the Quaternary), whichever period the game began in. At the limit, a group can only evolve into a species you already have, or when it is the last of its own.",
                "The limit holds however a new species would come to you: at 30, a group your animal would take over by holding its tile scatters instead, and no group can be tamed or join you.",
                "An evolved species is always at least a tenth stronger than the one it evolved from, so evolving never weakens you. Once one of your groups has evolved into a species, your other groups of its ancestor can't take the same step, but they can evolve into others. What one player evolves never stops another from evolving the same species.",
            }),
            ("Evolution", "Functions and Behaviors", new[]
            {
                "Functions are what a species' body can do, such as gills, armour, flight or keen eyes; Behaviors are what it does, such as herding, ambushing, burrowing or raising young. Each species has its own Functions and Behaviors trees.",
                "They aren't bought: a species gains each one by living through the moment it is for. Each item has a task, such as moving so far, living through attacks, raising young or spending turns in water, and once the species has done it, it has the item. Point at an item to see its task and how far your species has got with it.",
                "A moment a species can't have, such as prey for a grazer, gives way to another, and a place it never reaches is dropped. Each item helps every group of the species: healing, less damage, cheaper breeding, cheaper evolving, more EP and more.",
                "An item any player acquires for a species goes to every group of it on the map, wild ones too, though the wild never acquires items itself.",
            }),
            ("Evolution", "Key species and Reappear", new[]
            {
                "The first species of each major group, and a few landmark animals such as Dickinsonia and Hallucigenia, are key species of the tree.",
                "Reappear, the circular arrow in the Evolution Tree, brings a species back for EP, on or near one of your habitat centers: a species you have lost every group of, or a key species whose first period is over, even if you never had it. It is a way back into a branch of the tree you have fallen behind on.",
            }),

            // ---------- Territory ----------
            ("Territory", "Habitat centers", new[]
            {
                "Habitat centers are the heart of your territory. Each holds its tile and the six around it, in its own layer, and earns EP every turn, more for every different landform in its range: sea, deep sea, lake, plain, hills, rivers, caves, reefs, volcanoes and more. Your resting animals in its range heal faster, the more plant species grow there.",
                "Found center settles a group down into a new center where it stands: the group is gone, and the center earns EP from then on. A new center must be more than three tiles from every other one in the same layer, anyone's; a burrow's center can lie right under a surface one. Your last animal can't settle down.",
                "A rival's animal that reaches one of your centers in the center's own layer takes it over, and may raze it that turn instead, unless it is a cradle. Guard them.",
                "Your first center is your cradle. A rival who holds it has conquered you, until you take it back; holding every rival's cradle wins the game. A center taken from the player who founded it is marked under its name.",
                "Click a center's tile to see all about it: whose it is, the EP it brings and from which landforms, its plants and healing, and its range.",
            }),
            ("Territory", "Territory", new[]
            {
                "Each layer has a territory of its own. A group claims only its own tile, in the layer it lives in; habitat centers hold the tiles around them in their own layer, and bioworks their tile and the six around it.",
                "Underground, the seabed and the soil under the land are apart: a center or biowork on one claims no tiles of the other across the shore.",
                "Territory follows your animals: tiles that no animal, center or biowork of yours holds any more fall back to unclaimed. All of your territory is in sight.",
                "Wild animals never go onto a player's territory in their layer, so territory is also protection. Rival players' animals do come in.",
            }),
            ("Territory", "Bioworks", new[]
            {
                "Some animals can build a reef, mound, nest, web, pond or other biowork, using up the group. They can only be built in the range of one of your habitat centers, and the tiles they hold join that center's range, with their landforms and plants.",
                "Most works bring you EP, hold territory and shelter or heal your animals; some feed every animal of a diet on and next to them, and a web holds any other animal that enters its tile. Works of the same kind and owner side by side change each other's EP and shelter: reefs grow into barrier reefs, but ant nests, termite mounds and webs compete.",
                "A rival player's animal on one of your bioworks takes it over, and a hunter of its builders can wreck a reef, a nest or a web. The Encyclopedia's Bioworks tab lists every kind, who builds it and what it does.",
            }),

            // ---------- Rivals and the wild ----------
            ("Rivals and the wild", "Realms", new[]
            {
                "Every player plays a realm: a biogeographic realm of today's world, a paleocontinent or an ancient ocean. The realm gives your colour and emblem, the names of your habitat centers, and its abilities.",
                "Most realm abilities work where your animals stand: in the cold, in salt water, by rivers, on coasts or in your own territory. Others bring EP or change a rule of the game. They hang on places and events, never on a species or a period.",
                "Each realm also has iconic animals, each bringing EP when its period begins. See them in the Encyclopedia's Realms tab, or click a player in the faction list.",
            }),
            ("Rivals and the wild", "Wild animals", new[]
            {
                "Wild animals live all over the map. Many are the players' species or their close relatives, cousins that compete with you for food and space; the rest are other animals of the period. New ones turn up out of your sight and off every player's territory, and each new period brings a burst of them; in the Ediacaran and Cambrian they appear only on the sea floor.",
                "Wild animals don't evolve and don't build, and each species reproduces only up to a few groups. They strike back at whoever attacked them, hunters go after their prey, and a strong wild animal may drive off a weak neighbour of yours.",
                "They share their species' Functions and Behaviors with the players, and always have their special actions.",
            }),
            ("Rivals and the wild", "Computer players", new[]
            {
                "The other players are played by the computer, by the same rules as you: they earn and spend EP, reproduce, evolve, found habitat centers and build bioworks.",
                "Each plays in its own style, by its realm: some attack, some spread, some evolve fast, some play safe. Meeting a rival's animals for the first time brings EP, and so does finding each of their habitat centers.",
            }),
            ("Rivals and the wild", "Discoveries", new[]
            {
                "Moving your animals brings discoveries: the first time a new kind of ground (microbial mats, reefs, seamounts, vents, salt lakes...), a notable plant or animal, or a rival comes into their sight, a card tells you about it and brings a reward.",
                "The reward may be EP, a free Function or Behavior, healing, a new group, young raised for free, an extra action for every group, or the chance to reproduce again at once.",
                "Only moving discovers things: what is already in sight when a game begins brings nothing. Not every new species is notable, only the first of each kind of plant or animal, the giants of each period and rare colourful trees. The first wild group you ever meet, the first animal of each rival player and each of their habitat centers bring a first-encounter card.",
            }),

            // ---------- Controls ----------
            ("Controls", "The camera and the map", new[]
            {
                "Drag the map with any mouse button, or pan with WASD, the arrow keys or the screen edges; the scroll wheel zooms. Space brings the camera back to the selected animal.",
                "The map wraps east to west: keep going and you come round again. Click or drag on the minimap to move the camera there.",
                "Press Escape for the pause menu, where you can save, load, change settings and open the Encyclopedia. Save as many games as you like, each under its own name; the last ten start-of-turn autosaves are kept too.",
            }),
        };
    }
}
