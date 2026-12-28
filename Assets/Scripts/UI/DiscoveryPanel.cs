using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using NaturalHistory.Data;
using NaturalHistory.Progression;
using UnityEngine;
using UnityEngine.UIElements;

namespace NaturalHistory.UI
{
    // The card for each discovery (Progression/Discoveries): what kind of thing it is, its name,
    // picture (an animal's painting) and introduction, and the reward it brought. The same card tells
    // of each Function or Behavior one of your species acquires by its task (Progression/TreeTasks):
    // the item, its picture, what it does and the task that earned it. Several at once come one after
    // another; OK (or Enter / Esc) moves on.
    public class DiscoveryPanel
    {
        private readonly VisualElement overlay, picture;
        private readonly Label kind, title, text, reward;
        private readonly Queue<Card> queue = new();

        private class Card
        {
            public string kind, title, text, reward;
            public Texture picture;
        }

        public bool IsOpen => !overlay.ClassListContains("hidden");

        public DiscoveryPanel(VisualElement root)
        {
            overlay = root.Q("discovery-overlay");
            picture = root.Q("discovery-picture");
            kind    = root.Q<Label>("discovery-kind");
            title   = root.Q<Label>("discovery-title");
            text    = root.Q<Label>("discovery-text");
            reward  = root.Q<Label>("discovery-reward");
            root.Q<Button>("discovery-ok-button").clicked += Next;
            if (Discoveries.Instance != null) Discoveries.Instance.Found += Show;
            TreeTasks.Acquired += ShowItem;
        }

        public void Dispose()
        {
            if (Discoveries.Instance != null) Discoveries.Instance.Found -= Show;
            TreeTasks.Acquired -= ShowItem;
        }

        private void Show(Discoveries.Discovery d) => Enqueue(new Card
        {
            kind = Loc.T(d.kind switch
            {
                Discoveries.Kind.Animal => "New animal discovered",
                Discoveries.Kind.Plant  => "New plant discovered",
                Discoveries.Kind.Rival  => "Rival discovered",
                _                       => "New landscape discovered",
            }),
            title   = d.title,
            text    = d.text,
            reward  = string.IsNullOrEmpty(d.reward) ? "" : Loc.F("Reward: {0}", d.reward),
            picture = d.picture,
        });

        // "New Function acquired · Gills" for the species, with what it does and the task done
        private void ShowItem(SpeciesDefinition species, TreeNodeDefinition node, bool isFunction)
        {
            var lines = new List<string> { Loc.T(node.description) };
            var does = World.TraitBonuses.EffectLines(node);
            var b = World.TraitBonuses.Scaled(node, species);
            if (b != null)
            {
                if (b.attack  != 0) does.Add(Loc.F("Attack +{0}", b.attack));
                if (b.defense != 0) does.Add(Loc.F("Defense +{0}", b.defense));
                if (b.hp      != 0) does.Add(Loc.F("HP +{0}", b.hp));
                if (b.moves   != 0) does.Add(Loc.F("Actions +{0}", b.moves));
            }
            if (does.Count > 0) lines.Add(Loc.F("Your groups of it: {0}", "\n   " + string.Join("\n   ", does)));
            Enqueue(new Card
            {
                kind    = Loc.T(isFunction ? "New Function acquired" : "New Behavior acquired"),
                title   = Loc.F("{0}: {1}", Loc.T(species.commonName), Loc.T(node.displayName)),
                text    = string.Join("\n\n", lines),
                reward  = Loc.F("Earned by: {0}", TreeTasks.Goal(node, species, ProgressionManager.HumanIndex)),
                picture = TraitIcons.Get(isFunction, node.id),
            });
        }

        // Drops the cards still waiting and closes: a game is loaded or begun, they were the last one's
        public void Clear()
        {
            queue.Clear();
            Next();
        }

        // While this holds (a loading screen up, the map still being built), cards wait (Release)
        public Func<bool> Hold;

        private void Enqueue(Card c)
        {
            queue.Enqueue(c);
            Release();
        }

        // Shows the first waiting card once nothing holds them back (called every frame)
        public void Release()
        {
            if (queue.Count > 0 && !IsOpen && !(Hold?.Invoke() ?? false)) Next();
        }

        // The next card, or close when there are no more
        public void Next()
        {
            if (queue.Count == 0) { overlay.AddToClassList("hidden"); return; }
            var d = queue.Dequeue();
            kind.text   = d.kind;
            title.text  = d.title;
            text.text   = d.text;
            reward.text = d.reward;
            picture.style.backgroundImage = d.picture is Texture2D t ? Background.FromTexture2D(t) : new StyleBackground(StyleKeyword.None);
            picture.EnableInClassList("hidden", d.picture == null);
            overlay.RemoveFromClassList("hidden");
            overlay.BringToFront();
        }
    }
}
