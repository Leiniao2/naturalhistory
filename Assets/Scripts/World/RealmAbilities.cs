using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Climate;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Progression;
using NaturalHistory.Territory;
using UnityEngine;

namespace NaturalHistory.World
{
    // What a player's realm abilities (factions.json "abilities", FactionDefinition.abilities) do.
    // They hang on place (the climate biome HexCell.Biome, the tile's temperature, salt or fresh
    // water, the layer under sea level, rivers, the coast, territory), on events and on the
    // player's state, never on a species or a period, and only the player's own groups get them:
    //  - where a group stands (For): less damage taken, more healing at rest, less hunger, more
    //    vision, sooner or free births, cheaper evolving, harder blows... as TraitEffects, added to its species'
    //    items in TraitBonuses.Effects(ColonyGroup) and held to the same caps, so they reach
    //    Combat, ColonyGroup.Stats, FogOfWar and EvolutionManager the way the items do. Harder blows
    //    (TraitEffects.attackBoost) count in Combat.Damage, with the blow on a hurt foe (AttackBoost).
    //  - EP, for the human (ProgressionManager) and the AI players (AiPlayers) alike: each turn
    //    (Income), meeting a rival (ContactShare; burgess_shale again in every period; AI players,
    //    who have no such milestones, get just the extra), a new period.
    //    Flat amounts are Ediacaran EP, grown with the periods like every reward (EpCosts).
    //  - rules of their own: Halts (wallace_line: MoveRange, ColonyGroup.MoveAlong), AcrossWater
    //    (rafting: EvolutionManager.ReproduceCells), vast_heartland (TerritoryManager), relict_ark
    //    (species of earlier periods: no upkeep, free evolving, no Reappear: Relict), species of the
    //    period just ended given at the start of a new one (extinction_survivors: SurvivorsArrive),
    //    long_isolation (an item switched off made good: SwitchedOff, EvolutionManager.SetOff),
    //    closing_jaws (harm at the start of a turn: OnTurnBegin),
    //    holarctic (young born at any habitat center: EvolutionManager.ReproduceCells, AtCenters),
    //    bone_wars (another player's group wiped out may join you instead: WinsOver, Combat),
    //    canadian_shield, red_beds_of_perm, amazon_rivers, siberian_traps, mistaken_point,
    //    temperate_woodland (no upkeep on and next to its habitat centers, in polar seas, on dry land,
    //    on rivers, by volcanoes and vents, on the deep seabed, in forests: UpkeepFree, Progression.Upkeep),
    //    amazon_rivers' actions on a turn begun on a river (StartMoves, ColonyGroup.BeginTurn),
    //    rhynie_chert (a species' further evolutions in a turn free: FreeRadiation, EvolutionManager),
    //    opportunist (moving on after an attack: MovesAfterAttack, ColonyGroup.SpendAttack; ink_and_lightning
    //    keeps the move after a free special action the same way, AnimalActions.Use).
    public static class RealmAbilities
    {
        public const string WallaceLine = "wallace_line", Rafting = "rafting", VastHeartland = "vast_heartland", Holarctic = "holarctic",
                            MountainCenters = "himalaya", TaconicArc = "taconic_arc", ClosingGulf = "closing_gulf", RingOfFire = "ring_of_fire"; // habitat centers on mountains (TerritoryManager.FoundBlocker)
        // Rules of a single realm's own (they change how the game works, not a number)
        public const string AheadOfTime = "chengjiang", KeepBuilders = "living_atolls", RandomTraits = "endless_forms",
                            Tame = "fertile_crescent", OthersReappear = "uralian_seaway", FreeActions = "ink_and_lightning",
                            FedAround = "billabongs", FreePassage = "open_continent", SpeciesFinds = "linnaean_catalogue",
                            GroundFinds = "huttons_unconformity", CalvingSeason = "calving_season", NoDisasters = "kellwasser_survivors",
                            Exchange = "seaway_exchange", DoubleWorks = "great_carbonate_bank",
                            EasyWonders = "nama_reefs", RichWonders = "great_rift_valley", MoreSpecies = "garden_of_species", PeriodDash = "grande_coupure",
                            SightAhead = "world_ocean", CounterQuarter = "armoured_fishes", DisasterForms = "putorana_plateau",
                            FedAfar = "serengeti", HalfUpkeep = "polar_night",
                            WinOver = "bone_wars", CoreUpkeepFree = "canadian_shield", HitAndRun = "opportunist",
                            EarlyLand = "borrowdale_tracks", EarlySky = "kupferschiefer", AmberPast = "baltic_amber",
                            IceFortress = "ice_fortress", SouthernUpwelling = "southern_ocean_upwelling", RedBeds = "red_beds_of_perm", AmazonRivers = "amazon_rivers",
                            Radiation = "rhynie_chert", BurgessShale = "burgess_shale", RelictArk = "relict_ark", FragmentOfGondwana = "fragment_of_gondwana",
                            WegenersMap = "wegeners_map", IapetusSuture = "iapetus_suture", Messinian = "messinian_crisis",
                            Lazarus = "lazarus_taxa", Interchange = "great_interchange", Survivors = "extinction_survivors", LongIsolation = "long_isolation",
                            SiberianTraps = "siberian_traps", MistakenPoint = "mistaken_point", TemperateWoodland = "temperate_woodland", MammothSteppe = "mammoth_steppe", IslandRadiation = "island_radiation", OldRedSandstone = "old_red_sandstone";
        private static readonly HashSet<string> OneOfAKind = new() { AheadOfTime, KeepBuilders, RandomTraits, Tame, OthersReappear, FreeActions,
            FedAround, FreePassage, SpeciesFinds, GroundFinds, CalvingSeason, NoDisasters, Exchange, DoubleWorks,
            EasyWonders, MoreSpecies, PeriodDash, SightAhead, CounterQuarter, DisasterForms, FedAfar, HalfUpkeep,
            WinOver, CoreUpkeepFree, HitAndRun, RichWonders, EarlyLand, EarlySky, AmberPast, Radiation, RelictArk,
            Messinian, Lazarus, Interchange, Survivors, LongIsolation };
        public static bool Has(Player player, string id) => Share(player, id) > 0f;
        private const float AssemblyShare = 0.5f; // gondwana_assembly: each habitat center brings this much more
        private const int SmallIsland = 12;    // tiles of land, at most (island_radiation, taconic_arc)
        private const int RivalDistance = 5;   // fragment_of_gondwana: no rival's group this close
        private const int DriftIncome = 1, DriftReward = 40; // drifter: EP a turn, and at each new period (Ediacaran EP)
        public const string StoneForest = "stone_forest";

        // ---------- Who has what ----------

        // How strongly `player` has ability `id`: 1 if their realm has it, else 0
        public static float Share(Player player, string id)
        {
            var abilities = player?.Faction?.abilities;
            if (abilities == null) return 0f;
            foreach (var a in abilities) if (a.id == id) return 1f;
            return 0f;
        }

        private static IEnumerable<(string id, float share)> Of(Player player)
        {
            var abilities = player?.Faction?.abilities;
            if (abilities == null) yield break;
            foreach (var a in abilities) yield return (a.id, 1f);
        }

        private static string NameOf(Player player, string id) =>
            player?.Faction?.abilities?.FirstOrDefault(a => a.id == id)?.name ?? id;
        // ... in the player's language, for the UI
        public static string Name(Player player, string id) => Loc.T(NameOf(player, id));

        // ---------- Where a group stands ----------

