using System;
using System.Collections.Generic;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.Players
{
    // How the computer players play (Players/AiPlayers): every number and choice of their play that
    // isn't the rules. The faction's personality (factions.json) says what a realm likes doing; this
    // says how well it does it. The game plays by Resources/Data/ai_strategy.json (the champion of
    // the AI league, .claude/skills/ai-league); a simulated game can give each seat its own (Overrides).
    //
    // A new kind of behaviour goes in as a new field whose default keeps the old play (a flag, or a
    // weight of 0), so the champion and the challenger run in the same build and can be compared.
    [Serializable]
    public class AiStrategy
    {
        public string name = "default";

        // The order in which a group tries its actions, the first that happens ends its turn:
        // evolve, attack, raid, build, found, reproduce, move
        public string[] order = { "evolve", "attack", "raid", "build", "found", "reproduce", "move" };

        // Evolving: the chance it evolves when a link is ready = evolveBase + evolveByMood × evolution
        public float evolveBase = 0.4f, evolveByMood = 0.6f;
        // How strong a species looks (choosing what to evolve into)
        public float strengthAttack = 1f, strengthDefense = 1f, strengthHp = 0.5f, strengthMoves = 2f;

        // Raiding a rival's habitat center it can walk onto: chance raidBase + raidByAggression × aggression
        public float raidBase = 0.3f, raidByAggression = 0.6f;

        // Founding a habitat center: once it has foundSpareBase + foundSparePerCenter × centers groups,
        // with chance foundBase + foundByExpansion × expansion, then × landforms in range / foundLandforms
        public int   foundSpareBase = 2, foundSparePerCenter = 2;
        public float foundBase = 0.1f, foundByExpansion = 0.3f, foundLandforms = 3f;
        // ... but surely, without the dice, where its range holds foundMinLandforms landforms or more,
        // while it keeps at least foundReserve EP after paying (−1: by the dice only)
        public float foundReserve = -1f;
        public int   foundMinLandforms = 2;
        // TryFound waits for this many groups more than the count above (negative: fewer); NeedsYoung's
        // count of animals to spare stays as it is
        public int   foundGateShift;

        // Building a biowork: from buildMinGroups groups, chance buildBase + buildByExpansion × expansion
        public int   buildMinGroups = 3;
        public float buildBase = 0.08f, buildByExpansion = 0.2f;

        // Reproducing when it can: chance reproduceBase + reproduceByExpansion × expansion
        public float reproduceBase = 0.2f, reproduceByExpansion = 0.7f;
        // ... but surely, without the dice, while it keeps at least spendReserve EP after paying (−1: never)
        public float spendReserve = -1f;
        // A young whose upkeep the income can't cover yet may still come while the EP in hand would pay
        // the shortfall for upkeepHorizon turns (0: only when the income covers it)
        public float upkeepHorizon;

        // Attacking (AiPlayers.AttackScore): value = gain − risk × (riskBase + caution), risk = the
        // counterattack / its HP; it attacks when value × keen > attackThreshold and risk < maxRisk
        public float gainPredation = 1.5f, gainKill = 1.2f;
        public float riskBase = 0.35f, maxRisk = 1f, attackThreshold = 0.06f;
        public float keenWildBase = 0.6f, keenWildByAggression = 0.6f, keenHuman = 1.3f, keenAi = 1.2f;
        // a foe in one of its habitat centers' ranges or within homeReach tiles of one: homeGain more
        // value and homeKeen times as keen (it drives intruders off)
        public int   homeReach = 3;
        public float homeKeen = 2f, homeGain = 0.2f;
        public bool  hungryAlwaysHunts = true;

        // Moving: not hungry, it wanders off with chance wanderScale × expansion
        public float wanderScale = 0.5f;

        // Aiming to win (Progression/Victory), each weighed by the personality:
        //   Supreme Wisdom: a link on the way to Homo sapiens counts wisdomPull × (0.5 + evolution) more
        //     strength when choosing what to evolve into, and Homo sapiens itself is always taken;
        //   Total Dominion: a raid on a rival's cradle gets cradleRaid × (0.5 + aggression) more chance, and an
        //     idle group marches toward the nearest rival cradle with chance cradleMarch × aggression;
        //   Living Wonders: a biowork a wonder still to come asks for gets wonderBuild × (0.5 + expansion) more
        //     chance, and is built beside its own kind if the wonder wants them side by side;
        //   Whole Earth: a wandering group heads where most of what it would see is still unexplored, with
        //     chance explorePull × expansion
        // (all 0: the play before victories)
        public float wisdomPull, cradleRaid, cradleMarch, wonderBuild, explorePull;

        // Far goals, kept from turn to turn (AiPlayers.TryScout, TrySettle):
        //   scouting: scoutShare of its groups that can move (at least one, at most scoutMax, once it has
        //     two or more) head for the nearest ground it hasn't seen, each to its own (0: none), so the
        //     AI comes to know the whole map and meets its rivals;
        //   settling: one group at a time walks out to the best site for a new habitat center up to
        //     settleReach tiles off (the most landforms, the nearest), and founds it there (0: none)
        public float scoutShare;
        public int   scoutMax = 3, settleReach;
        //   gathering for Living Wonders: with chance wonderGather a group a wonder of groups or works side
        //     by side counts (or builds for) walks to its player's patch toward it, and stays in it; a builder
        //     beside the patch builds there surely (0: none)
        public float wonderGather;

        // Personality on top of the faction's: each is added and clamped to 0..1
        public float aggressionShift, expansionShift, evolutionShift, cautionShift;

        public FactionPersonality Mood(FactionPersonality p) => new()
        {
            style      = p.style,
            aggression = Mathf.Clamp01(p.aggression + aggressionShift),
            expansion  = Mathf.Clamp01(p.expansion + expansionShift),
            evolution  = Mathf.Clamp01(p.evolution + evolutionShift),
            caution    = Mathf.Clamp01(p.caution + cautionShift),
        };

        // ---------- Which one plays ----------

        private static AiStrategy champion;
        public static AiStrategy Champion
        {
            get
            {
                if (champion != null) return champion;
                var asset = Resources.Load<TextAsset>("Data/ai_strategy");
                champion = asset != null ? Parse(asset.text) : new AiStrategy();
                return champion;
            }
        }

        // Seat (player index) → strategy, for simulated games (Editor/AiLeague); empty in a real game
        public static readonly Dictionary<int, AiStrategy> Overrides = new();

        public static AiStrategy For(Player p) =>
            p != null && Overrides.TryGetValue(p.Index, out var s) ? s : Champion;

        public static AiStrategy Parse(string json)
        {
            var s = new AiStrategy();
            if (!string.IsNullOrWhiteSpace(json)) JsonUtility.FromJsonOverwrite(json, s);
            return s;
        }
    }
}
