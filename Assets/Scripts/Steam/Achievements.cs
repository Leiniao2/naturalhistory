using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Players;
using NaturalHistory.Progression;
using NaturalHistory.Territory;
using NaturalHistory.World;
using UnityEngine;
#if STEAMWORKS_NET
using Steamworks;
#endif

namespace NaturalHistory.Steam
{
    // Steam achievements (steam/achievements.md lists them, tools/steam/achievements.py makes their
    // names, descriptions and icons for Steamworks). Only the human player earns them:
    //   PERIOD_<AGE>      still have animals when that period ends (the Quaternary: reach the present day)
    //   REALM_<FACTION>   win a game as that realm (factions.json, the base game's)
    //   WIN_<KIND>        win by Supreme Wisdom, Total Dominion, Living Wonders or Whole Earth
    //   MAP_<SIZE>        win on that map size
    //   DIFF_<LEVEL>      win on that difficulty or a harder one
    //   WONDER_FIRST, WONDER_<ID>, WONDER_ALL   a wonder; that wonder; every wonder, over any number of games
    //   BIOWORK_FIRST, BIOWORK_ALL              a biowork; every kind of biowork, over any number of games
    //   CONQUER_FIRST     take a rival's cradle
    // What is earned is also kept in <persistentDataPath>/achievements.json, so it counts without
    // Steam too and is handed to Steam once it is there; the wonders and biowork kinds already had
    // carry the "every one" achievements from game to game.
    public class Achievements : MonoBehaviour
    {
        public static Achievements Instance { get; private set; }

        public static event Action<string> Unlocked; // an achievement earned now (its id)

        [Serializable]
        private class Record
        {
            public List<string> unlocked = new();
            public List<string> wonders = new();  // wonder ids brought about, in any game
            public List<string> bioworks = new(); // biowork kinds built, in any game
        }

        private Record record = new();
        private static string FilePath => Path.Combine(Application.persistentDataPath, "achievements.json");
        private AgeManager ages;   // the one subscribed to (it comes and goes with the game scene)
        private bool synced;       // handed to Steam since it started

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            if (Instance == null) new GameObject("Achievements").AddComponent<Achievements>();
        }