        // What the owner's abilities, and the rewards of its biological wonders (WonderRewards), do
        // for `g` on its tile (null: nothing, or a wild group)
        public static TraitEffects For(ColonyGroup g)
        {
            var cell = g?.Cell;
            if (g?.Owner == null || cell == null || cell.Terrain == null) return null;
            Hook();
            var e = new TraitEffects();
            bool any = false;
            foreach (var (id, share) in Of(g.Owner)) any |= Apply(id, share, g, cell, e);
            any |= WonderRewards.Apply(g, e);
            return any ? e : null;
        }

        // Adds what ability `id` does for `g` on `cell` (at `s` of its strength) to `e`; false if nothing here
        private static bool Apply(string id, float s, ColonyGroup g, HexCell cell, TraitEffects e)
        {
            var biome = cell.Biome;
            bool land = !cell.IsWater;
            switch (id)
            {
                // Palearctic
                case "silk_road_corridor":   e.centerFreeMove = true; return true; // (MoveRange, TraitBonuses.FreeStep)
                // (mammoth_steppe: UpkeepFree, StartMoves)
                // (Nearctic: great_interchange, Income)
                // Oriental
                case "humid_recovery":       e.fieldHeal += 0.05f * s; return true;
                // (lazarus_taxa: FreeReappear)
                case "himalaya":             if (!land) return false; // land animals onto mountains (their slopes, in the surface layer), no hardship there (ColonyGroup.ClimbsMountain, TerrainStress)
                                             e.mountainClimb = true; return true;
                // Afrotropic (homeGuard: Combat checks the territory; friendGuard: a friend next to it)
                // Neotropic (amazon_rivers: UpkeepFree, StartMoves)
                // Australasia
                case "ediacara_hills":       if (!Salt(cell) || g.Layer == MapLayer.Sky) return false; // the sea, at the surface or on the seabed
                                             e.freeBreed = true; e.freeEvolve = true; return true;
                // Oceanian
                // (island_radiation: IslandEvolving, EvolutionManager)
                // Antarctic
                case IceFortress:            return ByTemperature(e, Temperature(cell) < 10f, Temperature(cell) > 20f, s); // stronger in the cold, weaker in the warm
                // (southern_ocean_upwelling: FreeShift, FedAtSea)
                // (Laurentia: canadian_shield, UpkeepFree)
                // Avalonia
                case MistakenPoint:          if (!OnDeepSeabed(g, cell)) return false; // (and no upkeep there: UpkeepFree)
                                             e.restoreAt.Add(nameof(UnderKind.DeepSeabed)); return true; // a turn's rest heals it to full (ColonyGroup.Stats)
                // Nearctic: bering_land_bridge, a turn begun on an ice sheet or tundra (ColonyGroup.BeginTurn)
                case "bering_land_bridge":   if (!Combat.OnSnow(cell) || g.Layer != MapLayer.Surface) return false;
                                             e.startMoves += 2; return true;
                // Siberia
                case SiberianTraps:          if (!HotAround(cell)) return false; // (and no upkeep there: UpkeepFree)
                                             e.attackBoost += 0.25f * s; e.guard += DefenseGuard(0.25f * s); return true;
                // Cathaysia
                // stone_forest: land animals (not fliers) go down into the caves under karst, and it is no
                // hardship for them there (Niches.In, TerrainStress); nowhere else
                case StoneForest:            if (!land || cell.Under != UnderKind.Cave || Niches.IsFlyer(g.Definition)) return false;
                                             e.underAccess = true; return true;
                // Gondwana
                case "continental_jigsaw":   e.friendGuard += 0.1f * s; return true;
                case WegenersMap:            if (!Coastal(cell)) return false; // Wegener read the drift from coastlines that fit
                                             e.vision += 1; return true;
                // Euramerica
                case OldRedSandstone:        if (!InLake(g, cell)) return false; // (and no upkeep there: UpkeepFree)
                                             e.attackBoost += 0.5f * s; return true;
                // (rhynie_chert: FreeRadiation)
                // Pangaea
                case "recovery_pioneers":    if (!Recovering) return false;
                                             e.freeBreed = true; e.freeEvolve = true; return true;
                // Laurasia (holarctic: AtCenters)
                case TemperateWoodland:      if (!InForest(g, cell)) return false; // (and no upkeep there: UpkeepFree)
                                             e.restoreAt.Add(cell.Feature.ToString()); return true; // a turn's rest heals it to full (ColonyGroup.Stats)
                // Tethys
                case "warm_seaway":          return ByTemperature(e, Temperature(cell) > 20f, Temperature(cell) < 10f, s); // stronger in the warm, weaker in the cold
                // (messinian_crisis: Destroyed)
                // Panthalassa (ink_and_lightning: splash doubled and the move kept, AnimalActions.Use)
                // (ring_of_fire: RingFireEvolving, RingFireUnlocked, EvolutionManager/TreeTasks)
                // Zealandia
                // (fragment_of_gondwana: FragmentEvolving, FragmentUnlocked, EvolutionManager/TreeTasks)
                // relict_ark: a species of an earlier period is stronger (and costs no upkeep: UpkeepFree)
                case RelictArk:              if (!Relict(g.Owner, g.Definition)) return false;
                                             e.attackBoost += 0.25f * s; e.guard += DefenseGuard(0.25f * s); return true;
                // (long_isolation: SwitchedOff)
                // Iapetus
                case "dobs_linn":            if (!Salt(cell)) return false; // reproducing costs no EP there (MaxBreedDiscount caps it at 1)
                                             e.breedDiscount += 1f * s; e.killHeal += 0.25f * s; return true;
                // (taconic_arc: a habitat center founded on a small island claims the whole of it,
                // TerritoryManager.Held; no upkeep there, UpkeepFree)
                case IapetusSuture:          if (!Salt(cell) || g.Layer == MapLayer.Sky) return false; // the sea, at the surface or on the seabed; a turn begun there (ColonyGroup.BeginTurn)
                                             e.startMoves += 1; return true;
                // Rheic
                case "reef_crevices":        if (Bioworks.Instance == null || Bioworks.Instance.At(cell) == null) return false; // any biowork, anyone's
                                             e.cloak = true; return true; // hidden (protective colouring)
                case CounterQuarter:         e.counterQuarter = true; return true; // (Combat.CounterTaken)
                // Ural
                // (uralian_seaway: OthersReappear, EvolutionManager.CanReappear)
                case "last_stitch":
                {
                    int borders = land ? TerritoryOf(g.Owner).borders : 0; // no cap
                    if (borders <= 0) return false;
                    e.guard += 0.05f * borders * s; return true;
                }
                case RedBeds:                if (!land || !Dry(cell)) return false; // (and no upkeep there: UpkeepFree)
                                             e.attackBoost += 0.25f * s; return true;
                // Mozambique Ocean (gondwana_assembly: Income)
                case "first_predators":      if (!cell.IsWater || cell.Under is not (UnderKind.Seabed or UnderKind.DeepSeabed)) return false;
                                             e.freeHunt = true; return true;
                // Mongol-Okhotsk (closing_jaws: OnTurnBegin)
                case ClosingGulf:            if (!Salt(cell) || !Neighbors(cell).Any(n => !n.IsWater)) return false; // (and no upkeep there: UpkeepFree)
                                             e.attackBoost += 0.25f * s; return true;
                case "yanliao_forests":      if (!cell.IsForest) return false;
                                             e.vision += 1; e.startMoves += 2; return true;
                default: return false;
            }
        }

        // The attacker's harder blows on `to`: its abilities where it stands (no cap)
        public static float AttackBoost(ColonyGroup from, ColonyGroup to)
        {
            if (from?.Owner == null) return 0f;
            return TraitBonuses.Effects(from).attackBoost;
        }

