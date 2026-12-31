using System;
using System.Collections.Generic;

namespace NaturalHistory.Data
{
    // --- Realm ---

    [Serializable]
    public class RealmDefinition
    {
        public string id;
        public string displayName;
        public string type;           // "Land" | "Marine"
        public string thermalZone;    // "Polar" | "Temperate" | "Tropical" (marine only)
        public string description;
        public List<string> subrealms;
        public List<string> dominantTerrains;
        public int startingSlots;
        public string color;          // hex color string e.g. "#4A90D9"
    }

    [Serializable]
    public class RealmCollection
    {
        public List<RealmDefinition> realms;
    }

    // --- Age ---

    [Serializable]
    public class AgeEnvironment
    {
        public string globalTemp;
        public string seaLevel;
        public string oxygenLevel;
        public string landCoverage;
    }

    [Serializable]
    public class AgeDefinition
    {
        public string id;             // GeologicalAge enum name
        public string displayName;
        public string era;            // Paleozoic | Mesozoic | Cenozoic
        public float startMillionYearsAgo;
        public float endMillionYearsAgo;
        public int turns;             // game turns spent in this period
        public string description;
        public List<string> keyEvents;
        public string vegetation;
        public AgeEnvironment environmentalConditions;
        public int slotExpansionAmount;
        public List<string> availableTerrains;
    }

    [Serializable]
    public class AgeCollection
    {
        public List<AgeDefinition> ages;
    }

    // --- Gene ---

    [Serializable]
    public class GeneDefinition
    {
        public string id;
        public string displayName;
        public string category;       // matches GeneCategory enum
        public float defaultExpression;
        public string description;
        public string unlockAge;      // GeologicalAge enum name
    }

    [Serializable]
    public class GeneCollection
    {
        public List<GeneDefinition> genes;
    }

    // --- Progression trees (Morphology = tech tree, Ethology = civics tree) ---

    [Serializable]
    public class TreeNodeDefinition
    {
        public string id;
        public string displayName;
        public string branch;             // sub-tree id (TreeBranchDefinition.id); tier/row are within it
        public int tier;                  // column in the tree view (left → right)
        public int row;                   // vertical slot within the column
        public int cost;                  // how far along the tree it is (sets its task's size, tools/trees/tasks.py); 0 = had from the start
        public List<string> prerequisites;
        public List<string> unlocksGenes; // gene ids from genes.json
        public string description;
        public string lore;               // the longer natural-history account the Encyclopedia shows after the description
        public TraitBonus bonus;          // flat stats the player's groups of a species with it gain (World/TraitBonuses); few items have one
        public TraitEffects effects;      // what else it does for them (World/TraitBonuses.Effects); most items have one
        public NaturalHistory.Progression.TreeTask task; // what the species has to do to acquire it (Progression/TreeTasks); null for the free roots
        public List<string> at;           // where its effects hold (TreeTasks.PlaceIs names: "River", "Desert"...): only for its groups on these tiles; none = everywhere
        public List<string> when;         // and when (TraitBonuses.Conditions: "cold", "lowO2", "wounded"...): any one of them, on the group's tile; none = always
    }

