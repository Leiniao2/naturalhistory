using System.IO;
using UnityEditor;

namespace NaturalHistory.Editor
{
    // A file Temp/nh_build.request makes the open editor (not playing) build the game as the
    // NaturalHistory/Build menu does: "mac" (or empty), "windows" or "all". The result is written to
    // Temp/nh_build.txt ("succeeded" or "failed"; the details are in the Console and Editor.log).
    [InitializeOnLoad]
    public static class BuildOnRequest
    {
        private const string Request = "Temp/nh_build.request", Result = "Temp/nh_build.txt";

        static BuildOnRequest() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!File.Exists(Request) || EditorApplication.isPlayingOrWillChangePlaymode
                || EditorApplication.isCompiling || EditorApplication.isUpdating) return;
            var what = File.ReadAllText(Request).Trim().ToLowerInvariant();
            File.Delete(Request);
            File.WriteAllText(Result, "building");
            bool ok;
            try
            {
                ok = what switch
                {
                    "windows" => BuildMenu.BuildWindows(),
                    "all"     => BuildMenu.BuildMac() && BuildMenu.BuildWindows(),
                    _         => BuildMenu.BuildMac(),
                };
            }
            catch (System.Exception e) { File.WriteAllText(Result, "failed\n" + e); return; }
            File.WriteAllText(Result, ok ? "succeeded" : "failed");
        }
    }
}