        // bone_wars: another player's group that `winner` has just wiped out joins winner's side
        // instead, one time in ten, if winner's player has room for its species
        public const float WinOverChance = 0.1f;
        public static bool WinsOver(ColonyGroup winner, ColonyGroup loser)
        {
            if (winner?.Owner == null || loser?.Owner == null || loser.Owner.Index == winner.Owner.Index) return false;
            float s = Share(winner.Owner, WinOver);
            if (s <= 0f || Random.value >= WinOverChance * s) return false;
            var evolution = EvolutionManager.Instance;
            return evolution == null || evolution.HasRoomFor(winner.Owner, loser);
        }

        // No EP upkeep for its groups on `cell` (where it stands, or a tile it might move to):
        // canadian_shield on its habitat centers and the tiles next to them, red_beds_of_perm on dry land, amazon_rivers on rivers and
        // mammoth_steppe on tundra (on the ground), old_red_sandstone in lakes and on lakebeds,
        // siberian_traps on and next to volcanoes, geothermal fields and vents, mistaken_point on the
        // deep seabed, temperate_woodland in forests (on the ground), closing_gulf in its enclosed sea,
        // taconic_arc on a small island
        public static bool UpkeepFree(ColonyGroup g, HexCell cell = null)
        {
            var c = cell ?? g?.Cell;
            if (g?.Owner == null || c == null || c.Terrain == null) return false;
            if (Relict(g.Owner, g.Definition)) return true; // relict_ark: a species of an earlier period, anywhere
            return (Has(g.Owner, CoreUpkeepFree) && OnOwnCore(g.Owner, c))
                || (Has(g.Owner, RedBeds) && !c.IsWater && Dry(c)) || (Has(g.Owner, AmazonRivers) && OnRiver(g, c))
                || (Has(g.Owner, MammothSteppe) && OnTundra(g, c)) || (Has(g.Owner, OldRedSandstone) && InLake(g, c))
                || (Has(g.Owner, SiberianTraps) && HotAround(c)) || (Has(g.Owner, MistakenPoint) && OnDeepSeabed(g, c))
                || (Has(g.Owner, TemperateWoodland) && InForest(g, c))
                || (Has(g.Owner, ClosingGulf) && Salt(c) && Neighbors(c).Any(n => !n.IsWater))
                || (Has(g.Owner, TaconicArc) && OnSmallIsland(c));
        }

        // amazon_rivers, mammoth_steppe: more actions on a turn its group begins on a river, on tundra (ColonyGroup.BeginTurn)
        public const int RiverMoves = 2, TundraMoves = 2;
        public static int StartMoves(ColonyGroup g)
        {
            if (g?.Owner == null || g.Cell == null) return 0;
            if (Has(g.Owner, AmazonRivers) && OnRiver(g, g.Cell)) return RiverMoves;
            if (Has(g.Owner, MammothSteppe) && OnTundra(g, g.Cell)) return TundraMoves;
            return 0;
        }
        // on the ground by a river, not over it in the sky or under it in the ground
        private static bool OnRiver(ColonyGroup g, HexCell c) => g.Layer == MapLayer.Surface && c.HasRiver;
        // in fresh water or on a lakebed, not in the sky over it
        private static bool InLake(ColonyGroup g, HexCell c) =>
            g.Layer != MapLayer.Sky && c.Terrain != null && (c.Terrain.kind == TerrainKind.FreshWater || c.Under == UnderKind.Lakebed);
        // on the ground of tundra, not in the sky over it or under it in the ground
        private static bool OnTundra(ColonyGroup g, HexCell c) => g.Layer == MapLayer.Surface && c.Terrain != null && c.Terrain.kind == TerrainKind.Tundra;
        // on the deep seabed itself, not in the water over it
        private static bool OnDeepSeabed(ColonyGroup g, HexCell c) => g.Layer == MapLayer.Under && c.IsWater && c.Under == UnderKind.DeepSeabed;
        // on the ground of a forest (broadleaf, conifer or jungle), not in the sky over it or under it in the ground
        private static bool InForest(ColonyGroup g, HexCell c) =>
            g.Layer == MapLayer.Surface && c.Feature is TerrainFeature.BroadleafForest or TerrainFeature.ConiferForest or TerrainFeature.Jungle;

        // warm_seaway, ice_fortress: attack and defense TemperatureShare stronger where the
        // tile's temperature suits the realm, as much weaker where it doesn't (nothing in between)
        private const float TemperatureShare = 0.5f;
        private static bool ByTemperature(TraitEffects e, bool suits, bool against, float s)
        {
            if (!suits && !against) return false;
            float more = (suits ? TemperatureShare : -TemperatureShare) * s;
            e.attackBoost += more; e.guard += DefenseGuard(more); return true;
        }

        // rhynie_chert: once a player's species has evolved this turn, its further evolutions that
        // turn cost no EP (EvolutionManager.EvolveCostFor). Kept with the milestones, so a save keeps it.
        public static bool FreeRadiation(int player, string from) =>
            ProgressionManager.Instance != null && ProgressionManager.Instance.Discovered.Contains(RadiationKey(player, from, CurrentTurn));
        public static void Evolved(Player player, string from)
        {
            if (player != null && Has(player, Radiation)) ProgressionManager.Instance?.FirstTime(RadiationKey(player.Index, from, CurrentTurn));
        }
        private static string RadiationKey(int player, string species, int turn) => $"#radiated:{player}:{turn}:{species}";

        // opportunist: an attack doesn't end the group's turn; it moves on with the actions it has left
        public static bool MovesAfterAttack(ColonyGroup g) => g?.Owner != null && Has(g.Owner, HitAndRun);

        // relict_ark: `owner`'s species that first appeared before the period the game is in cost no
        // EP upkeep (UpkeepFree) and fight 25% harder and stronger (Apply), but can't be brought back
        // with Reappear (EvolutionManager.CanReappear)
        public static bool Relict(Player owner, SpeciesDefinition def)
        {
            if (!Has(owner, RelictArk) || def == null || !System.Enum.TryParse(def.firstAge, true, out GeologicalAge first)) return false;
            var grid = HexGrid.Instance;
            var now = grid != null && grid.IsGenerated ? grid.DisplayedAge : AgeManager.Instance != null ? AgeManager.Instance.CurrentAge : first;
            return first < now;
        }
        public static bool Relict(int player, string species) =>
            Relict(PlayerManager.Instance?.Players.FirstOrDefault(p => p.Index == player), GameDataLoader.GetSpecies(species));

        // messinian_crisis: wrecking another player's biowork, or razing a biowork or habitat center
        // taken from another player, on `cell`, brings a random gift as meeting a new rival does
        // (Discoveries.RivalGift; a computer player, who has no such gifts, its EP: Bioworks, TerritoryManager.Raze)
        public static void Destroyed(Player by, HexCell cell)
        {
            if (by == null || !Has(by, Messinian)) return;
            if (!by.IsHuman) { Give(by, EpCosts.Of(Discoveries.RivalPoints), Messinian); return; }
            var gift = Discoveries.Instance != null ? Discoveries.Instance.RivalGift(cell) : null;
            if (!string.IsNullOrEmpty(gift)) ProgressionManager.Instance?.Notify(Loc.F("{0}: {1}", Loc.T(NameOf(by, Messinian)), gift));
        }

        // lazarus_taxa: once each period, bringing a species back with Reappear costs no EP
        // (EvolutionManager.ReappearCost, Reappear; kept with the milestones, so a save keeps it)
        public static bool FreeReappear(Player player) =>
            Has(player, Lazarus) && ProgressionManager.Instance != null && !ProgressionManager.Instance.Discovered.Contains(LazarusKey(player));
        public static void Reappeared(Player player)
        {
            if (FreeReappear(player)) ProgressionManager.Instance.FirstTime(LazarusKey(player));
        }
        private static string LazarusKey(Player player) => $"#lazarus:{player.Index}@{EpCosts.Period}";