    // What a Functions / Behaviors item does for its species' groups beyond flat stats
    // (tools/trees/bonuses.py, chosen from what the item is). Fractions add up over the species'
    // items, to the caps in TraitBonuses.Effects; flags count once.
    [Serializable]
    public class TraitEffects
    {
        public float heal;            // more of the max HP healed when resting
        public float fieldHeal;       // healed each turn even after acting
        public float poisonResist;    // less HP lost to poison and infection
        public float starveResist;    // less HP lost with no food
        public float disasterResist;  // less HP lost to disasters
        public float guard;           // less damage taken
        public float homeGuard;       // less damage taken in its player's territory
        public float friendGuard;     // less damage taken with a friendly group next to it
        public float counterResist;   // less damage taken back when attacking
        public float counterBoost;    // harder counterattacks
        public float killHeal;        // HP (of its max) back when it wipes out a foe
        public float killEp;          // more EP for wiping out a foe
        public float breedDiscount;   // less EP to reproduce
        public float evolveDiscount;  // less EP for evolving it
        public int breedCooldown;     // turns fewer between births
        public int vision;            // tiles further it sees
        public int income;            // EP a turn while the player has the species
        public bool freeHunt;         // eating prey doesn't end its turn
        public bool freeBreed;        // reproducing takes no action
        public bool freeEvolve;       // evolving takes no action: the new species acts on this turn (realm abilities, EvolutionManager.Evolve)
        public bool holdImmune;       // can't be held or stunned
        public bool swallowImmune;    // can't be swallowed whole
        public bool ambushImmune;     // can't be ambushed
        public float attackBoost;     // harder blows (Combat.Damage; realm abilities, and items with a place)
        public int startMoves;        // more actions on a turn it starts where the item holds (an item with a place; ColonyGroup.Stats)
        // signature effects (tools/trees/bonuses.py SIGNATURE): rules of their own
        public bool foundKeeps;       // settling a habitat center costs EP (a birth's price) and the group stays (TerritoryManager.Found)
        public List<string> freeMove = new();  // moving onto these tiles (TreeTasks.PlaceIs names) takes no action (MoveRange, ColonyGroup.MoveAlong)
        public List<string> restoreAt = new(); // resting a turn on these tiles heals it to full (ColonyGroup.Stats)
        public List<string> upkeepFreeAt = new(); // its groups on these tiles cost no EP upkeep (Progression.Upkeep)
        public bool tame;             // the "tame" action: a wild group next to it joins you, for EP (AnimalActions)
        public bool kinGuard;         // +KinBonus defence for each of your groups of its species next to it (Combat)
        public bool kinStrength;      // +KinBonus attack for each of your groups of its species next to it (Combat)
        public bool breedEveryTurn;   // no wait between births, but each group once a turn (EvolutionManager)
        public bool kinBreedRefund;   // a birth with another of your groups of its species next to it costs no EP (EvolutionManager)
        public bool evolveHalf;       // evolving it costs half the EP (EvolutionManager.EvolveCostFor)
        public bool kinFury;          // three times the attack on animals of its own species, rivals' or wild (Combat)
        public bool homeFury;         // twice the attack on your own habitat center or biowork (Combat)
        public bool speciesFinds;     // one more reward for a new species it discovers (Progression/Discoveries)
        public bool groundFinds;      // one more reward for new ground it discovers (Progression/Discoveries)
        public bool cloak;            // protective colouring: other players don't see it, AI players and wild animals don't go for it, its attacks are ambushes; echolocation and electroreception see through it (World/Stealth)
        public bool centerFreeMove;   // moving onto its player's habitat centers and the tiles next to them takes no action (silk_road_corridor, MoveRange.ActionsFor)
        public bool fungusFood;       // fungi on or next to its tile count as food: it doesn't go hungry (Diets.Starving)
        public bool underMoves;       // +SignatureMoves actions on a turn it starts in the layer under the surface (ColonyGroup.Stats)
        public bool skyMoves;         // +SignatureMoves actions on a turn it starts in the sky (ColonyGroup.Stats)
        public bool rainMoves;        // +SignatureMoves actions on a turn it starts in the rain (SkyLayer.Raining; ColonyGroup.Stats)
        public bool rainBreedFree;    // a birth in the rain costs no EP (EvolutionManager)
        public bool riverBreedFree;   // a birth on a river (waterfalls included) costs no EP (EvolutionManager)
        public bool desertAdapted;    // deserts aren't unsuited ground for it (TerrainStress)
        public bool coldAdapted;      // tundra, ice and mountains aren't unsuited ground for it, and it can go onto mountains (TerrainStress, ColonyGroup.CanEnter)
        public bool bigGame;          // can attack animals up to BigGameRatio times smaller, not MaxSizeRatio (Combat.CanFight)
        public List<string> disasterHalf = new(); // half the HP lost to these disasters (Phenomenon names; DisasterEffects)
        public bool underAccess;      // a land animal can go down into the ground under land tiles (Niches.In)
        public bool swim;             // a land animal can swim out onto the shallow sea along the continental margin and onto lakes, unharmed (Niches.In, ColonyGroup.CanEnter, TerrainStress)
        public bool dive;             // a land or sky animal can go down to the bed of that shallow water, but loses all its HP if it ends a turn there (Niches.Dives, Combat.BeginTurn)
        public bool skyAccess;        // can rise into the sky, flier or not: glides, balloons on silk (Niches.In)
        public bool forestCloak;      // protective colouring in forests and jungle (Combat.Cloaked)
        public bool snowCloak;        // protective colouring on ice and tundra (Combat.Cloaked)
        public bool mountainClimb;    // a land animal can go onto mountains (their slopes, in the surface layer), no hardship there (ColonyGroup.ClimbsMountain, TerrainStress; himalaya)
        public bool counterHalf;      // half the damage back when it attacks (Combat)
        public bool counterQuarter;   // a quarter of the damage back when it attacks (Combat; armoured_fishes)
        // for an item that holds only when or where (TreeNodeDefinition.when / at): the same as
        // restoreAt / upkeepFreeAt, wherever its condition holds
        public bool restore;          // resting a turn heals it to full (ColonyGroup.Stats)
        public bool upkeepFree;       // no EP upkeep (Progression.Upkeep)
        public bool freeDisengage;    // its first step away from a tile next to a foe takes no action (MoveRange)
        public bool breedRange;       // its young can be put down up to two tiles away (EvolutionManager.ReproduceCells)
        public bool poisonMemory;     // poisoned once by a species, never again by that one (SpeciesTraits.immuneTo; ColonyGroup.Poison)
        public bool healBlockImmune;  // nothing stops it healing (ColonyGroup.StopHealing)
        public bool newbornShield;    // its newborn groups take half the damage for their first NewbornTurns turns (Combat)
        public bool unpalatable;      // looks like warning colours: AI players and wild animals that have learnt them leave it alone (Combat.Shunned)
        public bool kinFeed;          // it doesn't go hungry while one of its player's groups of its species next to it finds food (Diets)
    }

