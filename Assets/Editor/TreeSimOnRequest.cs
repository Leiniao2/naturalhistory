using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Evolution;
using NaturalHistory.Players;
using NaturalHistory.Progression;
using NaturalHistory.World;
using UnityEditor;
using UnityEngine;

namespace NaturalHistory.EditorTools
{
    // Tree tuning aid (.claude/skills/tree-iterate): while playing the Game scene in the editor, a
    // file Temp/nh_treesim.request ({"age":"Cambrian","turns":30,"mapSize":"Huge","seed":1}, every
    // field optional) starts a new game in that period and lets the AI players play it for that many
    // turns, ending each turn once they and the wild animals are done (the human seat stands idle).
    // Every player's species earn their Functions and Behaviors items by their tasks, as in a real
    // game (Progression/TreeTasks). Each turn it notes which items each species held got, and at the
    // end writes Temp/nh_treesim.json: per player and species held, every item it could have, when it
    // got it, or how far its task came (have/need). Temp/nh_treesim.txt shows the progress; a file
    // Temp/nh_treesim.stop ends the run early and still writes the report.
    [InitializeOnLoad]
    public static class TreeSimOnRequest
    {
        private const string Request = "Temp/nh_treesim.request";
        private const string Stop    = "Temp/nh_treesim.stop";
        private const string Status  = "Temp/nh_treesim.txt";
        private const string Report  = "Temp/nh_treesim.json";
        private const float  Speed   = 8f; // time scale while it runs: moves and fights play out faster

        [System.Serializable]
        private class Settings { public string age = "Cambrian"; public int turns = 30; public string mapSize = "Huge"; public int seed = 1; }

        private static IEnumerator run;

        static TreeSimOnRequest() => EditorApplication.update += Tick;

        private static void Tick()
        {
            if (!EditorApplication.isPlaying) { run = null; return; }
            if (run == null)
            {
                if (!File.Exists(Request)) return;
                var text = File.ReadAllText(Request);
                File.Delete(Request);
                if (File.Exists(Stop)) File.Delete(Stop);
                var s = string.IsNullOrWhiteSpace(text) ? new Settings() : JsonUtility.FromJson<Settings>(text);
                run = Run(s);
            }
            try { if (!run.MoveNext()) run = null; }
            catch (System.Exception e) { Debug.LogException(e); File.AppendAllText(Status, "failed: " + e.Message + "\n"); run = null; Time.timeScale = 1f; }
        }

        // What one species held by one player did with one item
        private class Item { public string state = "open"; public int turn; public string kind, at; public int have, need; }

        private class Held
        {
            public int player; public string faction, species, firstAge; public int firstTurn, lastTurn;
            public readonly Dictionary<string, Item> items = new(); // "F:id" / "B:id"
        }

        private static IEnumerator Run(Settings s)
        {
            File.WriteAllText(Status, "starting\n");
            var players = PlayerManager.Instance;
            var turns = TurnManager.Instance;
            if (players == null || turns == null || GameManager.Instance == null) { File.WriteAllText(Status, "failed: open the Game scene and press Play\n"); yield break; }

            var next = GameOptions.Next;
            next.startAge   = s.age;
            next.mapSize    = s.mapSize;
            next.difficulty = "Normal";
            GameOptions.Next = next;
            UnityEngine.Random.InitState(s.seed);
            var setups = PlayerManager.RandomSetup(GameOptions.MapPlayers[GameOptions.MapSizeTier(next)], new System.Random(s.seed));
            var steps = players.StartNewGameSteps(setups);
            while (steps.MoveNext()) yield return null;
            for (int i = 0; i < 10; i++) yield return null;

            Time.timeScale = Speed;
            var held = new Dictionary<(int, string), Held>();
            int first = turns.CurrentTurn;
            for (int t = 0; t <= s.turns; t++)
            {
                // the AI players and the wild animals are done, and every group has arrived
                int waited = 0;
                while (Busy() && waited++ < 20000) yield return null;
                yield return null;
                Snapshot(held, turns.CurrentTurn);
                File.WriteAllText(Status, $"turn {turns.CurrentTurn - first}/{s.turns} ({AgeManager.Instance?.CurrentAge}) species {held.Count}\n");
                if (t == s.turns || File.Exists(Stop) || AgeManager.Instance != null && AgeManager.Instance.IsPresentDay) break;
                turns.EndTurn();
                yield return null;
            }
            Time.timeScale = 1f;
            if (File.Exists(Stop)) File.Delete(Stop);
            File.WriteAllText(Report, Write(s, first, turns.CurrentTurn, held));
            File.AppendAllText(Status, "done\n");
        }