        // extinction_survivors: on the first turn of each period after the one the game began in,
        // SurvivorPicks species that lived in the period just ended, at random, join the player for
        // nothing, each as one group on or near one of their habitat centers (EvolutionManager.BringBack:
        // as many as they have room and tiles for). Kept with the milestones, so it comes once a period.
        public const int SurvivorPicks = 3;
        private static void SurvivorsArrive(IEnumerable<Player> players, ProgressionManager progression)
        {
            var ages = AgeManager.Instance;
            var evolution = EvolutionManager.Instance;
            if (ages == null || evolution == null || ages.CurrentAge <= GameOptions.StartAge || GameDataLoader.Species == null) return;
            foreach (var p in players)
            {
                if (!Has(p, Survivors) || !progression.FirstTime($"#survivors:{p.Index}@{EpCosts.Period}")) continue;
                var owned = new HashSet<string>(evolution.CopiesOf(p).Select(c => c.species));
                var pool = GameDataLoader.Species.Where(d => d != null && d.playable && !owned.Contains(d.id) && OfLastPeriod(d) && SpeciesColonies.HasModel(d)).ToList();
                var rng = new System.Random((HexGrid.Instance != null ? HexGrid.Instance.WorldSeed : 0) ^ (p.Index * 7919) ^ (EpCosts.Period * 104729));
                var got = new List<string>();
                while (got.Count < SurvivorPicks && pool.Count > 0)
                {
                    int i = rng.Next(pool.Count);
                    var def = pool[i];
                    pool.RemoveAt(i);
                    if (evolution.BringBack(p, def)) got.Add(Loc.T(def.commonName));
                }
                if (got.Count > 0 && p.IsHuman)
                    progression.Notify(Loc.F("{0}: {1} join you", Loc.T(NameOf(p, Survivors)), string.Join(Loc.T(", "), got)));
            }
        }

        // Lived in the period before the current one
        private static bool OfLastPeriod(SpeciesDefinition def)
        {
            var ages = AgeManager.Instance;
            if (def == null || ages == null || !System.Enum.TryParse(def.firstAge, true, out GeologicalAge first)) return false;
            int last = System.Enum.TryParse(def.lastAge, true, out GeologicalAge l) ? (int)l : int.MaxValue;
            int before = (int)ages.CurrentAge - 1;
            return (int)first <= before && last >= before;
        }

        // long_isolation: a Function or Behavior the player switches off that the species had
        // (EvolutionManager.SetOff) is made good with one of the same kind it can have now, at
        // random, free; once for each item of each species, so switching it on and off again
        // brings nothing more (kept with the milestones, so a save keeps it)
        public static void SwitchedOff(Player player, string speciesId, string id, bool isFunction)
        {
            var progression = ProgressionManager.Instance;
            if (progression == null || !Has(player, LongIsolation)) return;
            string key = $"#isolation:{player.Index}:{speciesId}:{(isFunction ? "f" : "b")}:{id}";
            if (!progression.FirstTime(key)) return;
            GiveRandomItems(player, speciesId, isFunction ? 1 : 0, isFunction ? 0 : 1, 0, Loc.T(NameOf(player, LongIsolation)));
        }

        // ---------- Places ----------

        private static float Temperature(HexCell cell) => ClimateSystem.Instance != null ? ClimateSystem.Instance.Get(cell).TemperatureC : 14f;
        private static bool Salt(HexCell cell) => cell.Terrain != null && cell.Terrain.kind == TerrainKind.SaltWater;
        // land next to water, or water next to land
        private static bool Coastal(HexCell cell) => Neighbors(cell).Any(n => n.IsWater != cell.IsWater);
        private static bool ShallowSeabed(HexCell cell) => cell.IsWater && cell.Under == UnderKind.Seabed;
        // as HexGrid judges dry country
        private static bool Dry(HexCell cell) => cell.Moisture < 0.3f || cell.Biome is TerrainKind.Desert or TerrainKind.Savanna or TerrainKind.Steppe;
        // `more` defense as less damage taken: the same as defense × (1 + more)
        private static float DefenseGuard(float more) => 1f - 1f / (1f + more);
        // volcanoes and geothermal fields on land, seamounts, vents and geothermal fields under the sea
        private static bool Hot(HexCell cell) =>
            cell.Feature is TerrainFeature.Volcano or TerrainFeature.Geothermal || cell.UnderFeature is UnderFeature.Volcano or UnderFeature.Vents or UnderFeature.Geothermal;
        // ... or next to one (siberian_traps)
        private static bool HotAround(HexCell cell) => Hot(cell) || Neighbors(cell).Any(Hot);

        private static IEnumerable<HexCell> Neighbors(HexCell cell) =>
            HexGrid.Instance != null ? HexGrid.Instance.GetNeighbors(cell).Where(n => n != null && n.Terrain != null) : Enumerable.Empty<HexCell>();

        // On one of the 7 core tiles of the player's habitat centers
        private static bool OnOwnCore(Player player, HexCell cell)
        {
            var territory = TerritoryManager.Instance;
            return territory != null && territory.Centers.Any(c => c.Owner != null && c.Owner.Index == player.Index && c.Cell != null && territory.Distance(c.Cell, cell) <= 1);
        }

        // Another player's group within `tiles` of g
        private static bool RivalNear(ColonyGroup g, int tiles)
        {
            var colonies = SpeciesColonies.Instance;
            var territory = TerritoryManager.Instance;
            if (colonies == null || territory == null) return false;
            foreach (var other in colonies.Groups)
                if (other != null && other.Owner != null && other.Cell != null && other.Owner.Index != g.Owner.Index
                    && territory.Distance(other.Cell, g.Cell) <= tiles) return true;
            return false;
        }

        // The first 5 turns of a period after the one the game started in (recovery_pioneers)
        private static bool Recovering => NewPeriodTurn(5);

        // Within the first `turns` turns of a period after the one the game started in
        private static bool NewPeriodTurn(int turns)
        {
            var ages = AgeManager.Instance;
            return ages != null && ages.CurrentAge > GameOptions.StartAge && ages.TurnInAge <= turns;
        }

        // Tiles of the land mass `cell` is part of (island_radiation, taconic_arc), found once a map
        // and coastline: every cell of one mass shares the same list, so LandMassTiles(cell).Count is
        // LandMass(cell) and the list is every one of its tiles, for widening a center's core over it.
        private static readonly Dictionary<HexCell, List<HexCell>> landMass = new();
        private static void ForgetLand() => landMass.Clear();

        private static int LandMass(HexCell cell) => LandMassTiles(cell).Count;

        // All the tiles of the land mass `cell` is part of (empty, not null, if there is no grid)
        public static IReadOnlyList<HexCell> LandMassTiles(HexCell cell)
        {
            if (cell == null) return System.Array.Empty<HexCell>();
            if (landMass.TryGetValue(cell, out var known)) return known;
            var grid = HexGrid.Instance;
            if (grid == null) return System.Array.Empty<HexCell>();
            var mass = new List<HexCell> { cell };
            var seen = new HashSet<HexCell> { cell };
            for (int i = 0; i < mass.Count; i++)
                foreach (var n in grid.GetNeighbors(mass[i]))
                    if (n != null && n.Terrain != null && !n.IsWater && seen.Add(n)) mass.Add(n);
            foreach (var c in mass) landMass[c] = mass;
            return mass;
        }

