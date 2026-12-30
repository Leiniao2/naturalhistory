using UnityEngine;

namespace NaturalHistory.World
{
    // A group's HP and actions left, kept while it is off the map: the map's groups are re-spawned
    // when the period or the climate shown changes (SpeciesColonies.PlaceColonies), and saved games
    // keep them too, so neither heals a group or gives it its actions back.
    public class CombatState
    {
        public float hp;
        public int actionsLeft, attacksLeft;
        public int turn; // TurnManager.CurrentTurn they were taken in
        // Abilities (see Abilities): poison still to come, turns held or stunned, a limb already shed
        public int poisonTurns, heldTurns, noHealTurns;
        public float poisonPerTurn;
        public bool limbShed;
        public bool acted; // moved, attacked or reproduced in that turn: no healing at the next
        public bool stationed; // staying put until ordered (the only state that heals)
        public string layer;   // the MapLayer it had risen or sunk to (empty: its niche's own)
    }

    // A group's combat state for the turn (see CombatStats, Combat): its hit points, and how many
    // actions (CombatStats.moves: a tile moved, an attack, reproducing) and attacks (one) it has
    // left. Each turn (Combat.BeginTurn) the actions come back and, if it is stationed (Stationed)
    // and took none the turn before, it heals a tenth of its HP, or, with no food on its tile or next
    // to it, loses a quarter (Diets) and may starve. Abilities
    // (Abilities, Combat) add: poison, which takes HP each turn instead of healing; being held or
    // stunned, which halves the next turn's actions; regeneration, which heals twice as fast.
    // Only groups the player orders are held to their actions: their own, or any in Safari Mode;
    // wild groups moved by the game (WildBirths, migrations) aren't.
    public partial class ColonyGroup
    {
        public const float HealPerTurn = 0.1f; // of the maximum HP (twice that with Regeneration)

        // More of its HP healed a turn at rest in the range of one of its owner's habitat centers,
        // for the plant species there (HabitatCenter.HealShare)
        public float CenterHeal => Territory.TerritoryManager.Instance != null ? Territory.TerritoryManager.Instance.HealShareAt(Cell, Owner) : 0f;

        // The species' stats plus what its owner's Functions and Behaviors items add (TraitBonuses),
        // worked out again when those change or the group changes hands; HP it gains comes on top
        public CombatStats Stats
        {
            get
            {
                if (bonusVersion != TraitBonuses.Version || bonusOwner != Owner) ApplyBonus();
                return stats;
            }
            private set { baseStats = value; stats = value; bonusVersion = -1; }
        }
        private CombatStats baseStats, stats;
        private int bonusVersion = -1;
        private Players.Player bonusOwner;

        private void ApplyBonus()
        {
            var b = TraitBonuses.For(Definition, Owner);
            int before = stats.hp;
            bool first = bonusVersion < 0 && bonusOwner == null && Owner == null;
            stats = new CombatStats
            {
                attack  = baseStats.attack  + b.attack,
                defense = baseStats.defense + b.defense,
                hp      = baseStats.hp + b.hp,
                moves   = baseStats.moves + b.moves, // no cap on actions
            };
            bonusVersion = TraitBonuses.Version;
            bonusOwner   = Owner;
            if (!first && stats.hp != before) Hp = Mathf.Clamp(Hp + (stats.hp - before), 1f, stats.hp);
        }
        // Always whole points: anything that would leave a fraction is rounded up (Combat.Whole)
        public float Hp { get => hp; set => hp = value > 0f ? Combat.Whole(value) : value; }
        private float hp;
        public int MaxHp => Stats.hp;

        // A loss or gain of `amount` HP in whole points, rounded to the nearest with the rest carried
        // over to the group's next one (keep: false only looks, for previews): so 10% less damage
        // or 10% more healing tells over a few turns even on a group of a few HP, rather than being
        // lost to rounding up or turning a fraction into a whole point
        public float Loss(float amount, bool keep = true) => amount <= 0f ? 0f : Mathf.Max(0f, -Change(-amount, keep));
        public float Gain(float amount, bool keep = true) => amount <= 0f ? 0f : Mathf.Max(0f, Change(amount, keep));
        private float hpCarry; // in [-0.5, 0.5)

