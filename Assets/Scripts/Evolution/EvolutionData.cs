using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.Evolution
{
    // --- trait_rules.json: which tree items each species can acquire ---

    [Serializable]
    public class TraitTagRule
    {
        public string group;          // species.json group (in "groups")
        public string item;           // tree node id (in "functions" / "behaviors")
        public List<string> tags;
    }

    // Items a species has from the start, by a tag or group (tools/evolution/rules.py INNATE)
    [Serializable]
    public class InnateRule
    {
        public string key;
        public List<string> functions;
        public List<string> behaviors;
    }

    // … and by a gene it expresses at `min` or more (GENE_INNATE); one: only the first it can have
    [Serializable]
    public class GeneInnateRule
    {
        public string gene;
        public float min;
        public List<string> functions;
        public List<string> behaviors;
        public bool one;
    }

    [Serializable]
    public class TraitRulesFile
    {
        public List<TraitTagRule> groups;
        public List<TraitTagRule> functions;
        public List<TraitTagRule> behaviors;
        public List<InnateRule> innate;
        public List<GeneInnateRule> geneInnate;
        public List<TraitTagRule> functionLife; // what an item also needs of how the species lives (tags: the conditions)
        public List<TraitTagRule> behaviorLife;
        // One species at a time (tools/evolution/species_audit.json): items closed to it whatever
        // its clade allows, items open to it whatever its clade and way of life say, and items it
        // starts without or with beyond its clade's (EvolutionData.Innate)
        public List<SpeciesItems> speciesDeny;
        public List<SpeciesItems> speciesAllow;
        public List<SpeciesItems> speciesInnateAdd;
        public List<SpeciesItems> speciesInnateRemove;
        // Of everything its clade could have, what a group really learns in play (tools/evolution/
        // group_items.json): what its real members have or do, as many as that is, so a species meets
        // a handful of cards, not a hundred
        public List<GroupItems> groupItems;
    }

    [Serializable]
    public class GroupItems
    {
        public string group;
        public List<string> functions;
        public List<string> behaviors;
    }

    [Serializable]
    public class SpeciesItems
    {
        public string species;
        public List<string> functions;
        public List<string> behaviors;
    }

    // --- evolution.json: which species evolve into which ---

    [Serializable]
    public class EvolutionLink
    {
        public string from;                 // species id
        public string to;
        public List<string> functions;      // required items of the origin species' Function (morphology) tree
        public List<string> behaviors;      // … and Behavior (ethology) tree
        public List<string> grantFunctions; // acquired automatically on evolving
        public List<string> grantBehaviors;
        public string description;

        public string Key => $"{from}>{to}";
    }

    [Serializable]
    public class EvolutionFile
    {
        public List<EvolutionLink> links;
    }

    // Loads trait_rules.json and evolution.json (Resources/Data) on first use.
    //
    // A species' tags come from its group (e.g. "Theropod dinosaur" → Animal, Vertebrate, Amniote,
    // Reptile, Archosaur, Dinosaur, Theropod). A Function or Behavior item can be acquired by a
    // species that has any of the item's tags; items not listed need "Animal".
    public static class EvolutionData
    {
        private static Dictionary<string, HashSet<string>> groupTags;
        private static Dictionary<string, HashSet<string>> functionTags;
        private static Dictionary<string, HashSet<string>> behaviorTags;
        private static Dictionary<string, HashSet<string>> functionLife, behaviorLife; // item → the conditions it needs (Lives)
        private static List<EvolutionLink> links;
        private static List<InnateRule> innate;
        private static List<GeneInnateRule> geneInnate;
        private static readonly HashSet<string> Animal = new() { "Animal" };

        public static IReadOnlyList<EvolutionLink> Links { get { Load(); return links; } }

        public static IEnumerable<EvolutionLink> From(string speciesId) => Links.Where(l => l.from == speciesId);
        public static IEnumerable<EvolutionLink> To(string speciesId)   => Links.Where(l => l.to == speciesId);

        public static IReadOnlyCollection<string> TagsOf(SpeciesDefinition species)
        {
            Load();
            return species != null && species.group != null && groupTags.TryGetValue(species.group, out var tags) ? tags : Animal;
        }

        // The major groups (a phylum, class... ) by the trait tag that marks them (trait_rules.json),
        // broadest first: a species with a tag its ancestor lacks starts that group. The Evolution
        // Tree gives each its own card (ZoologyPanel), and a species one starts from is a key species.
        public static readonly (string tag, string name)[] Clades =
        {
            ("Arthropod",     "Phylum Arthropoda"),
            ("Crustacean",    "Subphylum Crustacea"),
            ("Chelicerate",   "Subphylum Chelicerata"),
            ("Myriapod",      "Subphylum Myriapoda"),
            ("Insect",        "Class Insecta"),
            ("Social insect", "Social insects"),
            ("Mollusc",       "Phylum Mollusca"),
            ("Cephalopod",    "Class Cephalopoda"),
            ("Chordate",      "Phylum Chordata"),
            ("Vertebrate",    "Subphylum Vertebrata"),
            ("Cartilaginous", "Class Chondrichthyes"),
            ("Bony fish",     "Class Osteichthyes"),
            ("Lobe-finned",   "Class Sarcopterygii"),
            ("Amphibian",     "Class Amphibia"),
            ("Synapsid",      "Clade Synapsida"),
            ("Reptile",       "Class Reptilia"),
            ("Turtle",        "Order Testudines"),
            ("Squamate",      "Order Squamata"),
            ("Archosaur",     "Clade Archosauria"),
            ("Pterosaur",     "Order Pterosauria"),
            ("Dinosaur",      "Superorder Dinosauria"),
            ("Bird",          "Class Aves"),
            ("Mammal",        "Class Mammalia"),
            ("Marsupial",     "Infraclass Marsupialia"),
            ("Placental",     "Infraclass Placentalia"),
            ("Ungulate",      "Ungulates"),
            ("Cetacean",      "Infraorder Cetacea"),
            ("Proboscidean",  "Order Proboscidea"),
            ("Carnivoran",    "Order Carnivora"),
            ("Rodent",        "Order Rodentia"),
            ("Bat",           "Order Chiroptera"),
            ("Primate",       "Order Primates"),
        };

        // The first major group (index into Clades) `child` belongs to and `parent` doesn't, or -1
        public static int NewClade(string parent, string child)
        {
            var had = TagsOf(GameDataLoader.GetSpecies(parent));
            var has = TagsOf(GameDataLoader.GetSpecies(child));
            for (int i = 0; i < Clades.Length; i++)
                if (has.Contains(Clades[i].tag) && !had.Contains(Clades[i].tag)) return i;
            return -1;
        }

        // The key species of the tree: the first species of each major group (Clades), the one
        // whose descendants make most of the group where several start it. About thirty in all;
        // any of them can be brought back once its first period is over (EvolutionManager.Reappear).
        // The landmarks of their periods (Landmarks) are key species too, whatever group they start,
        // and so are the first species of the Evolution Tree's group tiles (TreeGroups.Start).
        private static Dictionary<string, int> keys; // species → its group (index into Clades; -1 a landmark)
        private static readonly string[] Landmarks =
        {
            "choanoflagellate", "dickinsonia_costata", "spriggina_floundersi", "chancelloria_eros",
            "hallucigenia", "marrella_splendens", "tremataspis_mammillata",
        };
        public static IReadOnlyCollection<string> KeySpecies { get { FindKeys(); return keys.Keys; } }
        public static bool IsKeySpecies(string id) { FindKeys(); return id != null && keys.ContainsKey(id); }

        // The roots of the tree: the species nothing evolves into (the three earliest protists),
        // which like the key species can always be brought back, whatever period the game began in
        private static HashSet<string> roots;
        public static bool IsRoot(string id)
        {
            if (roots == null)
            {
                var to = new HashSet<string>(Links.Select(l => l.to));
                roots = new HashSet<string>(Links.Select(l => l.from).Where(f => !to.Contains(f)));
            }
            return id != null && roots.Contains(id);
        }

        // The name of the major group a key species starts ("Class Mammalia"), or null (a landmark too)
        public static string KeyClade(string id) { FindKeys(); return id != null && keys.TryGetValue(id, out var i) && i >= 0 ? Clades[i].name : null; }

        private static void FindKeys()
        {
            if (keys != null) return;
            keys = new Dictionary<string, int>();
            var parent = new Dictionary<string, string>();
            foreach (var l in Links) parent[l.to] = l.from;
            int Descendants(string id)
            {
                var seen = new HashSet<string>();
                var todo = new Stack<string>(new[] { id });
                while (todo.Count > 0)
                    foreach (var l in From(todo.Pop())) if (seen.Add(l.to)) todo.Push(l.to);
                return seen.Count;
            }
            for (int i = 0; i < Clades.Length; i++)
            {
                var tag = Clades[i].tag;
                var first = GameDataLoader.Species
                    .Where(d => d != null && TagsOf(d).Contains(tag) && parent.TryGetValue(d.id, out var p) && !TagsOf(GameDataLoader.GetSpecies(p)).Contains(tag))
                    .OrderByDescending(d => Descendants(d.id)).FirstOrDefault();
                if (first != null && !keys.ContainsKey(first.id)) keys[first.id] = i;
            }
            foreach (var id in Landmarks)
                if (GameDataLoader.GetSpecies(id) != null && !keys.ContainsKey(id)) keys[id] = -1;
            // the first species of each All species tile's tree (TreeGroups.Start), so every tile's
            // tree can be entered by bringing its root back once its first period is over
            foreach (var group in TreeGroups.All)
                if (TreeGroups.Start(group) is { } id && GameDataLoader.GetSpecies(id) != null && !keys.ContainsKey(id)) keys[id] = -1;
        }

        // Whether `species` can ever acquire `node` (isFunction: Function/morphology tree, else Behavior/ethology):
        // its clade allows it (trait_rules.json functions / behaviors) and so does how it lives
        // (functionLife / behaviorLife, Lives), unless it has the item from the start or one of its
        // evolution links needs it, so no way of evolving is closed. The clade lists name only the
        // clades that really have an item; a species reaches its descendants' items through the links.
        // `ignoreLifestyle`: skips Unmet (island_radiation, TreeTasks.AcquireIn) - the species' clade
        // still has to allow the item (Learns/Exempt); only how it currently lives is waived
        public static bool CanAcquire(SpeciesDefinition species, TreeNodeDefinition node, bool isFunction, bool ignoreLifestyle = false)
        {
            if (species == null || node == null) return true;
            Load();
            return (Learns(species, node, isFunction) || Exempt(species).Contains((node.id, isFunction)))
                && (ignoreLifestyle || Unmet(species, node.id, isFunction) == null);
        }

        // Whether the species can learn the item: a group with a list (groupItems) learns what is on
        // it, even beyond its clade's tags (sea turtles navigate by the Earth's field though few
        // reptiles do), and nothing else but the free roots its clade starts from; its own review
        // still closes or opens items to it (speciesDeny / speciesAllow). A group without a list
        // learns all its clade can have.
        private static bool Learns(SpeciesDefinition species, TreeNodeDefinition node, bool isFunction)
        {
            if (species == null || groupLearns == null || !groupLearns.TryGetValue(species.group ?? "", out var l) || node.cost == 0)
                return CanHave(species, node.id, isFunction);
            if (Listed(speciesDeny, species, node.id, isFunction)) return false;
            return (isFunction ? l.f : l.b).Contains(node.id) || Listed(speciesAllow, species, node.id, isFunction);
        }

        // Whether the item is in the species' trees at all: its clade can have it (trait_rules.json
        // functions / behaviors), or it has it from the start or its links need it. Its group may
        // still not learn it (CanAcquire: groupItems): magnetic navigation is in every reptile's
        // tree, since sea turtles navigate so, but greyed out for a lizard. How it lives
        // doesn't matter here (an item it would need to live otherwise for is still in its trees,
        // greyed out). The trees show only these, so each major group has its own (Malpighian
        // tubules only an arthropod's, mammary glands only a mammal's: TreePanel)
        public static bool InClade(SpeciesDefinition species, TreeNodeDefinition node, bool isFunction)
        {
            if (species == null || node == null) return true;
            Load();
            return CanHave(species, node.id, isFunction) || OnList(species, node.id, isFunction) || Exempt(species).Contains((node.id, isFunction));
        }

        // Whether the species can have the item at all, as CanAcquire by id: its clade, how it lives
        // and its own review (species_audit) allow it, or it has it from the start or its links need
        // it. What an evolved species keeps of its origin's items (EvolutionManager): the rest is left
        // behind, so a reptile descended from worms carries no flame cells, a whale back in the sea
        // no sweat glands, a snake no toes
        public static bool Keeps(SpeciesDefinition species, string id, bool isFunction)
        {
            if (species == null) return true;
            Load();
            return (CanHave(species, id, isFunction) || OnList(species, id, isFunction) || Exempt(species).Contains((id, isFunction)))
                && Unmet(species, id, isFunction) == null;
        }

        // Whether the item is on the species' group's list (groupItems) and its own review doesn't close it
        private static bool OnList(SpeciesDefinition species, string id, bool isFunction) =>
            groupLearns != null && groupLearns.TryGetValue(species.group ?? "", out var l) && (isFunction ? l.f : l.b).Contains(id)
            && !Listed(speciesDeny, species, id, isFunction);

        // What of the item's needs the species' way of life doesn't meet (null if none, or it has or
        // needs the item anyway): the conditions, e.g. ["water"]; a list of options reads "land|flies"
        public static List<string> Unmet(SpeciesDefinition species, string id, bool isFunction)
        {
            if (species == null) return null;
            Load();
            var table = isFunction ? functionLife : behaviorLife;
            if (!table.TryGetValue(id, out var needs)) return null;
            var unmet = needs.Where(n => !n.Split('|').Any(c => Lives(species, c))).ToList();
            if (unmet.Count == 0 || Exempt(species).Contains((id, isFunction)) || Listed(speciesAllow, species, id, isFunction)) return null;
            return unmet;
        }

        // Whether how the species lives meets all the item's needs (functionLife / behaviorLife), exemptions aside
        private static bool Suits(SpeciesDefinition species, string id, bool isFunction) =>
            Listed(speciesAllow, species, id, isFunction) || !(isFunction ? functionLife : behaviorLife).TryGetValue(id, out var needs) || needs.All(n => n.Split('|').Any(c => Lives(species, c)));

        // What the species would need to live like to acquire `node`, for the tree: "" if it can, or
        // if nothing about how it lives would change that (the item just isn't for this species)
        public static string WhyNot(SpeciesDefinition species, TreeNodeDefinition node, bool isFunction)
        {
            if (species == null || node == null || CanAcquire(species, node, isFunction)) return "";
            if (!CanHave(species, node.id, isFunction)) return "";
            var unmet = Unmet(species, node.id, isFunction);
            return unmet == null ? "" : string.Join("; ", unmet.Select(n => string.Join(Core.Loc.T(" or "), n.Split('|').Select(c => Core.Loc.T(NeedText(c))))));
        }

        private static string NeedText(string condition) => condition switch
        {
            "water"    => "Needs to live in water",
            "sea"      => "Needs to live in the sea",
            "fresh"    => "Needs to live in lakes or wetlands",
            "land"     => "Needs to live on land",
            "moves"    => "Needs to move about",
            "fixed"    => "Only for animals fixed in place",
            "swims"    => "Needs to swim",
            "walks"    => "Needs to walk",
            "flies"    => "Needs to fly",
            "hunter"   => "Needs to hunt",
            "plants"   => "Needs to eat plants",
            "filter"   => "Needs to filter its food",
            "detritus" => "Needs to eat detritus or carrion",
            "burrows"  => "Needs to burrow",
            "big"      => "Needs to be big (50 cm or more)",
            "small"    => "Needs to be small (5 cm or less)",
            "light"    => "Needs to be light (1 m or less)",
            "active"   => "Needs to swim, walk or fly under its own power",
            "cold"     => "Needs to live in the cold",
            "dry"      => "Needs to live in dry country",
            _          => condition,
        };

        // How the species lives, by its species.json habitats, map style, tags, diet and size
        public static bool Lives(SpeciesDefinition d, string condition)
        {
            var h = d.habitats ?? new List<string>();
            bool Has(params string[] any) => any.Any(h.Contains);
            return condition switch
            {
                "water"    => Has("SaltWater", "FreshWater"),
                "sea"      => Has("SaltWater"),
                "fresh"    => Has("FreshWater", "Wetland"),
                "land"     => h.Any(x => x != "SaltWater" && x != "FreshWater"),
                "moves"    => d.mapStyle != "Fixed",
                "fixed"    => d.mapStyle == "Fixed",
                "swims"    => d.mapStyle is "Swim" or "Float",
                "walks"    => d.mapStyle == "Ground",
                "flies"    => d.mapStyle is "Soar" or "Swarm" || (d.tags?.Contains("Flyer") ?? false) || !string.IsNullOrEmpty(d.flightModel),
                "hunter"   => d.diet is "Carnivore" or "Omnivore",
                "plants"   => d.diet is "Herbivore" or "Omnivore",
                "filter"   => d.diet == "Filter feeder",
                "detritus" => d.diet is "Detritivore" or "Scavenger",
                "burrows"  => d.tags?.Contains("Burrower") ?? false,
                "big"      => d.sizeCm >= 50f,
                "small"    => d.sizeCm <= 5f,
                "light"    => d.sizeCm <= 100f,
                "active"   => d.mapStyle is "Swim" or "Ground" or "Soar" or "Swarm",
                "cold"     => Has("Tundra", "IceSheet"),
                "dry"      => Has("Desert", "Steppe", "Barren", "Savanna"),
                _          => true,
            };
        }

        // The items a species keeps whatever its way of life: those it has from the start, and those
        // its evolution links require
        private static readonly Dictionary<string, HashSet<(string, bool)>> exempt = new();
        private static HashSet<(string, bool)> Exempt(SpeciesDefinition species)
        {
            if (exempt.TryGetValue(species.id, out var known)) return known;
            var set = new HashSet<(string, bool)>();
            var (f, b) = Innate(species);
            foreach (var id in f) set.Add((id, true));
            foreach (var id in b) set.Add((id, false));
            foreach (var l in From(species.id))
            {
                foreach (var id in l.functions) set.Add((id, true));
                foreach (var id in l.behaviors) set.Add((id, false));
            }
            exempt[species.id] = set;
            return set;
        }

        // The items the species has from the start (what real members of its clade are known for:
        // trait_rules.json "innate" by its tags and group, and "geneInnate" by its genes), among those
        // it can acquire. Prerequisites, periods, abilities and diet are added by EvolutionManager.
        public static (List<string> functions, List<string> behaviors) Innate(SpeciesDefinition species)
        {
            var f = new List<string>();
            var b = new List<string>();
            if (species == null) return (f, b);
            Load();
            var tags = TagsOf(species);
            foreach (var r in innate ?? new List<InnateRule>())
            {
                if (r.key != species.group && !tags.Contains(r.key)) continue;
                // a clade's traits the species' own branch has left behind or never had are not its
                // (a mammal has no gill arches, a clam no head)
                // and none that doesn't suit how it lives (a whale has no sweat glands, an ichthyosaur doesn't bask)
                if (r.functions != null) f.AddRange(r.functions.Where(id => CanHave(species, id, true) && Suits(species, id, true)));
                if (r.behaviors != null) b.AddRange(r.behaviors.Where(id => CanHave(species, id, false) && Suits(species, id, false)));
            }
            foreach (var r in geneInnate ?? new List<GeneInnateRule>())
            {
                float level = species.genes?.FirstOrDefault(g => g.gene == r.gene)?.expression ?? 0f;
                if (level < r.min) continue;
                foreach (var (ids, isFunction, into) in new[] { (r.functions, true, f), (r.behaviors, false, b) })
                {
                    if (ids == null) continue;
                    foreach (var id in ids)
                    {
                        if (!CanHave(species, id, isFunction) || !Suits(species, id, isFunction)) continue;
                        into.Add(id);
                        if (r.one) break;
                    }
                }
            }
            // and as reviewed one species at a time (speciesInnateAdd / speciesInnateRemove)
            if (speciesInnateAdd != null && speciesInnateAdd.TryGetValue(species.id, out var add)) { f.AddRange(add.f); b.AddRange(add.b); }
            if (speciesInnateRemove != null && speciesInnateRemove.TryGetValue(species.id, out var drop)) { f.RemoveAll(drop.f.Contains); b.RemoveAll(drop.b.Contains); }
            return (f.Distinct().ToList(), b.Distinct().ToList());
        }

        // CanAcquire by item id (only the item's tags matter): one of its tags, and none of its
        // "!" tags (a gill slit is a chordate's, but not an amniote's: "!Amniote")
        private static bool CanHave(SpeciesDefinition species, string id, bool isFunction)
        {
            if (Listed(speciesDeny, species, id, isFunction)) return false;
            if (Listed(speciesAllow, species, id, isFunction)) return true;
            var table = isFunction ? functionTags : behaviorTags;
            var needed = table.TryGetValue(id, out var t) ? t : Animal;
            var tags = TagsOf(species);
            bool any = false;
            foreach (var n in needed)
            {
                if (n.Length > 0 && n[0] == '!') { if (tags.Contains(n.Substring(1))) return false; }
                else if (tags.Contains(n)) any = true;
            }
            return any;
        }

        // The per-species tables (SpeciesItems): species id -> (functions, behaviors)
        private static Dictionary<string, (HashSet<string> f, HashSet<string> b)> speciesDeny, speciesAllow, speciesInnateAdd, speciesInnateRemove;
        private static Dictionary<string, (HashSet<string> f, HashSet<string> b)> groupLearns; // group -> what it learns (groupItems)

        private static bool Listed(Dictionary<string, (HashSet<string> f, HashSet<string> b)> table, SpeciesDefinition species, string id, bool isFunction) =>
            species != null && table != null && table.TryGetValue(species.id, out var items) && (isFunction ? items.f : items.b).Contains(id);

        private static Dictionary<string, (HashSet<string>, HashSet<string>)> BySpecies(List<SpeciesItems> list)
        {
            var d = new Dictionary<string, (HashSet<string>, HashSet<string>)>();
            foreach (var r in list ?? new List<SpeciesItems>())
                if (!string.IsNullOrEmpty(r.species))
                    d[r.species] = (new HashSet<string>(r.functions ?? new List<string>()), new HashSet<string>(r.behaviors ?? new List<string>()));
            return d;
        }

        // Whether a prerequisite holds `species` back: one its body plan can never have doesn't (a
        // sponge grows spicules without a chitin cuticle), so no item it can have is out of reach
        public static bool Blocks(SpeciesDefinition species, TreeNodeDefinition prerequisite, bool isFunction) =>
            prerequisite == null || CanAcquire(species, prerequisite, isFunction);

        private static void Load()
        {
            if (links != null) return;
            groupTags    = new Dictionary<string, HashSet<string>>();
            functionTags = new Dictionary<string, HashSet<string>>();
            behaviorTags = new Dictionary<string, HashSet<string>>();
            functionLife = new Dictionary<string, HashSet<string>>();
            behaviorLife = new Dictionary<string, HashSet<string>>();
            links        = new List<EvolutionLink>();

            // the base game's rules and links, then each content pack's (ContentPacks)
            var rules = Merge(ContentPacks.Layers<TraitRulesFile>("Data/trait_rules"));
            if (rules != null)
            {
                Fill(groupTags,    rules.groups,    r => r.group);
                Fill(functionTags, rules.functions, r => r.item);
                Fill(behaviorTags, rules.behaviors, r => r.item);
                Fill(functionLife, rules.functionLife, r => r.item);
                Fill(behaviorLife, rules.behaviorLife, r => r.item);
                innate     = rules.innate ?? new List<InnateRule>();
                speciesDeny         = BySpecies(rules.speciesDeny);
                speciesAllow        = BySpecies(rules.speciesAllow);
                speciesInnateAdd    = BySpecies(rules.speciesInnateAdd);
                speciesInnateRemove = BySpecies(rules.speciesInnateRemove);
                geneInnate = rules.geneInnate ?? new List<GeneInnateRule>();
                groupLearns = new Dictionary<string, (HashSet<string>, HashSet<string>)>();
                foreach (var g in rules.groupItems ?? new List<GroupItems>())
                    if (!string.IsNullOrEmpty(g.group))
                        groupLearns[g.group] = (new HashSet<string>(g.functions ?? new List<string>()),
                                                new HashSet<string>(g.behaviors ?? new List<string>()));
            }

            foreach (var evolution in ContentPacks.Layers<EvolutionFile>("Data/evolution"))
                foreach (var l in evolution.links ?? new List<EvolutionLink>())
                {
                    if (string.IsNullOrEmpty(l.from) || string.IsNullOrEmpty(l.to)) continue;
                    l.functions      ??= new List<string>();
                    l.behaviors      ??= new List<string>();
                    l.grantFunctions ??= new List<string>();
                    l.grantBehaviors ??= new List<string>();
                    links.Add(l);
                }
            Debug.Log($"[EvolutionData] {links.Count} evolution links, {groupTags.Count} species groups with trait tags");
        }

        private static void Fill(Dictionary<string, HashSet<string>> into, List<TraitTagRule> rules, Func<TraitTagRule, string> key)
        {
            if (rules == null) return;
            foreach (var r in rules)
                if (!string.IsNullOrEmpty(key(r))) into[key(r)] = new HashSet<string>(r.tags ?? new List<string>());
        }

        // One set of rules from the base game's and the packs': every list joined, in load order
        private static TraitRulesFile Merge(List<TraitRulesFile> layers)
        {
            if (layers.Count == 0) { Debug.LogError("[EvolutionData] Missing Resources/Data/trait_rules.json"); return null; }
            var all = layers[0];
            for (int i = 1; i < layers.Count; i++)
            {
                var l = layers[i];
                all.groups              = Join(all.groups, l.groups);
                all.functions           = Join(all.functions, l.functions);
                all.behaviors           = Join(all.behaviors, l.behaviors);
                all.innate              = Join(all.innate, l.innate);
                all.geneInnate          = Join(all.geneInnate, l.geneInnate);
                all.functionLife        = Join(all.functionLife, l.functionLife);
                all.behaviorLife        = Join(all.behaviorLife, l.behaviorLife);
                all.speciesDeny         = Join(all.speciesDeny, l.speciesDeny);
                all.speciesAllow        = Join(all.speciesAllow, l.speciesAllow);
                all.speciesInnateAdd    = Join(all.speciesInnateAdd, l.speciesInnateAdd);
                all.speciesInnateRemove = Join(all.speciesInnateRemove, l.speciesInnateRemove);
                all.groupItems          = Join(all.groupItems, l.groupItems);
            }
            return all;
        }

        private static List<T> Join<T>(List<T> a, List<T> b)
        {
            if (b == null || b.Count == 0) return a;
            if (a == null) return new List<T>(b);
            a.AddRange(b);
            return a;
        }
    }
}