        // Whether `cell` is part of an island at most SmallIsland tiles of land (island_radiation,
        // taconic_arc): not water, and not part of a bigger landmass
        public static bool OnSmallIsland(HexCell cell) => cell?.Terrain != null && !cell.IsWater && LandMass(cell) <= SmallIsland;

        // ---------- Moving and reproducing ----------

        // wallace_line: a group of another player's moving from `from` into the territory of a
        // player who has it stops there for the turn (wild groups don't); and anyone else's
        // animal entering a web (Bioworks.Snares)
        public static bool Halts(ColonyGroup g, HexCell from, HexCell to)
        {
            if (Bioworks.Snares(g, to)) return true; // a web (Bioworks) holds whoever blunders in, wild groups too
            var territory = TerritoryManager.Instance;
            if (g?.Owner == null || to == null || territory == null) return false;
            var holder = territory.OwnerOf(g, to); // in the layer it moves in
            if (holder == null || holder.Index == g.Owner.Index || Share(holder, WallaceLine) <= 0f) return false;
            var before = territory.OwnerOf(g, from);
            return before == null || before.Index != holder.Index;
        }

        // Whether walking `path` from its tile takes g into such a territory
        public static bool Halts(ColonyGroup g, IReadOnlyList<HexCell> path)
        {
            var prev = g?.Cell;
            foreach (var next in path)
            {
                if (Halts(g, prev, next)) return true;
                prev = next;
            }
            return false;
        }

        // rafting: the tiles two steps from `from` with water in between, for the young
        public static List<HexCell> AcrossWater(HexCell from)
        {
            var list = new List<HexCell>();
            var grid = HexGrid.Instance;
            if (grid == null || from == null) return list;
            var near = grid.GetNeighbors(from);
            foreach (var water in near)
            {
                if (water == null || !water.IsWater) continue;
                foreach (var c in grid.GetNeighbors(water))
                    if (c != null && c != from && !near.Contains(c) && !list.Contains(c)) list.Add(c);
            }
            return list;
        }

        private static int CurrentTurn => TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;

        // ---------- EP ----------

        // EP a turn: drifter (DriftIncome), terrane_assembly (1 for each of its groups and each other
        // player whose territory that group touches, no cap: Touching; both grown with the periods like the prices), gondwana_assembly (AssemblyShare more of what
        // each habitat center brings, TerritoryManager.Income) and great_interchange (1 for each other
        // player's group in its territory, grown with the periods)
        public static int Income(Player player)
        {
            if (player?.Faction?.abilities == null) return 0;
            Hook();
            float terrane = Share(player, "terrane_assembly"), gondwana = Share(player, "gondwana_assembly"), drift = Share(player, "drifter"),
                  interchange = Share(player, Interchange);
            if (terrane <= 0f && gondwana <= 0f && drift <= 0f && interchange <= 0f) return 0;
            int ep = 0;
            if (drift > 0f) ep += Mathf.RoundToInt(drift * DriftIncome * EpCosts.Factor);
            if (terrane > 0f) ep += Mathf.RoundToInt(terrane * Touching(player) * EpCosts.Factor);
            if (gondwana > 0f && TerritoryManager.Instance != null)
                ep += Mathf.RoundToInt(gondwana * AssemblyShare * TerritoryManager.Instance.Income(player));
            if (interchange > 0f) ep += Mathf.RoundToInt(interchange * Visitors(player) * EpCosts.Factor);
            return ep;
        }

        // terrane_assembly: for each of the player's groups, the other players whose territory lies on
        // its tile or a tile next to it (in the layer the group holds there), each player once a group
        private static int Touching(Player player)
        {
            var colonies = SpeciesColonies.Instance;
            var territory = TerritoryManager.Instance;
            var grid = HexGrid.Instance;
            if (colonies == null || territory == null || grid == null) return 0;
            int n = 0;
            var others = new HashSet<int>();
            foreach (var g in colonies.Groups)
            {
                if (g?.Cell == null || g.Owner == null || g.Owner.Index != player.Index) continue;
                others.Clear();
                foreach (var c in grid.GetNeighbors(g.Cell).Append(g.Cell))
                    if (c != null && territory.OwnerOf(g, c) is { } holder && holder.Index != player.Index) others.Add(holder.Index);
                n += others.Count;
            }
            return n;
        }

        // great_interchange: other players' groups in the player's territory (in the layer each stands in)
        private static int Visitors(Player player)
        {
            var colonies = SpeciesColonies.Instance;
            var territory = TerritoryManager.Instance;
            if (colonies == null || territory == null) return 0;
            return colonies.Groups.Count(g => g != null && g.Cell != null && g.Owner != null && g.Owner.Index != player.Index
                                              && territory.OwnerOf(g) is { } holder && holder.Index == player.Index);
        }

        // gondwana_assembly: how many more EP a turn Income would bring once a new habitat center
        // bringing `income` is founded (for the Found button's tip)
        public const string GondwanaAssembly = "gondwana_assembly";
        public static int AssemblyExtra(Player player, int income)
        {
            float gondwana = Share(player, GondwanaAssembly);
            if (gondwana <= 0f || TerritoryManager.Instance == null) return 0;
            int now = TerritoryManager.Instance.Income(player);
            return Mathf.RoundToInt(gondwana * AssemblyShare * (now + income)) - Mathf.RoundToInt(gondwana * AssemblyShare * now);
        }

        // What meeting a rival's EP are multiplied by: burgess_shale, three times as much (and again in
        // every period: ProgressionManager.CheckMilestones, OnTurnBegin)
        public static float ContactShare(Player player) => 1f + 2f * Share(player, BurgessShale);

        // EP for `player`, with a toast for the human
        private static void Give(Player player, int ep, string id)
        {
            if (ep <= 0) return;
            if (player.IsHuman) ProgressionManager.Instance?.Grant(ep, Loc.F("{0}: +{1} EP", Loc.T(NameOf(player, id)), ep));
            else AiPlayers.Instance?.AddPoints(player.Index, ep);
        }

        // Tiles of territory each player holds (in any layer, each tile once), and how many other
        // players' territories border it (in the same layer)
        private static Dictionary<int, (int tiles, int borders)> territoryStats; // null: to count again

        private static (int tiles, int borders) TerritoryOf(Player player)
        {
            var territory = TerritoryManager.Instance;
            var grid = HexGrid.Instance;
            if (territory == null || grid == null || !grid.IsGenerated) return default;
            territoryStats ??= CountTerritory(territory, grid);
            return territoryStats.TryGetValue(player.Index, out var known) ? known : default;
        }

        private static Dictionary<int, (int, int)> CountTerritory(TerritoryManager territory, HexGrid grid)
        {
            var tiles = new Dictionary<int, int>();
            var touching = new Dictionary<int, HashSet<int>>();
            for (int r = 0; r < grid.Height; r++)
            for (int q = 0; q < grid.Width; q++)
            {
                var cell = grid.GetCell(q, r);
                var counted = new HashSet<int>();
                foreach (var layer in TerritoryManager.Layers)
                {
                    var owner = territory.OwnerOf(cell, layer);
                    if (owner == null) continue;
                    if (counted.Add(owner.Index)) tiles[owner.Index] = tiles.TryGetValue(owner.Index, out int n) ? n + 1 : 1;
                    if (!touching.TryGetValue(owner.Index, out var others)) touching[owner.Index] = others = new HashSet<int>();
                    foreach (var next in grid.GetNeighbors(cell))
                    {
                        var other = territory.OwnerOf(next, layer);
                        if (other != null && other.Index != owner.Index) others.Add(other.Index);
                    }
                }
            }
            return tiles.ToDictionary(kv => kv.Key, kv => (kv.Value, touching[kv.Key].Count));
        }