        private void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
            DontDestroyOnLoad(gameObject);
            Load();
            Victory.Won                += OnWon;
            Victory.WonderReached      += OnWonder;
            Bioworks.Built             += OnBuilt;
            TerritoryManager.Conquered += OnConquered;
        }

        private void OnDestroy()
        {
            if (Instance != this) return;
            Victory.Won                -= OnWon;
            Victory.WonderReached      -= OnWonder;
            Bioworks.Built             -= OnBuilt;
            TerritoryManager.Conquered -= OnConquered;
            Watch(null);
            Instance = null;
        }

        private void Update()
        {
            if (ages != AgeManager.Instance) Watch(AgeManager.Instance);
            if (!synced && SteamManager.Instance != null && SteamManager.Instance.IsSteamInitialized) SyncWithSteam();
        }

        private void Watch(AgeManager next)
        {
            if (ages != null) { ages.OnAgeTransition -= OnAgeTransition; ages.TimeChanged -= OnTimeChanged; }
            ages = next;
            if (ages != null) { ages.OnAgeTransition += OnAgeTransition; ages.TimeChanged += OnTimeChanged; }
        }

        // ---------- Ids ----------

        public static string Id(string prefix, string name) =>
            prefix + "_" + new string((name ?? "").ToUpperInvariant().Select(c => char.IsLetterOrDigit(c) ? c : '_').ToArray());

        public const string WonderFirst = "WONDER_FIRST", WonderAll = "WONDER_ALL";
        public const string BioworkFirst = "BIOWORK_FIRST", BioworkAll = "BIOWORK_ALL";
        public const string ConquerFirst = "CONQUER_FIRST";

        // Every achievement, in the order steam/achievements.md lists them
        public static List<string> AllIds()
        {
            if (GameDataLoader.Factions == null) GameDataLoader.Initialize();
            var ids = new List<string>();
            ids.AddRange(Enum.GetNames(typeof(GeologicalAge)).Select(a => Id("PERIOD", a)));
            ids.AddRange(GameDataLoader.Factions.Select(f => Id("REALM", f.id)));
            ids.AddRange(new[] { VictoryKind.Wisdom, VictoryKind.Dominion, VictoryKind.Wonders, VictoryKind.Panorama }.Select(k => Id("WIN", k.ToString())));
            ids.AddRange(GameOptions.MapSizeNames.Select(s => Id("MAP", s)));
            ids.AddRange(GameOptions.DifficultyNames.Select(d => Id("DIFF", d)));
            ids.Add(WonderFirst);
            ids.AddRange(Victory.AllWonders.Select(w => Id("WONDER", w.id)));
            ids.Add(WonderAll);
            ids.Add(BioworkFirst);
            ids.Add(BioworkAll);
            ids.Add(ConquerFirst);
            return ids;
        }

        public bool Has(string id) => record.unlocked.Contains(id);

        // ---------- What earns them ----------

        private static Player Human => PlayerManager.Instance?.Human;

        private static bool Alive(Player p) =>
            p != null && SpeciesColonies.Instance != null && SpeciesColonies.Instance.Groups.Any(g => g != null && g.Owner == p);

        // A period ends with the human's animals still on the map
        private void OnAgeTransition(GeologicalAge from, GeologicalAge to)
        {
            if (!TurnManager.Restoring && Alive(Human)) Unlock(Id("PERIOD", from.ToString()));
        }

        // The last one, the Quaternary, ends at the present day
        private void OnTimeChanged()
        {
            if (ages != null && ages.IsPresentDay && !TurnManager.Restoring && Alive(Human))
                Unlock(Id("PERIOD", nameof(GeologicalAge.Quaternary)));
        }

        private void OnWon(Player p, VictoryKind kind)
        {
            if (p == null || !p.IsHuman) return;
            Unlock(Id("WIN", kind.ToString()));
            if (p.Faction != null) Unlock(Id("REALM", p.Faction.id));
            var settings = GameOptions.Current;
            Unlock(Id("MAP", GameOptions.MapSizeNames[GameOptions.MapSizeTier(settings)]));
            for (int d = GameOptions.DifficultyTier(settings); d >= 0; d--) // this difficulty and every easier one
                Unlock(Id("DIFF", GameOptions.DifficultyNames[d]));
        }

        private void OnWonder(Player p, WonderDefinition w)
        {
            if (p == null || !p.IsHuman || w == null || TurnManager.Restoring) return;
            Unlock(WonderFirst);
            Unlock(Id("WONDER", w.id));
            if (!record.wonders.Contains(w.id)) { record.wonders.Add(w.id); Save(); }
            CheckAll();
        }

        private void OnBuilt(Biowork work)
        {
            if (work?.Owner == null || !work.Owner.IsHuman || work.Definition == null || TurnManager.Restoring) return;
            Unlock(BioworkFirst);
            if (!record.bioworks.Contains(work.Definition.id)) { record.bioworks.Add(work.Definition.id); Save(); }
            CheckAll();
        }

        private void OnConquered(Player owner, Player by, bool cradle)
        {
            if (cradle && by != null && by.IsHuman && owner != by && !TurnManager.Restoring) Unlock(ConquerFirst);
        }

        // The "every one" achievements, over all games
        private void CheckAll()
        {
            if (Victory.AllWonders.Count > 0 && Victory.AllWonders.All(w => record.wonders.Contains(w.id))) Unlock(WonderAll);
            if (Bioworks.All.Count > 0 && Bioworks.All.All(b => record.bioworks.Contains(b.id))) Unlock(BioworkAll);
        }

        // ---------- Unlocking, saving, Steam ----------

        public void Unlock(string id)
        {
            if (string.IsNullOrEmpty(id) || record.unlocked.Contains(id)) return;
            record.unlocked.Add(id);
            Save();
            Debug.Log($"[Achievements] {id}");
            SetOnSteam(id, store: true);
            Unlocked?.Invoke(id);
        }

        // What Steam has and this machine doesn't (another computer), and the other way round
        private void SyncWithSteam()
        {
            synced = true;
#if STEAMWORKS_NET
            bool changed = false, toStore = false;
            foreach (var id in AllIds())
            {
                if (!SteamUserStats.GetAchievement(id, out bool achieved)) continue; // not set up in Steamworks
                bool here = record.unlocked.Contains(id);
                if (achieved && !here) { record.unlocked.Add(id); changed = true; }
                else if (!achieved && here) { SteamUserStats.SetAchievement(id); toStore = true; }
            }
            foreach (var w in Victory.AllWonders) // a wonder's own achievement counts toward all of them
                if (record.unlocked.Contains(Id("WONDER", w.id)) && !record.wonders.Contains(w.id)) { record.wonders.Add(w.id); changed = true; }
            if (toStore) SteamUserStats.StoreStats();
            if (changed) Save();
            CheckAll();
#endif
        }

        private static void SetOnSteam(string id, bool store)
        {
#if STEAMWORKS_NET
            if (SteamManager.Instance == null || !SteamManager.Instance.IsSteamInitialized) return;
            SteamUserStats.SetAchievement(id);
            if (store) SteamUserStats.StoreStats();
#endif
        }

        private void Load()
        {
            try
            {
                if (File.Exists(FilePath)) record = JsonUtility.FromJson<Record>(File.ReadAllText(FilePath)) ?? new Record();
            }
            catch (Exception e) { Debug.LogWarning($"[Achievements] Could not read {FilePath}: {e.Message}"); record = new Record(); }
        }

        private void Save()
        {
            try { File.WriteAllText(FilePath, JsonUtility.ToJson(record, true)); }
            catch (Exception e) { Debug.LogWarning($"[Achievements] Could not write {FilePath}: {e.Message}"); }
        }
    }
}