    // A Functions / Behaviors item's stat bonus (tools/trees/bonuses.py): added to CombatStats
    // before the era factor; usually one of them is set
    [Serializable]
    public class TraitBonus
    {
        public int attack, defense, hp, moves;
        public bool Any => attack != 0 || defense != 0 || hp != 0 || moves != 0;
    }

    [Serializable]
    public class TreeBranchDefinition
    {
        public string id;
        public string displayName;        // tab title, e.g. "Nervous System"
        public string description;
    }

    [Serializable]
    public class TreeNodeCollection
    {
        public List<TreeBranchDefinition> branches; // tab order; nodes may require nodes in other branches
        public List<TreeNodeDefinition> nodes;
    }

    // --- Climate history (climate_history.json) ---

    [Serializable]
    public class ClimateKeyframe
    {
        public float ma;              // millions of years ago
        public float temperatureC;    // global mean surface temperature
        public float co2ppm;
        public float o2Percent;
        public float seaLevelM;       // relative to today
        public float humidityOffset;  // aridity nudge, percentage points of relative humidity
        public string note;
    }

    [Serializable]
    public class ClimateHistoryCollection
    {
        public List<ClimateKeyframe> keyframes;
        public List<string> sources;
    }

    // --- Species templates (species.json) ---

    [Serializable]
    public class GeneValue
    {
        public string gene;           // gene id from genes.json
        public float expression;      // 0..1
    }

    // Another form a group of the species shows beside the main one (species.json "forms"): a caste
    // (the queen and the drones beside the workers of "model"), or a life stage (tadpoles beside the
    // frogs, larvae beside the beetles). Modelled at its true size beside the main model, like femaleModel.
    [Serializable]
    public class SpeciesForm
    {
        public string model;          // Resources path, e.g. "Models/Species/FormicaRufaQueen"
        public float share;           // the share of the group's members drawn with it (never the middle one)
        public string flightModel;    // optional: this form in flight (a winged queen, a drone)
        public float mapHip;          // its mapHip where its legs sit differently (a legless larva: 0.01); 0 = the species' mapHip
        public string label;          // what it is, for the people who read the data: "queen", "soldier", "tadpole"
        public bool grounded;         // a stage that can't fly (a caterpillar, a grub): in a flying colony it sits on the ground and never beats wings
    }