        // A new period: drifter's EP
        private static void OnNewPeriod(GeologicalAge from, GeologicalAge to)
        {
            var players = PlayerManager.Instance != null ? PlayerManager.Instance.Players : null;
            if (players == null) return;
            foreach (var p in players)
            {
                float drift = Share(p, "drifter");
                if (drift > 0f) Give(p, EpCosts.Of(Mathf.RoundToInt(DriftReward * drift)), "drifter");
            }
        }

        // Each turn, the AI players' milestones (the human's are ProgressionManager's): the extra EP of
        // burgess_shale for first meeting each rival (a group of theirs within sight), and the whole
        // of it for the first meeting in each later period. Kept with the human's milestones, so a save keeps them.
        private static void OnTurnBegin(int turn)
        {
            var players = PlayerManager.Instance != null ? PlayerManager.Instance.Players : null;
            var colonies = SpeciesColonies.Instance;
            var progression = ProgressionManager.Instance;
            var territory = TerritoryManager.Instance;
            if (players == null || colonies == null || progression == null || territory == null || SpeciesColonies.SafariMode) return;
            ClosingJaws(colonies, territory);
            SurvivorsArrive(players, progression);
            foreach (var p in players)
            {
                if (p.IsHuman) continue;
                float contact = Share(p, BurgessShale);
                if (contact <= 0f) continue;
                var mine = colonies.Groups.Where(g => g != null && g.Cell != null && g.Owner != null && g.Owner.Index == p.Index).ToList();
                foreach (var other in colonies.Groups)
                {
                    if (other == null || other.Cell == null || other.Owner == null || other.Owner.Index == p.Index) continue;
                    if (!mine.Any(g => FogOfWar.SameSight(g.Layer, other.Layer) && territory.Distance(g.Cell, other.Cell) < FogOfWar.Vision(g))) continue; // (in a layer it sees)
                    bool first = progression.FirstTime($"#ai-met:{p.Index}:{other.Owner.Index}");
                    bool inPeriod = progression.FirstTime($"#ai-met:{p.Index}:{other.Owner.Index}@{EpCosts.Period}");
                    if (first) Give(p, EpCosts.Of(Mathf.RoundToInt(ProgressionManager.ContactReward * 2f * contact)), BurgessShale);
                    else if (inPeriod) Give(p, EpCosts.Of(Mathf.RoundToInt(ProgressionManager.ContactReward * ContactShare(p))), BurgessShale);
                }
            }
        }

        // closing_jaws: another player's group that starts a turn in the territory of a player who has
        // it loses ClosingJawsShare of its max HP, never its last point (wild groups don't)
        private const float ClosingJawsShare = 0.05f;
        private static void ClosingJaws(SpeciesColonies colonies, TerritoryManager territory)
        {
            foreach (var g in colonies.Groups.ToList())
            {
                if (g == null || g.Owner == null || g.Cell == null || g.Hp <= 1) continue;
                var holder = territory.OwnerOf(g); // in its layer
                if (holder == null || holder.Index == g.Owner.Index) continue;
                float share = ClosingJawsShare * Share(holder, "closing_jaws") + WonderRewards.Jaws(holder); // and silk_shroud's
                if (share > 0f) g.Hp = Mathf.Max(1f, g.Hp - g.Loss(Mathf.Min(share * g.MaxHp, g.Hp - 1)));
            }
        }

        // ---------- One-of-a-kind rules (OneOfAKind) ----------
        // Each is read where the game decides the thing it changes:
        //  chengjiang (AheadOfTime): EvolutionManager.Requirements and Respawn, a period ahead (PeriodsAhead)
        //  living_atolls (KeepBuilders): Bioworks.Blocker and Build, the builder stays
        //  endless_forms (RandomTraits): EvolutionManager (RegisterFounder, Reproduce, Evolve) calls NewIndividual
        //  fertile_crescent (Tame): the "tame" action (AnimalActions), priced by TameCost
        //  uralian_seaway (OthersReappear): EvolutionManager.CanReappear
        //  ink_and_lightning (FreeActions): AnimalActions.Blocker and Use
        //  billabongs (FedAround): Diets.Starving (FedNearCenter)
        //  open_continent (FreePassage): TerrainStress.PassLossOf
        //  linnaean_catalogue, huttons_unconformity (SpeciesFinds, GroundFinds): Discoveries.Reward
        //  calving_season (CalvingSeason): EvolutionManager.TurnsUntilReproduce and Reproduce
        //  kellwasser_survivors (NoDisasters): DisasterEffects.OnStruck
        //  seaway_exchange (Exchange): the Swap Sides action (AnimalActions.SwapSides)
        //  great_carbonate_bank (DoubleWorks): Bioworks' effects (WorksFactor)
        //  nama_reefs (EasyWonders): Victory.Need (WonderEase); great_rift_valley (RichWonders): WonderRewards (WonderRewardFactor)
        //  garden_of_species (MoreSpecies): EvolutionManager.SpeciesCap (ExtraSpecies)
        //  grande_coupure (PeriodDash): ColonyGroup.BeginTurn (PeriodMoves)
        //  world_ocean (SightAhead): FogOfWar's sight (SeenAhead), the ways of ColonyGroup's last move
        //  armoured_fishes (CounterQuarter): Apply, TraitEffects.counterQuarter, Combat.CounterTaken
        //  putorana_plateau (DisasterForms): DisasterEffects.OnStruck (StruckByDisaster), EvolutionManager.EvolveCostFor (FreeEvolving)
        //  serengeti (FedAfar): Diets.StarvingAt (FedWithin)
        //  polar_night (HalfUpkeep): Progression.Upkeep.Of, every group's upkeep halved
        //  borrowdale_tracks, kupferschiefer (EarlyLand, EarlySky): the land / the sky a period sooner
        //    (UnderView.LandOpenFor / SkyOpenFor); borrowdale_tracks the first land animals a period
        //    ahead too (PeriodsAhead)
        //  baltic_amber (AmberPast): EvolutionManager.CanReappear (AmberOld) and ReappearCost, doubled

        // Periods past the current one the player may evolve `def` in (or bring it back): any species
        // with chengjiang; with borrowdale_tracks the Silurian's first land animals and the species
        // of that period on the way to them
        public static int PeriodsAhead(Player player, SpeciesDefinition def = null)
        {
            if (Has(player, AheadOfTime)) return 1;
            if (def == null || !System.Enum.TryParse(def.firstAge, true, out GeologicalAge first)) return 0;
            if (first == GeologicalAge.Silurian && Has(player, EarlyLand) && Leads(def, false)) return 1;
            return 0;
        }

        // `def` is (sky: a high flier; else a land animal), or evolves into one through species of its own period
        private static readonly Dictionary<(string, bool), bool> leads = new();
        private static bool Leads(SpeciesDefinition def, bool sky)
        {
            if (leads.TryGetValue((def.id, sky), out bool known)) return known;
            bool Is(SpeciesDefinition d) => sky ? Niches.IsHighFlyer(d)
                : d.mapStyle == "Ground" && d.habitats != null && d.habitats.Any(h => h != nameof(TerrainKind.SaltWater) && h != nameof(TerrainKind.FreshWater));
            bool found = false;
            var seen = new HashSet<string> { def.id };
            var todo = new Stack<SpeciesDefinition>(new[] { def });
            while (todo.Count > 0 && !found)
            {
                var d = todo.Pop();
                if (Is(d)) { found = true; break; }
                foreach (var l in EvolutionData.From(d.id))
                    if (seen.Add(l.to) && GameDataLoader.GetSpecies(l.to) is { } next && next.firstAge == def.firstAge) todo.Push(next);
            }
            return leads[(def.id, sky)] = found;
        }

