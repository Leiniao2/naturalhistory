using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Progression
{
    // Discoveries: the first time a new kind of ground (microbial mats, reefs, seamounts, vents,
    // salt lakes…), a notable plant or animal, or a rival comes into the human player's sight, a
    // card tells about it (UI/DiscoveryPanel) and brings a reward. Not every new species is
    // notable (Notable), or the later periods would bring a pile of rewards every turn: only the
    // first of each kind (group) of plant or animal, the giants of each period and the rare
    // colourful trees; the others become known quietly. Rivals: the first wild group ever met,
    // the first animal of each rival player, and each rival's habitat centers. The reward is picked
    // at random among those that fit:
    //  - EP (more for animals; grows with the periods, EpCosts)
    //  - a Function or Behavior the nearest of your species can acquire now, for free
    //  - your groups nearby healed to full HP
    //  - an animal: a group of that species joins you, next to your nearest group (rarely)
    //  - learning from an animal: the nearest of your species gains an item the animal's species has
    //  - an animal's tracks: the ground round every other group of its species is explored
    //  - food (a plant, or an animal your nearest group can eat): that group raises young for free
    //  - a second wind: every group of yours gets an extra action this turn
    //  - fertile ground: your groups nearby can reproduce again at once
    // Only a move of one of your groups discovers things, and only in the tiles the move brought into
    // its sight, in the layers it can see (OnTravelled, Scan): what is around you when a game begins
    // or at the start of a turn brings nothing, and what is in sight when a game begins counts as
    // known already (everything seen in its first moments, BaselineSeconds, while the founders and
    // territory appear: Baseline), so moving there later brings nothing either. Animals of a species you have bring nothing; the first wild group you ever meet, of whatever species, brings a
    // "first encounter" card instead of a new-species one. Off in Safari Mode. Saved.
    public class Discoveries : MonoBehaviour
    {
        public static Discoveries Instance { get; private set; }

        public const int Nearby = 3; // tiles: "your groups nearby"
        private const string FirstWildKey = "wild:first";
        private const float BaselineSeconds = 2f; // seen this soon after the game begins: known already

        public enum Kind { Terrain, Plant, Animal, Rival }

        public class Discovery
        {
            public Kind kind;
            public string key, title, text, reward;
            public string species; // an animal's species id
            public Texture picture;
            public HexCell cell;
            public MapLayer layer; // the layer it is in (the view switches there to show it)
            public ColonyGroup by;  // the group whose move found it
        }

        public event Action<Discovery> Found;

        private readonly HashSet<string> known = new();
        private System.Random rng = new();
        private bool baselineDue = true;
        private float baselineUntil = -1f;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<Discoveries>() != null) return;
            new GameObject("Discoveries").AddComponent<Discoveries>();
        }

        private void Awake() => Instance = this;

        private void Start()
        {
            ColonyGroup.Travelled += OnTravelled;
            if (HexGrid.Instance != null) HexGrid.Instance.Generated += OnNewMap;
        }

        private void OnDestroy()
        {
            ColonyGroup.Travelled -= OnTravelled;
            if (HexGrid.Instance != null) HexGrid.Instance.Generated -= OnNewMap;
            if (Instance == this) Instance = null;
        }

        private int lastSeed;
        private void OnNewMap()
        {
            if (HexGrid.Instance.WorldSeed == lastSeed) return;
            lastSeed = HexGrid.Instance.WorldSeed;
            known.Clear();
            baselineDue = true;
            baselineUntil = -1f;
        }

        // The opening: what is in sight (in either layer) once your founders are there, and for a
        // moment after while the rest appears, is known already, with no cards
        private void LateUpdate()
        {
            if (baselineDue || Time.unscaledTime < baselineUntil) Baseline();
        }

        private void Baseline()
        {
            var grid = HexGrid.Instance;
            var colonies = SpeciesColonies.Instance;
            var human = Human;
            if (grid == null || !grid.IsGenerated || colonies == null || human == null || !FogOfWar.Active) return;
            if (!colonies.Groups.Any(g => g != null && g.Owner == human)) return; // before the game has begun
            if (baselineDue) { baselineDue = false; baselineUntil = Time.unscaledTime + BaselineSeconds; }
            for (int r = 0; r < grid.Height; r++)
            for (int q = 0; q < grid.Width; q++)
            {
                var cell = grid.GetCell(q, r);
                if (cell?.Terrain == null) continue;
                // each layer's sight shows that layer's things (as Scan): the surface's from the
                // surface and the sky, the seabed's and underground's from below, open water from both
                bool top = FogOfWar.IsVisible(cell, MapLayer.Surface), below = FogOfWar.IsVisible(cell, MapLayer.Under);
                if (!top && !below) continue;
                if (top || cell.IsWater) known.Add("terrain:" + Shown(cell));
                if (top) known.Add("feature:" + cell.Feature);
                if (below) known.Add("under:" + cell.UnderFeature);
                if (below && grid.ShowsStromatoliteFloor(cell)) known.Add("floor:stromatolites");
                foreach (var p in (top ? cell.Plants : Enumerable.Empty<PlantDefinition>()).Concat(below ? cell.UnderPlants : Enumerable.Empty<PlantDefinition>()))
                    if (p != null) { known.Add("plant:" + p.id); known.Add("plants:" + p.group); }
                foreach (var g in colonies.GroupsAt(cell))
                    if (g?.Definition != null && g.Owner != human && FogOfWar.InSight(g)) { known.Add("species:" + g.Definition.id); known.Add("group:" + g.Definition.group); }
            }
        }

        // Only a move of one of your groups discovers anything, and only in the tiles the move brought
        // into its sight (not at the start of a turn, nor what others see)
        private void OnTravelled(ColonyGroup g, HexCell from)
        {
            var human = Human;
            var grid = HexGrid.Instance;
            if (g == null || g.Owner != human || human == null || g.Cell == null || from == null || grid == null || SpeciesColonies.SafariMode) return;
            if (baselineDue || Time.unscaledTime < baselineUntil) return; // still the opening
            if (TurnManager.Restoring) return; // a save being put back: nothing is found by it
            // the sight's radius as FogOfWar.Refresh draws it (Vision - 1), so only the new ring counts and
            // nothing is found beyond what the fog shows; the fog brought up to date first, and only tiles
            // it shows count (not those under ink)
            int bonus = Abilities.VisionBonus(g) + TraitBonuses.Effects(g).vision; // as FogOfWar.Vision(g)
            var before = new HashSet<HexCell>(grid.GetCellsInRange(from, FogOfWar.Vision(g.Definition, from, !g.CanMove) + bonus - 1));
            FogOfWar.Instance?.Refresh(grid);
            var fresh = grid.GetCellsInRange(g.Cell, FogOfWar.Vision(g) - 1)
                .Where(c => c != null && !before.Contains(c) && FogOfWar.IsVisible(c, g.Layer)).ToList(); // in its own layer's sight
            if (fresh.Count > 0) Scan(g, fresh);
        }

        public List<string> Capture() => known.ToList();

        public void Restore(List<string> saved)
        {
            known.Clear();
            if (saved != null) known.UnionWith(saved);
            baselineDue = saved == null || saved.Count == 0; // an older save: what is in sight now counts as known
            baselineUntil = -1f;
            lastSeed = HexGrid.Instance != null ? HexGrid.Instance.WorldSeed : 0;
        }

        // ---------- Looking ----------

        private static bool OnScreen(HexCell cell)
        {
            var v = Camera.main.WorldToViewportPoint(cell.transform.position);
            return v.z > 0f && v.x > 0.05f && v.x < 0.95f && v.y > 0.05f && v.y < 0.95f;
        }

        // The ground as it is drawn: a mountain under ice (an IceSheet tile at mountain height) shows
        // as a snow-capped mountain, so it is found as a mountain, not as an ice sheet
        private static TerrainKind Shown(HexCell cell) =>
            cell.Terrain.kind == TerrainKind.IceSheet && cell.IsMountain ? TerrainKind.Mountain : cell.Terrain.kind;

        private static Player Human => PlayerManager.Instance != null ? PlayerManager.Instance.Human : null;

        // What `mover` sees in `cells` that is new to you. What it can see depends on where it lives:
        // the surface's ground, landforms, plants and animals only from the surface or the sky, the
        // seabed's and underground's only from there (from the seabed you can't see a mesa on the
        // shore); open water from both. Below sea level the seabed and the ground under land are
        // apart: a water animal there sees only the tiles under water, a land animal underground
        // only the tiles under land. If something is found in another layer than the one on view,
        // the view switches to it and the camera goes there.
        private void Scan(ColonyGroup mover, List<HexCell> cells)
        {
            var grid = HexGrid.Instance;
            var colonies = SpeciesColonies.Instance;
            var human = Human;
            if (grid == null || !grid.IsGenerated || colonies == null || human == null) return;
            var moverLayer = mover.Layer;
            // Before the surface can be shown (UnderView.SurfaceOpen, the Silurian) only the layer under
            // sea level is drawn, so only what it shows can be found: the seabed and what lives in the
            // water, not the land above it (a polar ice cap, a plain) that no view of yours shows yet
            bool surfaceShown = UnderView.SurfaceOpen;
            bool seesSurface = surfaceShown && moverLayer != MapLayer.Under;
            bool seesUnder   = !surfaceShown || moverLayer == MapLayer.Under;
            bool fromWater   = mover.Cell != null && mover.Cell.IsWater;

            var found = new List<Discovery>();
            // notable: a card and a reward; otherwise it just becomes known
            void See(Kind kind, string key, HexCell cell, MapLayer layer, Func<Discovery> make, bool notable = true)
            {
                if (!known.Add(key) || !notable) return;
                var d = make();
                if (d == null) return;
                d.kind = kind; d.key = key; d.cell = cell; d.layer = layer; d.by = mover;
                found.Add(d);
            }

            foreach (var cell in cells)
            {
                if (cell?.Terrain == null) continue;
                if (seesUnder && cell.IsWater != fromWater) continue; // the seabed and the underground don't see each other
                var kind = Shown(cell);
                bool surface = seesSurface || cell.IsWater; // open water is seen from below as well
                var terrainLayer = seesSurface ? MapLayer.Surface : MapLayer.Under;
                if (surface && Grounds.Terrains.ContainsKey(kind)) See(Kind.Terrain, "terrain:" + kind, cell, terrainLayer, () => Grounds.Card(kind));
                if (seesSurface && Grounds.Features.ContainsKey(cell.Feature)) See(Kind.Terrain, "feature:" + cell.Feature, cell, MapLayer.Surface, () => Grounds.Card(cell.Feature));
                if (seesUnder && Grounds.UnderFeatures.ContainsKey(cell.UnderFeature)) See(Kind.Terrain, "under:" + cell.UnderFeature, cell, MapLayer.Under, () => Grounds.Card(cell.UnderFeature));
                if (seesUnder && grid.ShowsStromatoliteFloor(cell)) See(Kind.Terrain, "floor:stromatolites", cell, MapLayer.Under, Grounds.StromatoliteCard);
                if (seesSurface)
                    foreach (var p in cell.Plants)
                        if (p != null && !UnderView.IsFloor(p)) SeePlant(p, cell, MapLayer.Surface);
                if (seesUnder)
                    foreach (var p in cell.UnderPlants)
                        if (p != null && !UnderView.IsFloor(p)) SeePlant(p, cell, MapLayer.Under);
                // a rival's habitat center (in the layer it lies in: under water, the one under sea level)
                var territory = Territory.TerritoryManager.Instance;
                if (territory != null)
                    foreach (var c in territory.Centers)
                        if (c?.Cell == cell && c.Owner != null && c.Owner != human)
                        {
                            var center = c;
                            var layer = cell.IsWater && !UnderView.SurfaceOpen ? MapLayer.Under : MapLayer.Surface;
                            if (layer == MapLayer.Under ? seesUnder || cell.IsWater : seesSurface)
                                See(Kind.Rival, "center:" + cell.Coordinates, cell, layer, () => CenterCard(center));
                        }
                foreach (var g in colonies.GroupsAt(cell))
                {
                    if (g?.Definition == null || g.Owner == human) continue;
                    if (!FogOfWar.Reveals(g)) continue; // hidden from you (camouflaged, cloaked): not drawn, so not found either
                    var layer = surfaceShown ? Niches.LayerOf(g.Niche) : MapLayer.Under;
                    if (surfaceShown ? (layer == MapLayer.Under ? !seesUnder : !seesSurface) : !UnderView.InLayer(g, MapLayer.Under)) continue; // in a layer it can't see, or not drawn
                    var def = g.Definition;
                    string key = "species:" + def.id;
                    if (g.Owner != null) See(Kind.Rival, "rival:" + g.Owner.Index, cell, layer, () => RivalCard(g.Owner, def)); // the first animal of a rival met
                    if (g.Owner == null && !known.Contains(FirstWildKey))
                    {
                        // the first wild group ever met: a card for the meeting itself, whatever the species
                        known.Add(key);
                        known.Add("group:" + def.group);
                        See(Kind.Animal, FirstWildKey, cell, layer, () => FirstWildCard(def));
                        continue;
                    }
                    if (Owns(human, def.id)) { known.Add(key); continue; } // a species of yours is no discovery
                    bool notable = !known.Contains(key) && NotableAnimal(def);
                    See(Kind.Animal, key, cell, layer, () => AnimalCard(def), notable);
                    known.Add("group:" + def.group);
                }
            }

            void SeePlant(PlantDefinition p, HexCell cell, MapLayer layer)
            {
                string key = "plant:" + p.id;
                bool notable = !known.Contains(key) && NotablePlant(p);
                See(Kind.Plant, key, cell, layer, () => PlantCard(p), notable);
                known.Add("plants:" + p.group);
            }
            if (found.Count == 0) return;

            // something in another layer: show that layer, and go to it
            var elsewhere = found.FirstOrDefault(d => d.layer != UnderView.Layer);
            if (elsewhere != null)
            {
                UnderView.Set(elsewhere.layer);
                CameraController.Main?.GlideTo(elsewhere.cell.transform.position, 0.6f);
            }
            // something found off the screen: the camera goes to it, so what is found is seen
            else if (Camera.main != null && found.All(d => !OnScreen(d.cell)))
                CameraController.Main?.GlideTo(found[0].cell.transform.position, 0.6f);
            foreach (var d in found)
            {
                d.reward = Reward(d);
                Found?.Invoke(d);
            }
        }

        // ---------- What is notable ----------

        // An animal worth a card: the first of its group met (the first trilobite, the first
        // sauropod…), or one of the giants of its period (Giants)
        private bool NotableAnimal(SpeciesDefinition def) =>
            !known.Contains("group:" + def.group) || (Giants?.Contains(def.id) ?? false);

        // A plant worth a card: the first of its group (the first conifer, the first flowering
        // plant…), or one of the rare colourful trees (plants.json "rarity")
        private bool NotablePlant(PlantDefinition p) =>
            !known.Contains("plants:" + p.group) || p.rarity > 0f;

        // The GiantsPerPeriod biggest animals to appear in each period
        private const int GiantsPerPeriod = 4;
        private static HashSet<string> giants;
        private static HashSet<string> Giants => giants ??= GameDataLoader.Species == null ? null : new HashSet<string>(
            GameDataLoader.Species
                .GroupBy(s => s.firstAge)
                .SelectMany(g => g.OrderByDescending(s => s.sizeCm).Take(GiantsPerPeriod))
                .Select(s => s.id));

        // A species the player has (or had: its trees exist) is no discovery
        private static bool Owns(Player human, string speciesId)
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies != null && colonies.Groups.Any(g => g != null && g.Owner == human && g.Definition?.id == speciesId)) return true;
            return EvolutionManager.Instance != null && EvolutionManager.Instance.HumanOwns(speciesId);
        }

        private static Discovery FirstWildCard(SpeciesDefinition def) => new()
        {
            species = def.id,
            title   = Loc.T("First encounter with the wild"),
            text    = Loc.F("Your animals meet a wild group for the first time: {0} ({1}). Others share this world with you.", Loc.T(def.commonName), def.scientificName),
            picture = UI.SpeciesPortraits.Painting(def),
        };

        private static Discovery RivalCard(Player rival, SpeciesDefinition def) => new()
        {
            species = def.id,
            title   = Loc.F("First encounter with {0}", rival.Name),
            text    = Loc.F("Your animals meet {0}'s for the first time: {1} ({2}). A rival for the same land and food.", rival.Name, Loc.T(def.commonName), def.scientificName),
            picture = UI.SpeciesPortraits.Painting(def),
        };

        private static Discovery CenterCard(Territory.HabitatCenter c) => new()
        {
            title = Loc.F("{0}'s habitat center", Loc.T(c.Owner.Name)),
            text  = Loc.F("You have found {0}, a habitat center of {1}. It earns them EP every turn; an animal of yours walking onto it takes it over.", c.Name, Loc.T(c.Owner.Name)),
        };

        private static Discovery PlantCard(PlantDefinition p) => new()
        {
            title = Loc.T(p.commonName),
            text  = (string.IsNullOrEmpty(p.scientificName) ? "" : p.scientificName + "\n") + Loc.T(p.description ?? ""),
        };

        private static Discovery AnimalCard(SpeciesDefinition def) => new()
        {
            species = def.id,
            title   = Loc.T(def.commonName),
            text    = $"{def.scientificName}\n{Loc.T(def.description ?? "")}",
            picture = UI.SpeciesPortraits.Painting(def),
        };

        // ---------- Rewards ----------

        private enum Gift { Points, Item, Heal, Join, Feast, SecondWind, Fertile, Mimic, Tracks }

        // linnaean_catalogue doubles what a new animal species brings, huttons_unconformity what new
        // ground does (a terrain, a landform): two gifts instead of one
        private static bool Twice(Discovery d) =>
            d.kind == Kind.Animal ? World.RealmAbilities.Has(Human, World.RealmAbilities.SpeciesFinds)
            : d.kind == Kind.Terrain && World.RealmAbilities.Has(Human, World.RealmAbilities.GroundFinds);

        // The finder's items (signature effects, TraitEffects): speciesFinds one more gift for a new
        // species (an animal or a plant), groundFinds for new ground
        private static bool ItemExtra(Discovery d)
        {
            if (d.by == null) return false;
            var e = TraitBonuses.Effects(d.by);
            return d.kind is Kind.Animal or Kind.Plant ? e.speciesFinds : d.kind == Kind.Terrain && e.groundFinds;
        }

        // A gift as for meeting a new rival, near `cell` (World/RealmAbilities: messinian_crisis); its text
        public string RivalGift(HexCell cell) =>
            cell == null || Human == null ? null : Reward(new Discovery { kind = Kind.Rival, cell = cell, layer = UnderView.Layer });
        public const int RivalPoints = 8; // the EP gift for a new animal or rival (Ediacaran EP)

        private string Reward(Discovery d)
        {
            var weights = d.kind switch
            {
                // a group joining you is rare (one find in a dozen or so): the animal is more often
                // learnt from or tracked
                Kind.Animal => new[] { (Gift.Points, 3), (Gift.Mimic, 2), (Gift.Tracks, 2), (Gift.Item, 2), (Gift.Feast, 1), (Gift.SecondWind, 1), (Gift.Join, 1) },

                Kind.Plant  => new[] { (Gift.Points, 2), (Gift.Feast, 3), (Gift.Heal, 2), (Gift.Item, 1) },
                Kind.Rival  => new[] { (Gift.Points, 3), (Gift.Item, 2), (Gift.SecondWind, 1) },
                _           => new[] { (Gift.Points, 3), (Gift.Item, 2), (Gift.Heal, 2), (Gift.SecondWind, 1), (Gift.Fertile, 1) },
            };
            var bag = weights.ToList();
            var got = new List<string>();
            int wanted = 1 + (Twice(d) ? 1 : 0) + (ItemExtra(d) ? 1 : 0); // each extra: one more, different gift
            while (bag.Count > 0 && got.Count < wanted)
            {
                int total = bag.Sum(w => w.Item2), pick = rng.Next(total), i = 0;
                while (pick >= bag[i].Item2) { pick -= bag[i].Item2; i++; }
                var gift = bag[i].Item1;
                bag.RemoveAt(i);
                var text = Give(gift, d);
                if (text != null) got.Add(text);
            }
            while (got.Count < wanted) got.Add(Give(Gift.Points, d));
            return string.Join(" · ", got);
        }

        // The reward's text, or null if it can't be given here
        private string Give(Gift gift, Discovery d)
        {
            var human = Human;
            var evolution = EvolutionManager.Instance;
            var progression = ProgressionManager.Instance;
            var colonies = SpeciesColonies.Instance;
            var mine = colonies.Groups.Where(g => g != null && g.Owner == human && g.Cell != null).ToList();
            var nearest = mine.OrderBy(g => g.Cell.Coordinates.DistanceTo(d.cell.Coordinates)).FirstOrDefault();
            var near = mine.Where(g => g.Cell.Coordinates.DistanceTo(d.cell.Coordinates) <= Nearby).ToList();
            switch (gift)
            {
                case Gift.Points:
                {
                    int ep = EpCosts.Of(d.kind is Kind.Animal or Kind.Rival ? RivalPoints : 6);
                    progression?.AddPoints(ep);
                    return Loc.F("+{0} EP", ep);
                }
                case Gift.Item:
                {
                    if (nearest == null || evolution == null || progression == null) return null;
                    var def = nearest.Definition;
                    var traits = evolution.TraitsOf(def.id);
                    var options = Available(progression.Morphology, def, traits.functions, true)
                        .Select(n => (n, true)).Concat(Available(progression.Ethology, def, traits.behaviors, false).Select(n => (n, false)))
                        .Where(o => !traits.Off(o.Item2).Contains(o.n.id)).ToList(); // not one the player has switched off
                    if (options.Count == 0) return null;
                    var (node, isFunction) = options[rng.Next(options.Count)];
                    (isFunction ? traits.functions : traits.behaviors).Add(node.id);
                    progression.AddPoints(0); // the trees and panels refresh
                    return Loc.F("Your {0} gains {1} for free", Loc.T(def.commonName), Loc.T(node.displayName));
                }
                case Gift.Heal:
                {
                    var hurt = near.Where(g => g.Hp < g.MaxHp).ToList();
                    if (hurt.Count == 0) return null;
                    foreach (var g in hurt) g.Hp = g.MaxHp;
                    return Loc.F(hurt.Count == 1 ? "{0} group of yours nearby is healed" : "{0} groups of yours nearby are healed", hurt.Count);
                }
                case Gift.Join:
                {
                    var def = (d.species == null ? null : GameDataLoader.GetSpecies(d.species));
                    if (def == null || nearest == null || evolution == null) return null;
                    if (Owns(human, def.id)) return null; // the first wild group met may be of a species you have already
                    if (!evolution.HasRoomFor(human.Index, def.id)) return null; // at MaxSpecies already
                    var group = SpawnNear(nearest, def, human);
                    return group == null ? null : Loc.F("A group of {0} joins you", Loc.T(def.commonName));
                }
                case Gift.Mimic:
                {
                    // an item the discovered species has (as the wild have it) that the nearest of
                    // yours can acquire now: learnt by watching it
                    var model = d.species == null ? null : GameDataLoader.GetSpecies(d.species);
                    if (model == null || nearest == null || evolution == null || progression == null) return null;
                    var def = nearest.Definition;
                    if (def.id == model.id) return null;
                    var traits = evolution.TraitsOf(def.id);
                    var theirs = evolution.TraitsOf(EvolutionManager.WildPlayer, model.id);
                    var options = Available(progression.Morphology, def, traits.functions, true).Where(n => theirs.functions.Contains(n.id)).Select(n => (n, true))
                        .Concat(Available(progression.Ethology, def, traits.behaviors, false).Where(n => theirs.behaviors.Contains(n.id)).Select(n => (n, false)))
                        .Where(o => !traits.Off(o.Item2).Contains(o.n.id)).ToList();
                    if (options.Count == 0) return null;
                    var (node, isFunction) = options[rng.Next(options.Count)];
                    (isFunction ? traits.functions : traits.behaviors).Add(node.id);
                    progression.AddPoints(0); // the trees and panels refresh
                    return Loc.F("Your {0} learns from the {1}: it gains {2}", Loc.T(def.commonName), Loc.T(model.commonName), Loc.T(node.displayName));
                }
                case Gift.Tracks:
                {
                    // the ground round every other group of the species, wherever it is, explored
                    var model = d.species == null ? null : GameDataLoader.GetSpecies(d.species);
                    if (model == null) return null;
                    var others = colonies.Groups.Where(g => g != null && g.Cell != null && g.Definition == model && g.Cell != d.cell).ToList();
                    int places = 0;
                    foreach (var g in others)
                        if (FogOfWar.Reveal(HexGrid.Instance.GetCellsInRange(g.Cell, 1), g.Layer)) places++;
                    return places == 0 ? null : Loc.F(places == 1 ? "On the {0}'s tracks: {1} more place where it lives is on your map" : "On the {0}'s tracks: {1} more places where it lives are on your map",
                                                       Loc.T(model.commonName), places);
                }
                case Gift.Feast:
                {
                    if (nearest == null) return null;
                    if (d.kind == Kind.Animal)
                    {
                        var prey = (d.species == null ? null : GameDataLoader.GetSpecies(d.species));
                        if (prey == null || !FoodWeb.IsPrey(nearest.Definition, prey)) return null;
                    }
                    else if (FoodWeb.SourceOf(nearest.Definition) == FoodWeb.FoodSource.Prey) return null; // a plant feeds plant-eaters only
                    var young = SpawnNear(nearest, nearest.Definition, human);
                    return young == null ? null : Loc.F("A feast: your {0} raises young for free", Loc.T(nearest.Definition.commonName));
                }
                case Gift.SecondWind:
                {
                    if (mine.Count == 0) return null;
                    foreach (var g in mine) g.GrantActions(1);
                    return Loc.T("A second wind: every group of yours gets an extra action this turn");
                }
                case Gift.Fertile:
                {
                    var copies = evolution == null ? new List<OwnedCopy>() : near.Select(evolution.CopyOf).Where(c => c != null && evolution.TurnsUntilReproduce(c) > 0).ToList();
                    if (copies.Count == 0) return null;
                    foreach (var c in copies) c.lastBred = -999;
                    return Loc.T("Fertile ground: your groups nearby can reproduce again at once");
                }
            }
            return null;
        }

        // Items the species can acquire now: not had yet, its prerequisites had (items belong to no period)
        public static IEnumerable<TreeNodeDefinition> Available(ProgressionTree tree, SpeciesDefinition def, HashSet<string> owned, bool isFunction) =>
            tree.Nodes.Where(n => n.cost > 0 && !owned.Contains(n.id)
                && (n.prerequisites ?? new List<string>()).All(p => owned.Contains(p) || !EvolutionData.Blocks(def, tree.Get(p), isFunction))
                && EvolutionData.CanAcquire(def, n, isFunction));

        // A new group of `def` for the player on a free tile next to `by` (or under it) that suits it
        private static ColonyGroup SpawnNear(ColonyGroup by, SpeciesDefinition def, Player owner)
        {
            var colonies = SpeciesColonies.Instance;
            var grid = HexGrid.Instance;
            var cells = new List<HexCell> { by.Cell };
            cells.AddRange(grid.GetNeighbors(by.Cell));
            var cell = cells.FirstOrDefault(c => c != null && ColonyGroup.CanPlace(def, c) // where it can move
                && colonies.GroupAt(c, Niches.Of(def, c)) == null && !colonies.HeldByOther(c, owner, def) && FoodWeb.HasFood(def, c, colonies, null));
            if (cell == null) return null;
            var group = colonies.SpawnColony(def, cell, owner, Environment.TickCount);
            if (group == null) return null;
            group.BornTurn = TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;
            EvolutionManager.Instance?.RegisterFounder(owner, group);
            Territory.TerritoryManager.Instance?.Refresh();
            return group;
        }
    }
}
