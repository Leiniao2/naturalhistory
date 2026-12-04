using System;
using System.Collections.Generic;
using System.Linq;
using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.World
{
    [Serializable]
    public class ActionDefinition
    {
        public string id, name, description;
        public string ability;                       // a group with this ability (Abilities.Has) has the action
        public List<string> groups = new();          // and species of these species.json groups
        public List<string> species = new();         // and these species
        // self | area | foe (an animal next to it) | attack (an attack on one, through Combat) |
        // reach (an animal up to `range` tiles off) | line (a dash of up to `range` tiles in a straight line)
        public string target = "self";
        public int range = 1;
        public bool attack;                          // it is the group's attack for the turn
        public int cooldown = 3;                     // turns before it can be used again
        public string fx;                            // the effect AnimalActionFx plays
        public bool Targeted => target is "foe" or "attack" or "reach" or "line";
        public bool UsesAttack => attack || target == "attack";
    }

    [Serializable]
    public class ActionsFile { public List<ActionDefinition> actions; }

    // Special actions animals take on an order of their own (Resources/Data/actions.json), each with
    // its own button on the unit panel (UI/ActionButtons) and its own effect on the map (AnimalActionFx).
    // Unlike the passive Abilities, which work by themselves in a fight, an action is used when the
    // player says so, takes one action (or the attack, for those marked "attack"), and then needs a
    // few turns before it can be used again. What each does is in its description in actions.json;
    // the rules here are:
    //  - effects on others never kill (they leave at least 1 HP), except the lunge feed, which eats
    //    animals far too small to fight back, and the death roll, which is an ordinary attack
    //  - what lasts does so until the end of the next turn (sonar: this turn only)
    //  - a dash ("line") costs one action however far it goes
    // Wild and AI groups use them too (TryAi). Cooldowns and effects are not saved: a loaded game
    // starts afresh.
    public static class AnimalActions
    {
        public const string InkJet = "ink_jet", ElectricDischarge = "electric_discharge", NoxiousSpray = "noxious_spray",
                            TailSlap = "tail_slap", ThreatDisplay = "threat_display", LightBurst = "light_burst",
                            PuffUp = "puff_up", PlayDead = "play_dead", AlarmCall = "alarm_call", DeathRoll = "death_roll",
                            Camouflage = "active_camouflage", Sonar = "sonar_ping", Stampede = "stampede",
                            TailSweep = "tail_sweep", Howl = "howl", Stoop = "stoop", LungeFeed = "lunge_feed",
                            Leap = "leap", Kick = "kick", ReflexBleed = "reflex_bleed", Ballooning = "ballooning",
                            GlowLure = "glow_lure", Wallow = "wallow", HeatBall = "heat_ball", GlueSquirt = "glue_squirt",
                            VenomSpit = "venom_spit", Cavitation = "cavitation_snap", WaterJet = "water_jet",
                            SlimeCloud = "slime_cloud", BloodSquirt = "blood_squirt", BoilingSpray = "boiling_spray",
                            BubbleNet = "bubble_net";

        private const float Cowed = 0.7f;      // damage dealt while cowed, startled or blinded
        private const float Puffed = 0.6f;     // damage taken while puffed up
        private const float Alert = 0.85f;     // damage taken after an alarm call
        private const float TinyPrey = 0.05f;  // the lunge feed and bubble net eat animals this small next to it

        private static List<ActionDefinition> all;
        private static readonly Dictionary<(ColonyGroup, string), int> lastUsed = new();
        private static readonly Dictionary<ColonyGroup, int> cowedUntil = new(), puffedUntil = new(), feignUntil = new(),
                                                             alertUntil = new(), dodgeUntil = new(), bleedUntil = new(),
                                                             sonarUntil = new(), slimeUntil = new();
        private static readonly Dictionary<ColonyGroup, (int until, HexCell at)> hidden = new();
        private static readonly HashSet<ColonyGroup> rolling = new(); // its next attack is a death roll

        // Something was used, for the panel and the map (the group, the action)
        public static event Action<ColonyGroup, ActionDefinition> Used;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void Reset()
        {
            lastUsed.Clear(); cowedUntil.Clear(); puffedUntil.Clear(); feignUntil.Clear(); alertUntil.Clear();
            dodgeUntil.Clear(); bleedUntil.Clear(); sonarUntil.Clear(); slimeUntil.Clear(); hidden.Clear(); rolling.Clear();
        }

        private static int Turn => TurnManager.Instance != null ? TurnManager.Instance.CurrentTurn : 0;

        public static IReadOnlyList<ActionDefinition> All
        {
            get
            {
                if (all != null) return all;
                var asset = Resources.Load<TextAsset>("Data/actions");
                all = asset != null ? JsonUtility.FromJson<ActionsFile>(asset.text)?.actions ?? new() : new();
                if (asset == null) Debug.LogWarning("[AnimalActions] Resources/Data/actions.json not found.");
                return all;
            }
        }

        public static ActionDefinition Get(string id) => All.FirstOrDefault(a => a.id == id);

        // The actions the group can take (whether or not it can right now)
        public static List<ActionDefinition> Of(ColonyGroup g)
        {
            var list = new List<ActionDefinition>();
            var def = g?.Definition;
            if (def == null) return list;
            foreach (var a in All)
                if (a.species.Contains(def.id) || a.groups.Contains(def.group ?? "")
                    || (!string.IsNullOrEmpty(a.ability) && Abilities.Has(g, a.ability)))
                    list.Add(a);
            return list;
        }

        // Turns until it can be used again; 0 = ready
        public static int CooldownLeft(ColonyGroup g, ActionDefinition a) =>
            lastUsed.TryGetValue((g, a.id), out int t) ? Mathf.Max(0, t + a.cooldown - Turn) : 0;

        // Why it can't be used now, or null
        public static string Blocker(ColonyGroup g, ActionDefinition a)
        {
            if (g == null || a == null || g.Cell == null) return Loc.T("Nothing selected");
            if (g.JustBorn) return Loc.T("New this turn: it can act from the next turn");
            if (g.IsBusy) return Loc.T("Busy");
            int wait = CooldownLeft(g, a);
            if (wait > 0) return Loc.F(wait == 1 ? "Ready again next turn" : "Ready again in {0} turns", wait);
            if (g.HeldTurns > 0 || (g.Owner != null && g.ActionsLeft <= 0)) return Loc.T("No actions left this turn");
            if (a.UsesAttack && !g.CanStrike) return Loc.T("It has already attacked this turn");
            if (a.target == "line" && (!g.CanMove || g.Halted)) return Loc.T("It can't move now");
            if (a.Targeted && Targets(g, a).Count == 0)
                return a.target == "line" ? Loc.T("No free way to go") : a.id == LungeFeed || a.id == BubbleNet ? Loc.T("No small prey next to it") : Loc.T("No foe in reach");
            if (a.id == Wallow && g.Hp >= g.MaxHp && g.PoisonTurns == 0) return Loc.T("It is unhurt");
            return null;
        }

        // The tiles it can aim a targeted action at
        public static List<HexCell> Targets(ColonyGroup g, ActionDefinition a)
        {
            var list = new List<HexCell>();
            var grid = HexGrid.Instance;
            if (g?.Cell == null || grid == null) return list;
            switch (a.target)
            {
                case "line":
                    foreach (var path in Dashes(g, a.range)) list.Add(path[path.Count - 1]);
                    break;
                case "reach":
                    foreach (var t in grid.GetCellsInRange(g.Cell, Mathf.Max(1, a.range)))
                        if (t != g.Cell && !Ink.Hides(t) && ReachFoe(g, t) != null) list.Add(t);
                    break;
                default:
                    foreach (var n in grid.GetNeighbors(g.Cell))
                    {
                        if (a.id == LungeFeed || a.id == BubbleNet) { if (Tiny(g, n).Count > 0) list.Add(n); continue; }
                        var foe = Combat.Defender(g, n);
                        if (foe == null) continue;
                        if (a.target == "attack" && !Combat.CanFight(g, foe)) continue;
                        if (a.id == GlowLure && !Flies(foe)) continue;
                        list.Add(n);
                    }
                    break;
            }
            return list;
        }

        // Uses the action (on `target` for a targeted one); the message says what happened
        public static bool Use(ColonyGroup g, ActionDefinition a, HexCell target, out string message)
        {
            message = Blocker(g, a);
            if (message != null) return false;
            if (a.Targeted && (target == null || !Targets(g, a).Contains(target)))
            {
                message = Loc.T("Nothing to aim at there");
                return false;
            }
            var colonies = SpeciesColonies.Instance;
            string A = Name(g);
            var hit = new List<ColonyGroup>();
            var path = new List<HexCell>();   // a dash's tiles
            int until = Turn + 1;
            ColonyGroup foe = a.target is "foe" ? Combat.Defender(g, target) : a.target == "reach" ? ReachFoe(g, target) : null;
            bool spent = false;               // the dash pays for itself
            var origin = g.Cell;

            switch (a.id)
            {
                // ---------- first batch ----------
                case InkJet:
                    Ink.Cloud(g.Cell, until);
                    message = Loc.F("The {0} squirted ink and can jet off (one more move this turn)", A);
                    break;
                case ElectricDischarge:
                    foreach (var f in FoesAround(g, true)) { Hurt(f, f.MaxHp / 6f); f.Hold(); hit.Add(f); }
                    message = hit.Count == 0 ? Loc.F("The {0} discharged, but nothing was near", A)
                                             : Loc.F("The {0} discharged: {1} stunned", A, Names(hit));
                    break;
                case NoxiousSpray:
                case TailSlap:
                case GlueSquirt:
                case Cavitation:
                case WaterJet:
                    Hurt(foe, foe.MaxHp * a.id switch { TailSlap => 0.125f, Cavitation => 1f / 6f, WaterJet => 0.08f, GlueSquirt => 0f, _ => 0.1f });
                    foe.Hold();
                    hit.Add(foe);
                    message = a.id switch
                    {
                        TailSlap   => Loc.F("The {0} slapped the water: the {1} is stunned", A, Name(foe)),
                        GlueSquirt => Loc.F("The {0} glued the {1} down: it loses its next turn", A, Name(foe)),
                        Cavitation => Loc.F("The {0} snapped its claw: the shock wave stunned the {1}", A, Name(foe)),
                        WaterJet   => Loc.F("The {0} shot the {1} down with a jet of water: it loses its next turn", A, Name(foe)),
                        _          => Loc.F("The {0} sprayed the {1}, which loses its next turn", A, Name(foe)),
                    };
                    break;
                case ThreatDisplay:
                case LightBurst:
                    foreach (var f in FoesAround(g, false))
                    {
                        if (a.id == ThreatDisplay && Size(f) > Size(g)) continue;
                        cowedUntil[f] = until;
                        hit.Add(f);
                    }
                    message = hit.Count == 0 ? Loc.F("The {0} put on a show, but nothing near was impressed", A)
                            : a.id == ThreatDisplay ? Loc.F("The {0} cowed {1}: 30% less damage until the end of the next turn", A, Names(hit))
                                                    : Loc.F("The {0} lit up and startled {1}: 30% less damage until the end of the next turn", A, Names(hit));
                    break;
                case PuffUp:
                    puffedUntil[g] = until;
                    message = Loc.F("The {0} puffed itself up: 40% less damage, can't be swallowed", A);
                    break;
                case PlayDead:
                    feignUntil[g] = until;
                    message = Loc.F("The {0} is playing dead: predators leave it alone", A);
                    break;
                case AlarmCall:
                    foreach (var friend in FriendsWithin(g, 2)) { alertUntil[friend] = until; hit.Add(friend); }
                    message = Loc.F("The {0} called the alarm: {1} on guard", A, Names(hit));
                    break;
                case DeathRoll:
                    rolling.Add(g);
                    if (!g.Attack(target)) { rolling.Remove(g); message = Loc.T("It can't attack there"); return false; }
                    message = null; // the fight reports itself (Combat.Strike)
                    break;

                // ---------- second batch ----------
                case Camouflage:
                    hidden[g] = (until, g.Cell);
                    message = Loc.F("The {0} changed colour and vanished into its surroundings", A);
                    break;
                case Sonar:
                    sonarUntil[g] = Turn;
                    foreach (var f in FoesWithin(g, 3)) if (hidden.Remove(f)) hit.Add(f);
                    FogOfWar.Instance?.Refresh();
                    message = hit.Count == 0 ? Loc.F("The {0} sent out a sonar ping: it sees 2 tiles further this turn", A)
                                             : Loc.F("The {0} sent out a sonar ping and found {1}", A, Names(hit));
                    break;
                case Stampede:
                case Leap:
                case Ballooning:
                {
                    path = Dashes(g, a.range).FirstOrDefault(p => p[p.Count - 1] == target);
                    if (path == null || colonies == null) { message = Loc.T("No free way to go"); return false; }
                    g.GrantActions(path.Count - 1); // the dash costs one action however far it goes
                    if (!colonies.Travel(g, path)) { message = Loc.T("No free way to go"); return false; }
                    spent = true;
                    if (a.id == Stampede)
                    {
                        foreach (var t in path)
                            foreach (var f in GroupsAround(g, t, true))
                                if (!hit.Contains(f)) { Hurt(f, f.MaxHp / 8f); hit.Add(f); }
                        message = hit.Count == 0 ? Loc.F("The {0} stampeded {1} tiles", A, path.Count)
                                                 : Loc.F("The {0} stampeded {1} tiles and trampled {2}", A, path.Count, Names(hit));
                    }
                    else if (a.id == Leap)
                    {
                        dodgeUntil[g] = until;
                        message = Loc.F("The {0} leapt {1} tiles: the next attack on it misses", A, path.Count);
                    }
                    else message = Loc.F("The {0} let out silk and drifted off on the wind, {1} tiles", A, path.Count);
                    break;
                }
                case TailSweep:
                    foreach (var f in FoesAround(g, false)) { Hurt(f, 0.6f * Combat.Damage(g, f)); hit.Add(f); }
                    message = hit.Count == 0 ? Loc.F("The {0} swung its tail at nothing", A)
                                             : Loc.F("The {0} swept its tail round: {1} hit", A, Names(hit));
                    break;
                case Howl:
                    foreach (var friend in FriendsWithin(g, 3))
                        if (friend != g) { friend.GrantActions(1); hit.Add(friend); }
                    message = hit.Count == 0 ? Loc.F("The {0} howled, but none of its pack was near", A)
                                             : Loc.F("The {0} howled: {1} one more move this turn", A, Names(hit));
                    break;
                case Stoop:
                    Hurt(foe, 1.5f * Combat.Damage(g, foe));
                    hit.Add(foe);
                    message = Loc.F("The {0} stooped on the {1} from the sky", A, Name(foe));
                    break;
                case LungeFeed:
                case BubbleNet:
                {
                    float eaten = 0f;
                    var prey = Tiny(g, target);
                    if (a.id == BubbleNet && colonies != null) // the net closes on the tiles next to it too
                        foreach (var n in HexGrid.Instance.GetNeighbors(target))
                            if (n != g.Cell && HexGrid.Instance.GetNeighbors(g.Cell).Contains(n)) prey.AddRange(Tiny(g, n));
                    foreach (var p in prey.Distinct().ToList()) { eaten += Mathf.Max(0f, p.Hp); hit.Add(p); }
                    foreach (var p in hit) Combat.Remove(p);
                    g.Hp = Mathf.Min(g.MaxHp, g.Hp + g.Gain(0.5f * eaten));
                    message = Loc.F("The {0} engulfed {1} (+{2} HP)", A, Names(hit), Mathf.RoundToInt(0.5f * eaten));
                    hit.Clear(); // gone: nothing for the effect to point at
                    break;
                }
                case Kick:
                {
                    Hurt(foe, Combat.Damage(g, foe));
                    hit.Add(foe);
                    var back = Beyond(g.Cell, target);
                    bool pushed = back != null && colonies != null && foe.CanMove && !foe.IsBusy && foe.CanEnter(back)
                                  && colonies.OpenTo(back, foe) && colonies.NicheFreeFor(back, foe) && colonies.Flee(foe, back);
                    message = pushed ? Loc.F("The {0} kicked the {1} and knocked it back", A, Name(foe))
                                     : Loc.F("The {0} kicked the {1}", A, Name(foe));
                    break;
                }
                case ReflexBleed:
                case BloodSquirt:
                    bleedUntil[g] = until;
                    message = a.id == BloodSquirt ? Loc.F("The {0} is ready to squirt blood from its eyes: the next attacker is poisoned and its next turn lost", A)
                                                  : Loc.F("The {0} oozes bitter blood: the next attacker is poisoned", A);
                    break;
                case GlowLure:
                    foreach (var f in FoesAround(g, false).Where(Flies)) { f.Hold(); hit.Add(f); }
                    message = Loc.F("The {0} lit its lures: {1} caught in the threads", A, Names(hit));
                    break;
                case Wallow:
                    g.Hp = Mathf.Min(g.MaxHp, g.Hp + g.Gain(0.15f * g.MaxHp));
                    g.CurePoison();
                    message = Loc.F("The {0} wallowed in the mud: healed and rid of poison", A);
                    break;
                case HeatBall:
                    foe.Poison(0.12f * foe.MaxHp, 2);
                    hit.Add(foe);
                    message = Loc.F("The {0} balled round the {1} and cooked it: it loses HP for 2 turns", A, Name(foe));
                    break;
                case VenomSpit:
                    Hurt(foe, 0.05f * foe.MaxHp);
                    cowedUntil[foe] = until;
                    foe.Hold();
                    hit.Add(foe);
                    message = Loc.F("The {0} spat venom in the eyes of the {1}: blinded, it loses its next turn and deals 30% less damage", A, Name(foe));
                    break;
                case SlimeCloud:
                    slimeUntil[g] = until;
                    message = Loc.F("The {0} let out a cloud of slime: whatever attacks it chokes and loses its next turn", A);
                    break;
                case BoilingSpray:
                    Hurt(foe, foe.MaxHp / 6f);
                    foe.Hold();
                    hit.Add(foe);
                    message = Loc.F("The {0} blasted the {1} with boiling spray", A, Name(foe));
                    break;
                default:
                    message = Loc.T("Nothing happens");
                    return false;
            }

            lastUsed[(g, a.id)] = Turn;
            Progression.TreeTasks.Count(g, "action"); // for its species' item tasks
            if (a.id == DeathRoll) { }                         // the attack paid for it
            else if (a.UsesAttack) g.SpendActionAttack();
            else if (a.id == PlayDead) g.SpendActions(Mathf.Max(1, g.ActionsLeft));
            else if (!spent) g.SpendActions(1);
            if (a.id == InkJet) g.GrantActions(2);
            if (a.target != "line") g.PlayAction(a, target);
            AnimalActionFx.Play(g, a, target, hit, path, origin);
            Used?.Invoke(g, a);
            if (message != null)
            {
                Debug.Log($"[Actions] {message}");
                var human = g.Owner != null && g.Owner.IsHuman ? g : hit.FirstOrDefault(h => h.Owner != null && h.Owner.IsHuman);
                Combat.ReportFor(human ?? g, message);
            }
            return true;
        }

        // ---------- In a fight (Combat) ----------

        // Damage the attacker deals: less while cowed, startled or blinded
        public static float AttackFactor(ColonyGroup attacker) => Active(cowedUntil, attacker) ? Cowed : 1f;

        // Damage the defender takes: less puffed up or on guard
        public static float Guard(ColonyGroup defender, List<string> notes = null)
        {
            float f = 1f;
            if (Active(puffedUntil, defender)) { f *= Puffed; notes?.Add(Loc.F("the {0} was puffed up", Name(defender))); }
            if (Active(alertUntil, defender)) f *= Alert;
            return f;
        }

        public static bool Unswallowable(ColonyGroup g) => Active(puffedUntil, g) || Active(slimeUntil, g);

        // Alarmed: no ambush on it
        public static bool Alerted(ColonyGroup g) => Active(alertUntil, g);

        // Playing dead: a predator doesn't attack it
        public static bool Ignored(ColonyGroup defender, ColonyGroup attacker) =>
            Active(feignUntil, defender) && Combat.IsPredation(attacker, defender);

        // Hidden by its colours: it can't be attacked or picked out (Combat.Defender) until it moves or attacks
        public static bool Hidden(ColonyGroup g)
        {
            if (g == null || !hidden.TryGetValue(g, out var h)) return false;
            if (Turn <= h.until && g.Cell == h.at) return true;
            hidden.Remove(g);
            return false;
        }

        // It attacks: its colours give it away
        public static void Reveal(ColonyGroup g) { if (g != null) hidden.Remove(g); }

        // Leapt clear: the next attack on it misses (once); look: the preview, which doesn't use it up
        public static bool Dodges(ColonyGroup g, bool look = false)
        {
            if (!Active(dodgeUntil, g)) return false;
            if (!look) dodgeUntil.Remove(g);
            return true;
        }

        // Touching it costs the attacker (reflex bleeding, blood squirt, slime): what it does to the
        // attacker, as a note for the report, or null
        public static string Repel(ColonyGroup defender, ColonyGroup attacker)
        {
            string A = Name(attacker);
            if (Active(slimeUntil, defender)) { attacker.Hold(); return Loc.F("the {0} choked on slime and loses its next turn", A); }
            if (!Active(bleedUntil, defender)) return null;
            bleedUntil.Remove(defender);
            attacker.Poison(0.15f * attacker.MaxHp, 2);
            if (defender.Definition != null && Of(defender).Any(a => a.id == BloodSquirt))
            {
                attacker.Hold();
                return Loc.F("the {0} got blood in its eyes: poisoned, it loses its next turn", A);
            }
            return Loc.F("the {0} got a mouthful of bitter blood and is poisoned", A);
        }

        // The attacker's strike is a death roll: taken once, as the blow lands
        public static bool TakeRoll(ColonyGroup attacker) => attacker != null && rolling.Remove(attacker);

        // Tiles more it sees this turn (FogOfWar, through Abilities.VisionBonus)
        public static int VisionBonus(ColonyGroup g) => Active(sonarUntil, g) ? 2 : 0;

        // Whether the group is puffed up / playing dead / hidden now (its pose, ColonyGroup.Actions)
        public static bool IsPuffed(ColonyGroup g) => Active(puffedUntil, g);
        public static bool IsFeigning(ColonyGroup g) => Active(feignUntil, g);

        // What actions do to it now, for the panel ("" if nothing)
        public static string Status(ColonyGroup g)
        {
            var parts = new List<string>();
            if (Active(cowedUntil, g)) parts.Add(Loc.T("Cowed: deals 30% less damage"));
            if (Active(puffedUntil, g)) parts.Add(Loc.T("Puffed up: takes 40% less damage"));
            if (Active(feignUntil, g)) parts.Add(Loc.T("Playing dead: predators leave it alone"));
            if (Active(alertUntil, g)) parts.Add(Loc.T("On guard: can't be ambushed"));
            if (Hidden(g)) parts.Add(Loc.T("Hidden: can't be attacked until it moves or attacks"));
            if (Active(dodgeUntil, g)) parts.Add(Loc.T("Ready to dodge: the next attack misses"));
            if (Active(bleedUntil, g)) parts.Add(Loc.T("Bitter blood: its next attacker is poisoned"));
            if (Active(slimeUntil, g)) parts.Add(Loc.T("Slimed: attackers choke"));
            if (Active(sonarUntil, g)) parts.Add(Loc.T("Sonar: sees 2 tiles further this turn"));
            return string.Join("\n", parts);
        }

        // ---------- Wild and AI groups ----------

        // Uses one of its actions if the moment is right: a foe next to it (or prey in reach). Returns whether it did.
        public static bool TryAi(ColonyGroup g, System.Random rng)
        {
            if (g?.Cell == null) return false;
            var foes = FoesAround(g, false);
            bool hurt = g.Hp < 0.6f * g.MaxHp;
            bool threatened = foes.Any(f => Size(f) >= Size(g) || Combat.IsPredation(f, g));
            foreach (var a in Of(g))
            {
                if (a.id is DeathRoll or Sonar or Ballooning or Stampede or Leap || Blocker(g, a) != null) continue;
                bool worth = a.id switch
                {
                    LungeFeed or BubbleNet => true,
                    Stoop => rng.NextDouble() < 0.5,
                    Wallow => hurt || g.PoisonTurns > 0,
                    Howl => foes.Count > 0,
                    _ when foes.Count == 0 => false,
                    InkJet or Camouflage => threatened && hurt,
                    PuffUp or PlayDead or ReflexBleed or BloodSquirt or SlimeCloud => threatened && rng.NextDouble() < 0.6,
                    AlarmCall => threatened,
                    ElectricDischarge => FoesAround(g, true).Count > 0,
                    ThreatDisplay => foes.Any(f => Size(f) <= Size(g)) && rng.NextDouble() < 0.7,
                    _ => rng.NextDouble() < 0.5,
                };
                if (!worth) continue;
                HexCell target = null;
                if (a.Targeted)
                {
                    var tiles = Targets(g, a);
                    if (tiles.Count == 0) continue;
                    target = tiles[rng.Next(tiles.Count)];
                }
                if (Use(g, a, target, out _)) return true;
            }
            return false;
        }

        // ---------- Helpers ----------

        private static bool Active(Dictionary<ColonyGroup, int> map, ColonyGroup g)
        {
            if (g == null || !map.TryGetValue(g, out int until)) return false;
            if (Turn <= until) return true;
            map.Remove(g);
            return false;
        }

        private static float Size(ColonyGroup g) => Mathf.Max(g?.Definition?.sizeCm ?? 1f, 0.0001f);

        private static bool Foes(ColonyGroup a, ColonyGroup b) =>
            a != b && (a.Owner == null || b.Owner == null || a.Owner != b.Owner);

        private static bool SameLayer(ColonyGroup a, ColonyGroup b) => a.Layer == b.Layer;

        private static bool Flies(ColonyGroup g) => g.Style is ColonyStyle.Soar or ColonyStyle.Swarm;

        // Foreign groups on tile t in g's layer (and next to it, with `around`), not hidden
        private static List<ColonyGroup> GroupsAround(ColonyGroup g, HexCell t, bool around)
        {
            var list = new List<ColonyGroup>();
            var colonies = SpeciesColonies.Instance;
            var grid = HexGrid.Instance;
            if (colonies == null || grid == null || t == null) return list;
            var tiles = new List<HexCell> { t };
            if (around) tiles.AddRange(grid.GetNeighbors(t));
            foreach (var c in tiles)
            {
                if (c == null || (Ink.Hides(c) && c != g.Cell)) continue;
                foreach (var other in colonies.GroupsAt(c))
                    if (other?.Definition != null && Foes(g, other) && SameLayer(g, other) && !Hidden(other) && !list.Contains(other))
                        list.Add(other);
            }
            return list;
        }

        // Foreign groups next to it in its layer (and on its own tile too)
        private static List<ColonyGroup> FoesAround(ColonyGroup g, bool ownTile)
        {
            var list = new List<ColonyGroup>();
            var grid = HexGrid.Instance;
            if (grid == null || g.Cell == null) return list;
            foreach (var n in grid.GetNeighbors(g.Cell))
                foreach (var f in GroupsAround(g, n, false)) if (!list.Contains(f)) list.Add(f);
            if (ownTile) foreach (var f in GroupsAround(g, g.Cell, false)) if (!list.Contains(f)) list.Add(f);
            return list;
        }

        // Foreign groups within `range` tiles, any layer
        private static List<ColonyGroup> FoesWithin(ColonyGroup g, int range)
        {
            var list = new List<ColonyGroup>();
            var colonies = SpeciesColonies.Instance;
            var grid = HexGrid.Instance;
            if (colonies == null || grid == null || g.Cell == null) return list;
            foreach (var t in grid.GetCellsInRange(g.Cell, range))
                foreach (var other in colonies.GroupsAt(t))
                    if (other?.Definition != null && Foes(g, other)) list.Add(other);
            return list;
        }

        // The foe it would hit on tile t from afar (a stoop, a spit, a jet): the biggest it can fight, any layer
        private static ColonyGroup ReachFoe(ColonyGroup g, HexCell t)
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || t == null) return null;
            return colonies.GroupsAt(t)
                .Where(o => o?.Definition != null && Foes(g, o) && !Hidden(o) && Combat.CanFight(g, o))
                .OrderByDescending(Size)
                .FirstOrDefault();
        }

        // Foreign groups on t in its layer far too small to fight back (the lunge feed's prey)
        private static List<ColonyGroup> Tiny(ColonyGroup g, HexCell t)
        {
            var list = new List<ColonyGroup>();
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || t == null || Ink.Hides(t)) return list;
            foreach (var o in colonies.GroupsAt(t))
                if (o?.Definition != null && Foes(g, o) && SameLayer(g, o) && Size(o) <= TinyPrey * Size(g)) list.Add(o);
            return list;
        }

        // Groups of its side (its species, for wild ones) within `range` tiles, itself included
        private static List<ColonyGroup> FriendsWithin(ColonyGroup g, int range)
        {
            var list = new List<ColonyGroup> { g };
            var colonies = SpeciesColonies.Instance;
            var grid = HexGrid.Instance;
            if (colonies == null || grid == null || g.Cell == null) return list;
            foreach (var t in grid.GetCellsInRange(g.Cell, range))
                foreach (var other in colonies.GroupsAt(t))
                    if (other != g && other?.Definition != null &&
                        (g.Owner != null ? other.Owner == g.Owner : other.Owner == null && other.Definition == g.Definition))
                        list.Add(other);
            return list;
        }

        // The straight dashes it can make, one per direction: as far as it can go up to `range` tiles,
        // through tiles it can enter, ending on one with room for it
        private static List<List<HexCell>> Dashes(ColonyGroup g, int range)
        {
            var result = new List<List<HexCell>>();
            var grid = HexGrid.Instance;
            var colonies = SpeciesColonies.Instance;
            if (grid == null || colonies == null || g.Cell == null) return result;
            for (int e = 0; e < 6; e++)
            {
                var path = new List<HexCell>();
                List<HexCell> best = null;
                var at = g.Cell;
                for (int step = 0; step < range; step++)
                {
                    var next = PhenomenaUtil.EdgeNeighbors(grid, at)[e];
                    if (next == null || !g.CanEnter(next) || !colonies.OpenTo(next, g) || Ink.Hides(next)) break;
                    path.Add(next);
                    if (colonies.NicheFreeFor(next, g)) best = new List<HexCell>(path);
                    at = next;
                }
                if (best != null) result.Add(best);
            }
            return result;
        }

        // The tile on the far side of `to`, seen from `from` (where a kick sends it)
        private static HexCell Beyond(HexCell from, HexCell to)
        {
            var grid = HexGrid.Instance;
            if (grid == null || from == null || to == null) return null;
            var edges = PhenomenaUtil.EdgeNeighbors(grid, from);
            for (int e = 0; e < 6; e++)
                if (edges[e] == to) return PhenomenaUtil.EdgeNeighbors(grid, to)[e];
            return null;
        }

        // `amount` HP off, but never the last point
        private static void Hurt(ColonyGroup g, float amount)
        {
            if (g == null || amount <= 0f) return;
            float loss = Mathf.Min(g.Loss(amount), Mathf.Max(0f, g.Hp - 1f));
            g.Hp -= loss;
        }

        private static string Name(ColonyGroup g) => Loc.T(g?.Definition?.commonName ?? "?");

        private static string Names(List<ColonyGroup> groups)
        {
            if (groups.Count == 0) return Loc.T("nothing");
            var names = groups.Select(Name).Distinct().ToList();
            return names.Count <= 2 ? string.Join(Loc.T(" and "), names) : Loc.F("{0} groups", groups.Count);
        }
    }
}