    [Serializable]
    public class SpeciesDefinition
    {
        public string id;
        public string commonName;
        public string scientificName;
        public string kingdom;        // matches SpeciesKingdom enum
        public string group;          // e.g. "Arthropod", "Chordate"
        public string firstAge;       // GeologicalAge name
        public string lastAge;        // GeologicalAge name; empty = extant
        public List<string> habitats; // TerrainKind names
        public string diet;           // Herbivore, Carnivore, Omnivore, Scavenger, Parasite, Filter feeder, Detritivore, Photosynthetic (see World/FoodWeb)
        public List<string> prey;     // hunters: what they eat, and all they can eat: species ids, species groups or clade tags (trait_rules.json, e.g. "Insect")
        public List<string> hosts;    // parasites: species ids or groups they live on
        public string mainDiet;       // omnivores: what they mostly eat, Herbivore, Carnivore or Scavenger, which picks their niche (see World/Niches)
        public List<string> tags;     // extra layers it shows in (see World/Niches): Flyer, Surfacer, Burrower, Pollinator
        public float sizeCm;
        public float widthCm;         // optional: a long worm's body width, where its model lies bunched up in loops (tapeworms); the map sizes it by that heap, not its length (SpeciesColonies.MemberSpan)
        public float[] sizeRange;     // optional [min, max] cm, as measured in the literature: what the panels show (sizeCm stays the figure the game works with)
        public float preyReach;       // hunters that take prey bigger than their kind can (a drilling snail, a venom-injecting larva): × on FoodWeb.MaxPreySize; 0 = none
        public int startingPopulation;
        public bool playable;
        public string model;          // optional Resources path of a map model, e.g. "Models/Species/ActinophrysSol"
        public string flightModel;    // optional: the same animal in flight, wings spread, for a flier that rests on the ground or water (shown when it takes off in the sky view)
        public string femaleModel;    // optional: the female, where the sexes look very different (a peahen beside the peacock of "model"); every second member of a group is drawn with it
        public string femaleFlightModel; // optional: the female's flightModel
        public string restModel;      // optional: the animal at rest on its tile (a Neanderthal sitting knapping a stone), shown while the group is settled (ColonyGroup.Rest)
        public string femaleRestModel; // optional: the female's restModel
        public float femaleMapHip;    // the female's mapHip, where her model's height differs from the male's in shape (no train, no antlers); 0 = mapHip
        public SpeciesForm[] forms;   // optional: castes and life stages that look very different (SpeciesForm), each drawn for its share of a group
        public float mapRear;         // snakes: the share of the body reared straight up while resting (cobras; MapFeatureFlap.cginc); 0 = head barely raised
        public bool mapGlide;         // Ground fliers that only glide (Coelurosauravus, Draco-like lizards): walk on level ground and uphill, glide down to lower tiles, never beat their wings
        public string mapStyle;       // ColonyStyle name: Drift, Fixed, Float, Ground, Soar, Swarm, Swim (default Drift)
        public string mapGait;        // Ground only: Walk (default), Hop, Slither or Run (gallops when travelling)
        public int colonySize;        // individuals shown on the map; 0 = the map style's default
        public float wingBeat;        // wing/fin beats per second on the map; 0 = the model doesn't flap
        public float wingRoot;        // body half-width as a fraction of the model's half-span (what stays still); 0 = 0.15
        public float wingFlap;        // fin/wing beat amplitude in radians; 0 = the map style's default
        public float[] finZone;       // optional [from, to]: only this stretch of the body beats, as fractions of its length from the snout (0) to the tail (1)
        public float wingAbove;       // optional: only what lies above this height beats, as a fraction of the model's height (wings over a back, not legs splayed beneath); 0 = all
        public int mapLegs;           // Ground walkers/hoppers: pairs of legs (1 = biped, 2 = quadruped, 3 = insect); 0 = 2
        public float mapHip;          // Ground walkers/hoppers: hip height as a fraction of the model's height; 0 = 0.45
        public float mapLegFront;     // Ground walkers: where the front legs are, as a fraction of the model's length from the snout (0) to the tail (1), for long necks and tails (sauropods); 0 = the leg pairs evenly spaced over the length (a quadruped's at 0.25 / 0.75). Needs mapLegRear
        public float mapLegRear;      // Ground walkers: where the hind legs are, the same way (greater than mapLegFront); 0 = evenly spaced
        public float mapLegBand;      // with mapLegFront / mapLegRear: half-width of the blend from the hind to the front pair, as a share of the gap between them; 0 = 0.2
        public bool mapBackward;      // swims tail first (squid, ammonites jetting backwards)
        public bool mapUndulate;      // swims with a body wave instead of a tail wag (eels); Slither snakes always do
        public string mapSwim;        // Swim only, against its group's way (SpeciesColonies): "Tail" wags the tail, "Fins" beats the fins instead; empty = the group's
        public float mapFlex;         // how much the body bends along its length as it goes (radians at the tail); 0 = its group's
        public float mapFur;          // amount of fur 0..1.25 against its group's (AnimalFur); 0 = its group's
        public bool mapPushed;        // a flagellate that swims with its flagella trailing, pushing the cell along (ColonyGroup.Microbes)
        public bool mapVivid;         // a bright-coloured bird shown with its painted colours, not feathers (AnimalFur)
        public string mapAttack;      // AttackStyle name (Charge, Bite, Pounce, Strike, Dive, Sting, Ram, Shock, Snap, Engulf, Lash); empty = from style and diet
        public string mapDefense;     // DefenseStyle name (Brace, Rear, Scatter, Coil, Hide, Ink, Tighten, Mob, Puff); empty = from style and size
        public int attack;            // combat stats (World/CombatStats): 0 = worked out from diet, genes, size and how it moves
        public int defense;
        public int hp;
        public int moves;             // actions per turn (move a tile, attack, reproduce)
        public List<GeneValue> genes;
        public string description;
    }

