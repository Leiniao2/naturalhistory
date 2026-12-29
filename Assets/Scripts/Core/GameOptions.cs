using System;
using UnityEngine;

namespace NaturalHistory.Core
{
    // The choices made when starting a game (New Game screen), kept in its save
    [Serializable]
    public struct GameSettings
    {
        public int landTier;    // index into GameOptions.LandShares
        public int lengthTier;  // index into GameOptions.LengthTables
        public string startAge; // GeologicalAge name
        // By name, so saves from before these existed (no value) read as the defaults
        public string mapSize;    // GameOptions.MapSizeNames
        public string difficulty; // GameOptions.DifficultyNames
        public string disasters;  // GameOptions.DisasterNames
        public int lengthTable;   // 1: lengthTier on today's table; 0: saves from before (GameOptions.FromSave)
        public int landTable;     // 1: landTier on today's shares (30-70 %); 0: saves from before, 20-60 % (GameOptions.FromSave)

        public static GameSettings Default => new() { landTier = 2, landTable = 1, lengthTier = 2, lengthTable = 1, startAge = nameof(GeologicalAge.Ediacaran),
                                                      mapSize = "Medium", difficulty = "Normal", disasters = "Normal" };
    }

    // Current game's settings and the ones the New Game screen will start with (Next)
    public static class GameOptions
    {
        // Map size and land area share one scale of words (SizeNames)
        public static readonly string[] SizeNames   = { "Tiny", "Small", "Medium", "Large", "Huge" };
        public static readonly string[] LandNames   = { "Tiny", "Small", "Normal", "Large", "Huge" };
        public static readonly float[]  LandShares  = { 0.3f, 0.4f, 0.5f, 0.6f, 0.7f }; // share of the map that is land today (Normal = 50 %)

        // Turns in each period (Ediacaran first), one table per game length, each one Standard (all multiples of 5) scaled exactly: the tier's total is a multiple of
        // 60 (180=×3, 240=×4, 300=×5, 480=×8, 600=×10 of 60), so every period scales with no rounding. The periods the game
        // is most fun in (Cambrian, Devonian, Permian to Cretaceous) get the most turns, the last three fewer;
        // none is more than twice another. Standard is also the table in ages.json.
        // The sixth, with no name, is the old Epic (×3 Standard), kept for saves made with it (FromSave)
        public static readonly string[] LengthNames = { "Very fast", "Fast", "Standard", "Long", "Epic" };
        public static readonly int[][] LengthTables =
        {
            new[] { 9, 15, 12, 9, 18, 12, 18, 18, 18, 18, 12, 9, 12 }, // 180
            new[] { 12, 20, 16, 12, 24, 16, 24, 24, 24, 24, 16, 12, 16 }, // 240
            new[] { 15, 25, 20, 15, 30, 20, 30, 30, 30, 30, 20, 15, 20 }, // 300
            new[] { 24, 40, 32, 24, 48, 32, 48, 48, 48, 48, 32, 24, 32 }, // 480
            new[] { 30, 50, 40, 30, 60, 40, 60, 60, 60, 60, 40, 30, 40 }, // 600
        };
        public const int DefaultLength = 2;

        // Map size: columns × rows of hexes, and how many players it suits (a suggestion, not a limit)
        public static readonly string[]     MapSizeNames = SizeNames; // saves naming "Standard" (now Medium) fall back to the default tier, the same one
        public static readonly Vector2Int[] MapSizes     = { new(44, 26), new(56, 34), new(68, 42), new(84, 50), new(100, 60) };
        public static readonly int[]        MapPlayers   = { 4, 6, 8, 12, 16 };
        public const int DefaultMapSize = 2;

