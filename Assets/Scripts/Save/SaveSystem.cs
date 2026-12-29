using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Progression;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.Save
{
    // Everything needed to resume a game. The map is stored as seed + size and regenerated
    // on load (WorldGenerator is deterministic); add per-cell changes here once cells can change.
    [Serializable]
    public class SaveData
    {
        public const int CurrentVersion = 2; // 2: packs

        public int version = CurrentVersion;
        public string savedAtUtc;          // ISO 8601

        public int mapWidth;
        public int mapHeight;
        public int worldSeed;
        public int mapGenerator;           // WorldGenerator.Version the map was made with (0: older saves, seas not joined)
        public float mapMillionYearsAgo = -1f; // the date the map's climate was drawn for (-1: older saves)

        public int playerCol = -1;         // human player's unit
        public int playerRow = -1;

        public List<PlayerSetup> players = new(); // empty in saves from before players existed

        public GameSettings settings;      // New Game choices: land area, game length, starting period
        public bool hasSettings;           // false in saves from before them (defaults then)

        public int turn;                   // 0 when no TurnManager is running
        public string age;                 // GeologicalAge name (informational; restored from turn)

        public int evolutionPoints;
        public List<string> discovered;         // species the human player has seen (ProgressionManager); null in older saves
        public List<string> morphology = new(); // focused species' items (saves before per-species trees: the only ones)
        public List<string> ethology   = new();

        // Evolution (see EvolutionManager); empty in older saves
        public List<SpeciesTraitsSave> speciesTraits = new();
        public List<CopySave> copies = new();
        public List<WildSave> wild = new();     // wild groups born during the game (WildBirths)
        public List<string> evolved = new();    // "player:from>to" links each player has used (older saves: "from>to", the human's)
        public string focusSpecies;
        public List<string> everOwned;          // species the human player has ever had (EvolutionManager: Reappear); null in older saves
        public List<int> aiPoints;
        public List<string> discoveries;        // grounds, plants and animals the human player has discovered (Progression/Discoveries); null in older saves              // each AI player's EP, by player index (Players/AiPlayers); null in older saves
        public string explored;                 // tiles the human player has explored on the surface and in the sky, a bit per tile (FogOfWar); null in older saves
        public string exploredUnder;            // ... and in the layer under sea level (FogOfWar); null in older saves, which explored both at once
        public string exploredSky;              // ... and in the sky; null in older saves, whose sky saw with the surface
        public List<string> exploredByRivals;   // what each computer player has explored, "player:surface:under" (FogOfWar); null in older saves
        public List<BioworkSave> bioworks;      // reefs, mounds, nests… built (World/Bioworks); null in older saves
        public List<BurntSave> burnt;           // land a wildfire has burnt, and the turns until it grows back (World/BurntLand); null in older saves
        public List<StormTraceSave> stormTraces; // snow or dust a storm left on the plants, and the turns it stays (World/StormTraces); null in older saves
        public List<CraterSave> craters;        // meteor craters on the land, and the turns until the plants grow back round them (World/MeteorCraters); null in older saves
        public List<TreeTaskSave> treeTasks;    // what each player's species have done toward their items' tasks (Progression/TreeTasks); null in older saves
        public List<string> wonders;            // biological wonders each player brought about, "player:wonder:turn" (Progression/Victory); null in older saves
        public string winner;                   // "player:kind" once someone has won (Progression/Victory); null until then
        public List<string> packs;              // content packs the game was played with: "base" and DLC ids (Data/ContentPacks); null before version 2 (the base game only)

        public DateTime SavedAt => DateTime.TryParse(savedAtUtc, null, System.Globalization.DateTimeStyles.RoundtripKind, out var t) ? t.ToLocalTime() : DateTime.MinValue;
    }

    // A save file in the Saves folder, as the save/load lists show it
    public class SaveEntry
    {
        public string File;     // its name without ".json": what Save, Load and Delete take
        public bool IsAuto;     // written by the game at the start of a turn
        public SaveData Data;   // null if unreadable
        public DateTime SavedAt;
    }

    // JSON save files in {persistentDataPath}/Saves, as many as the player likes, each named by the
    // player (as in Civilization); the game's own autosaves, written at the start of every turn, are
    // autosave_<turn>.json, the newest AutosavesKept of them kept. Saves from the three-slot days
    // (slot1.json…, autosave.json) still list and load.
    public static class SaveSystem
    {
        public const int AutosavesKept = 10;
        public const string AutoPrefix = "autosave";

        public static string Folder => Path.Combine(Application.persistentDataPath, "Saves");
        private static string PathFor(string file) => Path.Combine(Folder, file + ".json");

        // The company name was Unity's default "DefaultCompany" until 2026-12-28, and the data folder
        // is named after it (.../<company>/Natural History), so saves and earned achievements written
        // before then are copied over once, never overwriting a file already in the new folder
        private const string OldCompany = "DefaultCompany";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        private static void CopyFromOldCompanyFolder()
        {
            try
            {
                string data = Application.persistentDataPath;
                string companyDir = Path.GetDirectoryName(data);
                if (string.IsNullOrEmpty(companyDir) || Path.GetFileName(companyDir) == OldCompany) return;
                string old = Path.Combine(Path.GetDirectoryName(companyDir) ?? "", OldCompany, Path.GetFileName(data));
                if (!Directory.Exists(old)) return;
                CopyMissing(Path.Combine(old, "Saves"), Folder, "*.json");
                CopyMissing(old, data, "achievements.json");
            }
            catch (Exception e) { Debug.LogWarning($"Couldn't copy the old saves over: {e.Message}"); }
        }

        private static void CopyMissing(string from, string to, string pattern)
        {
            if (!Directory.Exists(from)) return;
            foreach (var src in Directory.GetFiles(from, pattern))
            {
                string dst = Path.Combine(to, Path.GetFileName(src));
                if (System.IO.File.Exists(dst)) continue;
                Directory.CreateDirectory(to);
                System.IO.File.Copy(src, dst);
            }
        }

        // Every save in the folder, newest first
        public static List<SaveEntry> List()
        {
            var list = new List<SaveEntry>();
            if (!Directory.Exists(Folder)) return list;
            foreach (var path in Directory.GetFiles(Folder, "*.json"))
            {
                var file = Path.GetFileNameWithoutExtension(path);
                var data = PeekCached(path, file);
                list.Add(new SaveEntry
                {
                    File = file,
                    IsAuto = file.StartsWith(AutoPrefix, StringComparison.OrdinalIgnoreCase),
                    Data = data,
                    SavedAt = data != null && data.SavedAt != DateTime.MinValue ? data.SavedAt : System.IO.File.GetLastWriteTime(path),
                });
            }
            list.Sort((x, y) => y.SavedAt.CompareTo(x.SavedAt));
            return list;
        }

        // The most recently saved game (autosaves included), for Continue; null if there is none
        public static string Latest() => List().FirstOrDefault(e => e.Data != null)?.File;

        public static bool Exists(string file) => !string.IsNullOrEmpty(file) && System.IO.File.Exists(PathFor(file));

        // A name for a new save of the game being played: "<player> – <period> – Turn <n>"
        public static string SuggestedName()
        {
            var human = PlayerManager.Instance != null ? PlayerManager.Instance.Human : null;
            var parts = new List<string>();
            if (human != null && !string.IsNullOrEmpty(human.Name)) parts.Add(Loc.T(human.Name));
            if (AgeManager.Instance != null)
            {
                var id = AgeManager.Instance.CurrentAge.ToString();
                parts.Add(Loc.T(GameDataLoader.GetAge(id)?.displayName ?? id));
            }
            if (TurnManager.Instance != null && TurnManager.Instance.CurrentTurn > 0) parts.Add(Loc.F("Turn {0}", TurnManager.Instance.CurrentTurn));
            return Clean(parts.Count > 0 ? string.Join(" - ", parts) : "Save");
        }

        // A typed name made safe for a file name: no path or reserved characters, not empty, not
        // taken for an autosave
        public static string Clean(string name)
        {
            var bad = Path.GetInvalidFileNameChars().Concat(new[] { '/', '\\', ':', '*', '?', '"', '<', '>', '|' }).ToHashSet();
            var chars = (name ?? "").Trim().Select(c => bad.Contains(c) || char.IsControl(c) ? '_' : c).ToArray();
            var clean = new string(chars).Trim(' ', '.');
            if (clean.Length > 80) clean = clean.Substring(0, 80).TrimEnd(' ', '.');
            if (clean.Length == 0) clean = "Save";
            if (clean.StartsWith(AutoPrefix, StringComparison.OrdinalIgnoreCase)) clean = "_" + clean;
            return clean;
        }

        // The lists read every save each time a menu opens: a file not changed since is read once
        private static readonly Dictionary<string, (DateTime written, long size, SaveData data)> peeked = new();

        private static SaveData PeekCached(string path, string file)
        {
            var info = new FileInfo(path);
            if (peeked.TryGetValue(path, out var hit) && hit.written == info.LastWriteTimeUtc && hit.size == info.Length) return hit.data;
            var data = Peek(file);
            peeked[path] = (info.LastWriteTimeUtc, info.Length, data);
            return data;
        }

        // Reads a save without applying it (for the save/load list). Null if missing or unreadable.
        public static SaveData Peek(string file)
        {
            var path = PathFor(file);
            if (!System.IO.File.Exists(path)) return null;
            try { return JsonUtility.FromJson<SaveData>(System.IO.File.ReadAllText(path)); }
            catch (Exception e)
            {
                Debug.LogWarning($"[SaveSystem] Could not read {path}: {e.Message}");
                return null;
            }
        }

        // Saves the game under `name` (cleaned; an existing save of that name is replaced) and
        // returns the file name it went to, or null if it failed
        public static string Save(string name) => Write(Clean(name)) ? Clean(name) : null;

        // The start-of-turn autosave, dropping the oldest beyond AutosavesKept
        public static bool Autosave()
        {
            int turn = TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;
            if (!Write($"{AutoPrefix}_{turn:0000}")) return false;
            foreach (var old in List().Where(e => e.IsAuto).Skip(AutosavesKept).ToList()) Delete(old.File);
            return true;
        }

        private static bool Write(string file)
        {
            var data = Capture();
            if (data == null) return false;

            try
            {
                Directory.CreateDirectory(Folder);
                // Write to a temp file first so a crash mid-write can't corrupt the existing save
                var path = PathFor(file);
                var tmp  = path + ".tmp";
                System.IO.File.WriteAllText(tmp, JsonUtility.ToJson(data, true));
                if (System.IO.File.Exists(path)) System.IO.File.Delete(path);
                System.IO.File.Move(tmp, path);
                Debug.Log($"[SaveSystem] Saved {path}");
                return true;
            }
            catch (Exception e)
            {
                Debug.LogError($"[SaveSystem] Save to {file} failed: {e.Message}");
                return false;
            }
        }

        public static bool Load(string file)
        {
            bool ok = false;
            var steps = LoadSteps(file, r => ok = r, float.PositiveInfinity);
            while (steps.MoveNext()) { }
            return ok;
        }

        // Load in steps, giving the frame back now and then while the map is rebuilt (the loading
        // screen runs it as a coroutine); `done` gets whether it worked
        public static System.Collections.IEnumerator LoadSteps(string file, Action<bool> done, float budget = 0.04f)
        {
            var data = Peek(file);
            if (data == null) { done(false); yield break; }
            if (data.version > SaveData.CurrentVersion)
            {
                Debug.LogError($"[SaveSystem] {file} is from a newer version ({data.version}).");
                done(false);
                yield break;
            }
            var missing = MissingPacks(data);
            if (missing.Count > 0)
            {
                // its species and their links aren't in this game: refuse rather than drop them
                Debug.LogError($"[SaveSystem] {file} needs content packs this game doesn't have: {string.Join(", ", missing)}.");
                done(false);
                yield break;
            }
            // nothing the load does is new: no tasks counted, items acquired, discoveries or rewards (TurnManager.Restoring)
            TurnManager.BeginRestoring();
            try
            {
                var apply = Apply(data, budget);
                while (apply.MoveNext()) yield return apply.Current;
            }
            finally { TurnManager.EndRestoring(); }
            Debug.Log($"[SaveSystem] Loaded {file} (seed {data.worldSeed}, turn {data.turn})");
            done(true);
        }

        // The DLC packs a save was played with that this game doesn't have (the save list shows them
        // and offers no Load)
        public static List<string> MissingPacks(SaveData data) => ContentPacks.Missing(data?.packs);

        public static void Delete(string file)
        {
            var path = PathFor(file);
            if (System.IO.File.Exists(path)) System.IO.File.Delete(path);
        }

        // Shows the Saves folder in Finder / Explorer
        public static void OpenFolder()
        {
            Directory.CreateDirectory(Folder);
            Application.OpenURL(new Uri(Folder).AbsoluteUri);
        }

        private static SaveData Capture()
        {
            var grid = HexGrid.Instance;
            if (grid == null || !grid.IsGenerated)
            {
                Debug.LogWarning("[SaveSystem] Nothing to save: no generated map.");
                return null;
            }

            var data = new SaveData
            {
                savedAtUtc = DateTime.UtcNow.ToString("o"),
                mapWidth   = grid.Width,
                mapHeight  = grid.Height,
                worldSeed  = grid.WorldSeed,
                mapGenerator = WorldGenerator.LastVersion,
                mapMillionYearsAgo = grid.DisplayedMillionYearsAgo,
                turn       = TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0,
                age        = AgeManager.Instance != null ? AgeManager.Instance.CurrentAge.ToString() : "",
                settings   = GameOptions.Current,
                hasSettings = true,
                packs      = ContentPacks.EnabledIds(),
            };

            if (PlayerManager.Instance != null) data.players = PlayerManager.Instance.CurrentSetups();

            var player = UnityEngine.Object.FindAnyObjectByType<PlayerBall>();
            if (player != null && player.Cell != null)
                (data.playerCol, data.playerRow) = player.Cell.Coordinates.ToOffsetCoordinates();

            var progression = ProgressionManager.Instance;
            if (progression != null)
            {
                data.evolutionPoints = progression.EvolutionPoints;
                data.discovered      = progression.Discovered.ToList();
                data.morphology = progression.Morphology.UnlockedIds.ToList();
                data.ethology   = progression.Ethology.UnlockedIds.ToList();
            }
            EvolutionManager.Instance?.Capture(data);
            data.aiPoints = Players.AiPlayers.Instance?.Capture();
            data.discoveries = Discoveries.Instance?.Capture();
            WildBirths.Instance?.Capture(data);
            data.explored = FogOfWar.Instance?.CaptureExplored();
            data.exploredUnder = FogOfWar.Instance?.CaptureExploredUnder();
            data.exploredSky = FogOfWar.Instance?.CaptureExploredSky();
            data.exploredByRivals = FogOfWar.Instance?.CaptureRivals();
            data.bioworks = Bioworks.Instance?.Capture();
            data.burnt = BurntLand.Instance?.Capture();
            data.stormTraces = StormTraces.Instance?.Capture();
            data.craters = MeteorCraters.Instance?.Capture();
            data.treeTasks = TreeTasks.Instance?.Capture();
            data.wonders = Victory.Instance?.Capture();
            data.winner = Victory.Instance?.CaptureWinner();
            return data;
        }

        private static System.Collections.IEnumerator Apply(SaveData data, float budget)
        {
            // The game's settings first: the land area shapes the regenerated map, the game length
            // how turns map onto dates
            GameOptions.Current = GameOptions.Next = GameOptions.FromSave(data.settings, data.hasSettings);
            AgeManager.Instance?.ReloadAges();

            // Before the map: PlayerManager places everyone when it is generated
            PlayerManager.Instance?.Restore(data.players);

            var grid = HexGrid.Instance;
            // the map is drawn for the date it showed when saved: within a period it is only redrawn
            // once the climate has moved enough, so the save's exact date could move the shore
            grid?.PinDate(Enum.TryParse(data.age, true, out GeologicalAge savedAge) ? savedAge : GeologicalAge.Ediacaran, Enum.TryParse(data.age, true, out GeologicalAge _) ? data.mapMillionYearsAgo : -1f);
            if (grid != null)
            {
                // Generated listeners (PlayerBall, camera) run inside this call; the map as the save's
                // generator made it
                WorldGenerator.NextVersion = data.mapGenerator;
                var generate = grid.GenerateSteps(data.mapWidth, data.mapHeight, data.worldSeed, budget);
                while (generate.MoveNext()) yield return generate.Current;

                var player = UnityEngine.Object.FindAnyObjectByType<PlayerBall>();
                var cell   = grid.GetCell(data.playerCol, data.playerRow);
                if (player != null && cell != null) player.PlaceAt(cell);
            }

            // The period, date and climate all follow from the turn number
            if (TurnManager.Instance != null && data.turn > 0)
                TurnManager.Instance.Restore(data.turn);
            grid?.PinDate(GeologicalAge.Ediacaran, -1f);
            // a game saved before the Devonian goes on on the seabed
            if (AgeManager.Instance != null) UnderView.Set(GameOptions.StartsUnderSea(AgeManager.Instance.CurrentAge));

            ProgressionManager.Instance?.Restore(data.evolutionPoints, data.morphology, data.ethology, data.discovered);
            EvolutionManager.Instance?.Restore(data); // after the map: puts the copies back on it
            Players.AiPlayers.Instance?.Restore(data.aiPoints);
            Discoveries.Instance?.Restore(data.discoveries);
            WildBirths.Instance?.Restore(data);       // and the wild groups
            Bioworks.Instance?.Restore(data.bioworks); // and the bioworks
            BurntLand.Instance?.Restore(data.burnt);   // and the burnt land
            StormTraces.Instance?.Restore(data.stormTraces); // and the snow or dust storms left on the plants
            MeteorCraters.Instance?.Restore(data.craters); // and the meteor craters
            FogOfWar.Instance?.RestoreExplored(data.explored, data.exploredUnder, data.exploredSky);
            FogOfWar.Instance?.RestoreRivals(data.exploredByRivals);
            TreeTasks.Instance?.Restore(data.treeTasks, data.turn); // the turn's own counts were in the save
            Victory.Instance?.Restore(data.wonders, data.winner);
        }
    }
}