    [Serializable]
    public class SpeciesCollection
    {
        public List<SpeciesDefinition> species;
    }

    // --- A content pack's additions to records it doesn't own (Packs/<id>/Data/patches.json) ---
    // Only additions, so the base game plays the same without the pack: a DLC animal becomes prey
    // of a base hunter, a host of a base parasite, or lives in one more faction's region.

    [Serializable]
    public class SpeciesPatch
    {
        public string id;                 // the species added to
        public List<string> addPrey;
        public List<string> addHosts;
        public List<string> addHabitats;
        public List<string> addTags;
        public List<string> addRegions;   // faction ids (species_regions.json)
    }

    [Serializable]
    public class PatchFile
    {
        public List<SpeciesPatch> species;
    }

    // --- Where species lived (species_regions.json) ---

    [Serializable]
    public class SpeciesRegions
    {
        public string species;        // species id
        public List<string> factions; // factions.json ids
    }

    [Serializable]
    public class SpeciesRegionCollection
    {
        public List<SpeciesRegions> regions;
    }

    // --- Factions (factions.json) ---
    // A faction is what a player plays as, like a civilization in Civ: a name, a two-colour band
    // and iconic animals that activate when the game reaches their geological period.

    [Serializable]
    public class IconicAnimalDefinition
    {
        public string name;
        public string scientificName;
        public string age;                // GeologicalAge name; the animal activates when this period begins
        public string description;
        public int bonusEvolutionPoints;  // granted to the faction's player on activation
    }

    [Serializable]
    public class FactionDefinition
    {
        public string id;
        public string displayName;        // default player name; players can type their own
        public string category;           // "Modern realm" | "Paleocontinent" | "Ancient ocean"
        public string realm;              // optional realms.json id
        public string primaryColor;       // hex, e.g. "#2F6DB5"
        public string secondaryColor;
        public string description;
        public string lore;               // the longer account of its history and life the Encyclopedia shows after the description
        public FactionPersonality personality; // how its AI plays (Players/AiPlayers)
        public List<IconicAnimalDefinition> iconicAnimals;
        public List<RealmAbilityDefinition> abilities; // shown when choosing a realm
    }

    // One of a realm's special abilities, from its geography and history (factions.json "abilities")
    [Serializable]
    public class RealmAbilityDefinition
    {
        public string id;   // what the game does with it (World/RealmAbilities)
        public string name;
        public string description;
        public bool early; // works from the first turn, on the seabed
    }

    // An AI player's temperament, from its faction: each 0..1
    [Serializable]
    public class FactionPersonality
    {
        public string style = "Balanced"; // Conqueror, Predator, Expansionist, Evolver, Balanced, Cautious, Isolationist, Opportunist
        public float aggression = 0.5f;   // how readily it attacks: other players, then wild animals
        public float expansion  = 0.5f;   // how keen it is to reproduce and spread out
        public float evolution  = 0.5f;   // how much it saves EP for its trees and for evolving
        public float caution    = 0.5f;   // how much a fight's risk puts it off
    }

    [Serializable]
    public class FactionCollection
    {
        public List<FactionDefinition> factions;
    }
}