        // Difficulty: the EP you start with and earn each turn, and how hard rival and wild animals
        // hit yours (CombatStats damage, see Combat.Damage)
        public static readonly string[] DifficultyNames  = { "Easy", "Normal", "Hard", "Brutal" };
        public static readonly float[]  StartPointShares = { 1.5f, 1f, 0.75f, 0.5f };
        public static readonly float[]  IncomeShares     = { 1.25f, 1f, 0.85f, 0.7f };
        public static readonly float[]  FoeDamageShares  = { 0.8f, 1f, 1.15f, 1.3f };
        public const int DefaultDifficulty = 1;

        // Natural disasters (NaturalEvents): the chance each turn that one strikes
        public static readonly string[] DisasterNames   = { "Rare", "Normal", "Frequent" };
        public static readonly float[]  DisasterChances = { 0.2f, 0.4f, 0.65f };
        public const int DefaultDisasters = 1;

        public static int MapSizeTier(GameSettings s)    => Index(MapSizeNames, s.mapSize, DefaultMapSize);
        public static int DisasterTier(GameSettings s)   => Index(DisasterNames, s.disasters, DefaultDisasters);
        public static int DifficultyTier(GameSettings s) => Index(DifficultyNames, s.difficulty, DefaultDifficulty);
        private static int Index(string[] names, string name, int fallback)
        {
            int i = Array.IndexOf(names, name);
            return i >= 0 ? i : fallback;
        }

        public static Vector2Int MapSize(GameSettings s) => MapSizes[MapSizeTier(s)];
        public static float StartPointShare => StartPointShares[DifficultyTier(Current)];
        public static float IncomeShare     => IncomeShares[DifficultyTier(Current)];
        public static float FoeDamageShare  => FoeDamageShares[DifficultyTier(Current)];
        public static float DisasterChance  => DisasterChances[DisasterTier(Current)];

        public static GameSettings Current = GameSettings.Default;
        public static GameSettings Next    = GameSettings.Default;

        public static float LandShare    => LandShares[Mathf.Clamp(Current.landTier, 0, LandShares.Length - 1)];
        // Each period's turns for a length tier (the unnamed tier past the table: ×3 Standard)
        public static int[] TurnsPerAge(int tier)
        {
            tier = Mathf.Max(0, tier);
            if (tier < LengthTables.Length) return LengthTables[tier];
            var t = (int[])LengthTables[DefaultLength].Clone();
            for (int i = 0; i < t.Length; i++) t[i] *= 3;
            return t;
        }

        public static GeologicalAge StartAge =>
            Enum.TryParse(Current.startAge, true, out GeologicalAge a) ? a : GeologicalAge.Ediacaran;

        // Until the Devonian life is mostly in the sea: games starting then begin on the seabed, in
        // the layer under sea level; from the Devonian on they begin on the surface. (The surface
        // can be shown from the Silurian on, see UnderView.SurfaceOpen.)
        public static bool StartsUnderSea(GeologicalAge age) => age < GeologicalAge.Devonian;

        // Saves from before these settings existed: the defaults (Normal land, the base table). Saves
        // from before today's length table: their tier moved to the one with the same factor (the old
        // Fast ×1 is now Standard, Standard ×1.5 Long, Long ×2 Epic, the old Epic ×3 the unnamed tier),
        // so the game keeps its periods
        public static GameSettings FromSave(GameSettings saved, bool present)
        {
            if (!present) return new GameSettings { landTier = 2, landTable = 1, lengthTier = DefaultLength, lengthTable = 1, startAge = nameof(GeologicalAge.Ediacaran) };
            if (saved.landTable < 1) // the old shares were 20-60 %: each tier moves to the one with the same share (the old 20 % to the new 30 %)
            {
                saved.landTier = Mathf.Max(0, saved.landTier - 1);
                saved.landTable = 1;
            }
            if (saved.lengthTable < 1)
            {
                saved.lengthTier = saved.lengthTier switch { 0 => 0, 1 => 2, 2 => 3, 3 => 4, _ => 5 };
                saved.lengthTable = 1;
            }
            return saved;
        }
    }
}