        // How many times its works' bonuses count for the player (great_carbonate_bank)
        public static float WorksFactor(Player player) => Has(player, DoubleWorks) ? 2f : 1f;

        // billabongs: on one of the player's habitat centers or a tile next to one, its animals are fed
        // southern_ocean_upwelling: rising or sinking on a sea tile costs the group no action (SpeciesColonies.Shift)
        public static bool FreeShift(ColonyGroup g) =>
            g?.Owner != null && g.Cell != null && Salt(g.Cell) && Has(g.Owner, SouthernUpwelling);

        // southern_ocean_upwelling: none of its owner's animals goes hungry on a sea tile (Diets.StarvingAt)
        public static bool FedAtSea(ColonyGroup g, HexCell cell) =>
            g?.Owner != null && cell != null && Salt(cell) && Has(g.Owner, SouthernUpwelling);

        public static bool FedNearCenter(ColonyGroup g) => FedNearCenter(g, g?.Cell);

        // ...on `cell` (a tile it might move to)
        public static bool FedNearCenter(ColonyGroup g, HexCell cell)
        {
            var territory = TerritoryManager.Instance;
            if (g?.Owner == null || cell == null || territory == null || !Has(g.Owner, FedAround)) return false;
            return territory.Centers.Any(c => c.Owner != null && c.Owner.Index == g.Owner.Index && c.Cell != null && territory.Distance(c.Cell, cell) <= 1);
        }

        // EP the player has, and spending them: the human's (ProgressionManager), an AI player's (AiPlayers)
        public static int PointsOf(Player player) =>
            player == null ? 0 : player.IsHuman ? (ProgressionManager.Instance != null ? ProgressionManager.Instance.EvolutionPoints : 0)
                                                : (AiPlayers.Instance != null ? AiPlayers.Instance.Points(player.Index) : 0);
        public static void SpendOf(Player player, int ep)
        {
            if (player == null || ep <= 0) return;
            if (player.IsHuman) ProgressionManager.Instance?.SpendPoints(ep);
            else AiPlayers.Instance?.Spend(player.Index, ep);
        }

        // fertile_crescent: what taming a wild group costs, as much as bringing back a species one
        // had (EvolutionManager.ReappearCost): its attack, defense, HP and moves added up
        public static int TameCost(ColonyGroup wild)
        {
            var st = CombatStats.Of(wild?.Definition);
            return Mathf.Max(1, st.attack + st.defense + st.hp + st.moves);
        }

        // endless_forms: a new animal of the player's (founded, born, evolved, brought back, taken
        // over or tamed) gives its species one Function or one Behavior it can have now, at random, free.
        // `announce` false: quietly, for the animals the game itself places (the founders a game begins
        // with), so a new game or a save of its first turn doesn't open on a string of these messages
        public static void NewIndividual(Player player, string speciesId, bool announce = true)
        {
            if (!Has(player, RandomTraits)) return;
            GiveRandomItems(player, speciesId, 0, 0, 1, Loc.T(NameOf(player, RandomTraits)), announce);
        }

        // Gives `speciesId` of `player`'s, at random and free, `functions` Functions and `behaviors`
        // Behaviors it can have now, then `either` more of whichever kind; a message naming `source`
        // (a realm ability, a biological wonder: WonderRewards), already in the player's language
        public static void GiveRandomItems(Player player, string speciesId, int functions, int behaviors, int either, string source, bool announce = true)
        {
            if (TurnManager.Restoring) return; // a save being put back: its animals are no new ones (their items are the save's)
            var evolution = EvolutionManager.Instance;
            var progression = ProgressionManager.Instance;
            var def = GameDataLoader.GetSpecies(speciesId);
            if (evolution == null || progression == null || def == null) return;
            var traits = evolution.TraitsOf(player.Index, speciesId);
            var rng = new System.Random((HexGrid.Instance != null ? HexGrid.Instance.WorldSeed : 0) ^ (CurrentTurn * 7919) ^ evolution.CopiesOf(player).Count() * 104729 ^ speciesId.GetHashCode() ^ source.GetHashCode());
            var got = new List<string>();
            bool Take(bool function)
            {
                var pool = (function ? Discoveries.Available(progression.Morphology, def, traits.functions, true)
                                     : Discoveries.Available(progression.Ethology, def, traits.behaviors, false))
                           .Where(n => !traits.Off(function).Contains(n.id)).ToList(); // none the player has switched off
                if (pool.Count == 0) return false;
                var n = pool[rng.Next(pool.Count)];
                (function ? traits.functions : traits.behaviors).Add(n.id);
                got.Add(Loc.T(n.displayName));
                return true;
            }
            for (int i = 0; i < functions; i++) Take(true);
            for (int i = 0; i < behaviors; i++) Take(false);
            for (int i = 0; i < either; i++) { bool f = rng.Next(2) == 0; if (!Take(f)) Take(!f); }
            if (got.Count == 0) return;
            progression.ItemsAcquired(); // the player's items of the species (EvolutionManager.TraitsOf): its groups' effects change
            if (!player.IsHuman) return;
            progression.AddPoints(0);
            if (announce) progression.Notify(Loc.F("{0}: your {1} gains {2}", source, Loc.T(def.commonName), string.Join(", ", got)));
        }

        // putorana_plateau: one of the player's groups lived through a disaster that hurt it: its
        // species gains DisasterItems Functions and as many Behaviors at random, and evolving costs
        // the player no EP for the rest of the turn (kept with the milestones, so a save keeps it)
        public const int DisasterItems = 3;
        public static void StruckByDisaster(ColonyGroup g)
        {
            if (g?.Owner == null || g.Definition == null || g.Hp <= 0f || !Has(g.Owner, DisasterForms)) return;
            GiveRandomItems(g.Owner, g.Definition.id, DisasterItems, DisasterItems, 0, Loc.T(NameOf(g.Owner, DisasterForms)));
            ProgressionManager.Instance?.FirstTime(FreeEvolvingKey(g.Owner.Index, CurrentTurn));
        }

        // island_radiation: evolving `g` costs no EP while it stands on a small island
        public static bool IslandEvolving(ColonyGroup g) =>
            g?.Owner != null && Has(g.Owner, IslandRadiation) && OnSmallIsland(g.Cell);

        // island_radiation: `player`'s `species` may acquire a Function or Behavior regardless of
        // how it lives (EvolutionData.CanAcquire's Unmet, "needs water", "needs to fly"...), while
        // one of the player's groups of it stands on a small island - fast, unconstrained radiation,
        // not a waiver of its clade (Learns/InClade stay; TreeTasks.AcquireIn)
        public static bool IslandUnlocked(int player, SpeciesDefinition species)
        {
            if (species == null || !Has(PlayerManager.Instance?.Players.FirstOrDefault(p => p.Index == player), IslandRadiation)) return false;
            var colonies = SpeciesColonies.Instance;
            return colonies != null && colonies.Groups.Any(g => g != null && g.Owner?.Index == player && g.Definition?.id == species.id && OnSmallIsland(g.Cell));
        }

        // fragment_of_gondwana: evolving `g` costs no EP while no other player's group is within RivalDistance tiles
        public static bool FragmentEvolving(ColonyGroup g) =>
            g?.Owner != null && g.Cell != null && Has(g.Owner, FragmentOfGondwana) && !RivalNear(g, RivalDistance);