        private float Change(float amount, bool keep)
        {
            float exact = amount + hpCarry;
            float whole = Mathf.Floor(exact + 0.5f);
            if (keep) hpCarry = exact - whole;
            return whole;
        }
        public int ActionsLeft { get; private set; }
        public int AttacksLeft { get; private set; }
        private int actionsTurn = -1; // the turn ActionsLeft / AttacksLeft (and its healing) are for

        public int PoisonTurns { get; private set; }
        public float PoisonPerTurn { get; private set; }
        public int HeldTurns { get; private set; }
        public int NoHealTurns { get; private set; }
        public bool Starved { get; private set; } // went hungry since it last found food (TreeTasks "famine")
        public bool LimbShed { get; set; }       // Abilities.Autotomy used up
        public bool ActedThisTurn { get; private set; } // moved or reproduced (Abilities.Ambush)
        public bool FoughtThisTurn { get; private set; } // attacked
        // Stationed: staying put until given an order (the Station button). Only a stationed group
        // that didn't act the turn before heals; any action (a move, an attack, young) ends it.
        public bool Stationed { get; set; }
        // Who attacked it last, and in which turn (wild groups strike back: Players/AiPlayers.PlayWild)
        public ColonyGroup LastAttacker { get; set; }
        public int LastAttackedTurn { get; set; } = -99;

        // There are three ailments, each for one turn, whatever gave them:
        //  held (a web, coils, a stun, glue...)  half its actions next turn (Hold)
        //  poisoned (venom, a poisonous body, stinging cells, germs, bitter blood...)  PoisonShare of
        //    its maximum HP when the turn ends, once; poisoned again before then, it is still the one loss
        //  no healing (insulin, a blood feeder's wound, foul sprays and blood)  it doesn't heal next turn (StopHealing)
        public const float PoisonShare = 0.2f;
        public const int PoisonDuration = 1;

        // from: the group whose venom, sting or body it was, if known: with TraitEffects.poisonMemory
        // (immune memory) its species learns that poison once and is never poisoned by it again
        public bool Poison(ColonyGroup from = null)
        {
            if (Bioworks.Bathes(this)) return false; // nothing takes hold in a wallow
            var traits = from?.Definition != null && Definition != null && Evolution.EvolutionManager.Instance != null
                ? Evolution.EvolutionManager.Instance.TraitsOf(Owner != null ? Owner.Index : Evolution.EvolutionManager.WildPlayer, Definition.id) : null;
            if (traits != null && traits.immuneTo.Contains(from.Definition.id)) return false;
            PoisonPerTurn = PoisonShare * MaxHp;
            PoisonTurns   = PoisonDuration;
            if (traits != null && TraitBonuses.Effects(this).poisonMemory) traits.immuneTo.Add(from.Definition.id);
            return true;
        }

        // Held (a web, coils), stunned, glued or tangled: half its actions next turn (rounded down)
        public void Hold()
        {
            if (!TraitBonuses.Effects(this).holdImmune) HeldTurns = Mathf.Max(HeldTurns, 1);
        }

        // Insulin, a blood feeder's wound: it doesn't heal next turn
        public void StopHealing() { if (!TraitBonuses.Effects(this).healBlockImmune) NoHealTurns = Mathf.Max(NoHealTurns, 1); }

        // A newborn group's first turns, when its species' items may shield it (TraitEffects.newbornShield; Combat)
        public const int NewbornTurns = 3;
        public bool Newborn => BornTurn >= 0 && CurrentTurn - BornTurn < NewbornTurns;

        private bool Ordered => Owner != null || SpeciesColonies.SafariMode;

        // Actions a turn: the species' moves, one more with Abilities.Sprint
        public int MaxActions => Stats.moves + (Abilities.Has(this, Abilities.Sprint) ? 1 : 0);

