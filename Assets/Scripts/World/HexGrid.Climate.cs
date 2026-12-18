using NaturalHistory.Climate;
using NaturalHistory.Core;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.World
{
    // Shares of the map's land, for the world panel
    public struct WorldShares
    {
        public float Land;        // of all tiles
        public float Desert, Vegetated, Forest, Tundra, Ice; // of the land
        public int Volcanoes;
    }

    // The map follows the climate of the date it shows (EarthHistory): sea level moves the shore,
    // temperature the tundra and ice, aridity the deserts, the period and wetness the forests,
    // volcanism the number of volcanoes. Re-dressed at each new period, and within a period whenever
    // the climate has moved enough to show (a glacial, a hothouse spike).
    public partial class HexGrid
    {
        public event System.Action TerrainChanging; // the map is about to be redrawn for a new date (then TerrainChanged)
        public WorldGenerator.Conditions DisplayedConditions { get; private set; } = WorldGenerator.Conditions.Today;
        public WorldShares Shares { get; private set; }
        public float DisplayedMillionYearsAgo { get; private set; }

        // A loaded game's map is drawn for the date it showed when saved (SaveSystem), not the
        // save's exact date: within a period the map is only redrawn once the climate has moved
        // enough (OnTimeChanged), so the two can differ, and the shore, deserts or ice would shift
        private float pinnedDate = -1f;
        private GeologicalAge pinnedAge;
        public void PinDate(GeologicalAge age, float millionYearsAgo) { pinnedAge = age; pinnedDate = millionYearsAgo; }

        // Whether the map changes within a period as its climate moves (sea level, deserts, ice…), or
        // only when a new period begins. Off: each period's map is drawn once, for its start, and
        // stays as it is until the next (mid-period redraws stalled the game).
        public static bool RedrawWithinPeriod = false;

        // The date shown: AgeManager's once a game is running (with RedrawWithinPeriod), else the start of the period
        private float DateFor(GeologicalAge age)
        {
            if (pinnedDate >= 0f && age == pinnedAge) return pinnedDate;
            var ages = AgeManager.Instance;
            if (RedrawWithinPeriod && Application.isPlaying && ages != null && ages.CurrentTurn > 0 && ages.CurrentAge == age) return ages.MillionYearsAgo;
            if (GameDataLoader.Ages == null) GameDataLoader.Initialize();
            return GameDataLoader.GetAge(age.ToString())?.startMillionYearsAgo ?? 0f;
        }

        private WorldGenerator.Conditions ConditionsFor(GeologicalAge age) => EarthHistory.ConditionsAt(DateFor(age), age);

        // Reclassifies the tiles for the date; rebuilds tile shapes, rivers and the under layer if
        // the shoreline moved.
        private void ApplyClimate(GeologicalAge age)
        {
            var steps = ApplyClimateSteps(age);
            while (steps.MoveNext()) { }
        }

        // The same in steps (a yield between them; GenerateSteps decides whether to give the frame back)
        private System.Collections.Generic.IEnumerator<object> ApplyClimateSteps(GeologicalAge age)
        {
            DisplayedMillionYearsAgo = DateFor(age);
            DisplayedConditions = EarthHistory.ConditionsAt(DisplayedMillionYearsAgo, age);
            if (!WorldGenerator.Reshape(cells, DisplayedConditions)) yield break;
            yield return null;
            RefreshSurfaceHeights(); // the flooded and emerged tiles' new heights, before the seabed is shaped
            GenerateRivers(WorldSeed);
            yield return null;
            GenerateUnder(WorldSeed);
            yield return null;
            var meshes = UpdateCellMeshesSteps();
            while (meshes.MoveNext()) yield return null;
        }

        // Set by the UI (GameMenus): puts a screen up over the map for a redraw within a period and
        // runs the work once it is on display, so the stall it causes isn't seen. False if it can't
        // now (a game loading, the title screen): the map is then redrawn at once.
        public static System.Func<System.Action, bool> CoverRedraw;
        // Set by the UI (GameMenus): a new period's redraw runs behind the loading screen, which drains
        // the steps it is given a frame at a time (the period's title and narration on it). False if
        // it can't now: the map is then redrawn at once.
        public static System.Func<GeologicalAge, System.Collections.IEnumerator, bool> NewPeriodScreen;
        // A redraw is waiting for its screen or under way behind it (the computer players and the autosave wait for it)
        public bool RedrawPending { get; private set; }

        // Re-dress for a new period, or the same one when its climate has moved enough
        private void OnTimeChanged()
        {
            if (cells == null || AgeManager.Instance == null || RedrawPending) return;
            var age = AgeManager.Instance.CurrentAge;
            if (age == DisplayedAge && (!RedrawWithinPeriod || !NeedsRedraw(age))) return;
            if (age == DisplayedAge && Application.isPlaying && CoverRedraw != null && !TurnManager.Restoring)
            {
                RedrawPending = true;
                if (CoverRedraw(RedrawCovered)) return;
                RedrawPending = false;
            }
            if (age != DisplayedAge && Application.isPlaying && NewPeriodScreen != null && !TurnManager.Restoring)
            {
                RedrawPending = true;
                if (NewPeriodScreen(age, RedrawSteps(age))) return;
                RedrawPending = false;
            }
            Redraw(age);
        }

        // Redraw for a new period over many frames: DressSteps with the frame given back every
        // `budget` seconds, as a new game's map is made (GenerateSteps). The map counts as being
        // built (IsGenerated false) until it is whole; then the groups are put back (TerrainChanged).
        private System.Collections.IEnumerator RedrawSteps(GeologicalAge age, float budget = 0.04f)
        {
            TerrainChanging?.Invoke();
            building = true;
            int frames = 0; float longest = 0f, since = Time.realtimeSinceStartup;
            try
            {
                var dress = DressSteps(age);
                while (dress.MoveNext())
                    if (Time.realtimeSinceStartup - since > budget)
                    {
                        frames++; longest = Mathf.Max(longest, Time.realtimeSinceStartup - since);
                        yield return null;
                        since = Time.realtimeSinceStartup;
                    }
            }
            finally { building = false; RedrawPending = false; }
            Debug.Log($"[HexGrid] Map now shows the {age} at {DisplayedMillionYearsAgo:0.#} Ma (over {frames + 1} frames, longest step {longest * 1000f:0} ms)");
            TerrainChanged?.Invoke();
        }

        // Within a period: only when the climate has moved enough, and only if a tile would show it
        private bool NeedsRedraw(GeologicalAge age)
        {
            var now = ConditionsFor(age);
            return EarthHistory.Differs(DisplayedConditions, now) && WorldGenerator.WouldReshape(cells, now);
        }

        private void RedrawCovered()
        {
            RedrawPending = false;
            if (cells == null || AgeManager.Instance == null) return;
            var age = AgeManager.Instance.CurrentAge;
            if (age == DisplayedAge && !NeedsRedraw(age)) return;
            Redraw(age);
        }

        private void Redraw(GeologicalAge age)
        {
            TerrainChanging?.Invoke(); // before the tiles change (UI/ClimateNotice compares)
            DressForAge(age);
            Debug.Log($"[HexGrid] Map now shows the {age} at {DisplayedMillionYearsAgo:0.#} Ma");
            TerrainChanged?.Invoke();
        }

        private void CountShares()
        {
            int all = 0, land = 0, desert = 0, vegetated = 0, forest = 0, tundra = 0, ice = 0, volcanoes = 0;
            foreach (var c in cells)
            {
                if (c?.Terrain == null) continue;
                all++;
                if (c.Feature == TerrainFeature.Volcano) volcanoes++;
                if (c.IsWater) continue;
                land++;
                var k = c.Terrain.kind;
                if (k == TerrainKind.Desert) desert++;
                // tundra and ice by climate (Biome): before tundra plants existed it is drawn as fern prairie
                if (c.Biome == TerrainKind.Tundra) tundra++;
                if (c.Biome == TerrainKind.IceSheet || k == TerrainKind.IceSheet) ice++;
                if (c.IsForest || c.Feature == TerrainFeature.Jungle) forest++;
                if (c.Plants.Count > 0 || c.IsForest || c.Feature == TerrainFeature.Jungle) vegetated++;
            }
            float L = Mathf.Max(1, land);
            Shares = new WorldShares
            {
                Land = land / (float)Mathf.Max(1, all),
                Desert = desert / L, Vegetated = vegetated / L, Forest = forest / L, Tundra = tundra / L, Ice = ice / L,
                Volcanoes = volcanoes,
            };
        }
    }
}