        private static bool Busy()
        {
            if (AiPlayers.Instance != null && AiPlayers.Instance.Thinking) return true;
            if (HexGrid.Instance != null && HexGrid.Instance.RedrawPending) return true;
            var colonies = SpeciesColonies.Instance;
            return colonies != null && colonies.Groups.Any(g => g != null && g.IsBusy);
        }

        private static void Snapshot(Dictionary<(int, string), Held> held, int turn)
        {
            var evolution = EvolutionManager.Instance;
            var progression = ProgressionManager.Instance;
            if (evolution == null || progression == null) return;
            string age = AgeManager.Instance != null ? AgeManager.Instance.CurrentAge.ToString() : "";
            foreach (var p in PlayerManager.Instance.Players)
            {
                if (p.IsHuman) continue; // the human seat stands idle
                foreach (var id in evolution.CopiesOf(p).Select(c => c.species).Distinct().ToList())
                {
                    var def = GameDataLoader.GetSpecies(id);
                    var traits = evolution.TraitsOf(p.Index, id);
                    if (def == null || traits == null) continue;
                    if (!held.TryGetValue((p.Index, id), out var h))
                        held[(p.Index, id)] = h = new Held { player = p.Index, faction = p.Faction?.id, species = id, firstAge = age, firstTurn = turn };
                    h.lastTurn = turn;
                    Note(h, "F", progression.Morphology, true, traits.functions, def, turn);
                    Note(h, "B", progression.Ethology, false, traits.behaviors, def, turn);
                }
            }
        }

        private static void Note(Held h, string tag, ProgressionTree tree, bool isFunction, HashSet<string> owned, SpeciesDefinition def, int turn)
        {
            foreach (var node in tree.Nodes)
            {
                if (node.task == null || !TreeTasks.Known(node.task.kind)) continue; // the free roots
                string key = tag + ":" + node.id;
                h.items.TryGetValue(key, out var item);
                if (owned.Contains(node.id))
                {
                    if (item == null) h.items[key] = new Item { state = "start", turn = turn };
                    else if (item.state is "open" or "locked") { item.state = "got"; item.turn = turn; }
                    continue;
                }
                if (!EvolutionData.CanAcquire(def, node, isFunction)) continue; // not for this animal: never shown as a task
                bool ready = !node.prerequisites.Any(id => !owned.Contains(id) && EvolutionData.Blocks(def, tree.Get(id), isFunction));
                var (kind, at, have, need) = TreeTasks.ProgressOf(node, def, h.player);
                h.items[key] = item ??= new Item();
                item.state = ready ? "open" : "locked";
                item.kind = kind; item.at = at; item.have = have; item.need = need;
            }
        }

        private static string Write(Settings s, int first, int last, Dictionary<(int, string), Held> held)
        {
            var b = new StringBuilder();
            b.Append("{\"age\":\"").Append(s.age).Append("\",\"turns\":").Append(last - first).Append(",\"seed\":").Append(s.seed)
             .Append(",\"endAge\":\"").Append(AgeManager.Instance != null ? AgeManager.Instance.CurrentAge.ToString() : "").Append("\",\"held\":[\n");
            bool firstHeld = true;
            foreach (var h in held.Values)
            {
                if (!firstHeld) b.Append(",\n");
                firstHeld = false;
                b.Append("{\"player\":").Append(h.player).Append(",\"faction\":\"").Append(h.faction).Append("\",\"species\":\"").Append(h.species)
                 .Append("\",\"firstAge\":\"").Append(h.firstAge).Append("\",\"turns\":").Append(h.lastTurn - h.firstTurn).Append(",\"items\":{");
                bool firstItem = true;
                foreach (var (key, i) in h.items)
                {
                    if (!firstItem) b.Append(',');
                    firstItem = false;
                    b.Append('"').Append(key).Append("\":{\"s\":\"").Append(i.state).Append('"');
                    if (i.state == "got") b.Append(",\"t\":").Append(i.turn - h.firstTurn);
                    if (i.kind != null && i.state is "open" or "locked")
                        b.Append(",\"k\":\"").Append(i.kind).Append(i.at != null ? "@" + i.at : "").Append("\",\"h\":").Append(i.have).Append(",\"n\":").Append(i.need);
                    b.Append('}');
                }
                b.Append("}}");
            }
            return b.Append("\n]}\n").ToString();
        }
    }
}
