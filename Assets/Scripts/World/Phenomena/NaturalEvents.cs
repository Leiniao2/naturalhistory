using System;
using System.Collections.Generic;
using NaturalHistory.Climate;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    public enum Phenomenon
    {
        Meteor,
        Eruption,
        Tornado,
        Sandstorm,
        Blizzard,
        Flood,
        Rockslide,
        Earthquake,
        Tsunami,
        GlacierCalving,
        Avalanche,
        Wildfire,
    }

    // Rare natural events: now and then, as a turn begins, one plays out on a suitable tile near
    // where the camera is looking (so the player sees it) and is announced. Each kind needs the
    // right ground and climate: tornadoes on open temperate lowland, sandstorms in deserts,
    // blizzards where it is freezing, floods along big rivers, eruptions at volcanoes, tsunamis on
    // low coasts... Struck reports the tiles each one hits, so the animals there suffer
    // (DisasterEffects); Occurred lets other systems react too.
    public class NaturalEvents : MonoBehaviour
    {
        private const float EffectSeconds = 14f;

        // Testing the animations: an event every few seconds, taking each kind in turn (the next
        // one with somewhere to happen near the camera), and one at every turn. Off for real play.
        public static bool TestMode = false;

        // Random events at the start of each turn, with the chance the game's setting gives
        // (GameOptions.DisasterChance: Rare, Normal, Frequent on the New Game screen)
        public static bool AutoEvents = true;
        private const float TestInterval = 6f;
        private float nextTest;
        private int nextTestKind;

        public static NaturalEvents Instance { get; private set; }

        // Message for the player (e.g. a toast) and the tile it happened on
        public static event Action<string, HexCell> Announced;
        public event Action<Phenomenon, HexCell> Occurred;
        // the kind, the tile it strikes hardest (ImpactOf) and every tile it hits (AreaOf, that one included)
        public event Action<Phenomenon, HexCell, IReadOnlyList<HexCell>> Struck;

        public static void Announce(string message, HexCell cell) => Announced?.Invoke(message, cell);

        public static readonly string[] Names =
        {
            "Meteor fall", "Volcanic eruption", "Tornado", "Sandstorm", "Blizzard", "Flood",
            "Rockslide", "Earthquake", "Tsunami", "Glacier calving", "Avalanche", "Wildfire",
        };

        // What each is, for the encyclopedia, in the order of Names
        public static readonly string[] Descriptions =
        {
            "Meteorite impacts happen when asteroids or comet fragments survive their fall through the air. Most are small, but large ones strike with the energy of enormous explosions, digging craters, starting fires and hurling debris worldwide. About 66 million years ago an asteroid some 10 km across struck Mexico's Yucatán, leaving the 180 km Chicxulub crater, a global layer rich in iridium and an impact winter that ended the age of non-bird dinosaurs. In 1908 the Tunguska blast over Siberia flattened some 80 million trees across about 2,000 km².",
            "Eruptions range from gentle lava flows to explosive blasts of ash and pumice and searing pyroclastic flows that race downhill at hundreds of km/h. Large eruptions throw sulphur into the stratosphere and cool the climate: Tambora in 1815 brought the year without a summer, and the vast lava floods of the Siberian Traps about 252 million years ago are blamed for the end-Permian extinction, the worst ever. Yet life returns fast: after Mount St Helens erupted in 1980, pocket gophers that survived underground helped plants recolonise the ash.",
            "A tornado is a violently rotating column of air reaching from a thunderstorm to the ground, usually spun up by supercell storms where warm, moist air meets cool, dry air over open plains. The United States, above all Tornado Alley on the Great Plains, has the most, about 1,200 a year. The strongest winds ever measured, over 480 km/h, came in the 1999 Bridge Creek–Moore tornado in Oklahoma. Tornadoes and waterspouts can lift birds, insects and even fish and frogs, a likely source of the rains of animals reported since ancient times.",
            "Sand and dust storms rise when strong winds sweep loose grains off dry ground; in a haboob, the downdraught of a thunderstorm drives a wall of dust kilometres high across the desert. Sand blasts low and scours rock into ridges, while fine dust can cross oceans: dust from Chad's Bodélé Depression, a dried ancient lakebed, helps fertilise the Amazon rainforest with phosphorus. Camels cope with closable nostrils and long eyelashes. In Mongolia's Gobi, dinosaurs such as Protoceratops seem to have been buried alive by sandstorms or collapsing dunes.",
            "A blizzard is a severe snowstorm with strong winds, of at least about 56 km/h, and blowing snow that cuts visibility below 400 m for hours, usually as cold polar air drives into a winter storm. Wind chill and drifting snow kill exposed animals, and small birds may starve when their food is buried, while grouse and ptarmigan burrow into snow, which insulates well, and emperor penguins huddle in their thousands through Antarctic storms. In Mongolia a dzud, a harsh winter of deep snow and cold, can kill millions of grazing animals.",
            "Floods come when rain, snowmelt or a burst ice or landslide dam send more water than a river can hold, spreading it over the floodplain. They drown and sweep away animals, yet also renew the land: silt fertilised the fields of ancient Egypt, and in the Amazon the yearly flood turns forests into feeding grounds for fish. Floods also make fossils, burying carcasses fast in mud. The greatest known were the Missoula Floods some 15,000 to 18,000 years ago, when an ice dam broke again and again, emptying a glacial lake across Washington State.",
            "A rockslide happens when a mass of rock breaks from a steep slope and crashes downhill, set off by earthquakes, heavy rain, frost prising cracks apart, or rivers and glaciers undercutting the slope. Repeated falls pile up scree, where pikas, marmots and hardy plants shelter among the boulders. In 1903 the Frank Slide in Canada sent some 30 million cubic metres of limestone off Turtle Mountain in under two minutes, and in 1911 a quake-triggered slide in Tajikistan built the Usoi Dam, which holds Lake Sarez and is the tallest dam on Earth.",
            "Earthquakes happen when stress built up by moving plates is released by sudden slip on a fault; about half a million detectable quakes strike each year, most too small to feel. Strong shaking collapses burrows and caves, sets off landslides and can turn waterlogged ground to liquid. The largest ever recorded, of magnitude 9.5, struck Valdivia in Chile in 1960. Quakes also remake habitats: the 1964 Alaska earthquake raised some shores by metres, leaving seashore life high and dry, and sank others beneath the sea.",
            "A tsunami is a series of waves raised when an undersea earthquake, landslide or volcanic eruption suddenly shifts a huge volume of water. In the open ocean the waves race at up to about 800 km/h yet pass almost unnoticed, but near shore they slow and pile up into walls of water that flood far inland. The 2004 Indian Ocean tsunami, from a magnitude 9.1 earthquake, struck coasts right around that ocean, and the asteroid that ended the Cretaceous raised a giant tsunami in the Gulf of Mexico. Mangroves and coral reefs help to blunt the waves.",
            "Calving is the breaking off of ice from the front of a glacier or ice shelf where it meets the sea or a lake, setting icebergs adrift; big falls of ice raise waves that sweep the nearby shore. Greenland's Sermeq Kujalleq, or Jakobshavn Glacier, one of the fastest-flowing on Earth, sheds vast numbers of icebergs and probably produced the one that sank the Titanic, and in 2017 Antarctica's Larsen C ice shelf let go of A68, a berg of about 5,800 km². Meltwater plumes at calving fronts stir up food that draws seabirds and seals.",
            "An avalanche is a mass of snow that breaks loose and pours down a mountainside, most often on slopes of about 30 to 45 degrees, when a weak layer in the snowpack gives way under fresh snow, wind-blown drifts, a thaw or the weight of a passing animal. Slab avalanches slide as great sheets, while powder avalanches can top 300 km/h, driving a blast of air before them. Avalanches are a major killer of mountain goats and chamois, yet their tracks keep open strips of shrubs and herbs through the forest, rich feeding grounds for bears and deer.",
            "Fire runs through dry vegetation in hot country, as far as the plants carry it: one tile or a whole stretch of grassland or forest. It leaves the land black for a while before it greens again.",
        };

        // How often each kind is picked when it has somewhere to happen
        private static readonly float[] Weights = { 0.5f, 1.4f, 1f, 1f, 1f, 1f, 1f, 0.8f, 0.5f, 0.8f, 0.9f, 1.2f };

        private HexGrid grid;
        private System.Random rng;
        private Vector3 wind;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (FindAnyObjectByType<HexGrid>() == null || FindAnyObjectByType<NaturalEvents>() != null) return;
            var go = new GameObject("NaturalPhenomena");
            go.AddComponent<NaturalEvents>();
            go.AddComponent<AmbientWater>();
        }

        private void Awake() => Instance = this;

        private void Start()
        {
            grid = HexGrid.Instance;
            rng  = new System.Random(Environment.TickCount);
            float a = (float)rng.NextDouble() * Mathf.PI * 2f;
            wind = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin += OnTurnBegin;
        }

        // Felt in the layer below the surface too; everything else happens on the surface only
        public static bool ReachesUnderground(Phenomenon kind) => kind == Phenomenon.Earthquake;

        private void OnDestroy()
        {
            if (TurnManager.Instance != null) TurnManager.Instance.OnTurnBegin -= OnTurnBegin;
            if (Instance == this) Instance = null;
        }

        private void Update()
        {
            if (!TestMode || grid == null || !grid.IsGenerated || Time.time < nextTest) return;
            nextTest = Time.time + TestInterval;
            var sites = SitesNearCamera(1.5f);
            for (int i = 0; i < Names.Length; i++)
            {
                int k = (nextTestKind + i) % Names.Length;
                if (sites[k].Count == 0) continue;
                if (UnderView.On && !ReachesUnderground((Phenomenon)k)) continue; // it wouldn't show
                nextTestKind = k + 1;
                Play((Phenomenon)k, sites[k][rng.Next(Mathf.Min(3, sites[k].Count))]);
                return;
            }
        }

        private void OnTurnBegin(int turn)
        {
            if (turn <= 1 || grid == null || !grid.IsGenerated) return;
            if (TurnManager.Restoring) return; // loading a save: its turn's disasters have struck already
            if (!AutoEvents && !TestMode) return;
            // how many this turn: the expected number's whole part, and one more by chance for the rest
            float expected = TestMode ? 1f : PerTurn;
            int count = (int)expected + (rng.NextDouble() < expected - (int)expected ? 1 : 0);
            if (count == 0) return;
            // the wind veers a little from turn to turn
            wind = Quaternion.Euler(0f, (float)(rng.NextDouble() * 60.0 - 30.0), 0f) * wind;

            // the first where the player is looking; any more anywhere on the map
            var used = new HashSet<HexCell>();
            PlayOne(SitesNearCamera(1f), used);
            if (count > 1)
            {
                var all = SitesNearCamera(100f);
                for (int i = 1; i < count; i++) PlayOne(all, used);
            }
        }

        private void PlayOne(List<HexCell>[] sites, HashSet<HexCell> used)
        {
            for (int k = 0; k < sites.Length; k++) sites[k].RemoveAll(c => used.Contains(c) || (k == (int)Phenomenon.Wildfire && !Suits(Phenomenon.Wildfire, c)));
            float total = 0f;
            for (int k = 0; k < sites.Length; k++) if (sites[k].Count > 0) total += Weight(k);
            if (total <= 0f) return;
            float pick = (float)rng.NextDouble() * total;
            for (int k = 0; k < sites.Length; k++)
            {
                if (sites[k].Count == 0) continue;
                pick -= Weight(k);
                if (pick > 0f) continue;
                var c = sites[k][rng.Next(sites[k].Count)];
                used.Add(c);
                Play((Phenomenon)k, c);
                return;
            }
        }

        // How many disasters to expect this turn: the New Game setting (a chance of one), multiplied
        // in times of upheaval (the end-Permian, the Carnian, the end-Cretaceous...: EarthHistory.Upheaval)
        // up to MaxBoost times, when several strike in one turn
        private const float UpheavalBoost = 0.8f, MaxBoost = 10f;
        public static float PerTurn
        {
            get
            {
                float ma = AgeManager.Instance != null ? AgeManager.Instance.MillionYearsAgo : 0f;
                return GameOptions.DisasterChance * Mathf.Min(MaxBoost, 1f + UpheavalBoost * EarthHistory.Upheaval(ma)) * ClimateMean(ma);
            }
        }

        // How likely each kind is this turn: eruptions, meteors, floods and fires follow the geological
        // record (more during large igneous provinces, impact showers, the Carnian's wet spell and the
        // great fires of the end-Permian and end-Cretaceous, see EarthHistory)
        private float Weight(int k)
        {
            float ma = AgeManager.Instance != null ? AgeManager.Instance.MillionYearsAgo : 0f;
            float climate = ClimateFactor((Phenomenon)k, ClimateSystem.SampleHistory(ma));
            return climate * (Phenomenon)k switch
            {
                Phenomenon.Eruption => Weights[k] * EarthHistory.Volcanism(ma),
                Phenomenon.Meteor   => Weights[k] * EarthHistory.MeteorRate(ma),
                Phenomenon.Flood    => Weights[k] * EarthHistory.FloodRate(ma),
                Phenomenon.Wildfire => Weights[k] * EarthHistory.FireRate(ma),
                _                   => Weights[k],
            };
        }

        // How the world's climate at the time makes each kind likelier or rarer than today (1):
        //   wildfires need oxygen: none below about 15% O2, today's rate at 21%, several times it in
        //     the Carboniferous' 30%+; and more in a hot, dry world
        //   tornadoes in a hot, humid world (more energy in the air); sandstorms in a dry one
        //   floods in a wet, warm world (more rain); rockslides on wet slopes
        //   blizzards and avalanches in a cold one (ice ages)
        //   eruptions already follow CO2 and the igneous provinces (EarthHistory.Volcanism); meteors,
        //   earthquakes and tsunamis don't care about the weather
        // warmth: degrees from today's 14 °C over 10; wet: the history's humidity offset (−6 … +5)
        public static float ClimateFactor(Phenomenon kind, GlobalClimate g)
        {
            float warmth = (g.TemperatureC - 14f) / 10f, wet = g.Humidity;
            float f = kind switch
            {
                Phenomenon.Wildfire  => Mathf.Pow(Mathf.Clamp01((g.O2Percent - 15f) / 6f) + Mathf.Max(0f, (g.O2Percent - 21f) / 6f), 1.5f)
                                        * (1f + 0.3f * warmth) * (1f - 0.08f * wet),
                Phenomenon.Tornado   => (1f + 0.4f * warmth) * (1f + 0.05f * wet),
                Phenomenon.Sandstorm => 1f - 0.12f * wet,
                Phenomenon.Flood     => (1f + 0.1f * wet) * (1f + 0.3f * warmth),
                Phenomenon.Rockslide => 1f + 0.06f * wet,
                Phenomenon.Blizzard or Phenomenon.Avalanche or Phenomenon.GlacierCalving => 1f - 0.6f * warmth,
                _ => 1f,
            };
            return kind == Phenomenon.Wildfire ? Mathf.Clamp(f, 0f, 4f) : Mathf.Clamp(f, 0.2f, 3f);
        }

        // The climate's effect on how many disasters there are at all: the kinds' factors averaged by
        // their base weights (kept within half to double)
        public static float ClimateMean(float ma)
        {
            var g = ClimateSystem.SampleHistory(ma);
            float sum = 0f, total = 0f;
            for (int k = 0; k < Weights.Length; k++) { sum += Weights[k] * ClimateFactor((Phenomenon)k, g); total += Weights[k]; }
            return Mathf.Clamp(sum / total, 0.5f, 2f);
        }

        // Plays `kind` on the nearest suitable tile to the camera (admin / testing). False if there is none.
        public bool Trigger(Phenomenon kind)
        {
            if (grid == null || !grid.IsGenerated) return false;
            var sites = SitesNearCamera(1f)[(int)kind];
            if (sites.Count == 0) sites = SitesNearCamera(4f)[(int)kind];
            if (sites.Count == 0) { Announced?.Invoke(Loc.F("No place for a {0} near here", InSentence(Loc.T(Names[(int)kind]))), null); return false; }
            Play(kind, sites[rng.Next(Mathf.Min(3, sites.Count))]);
            return true;
        }

        // A (translated) name used mid-sentence: lower case, except in German, which capitalises nouns
        public static string InSentence(string name) => Loc.Current == "de" ? name : name.ToLower();

        // Candidate tiles per kind within the camera's view (scaled by `reach`), nearest first.
        private List<HexCell>[] SitesNearCamera(float reach)
        {
            var sites = new List<HexCell>[Names.Length];
            for (int k = 0; k < sites.Length; k++) sites[k] = new List<HexCell>();
            if (!PhenomenaUtil.CameraFocus(out var focus, out float radius)) return sites;
            radius *= reach * PhenomenaUtil.CellSize(grid);

            var near = new List<(HexCell cell, float d)>();
            for (int r = 0; r < grid.Height; r++)
            for (int q = 0; q < grid.Width; q++)
            {
                var c = grid.GetCell(q, r);
                if (c == null || c.Terrain == null) continue;
                var p = c.transform.position;
                float d = new Vector2(p.x - focus.x, p.z - focus.z).magnitude;
                if (d <= radius) near.Add((c, d));
            }
            near.Sort((a, b) => a.d.CompareTo(b.d));
            foreach (var (c, _) in near)
                for (int k = 0; k < sites.Length; k++)
                    if (Suits((Phenomenon)k, c)) sites[k].Add(c);
            return sites;
        }

        private float Temperature(HexCell c) =>
            ClimateSystem.Instance != null && ClimateSystem.Instance.HasData ? ClimateSystem.Instance.Get(c).TemperatureC : 12f;

        private bool Suits(Phenomenon kind, HexCell c)
        {
            bool land = PhenomenaUtil.IsLand(c);
            var t = c.Terrain.kind;
            switch (kind)
            {
                case Phenomenon.Meteor:     return true;
                case Phenomenon.Eruption:   return c.Feature == TerrainFeature.Volcano;
                case Phenomenon.Tornado:
                    return land && !c.IsMountain && t is TerrainKind.Plain or TerrainKind.Savanna or TerrainKind.Steppe or TerrainKind.FernPrairie
                           && Temperature(c) is > 4f and < 30f;
                case Phenomenon.Sandstorm:  return land && (t == TerrainKind.Desert || t == TerrainKind.Barren && c.Moisture < 0.4f);
                case Phenomenon.Blizzard:
                    return land && (t is TerrainKind.Tundra or TerrainKind.IceSheet || Temperature(c) < -3f);
                case Phenomenon.Flood:
                    return land && !c.IsMountain && (c.Floodplain || c.HasRiver && c.RiverFlow >= 3 || t is TerrainKind.Wetland or TerrainKind.CoalSwamp);
                case Phenomenon.Rockslide:
                    return land && (c.IsMountain || t == TerrainKind.Hill) && !Snowy(c) && LowerNeighbor(c, 2) != null;
                case Phenomenon.Avalanche:
                    return land && c.IsMountain && Snowy(c) && LowerNeighbor(c, 1) != null;
                case Phenomenon.Earthquake: return land;
                case Phenomenon.Tsunami:    return PhenomenaUtil.IsSea(c) && LowCoast(c) != null;
                case Phenomenon.GlacierCalving:
                    return land && t == TerrainKind.IceSheet && SeaNeighbor(c) != null;
                case Phenomenon.Wildfire:
                    return Burns(c) && Temperature(c) >= FireHeat && c.Moisture <= FireDryness;
            }
            return false;
        }

        // ---------- Wildfire ----------
        // It starts where it is hot (FireHeat) and dry (FireDryness: the driest share of the map)
        // on a tile with plants, and runs on through neighbouring tiles that burn (Burns) to a size
        // picked from 1 to MaxFire, no further than the stretch of plants it is in.
        private const float FireHeat = 16f, FireDryness = 0.45f, FireSpreadDryness = 0.7f;
        public const int MaxFire = 15;

        // Land with plants on it that will burn: not wet ground, ice, bare rock or a tile burnt already
        private bool Burns(HexCell c) =>
            PhenomenaUtil.IsLand(c) && !c.IsMountain && c.Plants.Count > 0 && c.Moisture <= FireSpreadDryness
            && c.Terrain.kind is not (TerrainKind.Wetland or TerrainKind.CoalSwamp or TerrainKind.IceSheet or TerrainKind.Desert or TerrainKind.Barren or TerrainKind.MicrobialMat)
            && (BurntLand.Instance == null || !BurntLand.Instance.IsBurnt(c));

        private List<HexCell> fireArea; // the tiles the wildfire being played burns, in the order the fire reaches them

        private List<HexCell> FireArea(HexCell start)
        {
            int size = rng.Next(1, MaxFire + 1);
            var area = new List<HexCell> { start };
            var front = new List<HexCell>();
            void Spread(HexCell from) { foreach (var n in grid.GetNeighbors(from)) if (!area.Contains(n) && !front.Contains(n) && Burns(n)) front.Add(n); }
            Spread(start);
            while (area.Count < size && front.Count > 0)
            {
                var next = front[rng.Next(front.Count)];
                front.Remove(next);
                area.Add(next);
                Spread(next);
            }
            return area;
        }

        // ---------- Sandstorms and blizzards ----------
        // A storm sweeps on from its tile over the neighbouring tiles of the ground it needs (Suits),
        // mostly downwind, to a size picked from MinStorm to MaxStorm, no further than that ground runs.
        public const int MinStorm = 3, MaxStorm = 10;
        public const float StormSeconds = 18f;

        private List<HexCell> stormArea; // the tiles the storm being played sweeps over, its own first

        private List<HexCell> StormArea(Phenomenon kind, HexCell start)
        {
            int size = rng.Next(MinStorm, MaxStorm + 1);
            var area = new List<HexCell> { start };
            var front = new List<HexCell>();
            void Spread(HexCell from) { foreach (var n in grid.GetNeighbors(from)) if (!area.Contains(n) && !front.Contains(n) && Suits(kind, n)) front.Add(n); }
            float Downwind(HexCell x) => Vector3.Dot(PhenomenaUtil.Offset(grid, start, x), wind);
            Spread(start);
            while (area.Count < size && front.Count > 0)
            {
                // of two tiles it could reach, the one further downwind: it runs on with the wind
                var a = front[rng.Next(front.Count)];
                var b = front[rng.Next(front.Count)];
                var next = Downwind(b) > Downwind(a) ? b : a;
                front.Remove(next);
                area.Add(next);
                Spread(next);
            }
            return area;
        }

        private bool Snowy(HexCell c) => c.Terrain.kind == TerrainKind.IceSheet || Temperature(c) < 2f;

        private HexCell LowerNeighbor(HexCell c, int drop)
        {
            HexCell best = null;
            foreach (var n in grid.GetNeighbors(c))
                if (PhenomenaUtil.IsLand(n) && n.Elevation <= c.Elevation - drop && (best == null || n.Elevation < best.Elevation)) best = n;
            return best;
        }

        private HexCell LowCoast(HexCell sea)
        {
            foreach (var n in grid.GetNeighbors(sea))
                if (PhenomenaUtil.IsLand(n) && n.Elevation < PhenomenaUtil.CliffElevation) return n;
            return null;
        }

        private HexCell SeaNeighbor(HexCell c)
        {
            foreach (var n in grid.GetNeighbors(c)) if (PhenomenaUtil.IsSea(n)) return n;
            return null;
        }

        private void Play(Phenomenon kind, HexCell c)
        {
            fireArea = kind == Phenomenon.Wildfire ? FireArea(c) : null;
            stormArea = kind is Phenomenon.Blizzard or Phenomenon.Sandstorm ? StormArea(kind, c) : null;
            var go = new GameObject($"Phenomenon_{kind}");
            go.transform.SetParent(c.transform, false);
            int seed = rng.Next();
            var local = Quaternion.Inverse(c.transform.rotation) * wind;
            float seconds = EffectSeconds;
            PhenomenonFx fx;
            switch (kind)
            {
                case Phenomenon.Meteor:     fx = Add<MeteorFx>(go, m => m.wind = local); seconds = 7f; break;
                case Phenomenon.Eruption:   fx = Add<EruptionFx>(go, e => e.wind = local); seconds = 16f; break;
                case Phenomenon.Tornado:    fx = Add<TornadoFx>(go, e => e.wind = local); break;
                case Phenomenon.Sandstorm:  fx = Add<SandstormFx>(go, e => { e.area = stormArea; e.wind = local; }); seconds = StormSeconds; break;
                case Phenomenon.Blizzard:   fx = Add<BlizzardFx>(go, e => { e.area = stormArea; e.wind = local; }); seconds = StormSeconds; break;
                case Phenomenon.Flood:      fx = Add<FloodFx>(go, e => { e.area = FloodArea(c); e.flow = Downstream(c); }); seconds = 16f; break;
                case Phenomenon.Rockslide:  fx = Add<SlideFx>(go, e => { e.toward = LowerNeighbor(c, 2); e.snow = false; }); seconds = 9f; break;
                case Phenomenon.Avalanche:  fx = Add<SlideFx>(go, e => { e.toward = LowerNeighbor(c, 1); e.snow = true; }); seconds = 10f; break;
                case Phenomenon.Earthquake: fx = Add<EarthquakeFx>(go, e => e.area = grid.GetCellsInRange(c, 1)); seconds = 8f; break;
                case Phenomenon.Tsunami:
                    var coast = LowCoast(c);
                    fx = Add<TsunamiFx>(go, e => { e.coast = coast; e.flooded = LowLandAround(coast); });
                    seconds = 16f;
                    break;
                case Phenomenon.Wildfire:   fx = Add<FireFx>(go, e => { e.area = fireArea; e.wind = local; }); seconds = 16f; break;
                default:                    fx = Add<CalvingFx>(go, e => e.sea = SeaNeighbor(c)); break;
            }
            fx.Begin(grid, c, seconds, seed);

            string where = InSentence(EraFlora.DisplayName(c.Terrain.kind));
            string msg = kind switch
            {
                Phenomenon.Meteor         => c.IsWater ? Loc.T("A meteor plunges into the water!") : Loc.F("A meteor strikes the {0}!", where),
                Phenomenon.Eruption       => Loc.T("A volcano erupts!"),
                Phenomenon.Tornado        => Loc.F("A tornado tears across the {0}", where),
                Phenomenon.Sandstorm      => stormArea.Count > 1 ? Loc.F("A sandstorm sweeps across {0} tiles of {1}", stormArea.Count, where) : Loc.T("A sandstorm sweeps the desert"),
                Phenomenon.Blizzard       => stormArea.Count > 1 ? Loc.F("A blizzard rages across {0} tiles of {1}", stormArea.Count, where) : Loc.F("A blizzard rages over the {0}", where),
                Phenomenon.Flood          => Loc.T("A river bursts its banks"),
                Phenomenon.Rockslide      => Loc.T("A rockslide thunders down the slope"),
                Phenomenon.Earthquake     => Loc.T("An earthquake shakes the land"),
                Phenomenon.Tsunami        => Loc.T("A tsunami strikes the coast!"),
                Phenomenon.GlacierCalving => Loc.T("Ice breaks away from the glacier front"),
                Phenomenon.Wildfire       => fireArea.Count > 1 ? Loc.F("A wildfire sweeps across {0} tiles of {1}", fireArea.Count, where) : Loc.F("A wildfire burns the {0}", where),
                _                         => Loc.T("An avalanche roars down the mountain"),
            };
            Debug.Log($"[NaturalEvents] {kind} at {c}");
            if (DisasterEffects.HumanFeels(kind)) Announced?.Invoke(msg, c); // not to those it can't reach (only underground, say)
            Occurred?.Invoke(kind, c);
            Struck?.Invoke(kind, ImpactOf(kind, c), AreaOf(kind, c));
        }

        // The tile an event strikes hardest (DisasterEffects: everything there loses all its HP): its
        // own tile, except that a rockslide or avalanche crashes onto the tile below the slope
        private HexCell ImpactOf(Phenomenon kind, HexCell c) => kind switch
        {
            Phenomenon.Rockslide => LowerNeighbor(c, 2) ?? c,
            Phenomenon.Avalanche => LowerNeighbor(c, 1) ?? c,
            Phenomenon.Wildfire  => null, // a fire is as bad everywhere it burns
            _ => c,
        };

        // The tiles an event hits: the tile it strikes hardest and the ring around it, and also the
        // river's other flooding tiles, the low coast a tsunami runs over, the sea at a calving
        // glacier's front (a slide's own tile is in the ring round the tile below). A wildfire hits
        // the tiles it burns, a sandstorm or blizzard those it sweeps over (its own tile first).
        private List<HexCell> AreaOf(Phenomenon kind, HexCell c)
        {
            var area = new List<HexCell>();
            void Hit(HexCell x) { if (x != null && !area.Contains(x)) area.Add(x); }
            if (kind == Phenomenon.Wildfire) { foreach (var x in fireArea ?? new List<HexCell> { c }) Hit(x); return area; }
            if (kind is Phenomenon.Blizzard or Phenomenon.Sandstorm) { foreach (var x in stormArea ?? new List<HexCell> { c }) Hit(x); return area; }
            foreach (var x in grid.GetCellsInRange(ImpactOf(kind, c), 1)) Hit(x);
            switch (kind)
            {
                case Phenomenon.Flood: foreach (var x in FloodArea(c)) Hit(x); break;
                case Phenomenon.Rockslide: case Phenomenon.Avalanche: Hit(c); break;
                case Phenomenon.GlacierCalving: Hit(SeaNeighbor(c)); break;
                case Phenomenon.Tsunami:
                    var coast = LowCoast(c);
                    Hit(coast);
                    if (coast != null) foreach (var x in LowLandAround(coast)) Hit(x);
                    break;
            }
            return area;
        }

        private static T Add<T>(GameObject go, Action<T> setup) where T : PhenomenonFx
        {
            var fx = go.AddComponent<T>();
            setup(fx);
            return fx;
        }

        // The flooded tile and its neighbours along the same river, floodplain or wetland that lie no higher
        private List<HexCell> FloodArea(HexCell c)
        {
            var area = new List<HexCell> { c };
            foreach (var n in grid.GetNeighbors(c))
                if (PhenomenaUtil.IsLand(n) && !n.IsMountain && n.Elevation <= c.Elevation &&
                    (n.HasRiver || n.Floodplain || n.Terrain.kind is TerrainKind.Wetland or TerrainKind.CoalSwamp))
                    area.Add(n);
            return area;
        }

        private Vector3 Downstream(HexCell c)
        {
            if (c.RiverOut >= 0) return PhenomenaUtil.EdgeDirection(c.RiverOut);
            return wind;
        }

        private List<HexCell> LowLandAround(HexCell coast)
        {
            var list = new List<HexCell>();
            if (coast == null) return list;
            list.Add(coast);
            foreach (var n in grid.GetNeighbors(coast))
                if (PhenomenaUtil.IsLand(n) && n.Elevation <= Mathf.Max(coast.Elevation, 2) && !n.IsMountain) list.Add(n);
            return list;
        }
    }
}