        private void InitStats()
        {
            Stats = CombatStats.Of(Definition);
            Hp = Stats.hp;
            ActionsLeft = MaxActions;
            AttacksLeft = 1;
            actionsTurn = CurrentTurn;
        }

        private static int CurrentTurn => Core.TurnManager.Instance != null ? Core.TurnManager.Instance.CurrentTurn : 0;

        public CombatState CombatNow => new()
        {
            hp = Hp, actionsLeft = ActionsLeft, attacksLeft = AttacksLeft, turn = actionsTurn,
            poisonTurns = PoisonTurns, poisonPerTurn = PoisonPerTurn, heldTurns = HeldTurns, noHealTurns = NoHealTurns, limbShed = LimbShed,
            acted = ActedThisTurn || FoughtThisTurn,
            stationed = Stationed,
            layer = Cell != null && Layer != Niches.LayerOf(Niches.Of(Definition, Cell)) ? Layer.ToString() : null,
        };

        // Back to a state taken earlier (null: as new). Taken in an earlier turn: the turns since
        // have given it its actions back and healed it once.
        public void RestoreCombat(CombatState state)
        {
            if (state == null) return;
            Hp = Mathf.Clamp(Combat.Whole(state.hp), 1f, MaxHp); // whole points (older saves may hold fractions)
            PoisonTurns = state.poisonTurns; PoisonPerTurn = state.poisonPerTurn;
            HeldTurns = state.heldTurns; NoHealTurns = state.noHealTurns; LimbShed = state.limbShed;
            Stationed = state.stationed;
            if (System.Enum.TryParse(state.layer, out MapLayer layer)) SpeciesColonies.Instance?.Shift(this, layer, free: true);
            if (state.turn == CurrentTurn)
            {
                ActionsLeft = Mathf.Clamp(state.actionsLeft, 0, MaxActions);
                AttacksLeft = Mathf.Clamp(state.attacksLeft, 0, 1);
                actionsTurn = CurrentTurn;
                ActedThisTurn = state.acted; // so a rebuild of the map doesn't let it heal after acting
            }
            else
            {
                // taken before this turn began (the map is rebuilt as a turn begins, when another
                // period or climate shows): this turn's actions and healing
                actionsTurn = state.turn;
                BeginTurn();
            }
        }

