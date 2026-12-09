using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEngine;
#if STEAMWORKS_ENABLED
using Steamworks;
#endif

namespace NaturalHistory.Data
{
    // Content packs (docs/dlc-plan.md): the base game, whose data and art are in Resources, and
    // each DLC the player has, a folder StreamingAssets/Packs/<id>/ that Steam installs only for
    // its owners:
    //   pack.json                       id, name, steamAppId, order, version
    //   Data/species.json ...           more records for the base game's data files (same format)
    //   Data/patches.json               additions to base records (GameDataLoader: SpeciesPatch)
    //   Localization/<lang>.json        more translations
    //   bundles/<Windows|Mac|Linux>/<id>  an AssetBundle of its models and portraits, each named
    //                                   by its Resources-style path ("Models/Species/Foo", "Portraits/foo_bar")
    // Packs only add: a record whose id is already taken is skipped, so the base game is the same
    // with or without them. With no Packs folder everything reads straight from Resources, as before.
    public static class ContentPacks
    {
        public const string Base = "base";

        [Serializable]
        public class Pack
        {
            public string id;
            public string name;        // English; a Loc key
            public uint steamAppId;    // the DLC's App ID; 0 = always on (a test pack)
            public int order;          // packs load in this order (then by id)
            public int version = 1;
            [NonSerialized] public string folder;
            [NonSerialized] public AssetBundle bundle;
            [NonSerialized] public bool bundleTried;
        }

        public static string Root => Path.Combine(Application.streamingAssetsPath, "Packs");

        private static List<Pack> enabled;
        private static Dictionary<string, Pack> installed; // every pack folder, owned or not

        // The packs this game uses, in load order (not counting the base game)
        public static IReadOnlyList<Pack> Enabled { get { Find(); return enabled; } }

        // "base" and the enabled packs' ids: what a save records (SaveData.packs)
        public static List<string> EnabledIds() => new List<string> { Base }.Concat(Enabled.Select(p => p.id)).ToList();

        public static bool IsEnabled(string id) => id == Base || Enabled.Any(p => p.id == id);

        // The ones of `ids` this game doesn't have (a save from a game with a DLC not owned here)
        public static List<string> Missing(IEnumerable<string> ids) =>
            ids == null ? new List<string>() : ids.Where(id => !string.IsNullOrEmpty(id) && !IsEnabled(id)).Distinct().ToList();

        // A pack's name for the player (its id if it isn't installed)
        public static string NameOf(string id)
        {
            Find();
            return installed.TryGetValue(id, out var p) && !string.IsNullOrEmpty(p.name) ? p.name : id;
        }

        private static void Find()
        {
            if (enabled != null) return;
            enabled = new List<Pack>();
            installed = new Dictionary<string, Pack>();
            if (!Directory.Exists(Root)) return;
            foreach (var dir in Directory.GetDirectories(Root))
            {
                var file = Path.Combine(dir, "pack.json");
                if (!File.Exists(file)) continue;
                Pack p;
                try { p = JsonUtility.FromJson<Pack>(File.ReadAllText(file)); }
                catch (Exception e) { Debug.LogError($"[ContentPacks] {file}: {e.Message}"); continue; }
                if (p == null || string.IsNullOrEmpty(p.id) || p.id == Base || installed.ContainsKey(p.id)) continue;
                p.folder = dir;
                installed[p.id] = p;
                if (Owned(p)) enabled.Add(p);
                else Debug.Log($"[ContentPacks] {p.id} is installed but not owned; left out.");
            }
            enabled.Sort((a, b) => a.order != b.order ? a.order.CompareTo(b.order) : string.CompareOrdinal(a.id, b.id));
            if (enabled.Count > 0) Debug.Log($"[ContentPacks] Packs: {string.Join(", ", enabled.Select(p => p.id))}");
        }

        // Steam installs a DLC's depot only for its owners, so an installed folder is owned; with
        // Steam running, ask it as well
        private static bool Owned(Pack p)
        {
#if STEAMWORKS_ENABLED
            var steam = NaturalHistory.Steam.SteamManager.Instance;
            if (p.steamAppId != 0 && steam != null && steam.IsSteamInitialized)
                return SteamApps.BIsDlcInstalled(new AppId_t(p.steamAppId));
#endif
            return true;
        }

        // The texts of a data file: the base game's (Resources/<path>) first, then each pack's
        // (Packs/<id>/<path>.json). E.g. Texts("Data/species"), Texts("Localization/zh").
        public static List<string> Texts(string path)
        {
            var texts = new List<string>();
            var asset = Resources.Load<TextAsset>(path);
            if (asset != null) texts.Add(asset.text);
            foreach (var p in Enabled)
            {
                var file = Path.Combine(p.folder, path + ".json");
                if (!File.Exists(file)) continue;
                try { texts.Add(File.ReadAllText(file)); }
                catch (Exception e) { Debug.LogError($"[ContentPacks] {file}: {e.Message}"); }
            }
            return texts;
        }

        // The same, each read into T (unreadable ones left out)
        public static List<T> Layers<T>(string path) where T : class
        {
            var layers = new List<T>();
            foreach (var text in Texts(path))
            {
                try { var t = JsonUtility.FromJson<T>(text); if (t != null) layers.Add(t); }
                catch (Exception e) { Debug.LogError($"[ContentPacks] Could not parse {path}.json: {e.Message}"); }
            }
            return layers;
        }

        // Only the packs' texts of a file (for files the base game doesn't have, like Data/patches)
        public static List<T> PackLayers<T>(string path) where T : class
        {
            var layers = new List<T>();
            foreach (var p in Enabled)
            {
                var file = Path.Combine(p.folder, path + ".json");
                if (!File.Exists(file)) continue;
                try { var t = JsonUtility.FromJson<T>(File.ReadAllText(file)); if (t != null) layers.Add(t); }
                catch (Exception e) { Debug.LogError($"[ContentPacks] Could not parse {file}: {e.Message}"); }
            }
            return layers;
        }

        // An asset by its Resources path: from the base game, else from a pack's bundle. Use it for
        // everything a species can bring (models, their _N and _Hero, portraits).
        public static T Load<T>(string path) where T : UnityEngine.Object
        {
            if (string.IsNullOrEmpty(path)) return null;
            var asset = Resources.Load<T>(path);
            if (asset != null) return asset;
            foreach (var p in Enabled)
            {
                var bundle = BundleOf(p);
                if (bundle != null && bundle.Contains(path))
                {
                    asset = bundle.LoadAsset<T>(path);
                    if (asset != null) return asset;
                }
            }
            return null;
        }

        private static AssetBundle BundleOf(Pack p)
        {
            if (p.bundleTried) return p.bundle;
            p.bundleTried = true;
            var file = Path.Combine(p.folder, "bundles", Platform, p.id);
            if (File.Exists(file)) p.bundle = AssetBundle.LoadFromFile(file);
            if (File.Exists(file) && p.bundle == null) Debug.LogError($"[ContentPacks] Could not load {file}");
            return p.bundle;
        }

        public static string Platform => Application.platform switch
        {
            RuntimePlatform.WindowsPlayer or RuntimePlatform.WindowsEditor => "Windows",
            RuntimePlatform.OSXPlayer or RuntimePlatform.OSXEditor         => "Mac",
            _                                                              => "Linux",
        };
    }
}
