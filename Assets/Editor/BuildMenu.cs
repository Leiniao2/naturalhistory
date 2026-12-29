using System;
using System.Diagnostics;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;
using Debug = UnityEngine.Debug;

namespace NaturalHistory.Editor
{
    // One-click desktop builds into <project>/Builds/<Platform>/.
    // Also callable headless (Unity editor must be closed):
    //   Unity -batchmode -quit -projectPath <path> -executeMethod NaturalHistory.Editor.BuildMenu.BuildMacBatch
    // The Steam Mac build is signed and notarized right after it is built (BuildMacNotarized, or
    // tools/mac/build_notarized.sh from a terminal): tools/mac/notarize.sh, log in Builds/Mac/notarize.log
    public static class BuildMenu
    {
        const string BuildRoot = "Builds";

        [MenuItem("NaturalHistory/Build/Mac")]
        public static void BuildMacMenu() => BuildMac();

        [MenuItem("NaturalHistory/Build/Mac, signed and notarized (for Steam)")]
        public static void BuildMacNotarizedMenu()
        {
            if (BuildMac()) StartNotarize(wait: false);
        }

        [MenuItem("NaturalHistory/Build/Windows")]
        public static void BuildWindowsMenu() => BuildWindows();

        [MenuItem("NaturalHistory/Build/Mac and Windows")]
        public static void BuildAllMenu()
        {
            if (BuildMac()) BuildWindows();
        }

        // -executeMethod entry points: exit code 1 on failure so scripts can detect it.
        public static void BuildMacBatch()     => ExitWith(BuildMac());
        public static void BuildWindowsBatch() => ExitWith(BuildWindows());
        public static void BuildAllBatch()     => ExitWith(BuildMac() && BuildWindows());
        public static void BuildMacNotarizedBatch() => ExitWith(BuildMac() && StartNotarize(wait: true));

        static string MacAppPath => Path.Combine(BuildRoot, "Mac", $"{PlayerSettings.productName}.app");
        static string NotarizeLog => Path.Combine(BuildRoot, "Mac", "notarize.log");
        static Process notarizing;

        // Runs tools/mac/notarize.sh on the Mac build: signs it with the Developer ID certificate,
        // sends it to Apple, staples the ticket (10-40 minutes). In the Editor it runs in the
        // background and reports in the Console when done; in batch mode it waits.
        static bool StartNotarize(bool wait)
        {
            if (notarizing != null && !notarizing.HasExited)
            {
                Debug.LogError("[BuildMenu] A notarization is still running; see " + Path.GetFullPath(NotarizeLog));
                return false;
            }
            var root = Path.GetFullPath(".");
            var log = Path.GetFullPath(NotarizeLog);
            var psi = new ProcessStartInfo("/bin/bash")
            {
                WorkingDirectory = root,
                UseShellExecute = false,
                CreateNoWindow = true,
            };
            // everything into the log, so the Editor doesn't have to drain pipes
            psi.ArgumentList.Add("-c");
            psi.ArgumentList.Add("tools/mac/notarize.sh \"$0\" > \"$1\" 2>&1");
            psi.ArgumentList.Add(MacAppPath);
            psi.ArgumentList.Add(log);
            psi.Environment["PATH"] = "/usr/bin:/bin:/usr/sbin:/sbin";
            Debug.Log($"[BuildMenu] Signing and notarizing {Path.GetFullPath(MacAppPath)}; progress in {log}");
            notarizing = Process.Start(psi);
            if (notarizing == null) { Debug.LogError("[BuildMenu] Couldn't start tools/mac/notarize.sh"); return false; }
            if (wait)
            {
                notarizing.WaitForExit();
                return ReportNotarize();
            }
            EditorApplication.update += WatchNotarize;
            return true;
        }

        static void WatchNotarize()
        {
            if (notarizing == null || !notarizing.HasExited) return;
            EditorApplication.update -= WatchNotarize;
            ReportNotarize();
        }

        static bool ReportNotarize()
        {
            bool ok = notarizing.ExitCode == 0;
            var log = Path.GetFullPath(NotarizeLog);
            string tail = File.Exists(log) ? string.Join("\n", File.ReadAllLines(log).TakeLast(8)) : "";
            if (ok) Debug.Log($"[BuildMenu] Mac build signed, notarized and stapled: ready for Steam.\n{tail}");
            else Debug.LogError($"[BuildMenu] Notarization failed (exit {notarizing.ExitCode}); full log: {log}\n{tail}");
            notarizing = null;
            return ok;
        }

        public static bool BuildMac()
        {
            SetMacUniversalArchitecture();
            return Build(BuildTarget.StandaloneOSX, MacAppPath);
        }

        public static bool BuildWindows()
        {
            var path = Path.Combine(BuildRoot, "Windows", $"{PlayerSettings.productName}.exe");
            return Build(BuildTarget.StandaloneWindows64, path);
        }

        // Only one Mac app is kept under Builds/, the one just built, so an old copy (moved or
        // duplicated in Finder: "Natural History 3.app") can't be opened by mistake
        static void RemoveOtherApps(string keep)
        {
            var root = Path.GetFullPath(BuildRoot);
            var kept = Path.GetFullPath(keep).TrimEnd(Path.DirectorySeparatorChar);
            if (!Directory.Exists(root)) return;
            foreach (var app in Directory.GetDirectories(root, "*.app", SearchOption.AllDirectories))
            {
                var full = Path.GetFullPath(app).TrimEnd(Path.DirectorySeparatorChar);
                if (full == kept || full.StartsWith(kept + Path.DirectorySeparatorChar)) continue;
                if (!Directory.Exists(full)) continue; // inside one already removed
                Directory.Delete(full, true);
                Debug.Log($"[BuildMenu] Removed old build {full}");
            }
        }

        static bool Build(BuildTarget target, string path)
        {
            PanelSettingsAsset.Ensure(); // the menus' text needs it (see PanelSettingsAsset)
            var scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray();
            if (scenes.Length == 0)
            {
                Debug.LogError("[BuildMenu] No scenes enabled in Build Settings. Run NaturalHistory/Setup Game Scene first.");
                return false;
            }

            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes           = scenes,
                locationPathName = path,
                target           = target,
                options          = BuildOptions.None,
            });

            var summary = report.summary;
            if (summary.result == BuildResult.Succeeded)
            {
                Debug.Log($"[BuildMenu] {target} build succeeded: {Path.GetFullPath(path)} " +
                          $"({summary.totalSize / (1024 * 1024)} MB, {summary.totalTime.TotalSeconds:F0}s)");
                if (target == BuildTarget.StandaloneOSX) RemoveOtherApps(path);
                if (!Application.isBatchMode) EditorUtility.RevealInFinder(path);
                return true;
            }

            Debug.LogError($"[BuildMenu] {target} build {summary.result} with {summary.totalErrors} error(s).");
            return false;
        }

        // Intel + Apple silicon. Set via reflection because UserBuildSettings lives in the
        // Mac Build Support module, which isn't installed on every machine.
        static void SetMacUniversalArchitecture()
        {
            var settings = Type.GetType("UnityEditor.OSXStandalone.UserBuildSettings, UnityEditor.OSXStandalone.Extensions");
            var prop = settings?.GetProperty("architecture");
            if (prop == null)
            {
                Debug.LogWarning("[BuildMenu] Mac architecture setting not found; using the current Build Profile value.");
                return;
            }
            prop.SetValue(null, Enum.Parse(prop.PropertyType, "x64ARM64"));
        }

        static void ExitWith(bool success)
        {
            if (Application.isBatchMode) EditorApplication.Exit(success ? 0 : 1);
        }
    }
}