        // fed: it found food on its tile or next to it (Diets.Starving): it heals, else it goes hungry
        // Once a turn, whether the group was re-spawned before or after Combat.BeginTurn reached it
        public void BeginTurn(bool fed = true)
        {
            if (actionsTurn == CurrentTurn) return;
            actionsTurn = CurrentTurn;
            // only a stationed group that sat the last turn out (no move, attack or young) heals
            bool rested = Stationed && !ActedThisTurn && !FoughtThisTurn;
            ActionsLeft = MaxActions;
            AttacksLeft = 1;
            ActedThisTurn = false;
            FoughtThisTurn = false;
            // items (TraitBonuses.Effects) heal more at rest, heal a little anyway, and soften hunger and poison
            var effects = TraitBonuses.Effects(this);
            // signature effects: more actions on a turn it starts underground, in the sky or in the rain
            if ((effects.underMoves && Layer == MapLayer.Under) || (effects.skyMoves && Layer == MapLayer.Sky)
                || (effects.rainMoves && SkyLayer.Raining(Cell)))
                ActionsLeft += TraitBonuses.SignatureMoves;
            ActionsLeft += effects.startMoves; // items that hold where it stands (TreeNodeDefinition.at)
            ActionsLeft += RealmAbilities.PeriodMoves(this) + RealmAbilities.StartMoves(this) + WonderRewards.Actions(Owner); // grande_coupure: the first turns of a new period; amazon_rivers: begun on a river; great_migration
            if (HeldTurns > 0) { HeldTurns--; ActionsLeft /= 2; }
            bool noHeal = NoHealTurns > 0; // (poison doesn't stop healing: it is its own ailment)
            if (noHeal) NoHealTurns--;
            float heal = (rested ? (HealPerTurn + effects.heal) * (Abilities.Has(this, Abilities.Regeneration) ? 2f : 1f) : 0f) + effects.fieldHeal;
            if (rested) heal += CenterHeal;
            heal *= Bioworks.HealFactor(this); // faster on the tile of its owner's biowork
            // hungry: dormancy sleeps it off, blubber halves the loss
            // moments for its species' item tasks (Progression/TreeTasks): food found again after going
            // hungry, a bad wound rested off, poison or infection thrown off
            if (AnimalActions.Encysted(this)) { fed = true; AnimalActions.Hatch(this); } // a cyst keeps it through hunger, and opens now
            if (!fed) Starved = true;
            else if (Starved) { Starved = false; Progression.TreeTasks.Count(this, "famine"); }
            if (rested && PoisonTurns == 0 && Hp < 0.5f * MaxHp) Progression.TreeTasks.Count(this, "heal");
            if (!fed && !Abilities.Has(this, Abilities.Dormancy))
                Hp -= Loss(MaxHp * Diets.StarveLoss * (Abilities.Has(this, Abilities.Blubber) ? 0.5f : 1f) * (1f - effects.starveResist));
            else if (!noHeal && Hp < MaxHp) Hp = Mathf.Min(MaxHp, Hp + Gain(MaxHp * heal));
            // a signature effect (TraitEffects.restoreAt): a turn's rest in a cave, a reef... heals it to full
            if (rested && !noHeal && Hp > 0f && (TraitBonuses.OnPlace(Cell, effects.restoreAt) || effects.restore || Bioworks.RestsFull(this))) { Hp = MaxHp; PoisonTurns = 0; PoisonPerTurn = 0f; } // (or a termite mound)
            if (PoisonTurns > 0 && Bioworks.Bathes(this)) CurePoison(); // a wallow: rid of it
            if (PoisonTurns > 0)
            {
                Hp -= Loss(PoisonPerTurn * (1f - effects.poisonResist));
                if (--PoisonTurns == 0)
                {
                    PoisonPerTurn = 0f;
                    if (Hp > 0f) Progression.TreeTasks.Count(this, "cure");
                }
            }
        }

        // Eating prey with TraitEffects.freeHunt: the actions it had before the attack come back
        // (not the attack: one a turn still)
        private int actionsBeforeAttack;
        public void RefundHuntActions()
        {
            if (Ordered) ActionsLeft = Mathf.Max(ActionsLeft, actionsBeforeAttack);
        }

        // Extra actions this turn (a discovery's second wind, Progression/Discoveries)
        public void GrantActions(int n) => ActionsLeft += Mathf.Max(0, n);

        // Whether it can still move `tiles` tiles / attack this turn
        public bool HasActions(int tiles = 1) => !Ordered || ActionsLeft >= tiles;
        public bool CanStrike => !Ordered || (AttacksLeft > 0 && ActionsLeft > 0);

        // Stopped for the rest of the turn on entering the territory of a player with wallace_line
        // (RealmAbilities.Halts): it can't move again this turn, though it can still strike
        public bool Halted => Ordered && haltedTurn == CurrentTurn;
        private int haltedTurn = -1;
        public void Halt() => haltedTurn = CurrentTurn;

        public void SpendActions(int n)
        {
            ActedThisTurn = true;
            Stationed = false;
            if (Ordered) ActionsLeft = Mathf.Max(0, ActionsLeft - n);
        }

        // An attack ends the group's turn: it can't move on after it. With opportunist
        // (RealmAbilities.MovesAfterAttack) or `movesAfter` (ink_and_lightning's free use of a special
        // action, AnimalActions.Use) it takes one action and the group moves on with the rest
        private void SpendAttack(bool movesAfter = false)
        {
            FoughtThisTurn = true;
            Stationed = false;
            actionsBeforeAttack = ActionsLeft;
            if (!Ordered) return;
            AttacksLeft = 0;
            ActionsLeft = (movesAfter || RealmAbilities.MovesAfterAttack(this)) ? Mathf.Max(0, ActionsLeft - 1) : 0;
        }
    }
}
