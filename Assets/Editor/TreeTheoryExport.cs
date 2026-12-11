using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Progression;
using NaturalHistory.World;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Tree tuning aid (.claude/skills/tree-iterate), run in batch mode with no scene or UI:
    //   Unity -batchmode -quit -nographics -projectPath . -executeMethod NaturalHistory.EditorTools.TreeTheoryExport.Run -treeOut DIR
    // Writes, from the game's own rules:
    //  - DIR/tree_theory.json: every playable species (period span, diet, habitats, map style, size)
    //    and, for each Functions (F:) / Behaviors (B:) item it can ever acquire (EvolutionData.CanAcquire),
    //    its prerequisites and the task it really has (TreeTasks.TaskFor: after the fallbacks for
    //    moments and places it can't have), for the skill's turn estimate (theory.py)
    //  - DIR/tree_cards.json: each card's three texts in every language (Core/Loc), as a blue card
    //    shows them with none of its items before it had: name, how to get it, what it gives, for
    //    the skill's fit check (textfit.py)
    public static class TreeTheoryExport
    {
        public static void Run()
        {
            var args = System.Environment.GetCommandLineArgs();
            int at = System.Array.IndexOf(args, "-treeOut");
            string dir = at >= 0 && at + 1 < args.Length ? args[at + 1] : "Temp";
            Directory.CreateDirectory(dir);
            GameDataLoader.Initialize();
            var trees = new[] { ("F", ProgressionTree.Load("Functions", "Data/morphology"), true), ("B", ProgressionTree.Load("Behaviors", "Data/ethology"), false) };
            File.WriteAllText(Path.Combine(dir, "tree_theory.json"), Theory(trees));
            File.WriteAllText(Path.Combine(dir, "tree_cards.json"), Cards(trees));
            Debug.Log("[TreeTheoryExport] written to " + dir);
        }

        private static string Theory((string tag, ProgressionTree tree, bool isFunction)[] trees)
        {
            var b = new StringBuilder("{\"species\":[\n");
            bool first = true;
            foreach (var def in GameDataLoader.Species.Where(d => d != null && d.playable))
            {
                if (!first) b.Append(",\n");
                first = false;
                b.Append("{\"id\":").Append(Json(def.id)).Append(",\"first\":").Append(Json(def.firstAge)).Append(",\"last\":").Append(Json(def.lastAge))
                 .Append(",\"diet\":").Append(Json(def.diet)).Append(",\"style\":").Append(Json(def.mapStyle)).Append(",\"size\":").Append(def.sizeCm.ToString("0.###", System.Globalization.CultureInfo.InvariantCulture))
                 .Append(",\"group\":").Append(Json(def.group)).Append(",\"habitats\":[").Append(string.Join(",", (def.habitats ?? new List<string>()).Select(Json)))
                 .Append("],\"items\":{");
                bool firstItem = true;
                foreach (var (tag, tree, isFunction) in trees)
                    foreach (var node in tree.Nodes)
                    {
                        if (node.task == null || !TreeTasks.Known(node.task.kind)) continue; // the free roots
                        if (!EvolutionData.CanAcquire(def, node, isFunction)) continue;
                        string kind, where; int need;
                        try { (kind, where, need) = TreeTasks.TaskFor(node, def); }
                        catch (System.Exception e) { kind = "error:" + e.GetType().Name; where = null; need = 0; }
                        var blocking = node.prerequisites.Where(id => tree.Get(id) is { } p && EvolutionData.Blocks(def, p, isFunction)).Select(id => tag + ":" + id);
                        if (!firstItem) b.Append(',');
                        firstItem = false;
                        b.Append(Json(tag + ":" + node.id)).Append(":{\"k\":").Append(Json(kind)).Append(",\"at\":").Append(Json(where))
                         .Append(",\"n\":").Append(need).Append(",\"pre\":[").Append(string.Join(",", blocking.Select(Json))).Append("]}");
                    }
                b.Append("}}");
            }
            return b.Append("\n]}\n").ToString();
        }

        private static string Cards((string tag, ProgressionTree tree, bool isFunction)[] trees)
        {
            string was = Loc.Current;
            var b = new StringBuilder("{");
            try
            {
                bool firstLang = true;
                foreach (var (code, _) in Loc.Languages)
                {
                    Loc.SetLanguage(code);
                    if (!firstLang) b.Append(",\n");
                    firstLang = false;
                    b.Append(Json(code)).Append(":{");
                    bool firstCard = true;
                    foreach (var (tag, tree, _) in trees)
                        foreach (var node in tree.Nodes)
                        {
                            if (!firstCard) b.Append(",\n");
                            firstCard = false;
                            b.Append(Json(tag + ":" + node.id)).Append(":[").Append(Json(Loc.T(node.displayName))).Append(',')
                             .Append(Json(Needs(tree, node))).Append(',').Append(Json(Gives(node))).Append(']');
                        }
                    b.Append('}');
                }
            }
            finally { Loc.SetLanguage(was); }
            return b.Append("}\n").ToString();
        }

        // As a blue card says it with none of the items before it had yet (UI/TreePanel.HowToGet)
        private static string Needs(ProgressionTree tree, TreeNodeDefinition node)
        {
            var steps = new List<string>();
            var before = node.prerequisites.Select(id => tree.Get(id)).Where(n => n != null).Select(n => Loc.T(n.displayName)).ToList();
            if (before.Count > 0) steps.Add(Loc.F("first {0}", string.Join(", ", before)));
            string task;
            try { task = TreeTasks.Short(node, null, -1); } catch { task = ""; }
            if (task != "") steps.Add(task);
            return steps.Count == 0 ? Loc.T("Ready to acquire") : Loc.F("To get it: {0}", string.Join("; ", steps));
        }

        // What it gives (UI/TreePanel.BonusText, brief), the flat stats before the era factor
        private static string Gives(TreeNodeDefinition node)
        {
            var parts = TraitBonuses.EffectLines(node.effects, true);
            var b = node.bonus;
            if (b != null)
            {
                if (b.attack  != 0) parts.Add(Loc.F("Attack +{0}", b.attack));
                if (b.defense != 0) parts.Add(Loc.F("Defense +{0}", b.defense));
                if (b.hp      != 0) parts.Add(Loc.F("HP +{0}", b.hp));
                if (b.moves   != 0) parts.Add(Loc.F("Actions +{0}", b.moves));
            }
            return string.Join("  ·  ", parts);
        }

        private static string Json(string s) => s == null ? "null" :
            "\"" + s.Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\n", "\\n").Replace("\t", "\\t") + "\"";
    }
}
