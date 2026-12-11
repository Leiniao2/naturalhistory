using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Progression;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.EditorTools
{
    // Tree tuning aid (.claude/skills/tree-iterate): while playing the Game scene in the editor, a
    // file Temp/nh_treetext.request makes it lay out every Functions and Behaviors card's text in
    // every language (Core/Loc.Languages) on a hidden copy of the card (UI/TreePanel: .trait-node,
    // same style sheet, same fonts) and measure it: the name, what is still needed to get it (as a
    // blue card shows it, its items before it still missing: the longest it gets) and what it gives.
    // A card is too long when any of the three takes more than MaxLines lines, or all together are
    // taller than the card. Writes Temp/nh_treetext.json (the cards too long, each with its
    // languages, lines and text) and puts the language back as it was.
    [InitializeOnLoad]
    public static class TreeTextCheckOnRequest
    {
        private const string Request = "Temp/nh_treetext.request";
        private const string Report  = "Temp/nh_treetext.json";
        private const int MaxLines = 3;

        private static IEnumerator run;

        static TreeTextCheckOnRequest() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!EditorApplication.isPlaying) { run = null; return; }
            if (run == null)
            {
                if (!File.Exists(Request)) return;
                File.Delete(Request);
                run = Run();
            }
            try { if (!run.MoveNext()) run = null; }
            catch (System.Exception e) { Debug.LogException(e); File.WriteAllText(Report, "{\"error\":\"" + e.Message.Replace("\"", "'") + "\"}\n"); run = null; }
        }

        private static IEnumerator Run()
        {
            var progression = ProgressionManager.Instance;
            var doc = Object.FindObjectsByType<UIDocument>(FindObjectsSortMode.None)
                            .FirstOrDefault(d => d.rootVisualElement?.Q("tree-canvas") != null);
            if (progression == null || doc == null) { File.WriteAllText(Report, "{\"error\":\"open the Game scene and press Play\"}\n"); yield break; }

            // a card as TreePanel builds it, off screen
            var card = new VisualElement { pickingMode = PickingMode.Ignore };
            card.AddToClassList("tree-node"); card.AddToClassList("trait-node");
            card.style.position = Position.Absolute; card.style.left = -4000; card.style.top = 0;
            var pic = new VisualElement(); pic.AddToClassList("trait-node-image"); card.Add(pic);
            var text = new VisualElement(); text.AddToClassList("trait-node-text"); card.Add(text);
            var name  = new Label("A"); name.AddToClassList("node-name");         text.Add(name);
            var cost  = new Label("A"); cost.AddToClassList("node-cost");         text.Add(cost);
            var bonus = new Label("A"); bonus.AddToClassList("trait-node-bonus"); text.Add(bonus);
            doc.rootVisualElement.Add(card);

            string was = Loc.Current;
            var found = new Dictionary<string, Entry>();
            int cards = 0;
            try
            {
                foreach (var (code, _) in Loc.Languages)
                {
                    Loc.SetLanguage(code);
                    for (int i = 0; i < 4; i++) yield return null; // the language's fonts and the layout
                    float width = text.resolvedStyle.width;
                    float room  = card.resolvedStyle.height - card.resolvedStyle.paddingTop - card.resolvedStyle.paddingBottom;
                    foreach (var (tree, tag) in new[] { (progression.Morphology, "F"), (progression.Ethology, "B") })
                        foreach (var node in tree.Nodes)
                        {
                            cards++;
                            var texts = new[] { Loc.T(node.displayName), Needs(tree, node), Gives(node) };
                            var labels = new[] { name, cost, bonus };
                            var lines = new int[3];
                            float total = 0f;
                            for (int k = 0; k < 3; k++)
                            {
                                if (string.IsNullOrEmpty(texts[k])) continue;
                                float line = labels[k].MeasureTextSize("Ag", width, VisualElement.MeasureMode.AtMost, 0, VisualElement.MeasureMode.Undefined).y;
                                float h = labels[k].MeasureTextSize(texts[k], width, VisualElement.MeasureMode.AtMost, 0, VisualElement.MeasureMode.Undefined).y;
                                lines[k] = Mathf.Max(1, Mathf.RoundToInt(h / Mathf.Max(line, 1f)));
                                total += h;
                            }
                            bool over = lines.Any(n => n > MaxLines) || total > room + 0.5f;
                            if (!over) continue;
                            string key = tag + ":" + node.id;
                            if (!found.TryGetValue(key, out var e)) found[key] = e = new Entry { key = key };
                            e.langs.Add($"{{\"lang\":\"{code}\",\"lines\":[{lines[0]},{lines[1]},{lines[2]}],\"height\":{total:F0},\"room\":{room:F0},"
                                      + $"\"name\":{Json(texts[0])},\"needs\":{Json(texts[1])},\"gives\":{Json(texts[2])}}}");
                        }
                }
            }
            finally
            {
                card.RemoveFromHierarchy();
                Loc.SetLanguage(was);
            }
            var b = new StringBuilder($"{{\"cards\":{cards},\"maxLines\":{MaxLines},\"tooLong\":[\n");
            b.Append(string.Join(",\n", found.Values.Select(e => $"{{\"item\":\"{e.key}\",\"langs\":[{string.Join(",", e.langs)}]}}")));
            File.WriteAllText(Report, b.Append("\n]}\n").ToString());
        }

        private class Entry { public string key; public readonly List<string> langs = new(); }

        // As a blue card says it with none of the items before it had yet (TreePanel.HowToGet)
        private static string Needs(ProgressionTree tree, TreeNodeDefinition node)
        {
            var steps = new List<string>();
            var before = node.prerequisites.Select(id => tree.Get(id)).Where(n => n != null).Select(n => Loc.T(n.displayName)).ToList();
            if (before.Count > 0) steps.Add(Loc.F("first {0}", string.Join(", ", before)));
            var task = TreeTasks.Short(node, null, -1);
            if (task != "") steps.Add(task);
            return steps.Count == 0 ? Loc.T("Ready to acquire") : Loc.F("To get it: {0}", string.Join("; ", steps));
        }

        // What it gives (TreePanel.BonusText, brief), the flat stats unscaled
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

        private static string Json(string s) =>
            "\"" + (s ?? "").Replace("\\", "\\\\").Replace("\"", "\\\"").Replace("\n", "\\n") + "\"";
    }
}
