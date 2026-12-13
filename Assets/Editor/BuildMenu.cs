using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace NaturalHistory.Editor
{
    // One-click desktop builds into <project>/Builds/<Platform>/.
    // Also callable headless (Unity editor must be closed):
    //   Unity -batchmode -quit -projectPath <path> -executeMethod NaturalHistory.Editor.BuildMenu.BuildMacBatch
    public static class BuildMenu
    {
        const string BuildRoot = "Builds";

        [MenuItem("NaturalHistory/Build/Mac")]
        public static void BuildMacMenu() => BuildMac();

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

        public static bool BuildMac()
        {
            SetMacUniversalArchitecture();
            var path = Path.Combine(BuildRoot, "Mac", $"{PlayerSettings.productName}.app");
            return Build(BuildTarget.StandaloneOSX, path);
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
