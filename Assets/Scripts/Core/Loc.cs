using System;
using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.Core
{
    // Game text translation. The English text is the key: everything shown on screen goes through
    // Loc.T("End Turn") or Loc.F("Turn {0}", turn), and data names too (Loc.T(age.displayName)).
    // Translations live in Resources/Localization/<code>.json; text missing there stays English.
    // "Upkeep@@map filter": the same English word in a place that needs its own wording in some
    // languages (a short one for the map filters' buttons): that entry if the language has one,
    // else the word's own translation; English shows the word.
    public static class Loc
    {
        public const string Context = "@@";

        public static readonly (string code, string name)[] Languages =
        {
            ("en", "English"),
            ("zh", "中文"),
            ("ja", "日本語"),
            ("ko", "한국어"),
            ("fr", "Français"),
            ("it", "Italiano"),
            ("es", "Español"),
            ("pt", "Português"),
            ("ru", "Русский"),
            ("de", "Deutsch"),
        };

        private const string PrefKey = "language";

        public static event Action Changed;

        public static string Current
        {
            get { EnsureLoaded(); return current; }
        }

        private static string current;
        private static Dictionary<string, string> table;

        public static string T(string english)
        {
            if (string.IsNullOrEmpty(english)) return english;
            EnsureLoaded();
            if (table != null && table.TryGetValue(english, out var text) && !string.IsNullOrEmpty(text)) return text;
            int context = english.IndexOf(Context, StringComparison.Ordinal);
            if (context > 0) return T(english.Substring(0, context)); // no wording of its own here: the word's
#if UNITY_EDITOR || DEVELOPMENT_BUILD
            LocAudit.Miss(english, current);
#endif
            return english;
        }

        // English format string with {0}, {1}... placeholders, translated then filled in
        public static string F(string englishFormat, params object[] args)
        {
            var format = T(englishFormat);
            try { return string.Format(format, args); }
            catch (FormatException) { return string.Format(englishFormat, args); } // a broken translation
        }

        public static void SetLanguage(string code)
        {
            if (Array.FindIndex(Languages, l => l.code == code) < 0) code = "en";
            if (code == current && table != null) return;
            PlayerPrefs.SetString(PrefKey, code);
            PlayerPrefs.Save();
            Load(code);
            Changed?.Invoke();
        }

        private static void EnsureLoaded()
        {
            if (current != null) return;
            Load(PlayerPrefs.GetString(PrefKey, FromSystem()));
        }

        private static void Load(string code)
        {
            current = code;
            table = new Dictionary<string, string>();
            if (code == "en") return;
            // the base game's translations, then each content pack's (Data/ContentPacks)
            var files = NaturalHistory.Data.ContentPacks.Layers<LocFile>($"Localization/{code}");
            if (files.Count == 0) { Debug.LogWarning($"[Loc] Resources/Localization/{code}.json not found."); return; }
            foreach (var file in files)
            {
                var before = new HashSet<string>(table.Keys); // a pack can't change the base game's text
                foreach (var e in file.entries ?? new List<LocEntry>())
                    if (!string.IsNullOrEmpty(e.k) && !before.Contains(e.k)) table[e.k] = e.v;
            }
        }

        private static string FromSystem() => Application.systemLanguage switch
        {
            SystemLanguage.Chinese or SystemLanguage.ChineseSimplified or SystemLanguage.ChineseTraditional => "zh",
            SystemLanguage.Japanese   => "ja",
            SystemLanguage.Korean     => "ko",
            SystemLanguage.French     => "fr",
            SystemLanguage.Italian    => "it",
            SystemLanguage.Spanish    => "es",
            SystemLanguage.Portuguese => "pt",
            SystemLanguage.Russian    => "ru",
            SystemLanguage.German     => "de",
            _                         => "en",
        };

        [Serializable] private class LocEntry { public string k; public string v; }
        [Serializable] private class LocFile { public List<LocEntry> entries; }
    }
}
