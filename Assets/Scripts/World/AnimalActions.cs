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
        public string realm;                         // and every group of a player with this realm ability (RealmAbilities.Has)
        public List<string> groups = new();          // and species of these species.json groups
        public List<string> species = new();         // and these species
        // self | area | foe (an animal next to it) | attack (an attack on one, through Combat) |
        // reach (an animal up to `range` tiles off) | line (a dash of up to `range` tiles in a straight line)
        public string target = "self";
        public int range = 1;
        public bool attack;                          // it is the group's attack for the turn
        public float splash;                         // the share of its damage that foes next to the target also take (0 for none)
        public string fx;                            // the effect AnimalActionFx plays
        public string type;                          // its attack type (DamageTypes), "" for none
        public bool Targeted => target is "foe" or "attack" or "reach" or "line";
        public bool UsesAttack => attack || target == "attack";
    }

    [Serializable]
    public class ActionsFile { public List<ActionDefinition> actions; }

    // Special actions animals take on an order of their own (Resources/Data/actions.json), each with
    // its own button on the unit panel (UI/ActionButtons) and its own effect on the map (AnimalActionFx).
    // Unlike the passive Abilities, which work by themselves in a fight (some of them here, in the
    // fight hooks: puffing up, playing dead, bitter blood, slime, a startling flash), an action is
    // used when the player says so, takes one action (or the attack, for those marked "attack"),
    // and can be used once a turn. What each does is in its description in actions.json;
    // the rules here are:
    //  - a few ("splash" in actions.json) also hurt the foes next to their target, for that share of a normal blow
    //  - a blow can kill, as in a fight (Combat.Fell: a shell bed or a shed limb may still save the
    //    animal, bone_wars wins it over; the kill counts for the attacker); only what an action costs
    //    the user itself never takes its last HP
    //  - what lasts does so until the end of the next turn
    //  - a dash ("line") costs one action however far it goes
    //  - stunned, held, glued or tangled: half its actions next turn (ColonyGroup.Hold)
    //  - the stoop is made from the sky and the leap from under the water, each on an animal in
    //    the surface layer (on the ground or the water's surface) of a tile in reach, its own included
    // Wild and AI groups use them too (TryAi). What was used this turn and the effects are not saved: a loaded game
    // starts afresh.
    public static class AnimalActions
    {
        public const string InkJet = "ink_jet", ElectricDischarge = "electric_discharge", NoxiousSpray = "noxious_spray",
                            TailSlap = "tail_slap", ThreatDisplay = "threat_display",
                            AlarmCall = "alarm_call", DeathRoll = "death_roll", Stampede = "stampede",
                            TailSweep = "tail_sweep", Howl = "howl", Stoop = "stoop", LungeFeed = "lunge_feed",
                            Leap = "leap", Kick = "kick", Ballooning = "ballooning",
                            GlowLure = "glow_lure", Wallow = "wallow", HeatBall = "heat_ball", GlueSquirt = "glue_squirt",
                            VenomSpit = "venom_spit", Cavitation = "cavitation_snap", WaterJet = "water_jet",
                            BoilingSpray = "boiling_spray",
                            BubbleNet = "bubble_net",
                            SynchronousFlash = "synchronous_flash", InsulinCloud = "insulin_cloud", BeachCharge = "beach_charge",
                            ShellSmash = "shell_smash", ArmyRaid = "army_raid", SelfDestruct = "self_destruct",
                            CuvierianThreads = "cuvierian_threads", QuillCharge = "quill_charge",
                            Engulf = "engulf", ToxicystVolley = "toxicyst_volley", Encyst = "encyst",
                            FlagellarDash = "flagellar_dash", Contract = "contract",
                            Tame = "tame", SwapSides = "swap_sides";

        private const float TinyPrey = 0.05f;  // the lunge feed and bubble net eat animals this small next to it
        private const int FlashReach = 3;      // tiles the synchronous flash reaches

        private static List<ActionDefinition> all;
        private static readonly Dictionary<(ColonyGroup, string), int> lastUsed = new();
        private static readonly Dictionary<ColonyGroup, int> lastFree = new(); // ink_and_lightning: the turn it used its free action
        private static readonly Dictionary<ColonyGroup, int> puffedUntil = new(), feignUntil = new(),
                                                             alertUntil = new(), dodgeUntil = new();
        private static readonly Dictionary<ColonyGroup, (int until, HexCell at)> hidden = new();
        private static readonly HashSet<ColonyGroup> rolling = new(); // its next attack is a death roll
        private static readonly Dictionary<ColonyGroup, int> cystUntil = new(); // encysted: nothing harms it until its next turn begins

        // Something was used, for the panel and the map (the group, the action)
        public static event Action<ColonyGroup, ActionDefinition> Used;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        private static void Reset()
        {
            lastUsed.Clear(); lastFree.Clear(); burrowedTurn.Clear(); cystUntil.Clear(); puffedUntil.Clear(); feignUntil.Clear(); alertUntil.Clear();
            dodgeUntil.Clear(); feignedTurn.Clear(); hidden.Clear(); rolling.Clear();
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
                    || (!string.IsNullOrEmpty(a.ability) && Abilities.Has(g, a.ability))
                    || (!string.IsNullOrEmpty(a.realm) && RealmAbilities.Has(g.Owner, a.realm))
                    || (a.id == Tame && g.Owner != null && TraitBonuses.Effects(g).tame) // an item's signature effect
                    || Imitation.Learnt(g, a.id))                                        // learnt from another kind
                    list.Add(a);
            return list;
        }

        // No cooldowns: each action can be used every turn, but once a turn (it costs an action, and
        // some give actions back: ink jet, howl), so it can't be repeated for free moves
        public static bool UsedThisTurn(ColonyGroup g, ActionDefinition a) =>
            lastUsed.TryGetValue((g, a.id), out int t) && t == Turn;

        // Why it can't be used now, or null
        public static string Blocker(ColonyGroup g, ActionDefinition a)
        {
            using var typed = new Typed(a);
            if (g == null || a == null || g.Cell == null) return Loc.T("Nothing selected");
            if (g.JustBorn) return Loc.T("New this turn: it can act from the next turn");
            if (g.IsBusy) return Loc.T("Busy");
            if (UsedThisTurn(g, a)) return Loc.T("Already used this turn");
            bool free = Free(g, a);
            if (free && lastFree.TryGetValue(g, out int ft) && ft == Turn) return Loc.T("Already used a special action this turn");
            if (g.Owner != null && g.ActionsLeft <= 0 && !free) return Loc.T("No actions left this turn");
            if (a.UsesAttack && !g.CanStrike) return Loc.T("It has already attacked this turn");
            if ((a.target == "line" || a.id == FlagellarDash) && (!g.CanMove || g.Halted)) return Loc.T("It can't move now");
            if (a.id == Stoop && g.Layer != MapLayer.Sky) return Loc.T("Only from the sky: take off first");
            if (a.id == Leap && (g.Layer != MapLayer.Under || !g.Cell.IsWater)) return Loc.T("Only from under the water");
            if (a.id == Wallow && !Muddy(g.Cell) && !Bioworks.Bathes(g)) return Loc.T("Only in a wetland, by a river or on a lakeshore");
            if (a.Targeted && Targets(g, a).Count == 0)
                return a.target == "line" ? Loc.T("No free way to go") : a.id == LungeFeed || a.id == BubbleNet ? Loc.T("No small prey next to it")
                     : a.id == Engulf ? Loc.T("No smaller protist next to it")
                     : a.id == SwapSides ? Loc.T("No other player's animal next to it on the seabed")
                     : Imitation.Is(a.id) ? Loc.T("No other kind of animal next to it has anything to learn") : Loc.T("No foe in reach");
            if (a.id == Wallow && g.Hp >= g.MaxHp && g.PoisonTurns == 0) return Loc.T("It is unhurt");
            if (a.id == SynchronousFlash && Waiting(g).Count == 0) return Loc.T("None of its kind near it is waiting to reproduce");
            if (a.id is InsulinCloud or ArmyRaid && PreyAround(g).Count == 0) return Loc.T("No prey next to it");
            if (a.id is SelfDestruct or CuvierianThreads && FoesAround(g, false).Count == 0) return Loc.T("No foe in reach");
            if (a.id == SwapSides && !OnSeabedFloor(g)) return Loc.T("Only on the seabed");
            if (a.id == Tame)
            {
                int cheapest = Targets(g, a).Min(t => RealmAbilities.TameCost(Combat.Defender(g, t)));
                int ep = RealmAbilities.PointsOf(g.Owner);
                if (ep < cheapest) return Loc.F("Needs {0} EP (you have {1})", cheapest, ep);
            }
            return null;
        }

        // ink_and_lightning: the player's special actions take no action (an attack one still takes
        // the attack), but each group gets one a turn. Not the realm's own actions (taming).
        private static bool Free(ColonyGroup g, ActionDefinition a) =>
            g?.Owner != null && string.IsNullOrEmpty(a.realm) && RealmAbilities.Has(g.Owner, RealmAbilities.FreeActions);

        // The tiles it can aim a targeted action at
        public static List<HexCell> Targets(ColonyGroup g, ActionDefinition a)
        {
            using var typed = new Typed(a);
            var list = new List<HexCell>();
            var grid = HexGrid.Instance;
            if (g?.Cell == null || grid == null) return list;
            switch (a.target)
            {
                case "line":
                    foreach (var path in Dashes(g, a.range)) list.Add(path[path.Count - 1]);
                    break;
                case "reach":
                    if (a.id is Stoop or Leap) // straight down from the sky, or up out of the water, onto the surface
                    {
                        var tiles = grid.GetCellsInRange(g.Cell, Mathf.Max(1, a.range)).ToList();
                        if (!tiles.Contains(g.Cell)) tiles.Add(g.Cell);
                        foreach (var t in tiles)
                            if (!Ink.HidesFrom(t, g) && SurfaceFoe(g, t, a.id == Leap) != null) list.Add(t);
                        break;
                    }
                    foreach (var t in grid.GetCellsInRange(g.Cell, Mathf.Max(1, a.range)))
                        if (t != g.Cell && !Ink.HidesFrom(t, g) && ReachFoe(g, t) != null) list.Add(t);
                    break;
                default:
                    foreach (var n in grid.GetNeighbors(g.Cell))
                    {
                        if (a.id == LungeFeed || a.id == BubbleNet) { if (Tiny(g, n).Count > 0) list.Add(n); continue; }
                        if (a.id == Engulf) { if (Engulfable(g, n) != null) list.Add(n); continue; }
                        if (Imitation.Is(a.id)) { if (Imitation.Teacher(g, n, a.id) != null) list.Add(n); continue; } // any other kind, friend or foe
                        if (a.id == SwapSides) { if (Swappable(g, n) != null) list.Add(n); continue; } // another player's group on the seabed
                        if (a.id == Tame) { if (Combat.Defender(g, n) is { Owner: null }) list.Add(n); continue; } // a wild group
                        if (a.id == BeachCharge) { if (ShorePrey(g, n) != null) list.Add(n); continue; }
                        var foe = Combat.Defender(g, n);
                        if (foe == null || Immune(foe)) continue; // its defenses make it immune to the action's type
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
            using var typed = new Typed(a);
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
            ColonyGroup foe = a.id == BeachCharge ? ShorePrey(g, target) : a.id == Engulf ? Engulfable(g, target)
                            : a.id == SwapSides ? Swappable(g, target)
                            : Imitation.Is(a.id) ? Imitation.Teacher(g, target, a.id)
                            : a.id is Stoop or Leap ? SurfaceFoe(g, target, a.id == Leap)
                            : a.target is "foe" ? Combat.Defender(g, target) : a.target == "reach" ? ReachFoe(g, target) : null;
            hpBefore.Clear();
            bool spent = false;               // the dash pays for itself
            bool gone = false;                // it gave itself up (a burst)
            var origin = g.Cell;

            switch (a.id)
            {
                // ---------- first batch ----------
                case InkJet:
                    Ink.Cloud(g.Cell, until);
                    message = Loc.F("The {0} squirted ink and can jet off (one more move this turn)", A);
                    break;
                case ElectricDischarge:
                    foreach (var f in FoesAround(g, true)) { HurtT(f, Combat.Damage(g, f)); HoldT(f); hit.Add(f); }
                    message = hit.Count == 0 ? Loc.F("The {0} discharged, but nothing was near", A)
                                             : Loc.F("The {0} discharged: {1} stunned", A, Names(hit));
                    break;
                case NoxiousSpray:
                case TailSlap:
                case GlueSquirt:
                case Cavitation:
                    if (a.id != GlueSquirt) HurtT(foe, Combat.Damage(g, foe)); // a normal blow of its type (glue only holds)
                    HoldT(foe);
                    hit.Add(foe);
                    message = a.id switch
                    {
                        TailSlap   => Loc.F("The {0} slapped the water: the {1} is stunned", A, Name(foe)),
                        GlueSquirt => Loc.F("The {0} glued the {1} down: half its actions next turn", A, Name(foe)),
                        Cavitation => Loc.F("The {0} snapped its claw: the shock wave stunned the {1}", A, Name(foe)),
                        _          => Loc.F("The {0} sprayed the {1}: half its actions next turn", A, Name(foe)),
                    };
                    break;
                case WaterJet:
                case BoilingSpray:
                    HurtT(foe, Combat.Damage(g, foe)); // a shot from where it is: a normal blow, with no counterattack
                    hit.Add(foe);
                    message = a.id == WaterJet ? Loc.F("The {0} shot the {1} with a jet of water", A, Name(foe))
                                               : Loc.F("The {0} blasted the {1} with boiling spray", A, Name(foe));
                    break;
                case ThreatDisplay:
                    foreach (var f in FoesAround(g, false))
                    {
                        if (Size(f) > Size(g) || !Takes(f)) continue; // insensitive animals aren't cowed (mind)
                        f.Hold();
                        hit.Add(f);
                    }
                    message = hit.Count == 0 ? Loc.F("The {0} put on a show, but nothing near was impressed", A)
                                             : Loc.F("The {0} cowed {1}: half its actions next turn", A, Names(hit));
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
                case Stampede:
                case Ballooning:
                {
                    path = Dashes(g, a.range).FirstOrDefault(p => p[p.Count - 1] == target);
                    if (path == null || colonies == null) { message = Loc.T("No free way to go"); return false; }
                    g.GrantActions(path.Count - (Free(g, a) ? 0 : 1)); // the dash costs one action however far it goes (none if free)
                    if (!colonies.Travel(g, path)) { message = Loc.T("No free way to go"); return false; }
                    spent = true;
                    if (a.id == Stampede)
                    {
                        foreach (var t in path)
                            foreach (var f in GroupsAround(g, t, true))
                                if (!hit.Contains(f)) { HurtT(f, Combat.Damage(g, f)); hit.Add(f); }
                        message = hit.Count == 0 ? Loc.F("The {0} stampeded {1} tiles", A, path.Count)
                                                 : Loc.F("The {0} stampeded {1} tiles and trampled {2}", A, path.Count, Names(hit));
                    }
                    else message = Loc.F("The {0} let out silk and drifted off on the wind, {1} tiles", A, path.Count);
                    break;
                }
                case TailSweep:
                    foreach (var f in FoesAround(g, false)) { HurtT(f, Combat.Damage(g, f)); hit.Add(f); }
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
                case Leap:
                    HurtT(foe, Combat.Damage(g, foe));
                    hit.Add(foe);
                    message = a.id == Stoop ? Loc.F("The {0} stooped on the {1} from the sky", A, Name(foe))
                                            : Loc.F("The {0} burst out of the water at the {1}", A, Name(foe));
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
                    HurtT(foe, Combat.Damage(g, foe));
                    hit.Add(foe);
                    var back = Beyond(g.Cell, target);
                    bool pushed = back != null && colonies != null && foe.CanMove && !foe.IsBusy && foe.CanEnter(back)
                                  && colonies.OpenTo(back, foe) && colonies.NicheFreeFor(back, foe) && colonies.Flee(foe, back);
                    message = pushed ? Loc.F("The {0} kicked the {1} and knocked it back", A, Name(foe))
                                     : Loc.F("The {0} kicked the {1}", A, Name(foe));
                    break;
                }
                case GlowLure:
                    foreach (var f in FoesAround(g, false).Where(Flies)) { HoldT(f); hit.Add(f); }
                    message = Loc.F("The {0} lit its lures: {1} caught in the threads", A, Names(hit));
                    break;
                case Wallow:
                    g.Hp = Mathf.Min(g.MaxHp, g.Hp + g.Gain(0.15f * g.MaxHp));
                    g.CurePoison();
                    message = Loc.F("The {0} wallowed in the mud: healed and rid of poison", A);
                    break;
                case HeatBall:
                    HurtT(foe, Combat.Damage(g, foe));
                    hit.Add(foe);
                    message = Loc.F("The {0} balled round the {1} and cooked it", A, Name(foe));
                    break;
                case VenomSpit:
                    PoisonT(foe);
                    hit.Add(foe);
                    message = Loc.F("The {0} spat venom at the {1}: it is poisoned", A, Name(foe));
                    break;

                // ---------- third batch ----------
                case SynchronousFlash:
                    foreach (var copy in Waiting(g)) { copy.lastBred = -999; if (copy.group != null) hit.Add(copy.group); }
                    message = Loc.F("The {0} flashed in time with its kind: {1} can reproduce again", A, Names(hit));
                    break;
                case InsulinCloud:
                    foreach (var f in PreyAround(g)) { if (Takes(f)) f.StopHealing(); hit.Add(f); }
                    message = Loc.F("The {0} let out insulin: {1} can't heal next turn", A, Names(hit));
                    break;
                case BeachCharge:
                    HurtT(foe, Combat.Damage(g, foe));
                    hit.Add(foe);
                    message = Loc.F("The {0} charged up the shore at the {1}", A, Name(foe));
                    break;
                case ShellSmash:
                {
                    bool shelled = DamageTypes.Against(foe, a.type) == DamageTypes.Stand.Weak; // its blow breaks shells (DamageTypes)
                    HurtT(foe, Combat.Damage(g, foe));
                    hit.Add(foe);
                    message = shelled ? Loc.F("The {0} smashed the {1}'s armour open", A, Name(foe))
                                      : Loc.F("The {0} smashed the {1}", A, Name(foe));
                    break;
                }
                case ArmyRaid:
                {
                    int fled = 0;
                    foreach (var f in PreyAround(g))
                    {
                        hit.Add(f);
                        var away = Beyond(g.Cell, f.Cell);
                        if (away != null && colonies != null && f.CanMove && !f.IsBusy && f.CanEnter(away)
                            && colonies.OpenTo(away, f) && colonies.NicheFreeFor(away, f) && colonies.Flee(f, away)) { fled++; continue; }
                        HurtT(f, Combat.Damage(g, f));
                    }
                    message = fled == hit.Count ? Loc.F("The {0} raided: {1} fled before it", A, Names(hit))
                                                : Loc.F("The {0} raided: {1} fled or were overrun", A, Names(hit));
                    break;
                }
                case SelfDestruct:
                    foreach (var f in FoesAround(g, false)) { HurtT(f, Combat.Damage(g, f)); HoldT(f); hit.Add(f); }
                    gone = true;
                    message = Loc.F("The {0} burst open and glued down {1}: the group is gone", A, Names(hit));
                    break;
                case CuvierianThreads:
                    foreach (var f in FoesAround(g, false)) { HoldT(f); hit.Add(f); }
                    HurtSelf(g, g.MaxHp / 4f);
                    message = Loc.F("The {0} shot out sticky threads: {1} tangled, with half its actions next turn", A, Names(hit));
                    break;
                case Tame:
                {
                    if (Evolution.EvolutionManager.Instance != null && !Evolution.EvolutionManager.Instance.HasRoomFor(g.Owner, foe))
                    { message = Loc.F("At most {0} species at once", Evolution.EvolutionManager.SpeciesCap(g.Owner.Index)); return false; }
                    int cost = RealmAbilities.TameCost(foe);
                    if (RealmAbilities.PointsOf(g.Owner) < cost) { message = Loc.F("Needs {0} EP (you have {1})", cost, RealmAbilities.PointsOf(g.Owner)); return false; }
                    RealmAbilities.SpendOf(g.Owner, cost);
                    string wild = Name(foe);
                    if (Evolution.EvolutionManager.Instance != null) Evolution.EvolutionManager.Instance.ChangeOwner(foe, g.Owner);
                    else foe.Owner = g.Owner;
                    foe.BornTurn = Turn; // it acts for its new player from the next turn
                    Territory.TerritoryManager.Instance?.Refresh();
                    hit.Add(foe);
                    message = Loc.F("The {0} is tamed and joins you (−{1} EP)", wild, cost);
                    break;
                }
                case SwapSides:
                {
                    // seaway_exchange: the two groups change sides, each acting for its new player from the next turn
                    var mine = g.Owner; var theirs = foe.Owner;
                    string A2 = Name(g), B2 = Name(foe);
                    var evo = Evolution.EvolutionManager.Instance;
                    if (evo != null && (!evo.HasRoomFor(mine, foe) || !evo.HasRoomFor(theirs, g)))
                    { message = Loc.T("One side has too many species to take the other's"); return false; }
                    if (evo != null) { evo.ChangeOwner(g, theirs); evo.ChangeOwner(foe, mine); }
                    else { g.Owner = theirs; foe.Owner = mine; }
                    g.BornTurn = Turn; foe.BornTurn = Turn;
                    Territory.TerritoryManager.Instance?.Refresh();
                    hit.Add(foe); hit.Add(g);
                    message = Loc.F("The {0} and the {1} swapped sides: the {0} now acts for {2}, the {1} for {3}", A2, B2, theirs.IsHuman ? Loc.T("you") : Loc.T(theirs.Name), mine.IsHuman ? Loc.T("you") : Loc.T(mine.Name));
                    break;
                }
                case QuillCharge:
                    HurtT(foe, Combat.Damage(g, foe));
                    PoisonT(foe);
                    hit.Add(foe);
                    message = Loc.F("The {0} ran backwards into the {1}: its quills are stuck in the wound", A, Name(foe));
                    break;

                // ---------- protists ----------
                case Engulf:
                {
                    float eaten = Mathf.Max(0f, foe.Hp);
                    string taken = Abilities.Absorb(g, foe, new System.Random(Turn * 7919 ^ foe.GetHashCode()));
                    Combat.Remove(foe);
                    g.Hp = Mathf.Min(g.MaxHp, g.Hp + g.Gain(0.5f * eaten));
                    message = taken == null ? Loc.F("The {0} engulfed the {1} (+{2} HP)", A, Name(foe), Mathf.RoundToInt(0.5f * eaten))
                                            : Loc.F("The {0} engulfed the {1} (+{2} HP) and took in its {3} for good", A, Name(foe), Mathf.RoundToInt(0.5f * eaten), taken);
                    break; // (gone: nothing for the effect to point at)
                }
                // ---------- learning from another kind (Imitation) ----------
                case Imitation.Mimic:
                case Imitation.ColourChange:
                case Imitation.CopyBlows:
                {
                    string learnt = Imitation.Learn(g, foe, a.id);
                    hit.Add(foe);
                    message = g.Owner == null // a wild one: the wild keeps it (Imitation)
                        ? Loc.F(a.id == Imitation.Mimic ? "The wild {0} copied the {1}'s sounds ({2}): every wild animal knows them now"
                              : a.id == Imitation.CopyBlows ? "The wild {0} copied the {1}'s blows ({2}): every wild animal knows them now"
                                                        : "The wild {0} took on the {1}'s colours ({2}): every wild animal knows them now", A, Name(foe), learnt)
                        : a.id == Imitation.CopyBlows
                        ? Loc.F("The {0} watched the {1} strike and copied all the blows it lacked ({2}): your species keeps them for good", A, Name(foe), learnt)
                        : a.id == Imitation.Mimic
                        ? Loc.F("The {0} copied all the {1}'s sounds it lacked ({2}): your species keeps them for good", A, Name(foe), learnt)
                        : Loc.F("The {0} took on all the {1}'s colours it lacked ({2}): your species keeps them for good", A, Name(foe), learnt);
                    break;
                }
                case ToxicystVolley:
                    PoisonT(foe);
                    HoldT(foe);
                    hit.Add(foe);
                    message = Loc.F("The {0} fired its toxicysts into the {1}: poisoned, with half its actions next turn", A, Name(foe));
                    break;
                case Encyst:
                    cystUntil[g] = until;
                    message = Loc.F("The {0} sealed itself in a cyst: nothing harms it until its next turn", A);
                    break;
                case FlagellarDash:
                    message = Loc.F("The {0} lashed its flagellum: two more moves this turn", A);
                    break;
                case Contract:
                    dodgeUntil[g] = until;
                    message = Loc.F("The {0} snapped short: the next attack on it misses", A);
                    break;
                default:
                    message = Loc.T("Nothing happens");
                    return false;
            }

            bool freeUse = Free(g, a); // ink_and_lightning: its splash doubles, and it doesn't end the move (SpendActionAttack)
            float splash = freeUse ? a.splash * 2f : a.splash;
            if (splash > 0f && foe != null && target != null) // the blow spills over onto the target's neighbours
            {
                var spilled = GroupsAround(g, target, true).Where(f => f != foe && f != g).ToList();
                foreach (var f in spilled) { HurtT(f, splash * Combat.Damage(g, f)); hit.Add(f); }
                if (spilled.Count > 0 && message != null) message += Loc.F(" (it spilled over onto {0}: {1}% damage)", Names(spilled), Mathf.RoundToInt(splash * 100f));
            }
            if (splash > 0f && foe == null && a.target == "area" && hit.Count > 0) // an area one arcs on to those next to the ones it hit
            {
                var arced = hit.Where(h => h != g && h.Cell != null).SelectMany(h => GroupsAround(g, h.Cell, true)).Where(f => f != g && !hit.Contains(f)).Distinct().ToList();
                foreach (var f in arced) { HurtT(f, splash * Combat.Damage(g, f)); hit.Add(f); }
                if (arced.Count > 0 && message != null) message += Loc.F(" (it arced on to {0}: {1}% damage)", Names(arced), Mathf.RoundToInt(splash * 100f));
            }
            if (message != null && !string.IsNullOrEmpty(a.type)) // how the foes' defenses met it
            {
                var notes = hit.Where(h => h != g).Select(h => DamageTypes.Note(h, a.type)).Where(n => n != null).Distinct().ToList();
                if (notes.Count > 0) message += " (" + string.Join("; ", notes) + ")";
            }
            // those it wore down to nothing die as in a fight (Combat.Fell), removed once the effect has set off
            var felled = new List<ColonyGroup>();
            foreach (var h in hit.Distinct().ToList())
            {
                if (h == g || h.Hp > 0f) continue;
                if (Combat.Fell(g, h, hpBefore.TryGetValue(h, out float before) ? before : h.Hp, out string fate)) felled.Add(h);
                if (fate != null && message != null) message += " — " + fate;
            }
            lastUsed[(g, a.id)] = Turn;
            if (freeUse) lastFree[g] = Turn;
            Progression.TreeTasks.Count(g, "action"); // for its species' item tasks
            Progression.TreeTasks.Count(g, "use:" + a.id);
            if (a.id == DeathRoll) { }                         // the attack paid for it
            else if (a.UsesAttack) g.SpendActionAttack(freeUse);
            else if (!spent && !freeUse) g.SpendActions(1);
            if (a.id == InkJet) g.GrantActions(freeUse ? 1 : 2); // one more move either way
            if (a.id == FlagellarDash) g.GrantActions(freeUse ? 2 : 3); // two more moves either way
            if (a.id == Encyst) g.SpendActions(g.ActionsLeft); // shut in: no more this turn
            if (a.target != "line") g.PlayAction(a, target);
            AnimalActionFx.Play(g, a, target, hit, path, origin);
            Used?.Invoke(g, a);
            if (message != null)
            {
                Debug.Log($"[Actions] {message}");
                var human = g.Owner != null && g.Owner.IsHuman ? g : hit.FirstOrDefault(h => h.Owner != null && h.Owner.IsHuman);
                Combat.ReportFor(human ?? g, message);
            }
            foreach (var f in felled) Combat.Remove(f);
            if (gone) Combat.Remove(g); // after its effect has set off from where it was
            return true;
        }

        // ---------- In a fight (Combat) ----------

        // Dives into its burrow (Abilities.Burrow): the attack misses, once a turn, unless the attacker
        // senses it through the ground (electric sense); look: the preview, which doesn't use it up
        private static readonly Dictionary<ColonyGroup, int> burrowedTurn = new();
        public static bool Burrows(ColonyGroup defender, ColonyGroup attacker, bool look = true)
        {
            if (!Abilities.Has(defender, Abilities.Burrow) || Abilities.Has(attacker, Abilities.Electroreception)) return false;
            if (burrowedTurn.TryGetValue(defender, out int t) && t == Turn) return false;
            if (!look) burrowedTurn[defender] = Turn;
            return true;
        }

        public static bool Unswallowable(ColonyGroup g) => Abilities.Has(g, Abilities.Inflation) || Abilities.Has(g, Abilities.Slime);

        // Alarmed: no ambush on it
        public static bool Alerted(ColonyGroup g) => Active(alertUntil, g);

        // Playing dead (Abilities.Thanatosis): the first predator to go for it in a turn loses
        // interest; look: the preview, which doesn't use it up
        private static readonly Dictionary<ColonyGroup, int> feignedTurn = new();
        public static bool Ignored(ColonyGroup defender, ColonyGroup attacker, bool look = true)
        {
            if (!Abilities.Has(defender, Abilities.Thanatosis) || !Combat.IsPredation(attacker, defender)) return false;
            if (!DamageTypes.TakesEffect(attacker, "mind")) return false; // an insensitive predator isn't fooled
            if (feignedTurn.TryGetValue(defender, out int t) && t == Turn) return false;
            if (!look) { feignedTurn[defender] = Turn; feignUntil[defender] = Turn; } // (and lies still for the rest of the turn)
            return true;
        }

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

        // Encysted (Encyst): no attack or action harms it, and it doesn't go hungry, until its next
        // turn begins (ColonyGroup.BeginTurn: Hatch)
        public static bool Encysted(ColonyGroup g) => Active(cystUntil, g);
        public static void Hatch(ColonyGroup g) { if (g != null) cystUntil.Remove(g); }

        // Leapt clear: the next attack on it misses (once); look: the preview, which doesn't use it up
        public static bool Dodges(ColonyGroup g, bool look = false)
        {
            if (!Active(dodgeUntil, g)) return false;
            if (!look) dodgeUntil.Remove(g);
            return true;
        }

        // An attack lands on it: it puffs up (the pose, for the rest of the turn)
        public static void Struck(ColonyGroup defender)
        {
            if (Abilities.Has(defender, Abilities.Inflation)) puffedUntil[defender] = Turn;
        }

        // Touching it costs the attacker, every time (slime, reflex bleeding, blood squirted from the
        // eyes): what it does to the attacker, as a note for the report, or null
        public static string Repel(ColonyGroup defender, ColonyGroup attacker)
        {
            string A = Name(attacker);
            // slime entangles; squirted and bitter blood are foul: it can't heal (DamageTypes: its defenses may stop them)
            if (Abilities.Has(defender, Abilities.Slime))
                return DamageTypes.TakesEffect(attacker, "entangle") ? Hold(attacker, Loc.F("the {0} choked on slime: half its actions next turn", A)) : DamageTypes.Note(attacker, "entangle");
            if (Abilities.Has(defender, Abilities.BloodSquirt))
            {
                if (!DamageTypes.TakesEffect(attacker, "poison")) return DamageTypes.Note(attacker, "poison");
                attacker.StopHealing();
                attacker.Hold();
                return Loc.F("the {0} got foul blood in its eyes: it can't heal and has half its actions next turn", A);
            }
            if (!Abilities.Has(defender, Abilities.ReflexBleeding)) return null;
            if (!DamageTypes.TakesEffect(attacker, "poison")) return DamageTypes.Note(attacker, "poison");
            attacker.StopHealing();
            return Loc.F("the {0} got a mouthful of bitter blood: it can't heal next turn", A);
        }

        private static string Hold(ColonyGroup g, string note)
        {
            g.Hold();
            return note;
        }

        // The attacker's strike is a death roll: taken once, as the blow lands
        public static bool TakeRoll(ColonyGroup attacker) => attacker != null && rolling.Remove(attacker);

        // Whether the group is puffed up / playing dead / hidden now (its pose, ColonyGroup.Actions)
        public static bool IsPuffed(ColonyGroup g) => Active(puffedUntil, g);
        public static bool IsFeigning(ColonyGroup g) => Active(feignUntil, g);

        // What actions do to it now, for the panel ("" if nothing)
        public static string Status(ColonyGroup g)
        {
            var parts = new List<string>();
            if (Active(alertUntil, g)) parts.Add(Loc.T("On guard: can't be ambushed"));
            if (Hidden(g)) parts.Add(Loc.T("Hidden: can't be attacked until it moves or attacks"));
            if (Active(dodgeUntil, g)) parts.Add(Loc.T("Ready to dodge: the next attack misses"));
            if (Encysted(g)) parts.Add(Loc.T("Encysted: nothing harms it until its next turn"));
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
                if (a.id == Stoop && g.Layer != MapLayer.Sky)
                {
                    if (rng.NextDouble() < 0.5 && StoopFromBelow(g, a, rng)) return true;
                    continue;
                }
                if (a.id is DeathRoll or Ballooning or Stampede or FlagellarDash || Blocker(g, a) != null) continue;
                bool worth = a.id switch
                {
                    LungeFeed or BubbleNet or BeachCharge or Engulf => true,
                    Imitation.Mimic or Imitation.ColourChange or Imitation.CopyBlows => true,
                    Tame => true,                       // Blocker has checked the EP
                    SwapSides => false,                 // a player's choice
                    SynchronousFlash => true,
                    Stoop or Leap => rng.NextDouble() < 0.5,
                    Wallow => hurt || g.PoisonTurns > 0,
                    Howl => foes.Count > 0,
                    _ when foes.Count == 0 => false,
                    SelfDestruct => threatened && g.Hp < 0.4f * g.MaxHp, // a last resort
                    CuvierianThreads => threatened && g.Hp > 0.5f * g.MaxHp,
                    InkJet or Encyst => threatened && hurt,
                    Contract => threatened,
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

        // A wild or AI flier on the ground with prey below in reach: it takes off into the sky, stoops on
        // the prey and comes back down to its own layer (the AI doesn't otherwise change layers). Taking
        // off costs an action, as for a player; coming back down is free.
        private static bool StoopFromBelow(ColonyGroup g, ActionDefinition a, System.Random rng)
        {
            var colonies = SpeciesColonies.Instance;
            var grid = HexGrid.Instance;
            if (colonies == null || grid == null || g.LayerAbove != MapLayer.Sky || !g.CanStrike) return false;
            if (g.Owner != null && g.ActionsLeft < 2) return false; // one to take off, one to stoop
            // prey on the surface in reach from the sky over this tile
            var tiles = grid.GetCellsInRange(g.Cell, Mathf.Max(1, a.range)).Append(g.Cell).Distinct();
            if (!tiles.Any(t => !Ink.HidesFrom(t, g) && SurfaceFoe(g, t, false) is ColonyGroup o && o != g)) return false;
            var home = g.Layer;
            if (!colonies.Shift(g, MapLayer.Sky, free: g.Owner == null)) return false;
            bool used = false;
            if (Blocker(g, a) == null)
            {
                var targets = Targets(g, a);
                if (targets.Count > 0) used = Use(g, a, targets[rng.Next(targets.Count)], out _);
            }
            if (g.Cell != null && g.Layer == MapLayer.Sky) colonies.Shift(g, home, free: true);
            return used;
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

        // engulf: the biggest foreign protist on tile t in its layer smaller than it (null if none)
        private static ColonyGroup Engulfable(ColonyGroup g, HexCell t) =>
            GroupsAround(g, t, false).Where(o => o.Definition.kingdom == "Protista" && Size(o) < Size(g) && !Unswallowable(o))
                                     .OrderByDescending(Size).FirstOrDefault();

        // seaway_exchange: standing on the seabed floor (not the water above it)
        private static bool OnSeabedFloor(ColonyGroup g) =>
            g?.Cell != null && g.Layer == MapLayer.Under && g.Cell.IsWater && g.Cell.Under is UnderKind.Seabed or UnderKind.DeepSeabed;

        // seaway_exchange: another player's biggest group on the seabed tile `t`, one that the two can swap sides with
        private static ColonyGroup Swappable(ColonyGroup g, HexCell t)
        {
            var colonies = SpeciesColonies.Instance;
            if (g?.Owner == null || t == null || colonies == null || Ink.HidesFrom(t, g) || !t.IsWater
                || t.Under is not (UnderKind.Seabed or UnderKind.DeepSeabed)) return null;
            return colonies.GroupsAt(t)
                .Where(o => o != null && o.Definition != null && o.Owner != null && o.Owner != g.Owner && o.Layer == MapLayer.Under
                            && !Hidden(o) && !o.JustBorn)
                .OrderByDescending(Size).FirstOrDefault();
        }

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
                if (c == null || (Ink.HidesFrom(c, g) && c != g.Cell)) continue;
                foreach (var other in colonies.GroupsAt(c))
                    if (other?.Definition != null && Foes(g, other) && SameLayer(g, other) && !Hidden(other) && !Immune(other) && !list.Contains(other))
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
                .Where(o => o?.Definition != null && Foes(g, o) && !Hidden(o) && !Immune(o) && Combat.CanFight(g, o))
                .OrderByDescending(Size)
                .FirstOrDefault();
        }

        // The foe a stoop or a leap hits on tile t: the biggest it can fight in the surface layer (on the
        // ground or the water's surface; for a leap, a water tile's)
        private static ColonyGroup SurfaceFoe(ColonyGroup g, HexCell t, bool water)
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || t == null || (water && !t.IsWater)) return null;
            return colonies.GroupsAt(t)
                .Where(o => o?.Definition != null && Foes(g, o) && o.Layer == MapLayer.Surface && !Hidden(o) && !Immune(o) && Combat.CanFight(g, o))
                .OrderByDescending(Size)
                .FirstOrDefault();
        }

        // Where there is mud to wallow in: a wetland, a river, or the shore of a lake
        private static bool Muddy(HexCell c)
        {
            if (c == null || c.Terrain == null || c.IsWater) return false;
            if (c.Terrain.kind == TerrainKind.Wetland || c.HasRiver) return true;
            var grid = HexGrid.Instance;
            return grid != null && grid.GetNeighbors(c).Any(n => n != null && n.Terrain != null && n.Terrain.kind == TerrainKind.FreshWater);
        }

        // Foreign groups on t in its layer far too small to fight back (the lunge feed's prey)
        private static List<ColonyGroup> Tiny(ColonyGroup g, HexCell t)
        {
            var list = new List<ColonyGroup>();
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || t == null || Ink.HidesFrom(t, g)) return list;
            foreach (var o in colonies.GroupsAt(t))
                if (o?.Definition != null && Foes(g, o) && SameLayer(g, o) && !Immune(o) && Size(o) <= TinyPrey * Size(g)) list.Add(o);
            return list;
        }

        // Foreign groups next to it in its layer that it hunts (the insulin cloud's fish, the army raid's prey)
        private static List<ColonyGroup> PreyAround(ColonyGroup g) =>
            FoesAround(g, false).Where(f => Combat.IsPredation(g, f) && Combat.CanFight(g, f)).ToList();

        // The prey it would snatch from land tile t from the water (a beach charge): the biggest it can fight, any layer
        private static ColonyGroup ShorePrey(ColonyGroup g, HexCell t)
        {
            var colonies = SpeciesColonies.Instance;
            if (colonies == null || t == null || g.Cell == null || !g.Cell.IsWater || t.IsWater || t.Terrain == null || Ink.HidesFrom(t, g)) return null;
            return colonies.GroupsAt(t)
                .Where(o => o?.Definition != null && Foes(g, o) && !Hidden(o) && !Immune(o) && Combat.IsPredation(g, o) && Combat.CanFight(g, o))
                .OrderByDescending(Size)
                .FirstOrDefault();
        }

        // Its player's groups of its species within FlashReach tiles, itself included, that have to wait
        // to reproduce again (none for wild groups, which don't reproduce on orders)
        private static List<Evolution.OwnedCopy> Waiting(ColonyGroup g)
        {
            var list = new List<Evolution.OwnedCopy>();
            var manager = Evolution.EvolutionManager.Instance;
            var grid = HexGrid.Instance;
            if (manager == null || grid == null || g.Owner == null || g.Cell == null) return list;
            var near = new HashSet<HexCell>(grid.GetCellsInRange(g.Cell, FlashReach)) { g.Cell };
            foreach (var copy in manager.Copies)
                if (copy.group != null && copy.group.Owner == g.Owner && copy.group.Definition == g.Definition
                    && copy.group.Cell != null && near.Contains(copy.group.Cell) && !copy.JustBorn && manager.TurnsUntilReproduce(copy) > 0)
                    list.Add(copy);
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
                    if (next == null || !g.CanEnter(at, next) || !colonies.OpenTo(next, g) || Ink.Hides(next)) break;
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

        // ---------- Attack types (DamageTypes) ----------

        // The action being checked or used, for the foes' defenses against its type
        private static ActionDefinition current;

        private readonly struct Typed : IDisposable
        {
            private readonly ActionDefinition previous;
            public Typed(ActionDefinition a) { previous = current; current = a; }
            public void Dispose() => current = previous;
        }

        private static string CurrentType => current?.type;

        // Its defenses make it immune to the current action's type, or it is encysted: it can't be aimed at and isn't hit
        private static bool Immune(ColonyGroup o) =>
            Encysted(o) || (!string.IsNullOrEmpty(CurrentType) && DamageTypes.Against(o, CurrentType) == DamageTypes.Stand.Immune);

        // A stun, hold or poison of the current action's type takes hold on it (not if it resists)
        private static bool Takes(ColonyGroup o) => DamageTypes.TakesEffect(o, CurrentType);

        private static void HurtT(ColonyGroup o, float amount) => Hurt(o, amount * DamageTypes.Factor(o, CurrentType));
        private static void HoldT(ColonyGroup o) { if (Takes(o)) o.Hold(); }
        private static void PoisonT(ColonyGroup o) { if (Takes(o)) o.Poison(); }

        // `amount` HP off, which may kill it (Use: Combat.Fell); what each foe had before the action (hpBefore)
        private static readonly Dictionary<ColonyGroup, float> hpBefore = new();
        private static void Hurt(ColonyGroup g, float amount)
        {
            if (g == null || amount <= 0f || g.Hp <= 0f) return;
            hpBefore.TryAdd(g, g.Hp);
            g.Hp = Mathf.Max(0f, g.Hp - g.Loss(amount));
        }

        // what an action costs its user: `amount` HP off, but never the last point
        private static void HurtSelf(ColonyGroup g, float amount)
        {
            if (g == null || amount <= 0f) return;
            g.Hp -= Mathf.Min(g.Loss(amount), Mathf.Max(0f, g.Hp - 1f));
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