        // fragment_of_gondwana: as island_radiation's IslandUnlocked, while one of the player's groups of
        // the species has no other player's group within RivalDistance tiles (TreeTasks.AcquireIn)
        public static bool FragmentUnlocked(int player, SpeciesDefinition species)
        {
            if (species == null || !Has(PlayerManager.Instance?.Players.FirstOrDefault(p => p.Index == player), FragmentOfGondwana)) return false;
            var colonies = SpeciesColonies.Instance;
            return colonies != null && colonies.Groups.Any(g => g != null && g.Owner?.Index == player && g.Definition?.id == species.id && g.Cell != null && !RivalNear(g, RivalDistance));
        }

        // ring_of_fire: evolving `g` costs no EP on a vent, a seamount, a geothermal field or a
        // volcano, or next to one (HotAround)
        public static bool RingFireEvolving(ColonyGroup g) =>
            g?.Owner != null && g.Cell != null && Has(g.Owner, RingOfFire) && HotAround(g.Cell);

        // ring_of_fire: as island_radiation's IslandUnlocked, but by a vent, a seamount, a geothermal
        // field or a volcano (or next to one) instead of a small island (TreeTasks.AcquireIn)
        public static bool RingFireUnlocked(int player, SpeciesDefinition species)
        {
            if (species == null || !Has(PlayerManager.Instance?.Players.FirstOrDefault(p => p.Index == player), RingOfFire)) return false;
            var colonies = SpeciesColonies.Instance;
            return colonies != null && colonies.Groups.Any(g => g != null && g.Owner?.Index == player && g.Definition?.id == species.id && g.Cell != null && HotAround(g.Cell));
        }

        // Whether evolving costs `player` no EP this turn (putorana_plateau)
        public static bool FreeEvolving(int player) =>
            ProgressionManager.Instance != null && ProgressionManager.Instance.Discovered.Contains(FreeEvolvingKey(player, CurrentTurn));
        private static string FreeEvolvingKey(int player, int turn) => $"#free-evolving:{player}:{turn}";

        // nama_reefs: each biological wonder asks WonderEase fewer of its works, species or groups
        // (never under 1, Victory.Need)
        public const int WonderEase = 2;
        public static int WonderEaseFor(Player player) => Has(player, EasyWonders) ? WonderEase : 0;
        // great_rift_valley: the rewards of its biological wonders count double
        public static float WonderRewardFactor(Player player) => Has(player, RichWonders) ? 2f : 1f;

        // garden_of_species: one more species allowed at once for each period the game has moved on
        // since it began (EvolutionManager.SpeciesCap), at most MaxExtraSpecies
        public const int MaxExtraSpecies = 12;
        public static int ExtraSpecies(int player)
        {
            var p = PlayerManager.Instance?.Players?.FirstOrDefault(x => x.Index == player);
            if (!Has(p, MoreSpecies)) return 0;
            return Mathf.Clamp(EpCosts.Period - (int)GameOptions.StartAge, 0, MaxExtraSpecies);
        }

        // grande_coupure: PeriodMovesExtra more actions on each of the first PeriodMovesTurns turns of
        // a new period (ColonyGroup.BeginTurn)
        public const int PeriodMovesExtra = 2, PeriodMovesTurns = 5;
        public static int PeriodMoves(ColonyGroup g) => Has(g?.Owner, PeriodDash) && NewPeriodTurn(PeriodMovesTurns) ? PeriodMovesExtra : 0;

        // world_ocean: one ring further in sight in the direction of each step of the group's last
        // move: for each way it went, the tiles of that ring within a sixth of a turn of it (FogOfWar)
        public static IEnumerable<HexCell> SeenAhead(ColonyGroup g, int vision)
        {
            var grid = HexGrid.Instance;
            var territory = TerritoryManager.Instance;
            if (grid == null || territory == null || g?.LastSteps == null || g.Cell == null || vision < 1 || !Has(g.Owner, SightAhead)) yield break;
            var dirs = new HashSet<int>();
            foreach (var (from, to) in g.LastSteps)
                for (int i = 0; i < 6 && from != null; i++) if (grid.GetCell(from.Coordinates.Neighbor(i)) == to) { dirs.Add(i); break; }
            var seen = new HashSet<HexCell>();
            foreach (int dir in dirs)
            {
                var ahead = g.Cell;
                for (int k = 0; k < vision && ahead != null; k++) ahead = grid.GetCell(ahead.Coordinates.Neighbor(dir));
                if (ahead == null) continue;
                foreach (var c in grid.GetCellsInRange(g.Cell, vision))
                    if (territory.Distance(g.Cell, c) == vision && territory.Distance(c, ahead) <= vision / 2 && seen.Add(c)) yield return c;
            }
        }

        // serengeti: food on any tile the group sees within FedReach of `cell` feeds it, not only on
        // or next to its own (Diets.StarvingAt)
        public const int FedReach = 2;
        public static bool FedWithin(ColonyGroup g, HexCell cell)
        {
            var grid = HexGrid.Instance;
            var territory = TerritoryManager.Instance;
            var colonies = SpeciesColonies.Instance;
            if (g?.Owner == null || g.Definition == null || cell == null || grid == null || territory == null || colonies == null || !Has(g.Owner, FedAfar)) return false;
            int reach = Mathf.Min(FedReach, FogOfWar.Vision(g) - 1); // as far as it sees
            foreach (var c in grid.GetCellsInRange(cell, reach))
            {
                if (c == cell || Ink.Hides(c)) continue;
                int d = territory.Distance(cell, c);
                // a tile within reach - 1 holds food on it or next to it (FoodWeb.HasFood); one at the
                // edge of reach only on it (its plants: what the animal forages)
                if (d < reach ? FoodWeb.HasFood(g.Definition, c, colonies, g) : d == reach && FoodWeb.ForagesOn(g.Definition, c)) return true;
            }
            return false;
        }

        // holarctic: the free tiles next to each of the player's habitat centers, for the young, so a
        // species born on one side of the realm can turn up at the other (Laurasia's split left the
        // same animals in North America and Eurasia)
        public static IEnumerable<HexCell> AtCenters(Player player)
        {
            var territory = TerritoryManager.Instance;
            if (player == null || territory == null || HexGrid.Instance == null || !Has(player, Holarctic)) yield break;
            foreach (var c in territory.Centers)
                if (c.Owner != null && c.Owner.Index == player.Index && c.Cell != null)
                {
                    yield return c.Cell;
                    foreach (var n in HexGrid.Instance.GetNeighbors(c.Cell)) yield return n;
                }
        }

        // ---------- Hooks ----------

        private static TerritoryManager hookedTerritory;
        private static HexGrid hookedGrid;
        private static AgeManager hookedAges;
        private static TurnManager hookedTurns;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            Hook();
        }

        // Whenever the managers come (or come again): the counts follow the territory and the coast,
        // and the periods and turns bring their events
        private static void Hook()
        {
            var territory = TerritoryManager.Instance;
            if (territory != hookedTerritory)
            {
                if (territory != null) territory.TerritoryChanged += () => territoryStats = null;
                hookedTerritory = territory;
                territoryStats = null;
            }
            var grid = HexGrid.Instance;
            if (grid != hookedGrid)
            {
                if (grid != null) { grid.Generated += ForgetLand; grid.TerrainChanged += ForgetLand; }
                hookedGrid = grid;
                ForgetLand();
            }
            var ages = AgeManager.Instance;
            if (ages != hookedAges)
            {
                if (ages != null) ages.OnAgeTransition += OnNewPeriod;
                hookedAges = ages;
            }
            var turns = TurnManager.Instance;
            if (turns != hookedTurns)
            {
                if (turns != null) turns.OnTurnBegin += OnTurnBegin;
                hookedTurns = turns;
            }
        }
    }
}
