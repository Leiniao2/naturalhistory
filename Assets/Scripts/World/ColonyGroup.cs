using System;
using System.Collections.Generic;
using NaturalHistory.Data;
using UnityEngine;

namespace NaturalHistory.World
{
    // One species' group on the map (built by SpeciesColonies). Settled, every member plays its
    // style's idle motion around the tile centre: wandering, circling, bobbing. MoveTo / MoveAlong /
    // Attack blend each member out of that idle pose into a travelling formation facing the way the
    // group goes, carry the group across the tile borders with a travel animation (faster gait,
    // steady wing beats, tail wag...) and blend back into the idle motion on arrival. Every pose is
    // a blend of continuous motions, so nothing ever jumps.
    //
    // The group root stays a child of the tile it set out from until it arrives, and its path is
    // stored as offsets from that tile, so the east–west wrap (which moves whole cells) carries a
    // travelling group along with it.
    public partial class ColonyGroup : MonoBehaviour // attack and defence poses: ColonyGroup.Combat.cs
    {
        // Seconds to fall into formation / to break formation after arriving
        private const float GatherTime = 0.6f;
        private const float SettleTime = 0.9f;
        private const float SetOffDelay = 0.3f;  // the group starts moving while members are still falling in
        private const float RampTime   = 0.45f;  // accelerating / slowing down at each end of a leg
        private const float TurnRate   = 220f;   // degrees per second the formation turns at corners

        // Attack: charge to just short of the border, strike, back off facing the target
        private const float StrikeReach  = 0.42f; // fraction of the way to the target tile's centre
        private const float StrikeHold   = 0.55f; // seconds at the border
        private const float ChargeSpeed  = 1.7f;  // multiplier on the travel speed
        private const float BackOffSpeed = 0.6f;

        // Big animals (this many cells long or more) mostly just stand when settled: they rest
        // longer, and when a rest ends they often stay where they are and only shift their gaze
        private const float BigRestSpan   = 0.9f;
        private const float BigStayChance = 0.7f;

        private static readonly int FlapId        = Shader.PropertyToID("_Flap");
        private static readonly int StrideId      = Shader.PropertyToID("_Stride");
        private static readonly int StridePhaseId = Shader.PropertyToID("_StridePhase");
        private static readonly int StrideModeId  = Shader.PropertyToID("_StrideMode");
        private static readonly int UndulateId      = Shader.PropertyToID("_Undulate");
        private static readonly int UndulatePhaseId = Shader.PropertyToID("_UndulatePhase");
        private static readonly int CoilId          = Shader.PropertyToID("_Coil");
        private static readonly int LashId          = Shader.PropertyToID("_Lash");

        public SpeciesDefinition Definition { get; private set; }
        public Players.Player Owner { get; set; }      // null = wild
        public ColonyStyle Style { get; private set; }
        public ColonyGait Gait { get; private set; }
        public HexCell Cell { get; private set; }       // the group's tile (its destination while travelling)
        public float MemberSpan { get; private set; }   // size of one member, in cells

        public bool CanMove => Style != ColonyStyle.Fixed && members.Count > 0;
        public bool Backward => Definition != null && Definition.mapBackward; // swims tail first
        public bool IsBusy  => trip != null;

        // The turn it appeared in by reproducing or evolving (EvolutionManager): it can't move,
        // attack, reproduce or evolve until the next turn
        public int BornTurn { get; set; } = -1;
        public bool JustBorn => BornTurn >= 0 && Core.TurnManager.Instance != null && Core.TurnManager.Instance.CurrentTurn == BornTurn;

        public event Action<ColonyGroup> Arrived;            // finished a move or an attack and settled in
        public static event Action<ColonyGroup, HexCell> AttackStarted; // the attacker and the tile it strikes
        public static event Action<ColonyGroup, HexCell> Travelled;     // a move finished: the group and the tile it left (Discoveries)
        private HexCell tripFrom; // where the current move set out from
        public event Action<ColonyGroup, HexCell> Struck;    // reached the border of the tile it attacks

        public class Member
        {
            public Transform transform;
            public Vector3 basePosition;
            public Quaternion baseRotation;
            public Vector3 axis;   // Drift: tumble axis
            public float phase;
            public float speed;    // Soar/Swim: radians per second around the cell (sign = direction)
                                   // Ground: cells per second
            public float radius;   // Soar/Swim: circle radius; Ground: how far it strays from basePosition
            public bool  still;    // rests in place when settled, just swaying (shelled snails and cephalopods)
            public float span;     // size on the map, in cells

            // Ground wandering
            public Vector3 position, target;
            public float heading;  // yaw in degrees
            public bool moving;
            public float restUntil;

            // Wing beat
            public MeshRenderer renderer;
            public MaterialPropertyBlock block;
            public float flapRate;      // radians per second; 0 = no flapping
            public float flapAmplitude;
            public float airFlapAmplitude; // fliers on the ground or water: the beat in the sky view (ColonyGroup.Flight)
            public MeshFilter filter;
            public Mesh restMesh, flightMesh; // flightMesh: wings spread, swapped in on take-off (null = none)
            public Mesh[] sitMeshes;    // the resting model (species.json restModel) and its LODs, shown while settled (ColonyGroup.Rest); null = none
            public Mesh walkMesh;       // the model it walks in (LOD0)
            public string restPath, walkPath; // their Resources paths, for their normal maps (null: the species' model)
            public bool sitting;
            public Mesh[] lodMeshes;    // { LOD0, LOD1, LOD2 } swapped by screen size (ColonyGroup.Lod); null = no LODs
            public int lodLevel;
            public bool showingFlight;
            public bool perched;        // a Soar or Swarm flier modelled on its perch or the ground: sits still when settled (ColonyGroup.Flight)
            public float flapPhase;     // accumulated, so the beat can speed up without a jump
            public float swimPhase;     // 0..2π through a swimming stroke (ColonyGroup.Swim)

            // What a settled walker does (ColonyGroup.Idle): kind, when it began and ends, when the next
            // begins, how far the head is down, and what that adds to the body's pose
            public int   idleKind;
            public float idleStart, idleEnd, nextIdle, idleBlend;
            public float idlePitch, idleYaw, idleLift;
            public float idleTail;      // walkers other than the sprawlers: the tail's swing at the tip when it swishes it at rest (radians); 0 = no tail wave

            // Legs (Ground walkers and hoppers): the shader swings everything below the hips. The
            // cycle advances with the distance actually covered, so feet don't slide.
            public float strideAmplitude; // radians at full stride; 0 = no legs
            public float legLength;       // hip height, in cells
            public float stridePhase;
            public float strideFactor;    // 0 standing .. 1 full stride
            public float gaitSpeed;       // smoothed ground speed, cells per second
            public float runAmplitude;    // Run gait: stride at a full gallop; 0 = never gallops
            public float runBlend;        // 0 walking .. 1 galloping
            public float maxCadence;      // strides a second it keeps to at most while walking (more when galloping); 0 = no limit
            public int   legPairs;
            public bool  sprawls;         // four-legged walkers with legs out to the sides (lizards, early synapsids): the trunk wags side to side
            public Vector3 lastPosition;
            public bool hasLastPosition;

            // Body wave (snakes, eels): the shader bends the straight model into a wave running
            // from head to tail, instead of the whole body wagging
            public float undulateAmplitude; // fraction of the body length; 0 = rigid body
            public float undulateWaves;     // wavelengths along the body
            public float bodyLength;        // in cells
            public bool  undulateInWater;   // eels and fish: the wave slips through the water and never stops
            public float undulateIdleBeat;  // in water: tail beats per second while hanging in place
            public bool  undulateRests;     // the wave keeps its full depth while resting (swimming worms)
            public float undulatePhase;
            public bool  coils;             // snakes: rest coiled up, uncoil into the wave to travel
            public float tailWag;           // sprawling walkers: the tail's swing at the tip (radians), one sweep each way a stride; 0 = none

            // Legs and antennae of seabed arthropods and lobopodians (LimbMeshes, the shader's
            // ApplyLash): the cycle's phase, kept here so it can quicken on the move without a jump
            public float limbRate;          // cycles per second when settled; 0 = none
            public float limbPhase;

            // Single cells that swim with flagella or crawl on pseudopods (ColonyGroup.Microbes)
            public Microbe microbe;
            public Vector3 swimAxis = Vector3.forward; // the way it swims, in its mesh's space
            public bool    microbeRolls;               // a free swimmer: rolls about that axis on the move
            public float   lashRate;                   // its flagella's beats per second
            public float   turnTo;                     // the heading it is turning to
            public bool    microbeInit;

            // Jumping (frogs, kangaroos): instead of gliding with its pose, the animal sits still
            // until the pose has moved on, then leaps in an arc to where the pose will be on landing
            public bool  jumps;
            public float jumpLength;        // usual jump, in cells
            public float jumpTime;          // seconds in the air
            public float jumpHeight;        // arc height of a full-length jump, in cells
            public float jumpPause;         // shortest rest between jumps
            public bool  hopInit;
            public Vector3 hopAt, hopFrom, hopTo; // world, horizontal: where it sits / the current jump
            public float hopStart = -1f;    // time the current jump began; < 0 = sitting
            public float landedAt;
            public float hopAir;            // 0..1 through the current jump (0 when sitting)
            public Vector3 poseAt, poseVelocity;
            public Vector4 coilShape;       // _Coil: (coiled 0..1, inner radius, ring spacing, head rise)
            public float coilDefense;       // 0..1 coiling up tight against an attacker

            // Attack / defence poses that change size or colour
            public Vector3 baseScale;
            public bool scaleInit, scaled;
            public Color baseTint;
            public bool tintInit;

            // Jaw (ColonyGroup.Jaw): a model with a marked lower jaw opens its mouth
            public bool  hasJaw;
            public bool  quivers;           // a tapeworm: only its head and tail end shiver (MapFeature ApplyEnds), no twitch
            public float jawOpen;           // radians now
            public int   jawCue;            // idle chewing or calling under way (JawCue), 0 = none
            public float jawCueStart, nextJawCue;

            // Standing on sloped ground: smoothed tilt that lines the body up with the slope
            public Quaternion groundTilt = Quaternion.identity;

            // Travelling: place in the formation (x = right, z = forward of the heading)
            public Vector3 slot;
        }

        private readonly List<Member> members = new();
        private readonly System.Random motionRng = new();
        private Trip trip;
        private HexCell rootCell; // the tile the group root is parented to (the start tile while travelling)
        private float heading; // travel direction, degrees (0 = +Z)

        private class Leg
        {
            public List<Vector3> points = new(); // offsets from the start tile (y = surface height)
            public float length, duration, speed;
            public float startTime;              // since the trip began
            public bool faceForward = true;      // false: keep facing the way it was (backing off)
            public float pauseAfter;             // attack: strike at the end of the charge leg
        }

        private class Trip
        {
            public readonly List<Leg> legs = new();
            public HexCell destination;
            public HexCell strikeTarget;
            public float started;
            public float marchEnd;  // trip time when the last leg ends
            public bool struck, arrived;
            public bool glide;      // a glider going down to a lower tile: airborne for the way (ColonyGroup.Flight)
            public bool fly;        // a wader or other walking flier going to another tile: on the wing for the way (ColonyGroup.Flight)
        }

        public IReadOnlyList<Member> Members => members;

        public void Init(SpeciesDefinition def, ColonyStyle style, ColonyGait gait, HexCell cell, float memberSpan)
        {
            Definition = def;
            Style      = style;
            Gait       = gait;
            Cell       = cell;
            rootCell   = cell;
            MemberSpan = memberSpan;
            InitCombatStyles();
            InitStats();
        }

        public void AddMember(Member m) => members.Add(m);

        // Ground animals walk on land, swimmers, floaters and microbes stay in water, fliers go
        // anywhere but mountains: only mountain species (habitat "Mountain") go onto a mountain tile,
        // where they stay in the surface layer, on its slopes (the sky above it is only for fliers).
        // Fliers fly lower than the peaks and would pass through them, so a mountain on the way
        // stops them where they are.
        // A burrower that has gone underground (Layer) can't get through solid bedrock either, nor
        // from the ground under the land to the beds under the water or back (UnderView.Walled).
        // Up in the sky a flier passes over any ground: water, land and mountains alike
        public bool CanEnter(HexCell cell) => CanEnter(Cell, cell);

        // `from`: the tile it would be coming from (the group's own tile for a single step; the
        // search's current tile for a longer way, MoveRange). On the surface a cliff or a waterfall
        // stops anything afoot, either way up: on from the sea, over a river's fall, or between land
        // tiles five levels or more apart (CrossesCliff). The ways past are under it, over it in
        // the sky, flying, or with Climbing (either way) or, going down only, gliding (Niches.IsGlider).
        public bool CanEnter(HexCell from, HexCell cell) =>
            Layer == MapLayer.Sky ? cell?.Terrain != null && (cell == Cell || !Niches.WindBorne(Definition)) // an insect up there is only blown about
            : (CanEnter(Definition, Style, cell, Owner) || ClimbsMountain(cell)) && !(Layer == MapLayer.Under && cell.Terrain != null && !cell.Terrain.IsWater && UnderView.Blocks(cell.Under) && !Bioworks.DugUnder(cell))
              && !(Layer == MapLayer.Under && UnderView.Walled(Cell, cell)) // underground, land and water beds are walled apart (a diver from the surface keeps to the bed)
              && !(Layer == MapLayer.Under && Niches.Visitor(Definition) && cell.Terrain != null && cell.Terrain.IsWater && !Niches.Swimmable(cell)) // a diver keeps to the shallows
              && !(Layer == MapLayer.Surface && CrossesCliff(from, cell));

        // Whether getting from `from` to `cell` crosses a cliff or a waterfall (CliffBetween) that
        // stops it: not for a flier (it ignores them, perched or not), nor with Climbing (either
        // way), nor, heading downhill, as a glider (mapGlide, ColonyGroup.Flight) - everything else
        // is turned back, up or down, mountain-climbers, swimmers and the rest alike.
        private bool CrossesCliff(HexCell from, HexCell cell)
        {
            if (!CliffBetween(from, cell)) return false;
            if (Niches.IsFlyer(Definition) || Abilities.Has(this, Abilities.Climbing)) return false;
            return !(cell.Elevation < from.Elevation && Style == ColonyStyle.Ground && Niches.IsGlider(Definition));
        }

        // Whether there is a sheer drop between these two neighbouring surface tiles, climbing or
        // no: the open sea meeting high land (PhenomenaUtil.CliffElevation, no beach there) or a
        // river's waterfall (HexGrid.FallLevels, IsFallStep), or land on land that far apart
        // (HexGrid.LandCliffLevels, IsLandCliff). Gentler steps between land tiles are no cliff.
        private static bool CliffBetween(HexCell a, HexCell b)
        {
            if (a?.Terrain == null || b?.Terrain == null || a.Elevation == b.Elevation) return false;
            var (lo, hi) = a.Elevation < b.Elevation ? (a, b) : (b, a);
            if (lo.Terrain.IsWater && !hi.Terrain.IsWater && !hi.IsMountain && hi.Elevation >= PhenomenaUtil.CliffElevation) return true;
            if (HexGrid.IsLandCliff(a, b)) return true; // land five levels or more apart (drawn as a rock face)
            return HexGrid.Instance != null && HexGrid.Instance.IsFallStep(a, b);
        }

        // coldAdapted or mountainClimb (items' signature effects): a land animal goes onto mountains too
        // (on their slopes, in the surface layer);
        // swim: it swims out onto the shallow sea and lakes (at the surface), and with dive along their bed
        private bool ClimbsMountain(HexCell cell)
        {
            if (cell == null || Style != ColonyStyle.Ground || !UnderView.LandOpenFor(Owner)) return false;
            var e = TraitBonuses.Effects(this);
            if (cell.IsMountain) return Layer == MapLayer.Surface && (e.coldAdapted || e.mountainClimb);
            return Niches.Swimmable(cell) && (e.swim && Layer == MapLayer.Surface || e.dive && Layer == MapLayer.Under);
        }

        // Whether a group of `def` moving in `style` can go onto `cell`. Other terrain its habitats
        // don't list it can enter, at a cost in HP (TerrainStress); mountains only mountain species.
        // (`owner`: whose, for the realms that open the land and sky a period sooner; null: wild)
        public static bool CanEnter(SpeciesDefinition def, ColonyStyle style, HexCell cell, Players.Player owner = null)
        {
            if (cell == null || cell.Terrain == null) return false;
            if (!cell.Terrain.IsWater && !UnderView.LandOpenFor(owner)) return false; // before the Silurian all life is in the water
            // the walls of the underground maze: no way through for soil animals, nor for microbes in the land's soil
            if ((Niches.InSoil(def) || (style == ColonyStyle.Drift && !cell.Terrain.IsWater)) && UnderView.Blocks(cell.Under)) return false;
            if (def != null && !UnderView.FitsBelow(def, cell)) return false; // seabed animals keep to the seabed
            if (cell.IsMountain && !SpeciesColonies.LivesOnMountains(def)) return false; // only mountain species go onto a mountain
            return style switch
            {
                ColonyStyle.Ground => !cell.Terrain.IsWater,
                ColonyStyle.Swim or ColonyStyle.Float => cell.Terrain.IsWater,
                // microbes drift in water, and those of the land live in the soil anywhere on it
                // (ground they don't list at a cost in HP, TerrainStress)
                ColonyStyle.Drift => cell.Terrain.IsWater || LivesOnLand(def),
                ColonyStyle.Soar or ColonyStyle.Swarm => true,
                _ => false,
            };
        }

        // Whether `def` lists any land habitat (a microbe of the soil rather than only of the water);
        // public for PlayerManager.ChooseStartCells (an all-water starter wants a seabed cradle)
        public static bool LivesOnLand(SpeciesDefinition def) =>
            def?.habitats != null && def.habitats.Exists(h => System.Enum.TryParse(h, out TerrainKind k) && k != TerrainKind.SaltWater && k != TerrainKind.FreshWater);

        // Whether a new group of `def` can be put on `cell`: its habitat, and somewhere it can move
        // (or, for colonies fixed in place, just its habitat). Every placement goes through this, so
        // a group never appears where it couldn't move: founders, gifts, births, young, revivals.
        public static bool CanPlace(SpeciesDefinition def, HexCell cell, Players.Player owner = null)
        {
            if (def == null || !SpeciesColonies.FitsHabitat(def, cell, owner)) return false;
            if (!System.Enum.TryParse(def.mapStyle, true, out ColonyStyle style)) style = ColonyStyle.Drift;
            return style == ColonyStyle.Fixed ? UnderView.FitsBelow(def, cell) : CanEnter(def, style, cell, owner);
        }

        // Whether an animal can stand on a habitat center tile whatever its habitat: the center keeps
        // it fed and spares it the ground's harm (Diets.Starving, TerrainStress), but a swimmer still
        // needs water and a walker land (CanEnter: how it moves, the seabed, mountains)
        public static bool CanSettleOnCenter(SpeciesDefinition def, HexCell cell)
        {
            if (def == null || cell == null) return false;
            if (!System.Enum.TryParse(def.mapStyle, true, out ColonyStyle style)) style = ColonyStyle.Drift;
            return style == ColonyStyle.Fixed ? UnderView.FitsBelow(def, cell) : CanEnter(def, style, cell);
        }

        // Somewhere the group can settle: it can get there and wouldn't go hungry there (Diets.StarvingAt:
        // food on the tile or next door, FoodWeb, or a habitat center's tile, which feeds everyone).
        public bool CanLiveAt(HexCell cell) =>
            CanEnter(cell) && !Diets.StarvingAt(this, cell);

        // Moves to a neighbouring tile. Returns false if the group can't go there right now.
        public bool MoveTo(HexCell target) => MoveAlong(new[] { target });

        // Travels through a chain of tiles, each a neighbour of the one before it, without stopping
        // in between. The group belongs to the last tile from the moment it sets out. Entering the
        // territory of a player with wallace_line halts it for the turn (RealmAbilities.Halts).
        // The steps of its last move, each tile it left and the one it went to: the ways it went (RealmAbilities.SeenAhead)
        public IReadOnlyList<(HexCell from, HexCell to)> LastSteps { get; private set; } = System.Array.Empty<(HexCell, HexCell)>();

        public bool MoveAlong(IReadOnlyList<HexCell> path)
        {
            if (!CanMove || IsBusy || JustBorn || Halted || path == null || path.Count == 0) return false;
            // a trap (Abilities.Trap) on the way: it gets that far and no further, and is eaten there
            int caught = Combat.Trapped(this, path, out var trapper);
            if (caught >= 0) path = new List<HexCell>(path).GetRange(0, caught + 1);
            int cost = MoveRange.ActionsFor(this, path); // an action per tile, none onto ground its items cross free
            if (!HasActions(Mathf.Max(1, cost)) || path.Count > Mathf.Max(1, ActionsLeft) * MoveRange.FreeTilesShare) return false;
            var points = new List<Vector3> { Spot + Vector3.up * Cell.SurfaceHeight };
            var prev = Cell;
            var steps = new List<(HexCell, HexCell)>();
            var offset = Vector3.zero;
            foreach (var next in path)
            {
                if (next == null || next == prev || !CanEnter(next) || !AreNeighbors(prev, next)) return false;
                offset += GridStep(prev, next);
                points.Add(new Vector3(offset.x, next.SurfaceHeight, offset.z) + Spot);
                steps.Add((prev, next));
                prev = next;
            }
            // (it may stop where it finds no food, or on ground it isn't made for: it loses HP there
            // when the turn ends, Combat.BeginTurn)
            // unsuited ground it only passes through costs less on the way (TerrainStress); never its life
            float hurt = TerrainStress.PassLossAlong(this, path);
            if (hurt >= Hp) return false;
            SpendActions(cost);
            if (RealmAbilities.Halts(this, path)) Halt();
            if (hurt > 0f)
            {
                Hp -= hurt;
                Combat.ReportFor(this, Core.Loc.F("Your {0} lost {1} HP on ground it isn't made for", Core.Loc.T(Definition.commonName), UnityEngine.Mathf.RoundToInt(hurt)));
            }
            tripFrom = Cell;
            Progression.TreeTasks.Moved(this, Cell, path); // tiles moved, for its species' item tasks

            var t = new Trip { destination = prev, glide = GlidesDown(points[0].y, points[points.Count - 1].y) };
            t.fly = !t.glide && FliesAcross;
            t.legs.Add(MakeLeg(points, t.glide ? GlideSpeed : t.fly ? FlySpeed : TravelSpeed()));
            Begin(t);
            LastSteps = steps;
            Cell = prev;
            if (trapper != null) Combat.Spring(trapper, this);
            return true;
        }

        // Slips away to a neighbouring tile at once, out of turn and for no action (Ink): the way a
        // move goes, but nothing stops it but the ground itself (unsuited ground costs HP as the turn ends).
        public bool FleeTo(HexCell target)
        {
            if (!CanMove || IsBusy || target == null || target == Cell || !CanEnter(target) || !AreNeighbors(Cell, target)) return false;
            var offset = GridStep(Cell, target);
            var points = new List<Vector3> { Spot + Vector3.up * Cell.SurfaceHeight, new Vector3(offset.x, target.SurfaceHeight, offset.z) + Spot };
            tripFrom = Cell;
            var t = new Trip { destination = target, fly = FliesAcross };
            t.legs.Add(MakeLeg(points, t.fly ? FlySpeed : TravelSpeed() * 1.6f));
            Begin(t);
            LastSteps = new[] { (Cell, target) };
            Cell = target;
            return true;
        }

        // Through its owner's ant nests' tunnels to another nest (Bioworks.TunnelsFrom), for an
        // action, however far: underground, a quick run straight there
        public bool TunnelTo(HexCell target)
        {
            if (!CanMove || IsBusy || target == null || target == Cell || !CanEnter(target) || !HasActions()) return false;
            SpendActions(1);
            var offset = GridStep(Cell, target);
            var points = new List<Vector3> { Spot + Vector3.up * Cell.SurfaceHeight, new Vector3(offset.x, target.SurfaceHeight, offset.z) + Spot };
            tripFrom = Cell;
            var t = new Trip { destination = target };
            t.legs.Add(MakeLeg(points, TravelSpeed() * 4f));
            Begin(t);
            LastSteps = System.Array.Empty<(HexCell, HexCell)>();
            Cell = target;
            return true;
        }

        // Attacks a neighbouring tile in the species' style (AttackKind): closes in toward the border,
        // strikes, and backs off home still facing it. Fixed colonies strike in place. Struck fires at
        // the moment of the strike, so combat can resolve there; a group on the target tile plays its
        // defence (Defend) as the blow lands.
        public bool Attack(HexCell target)
        {
            if (!CanAttack || IsBusy || JustBorn || !CanStrike || target == null || target == Cell || !AreNeighbors(Cell, target)) return false;
            SpendAttack();
            AttackStarted?.Invoke(this, target); // e.g. the camera goes to watch an attack on the player (AttackCamera)
            var (hold, reachFraction, approach) = StrikeTiming();
            if (!CanMove) reachFraction = 0f;
            var home   = Spot + Vector3.up * Cell.SurfaceHeight;
            var step   = GridStep(Cell, target);
            var reach  = step * reachFraction;
            var border = new Vector3(reach.x, Cell.SurfaceHeight, reach.z) + Spot; // stays on its own tile's height

            var t = new Trip { destination = Cell, strikeTarget = target };
            var charge = MakeLeg(new List<Vector3> { home, border }, TravelSpeed() * approach);
            charge.pauseAfter = hold;
            var back = MakeLeg(new List<Vector3> { border, home }, TravelSpeed() * BackOffSpeed);
            back.faceForward = false;
            t.legs.Add(charge);
            t.legs.Add(back);
            Begin(t);
            heading = Yaw(step); // also for colonies that strike in place
            WarnDefender(target, charge.startTime + charge.duration);
            return true;
        }

        // Cells per second when travelling; big animals take longer strides but each takes longer.
        // Brisk for nearly everything (drifting protists and plankton included), so moving a group
        // never drags; only the few animals everyone knows as slow (SlowGroups) creep.
        private float TravelSpeed() => (Style switch
        {
            ColonyStyle.Ground => Gait switch
            {
                ColonyGait.Hop     => Definition != null && Definition.mapLegs == 1 ? 1.45f : 1.0f, // bounding bipeds / frogs, which rest between leaps
                ColonyGait.Slither => 0.9f,
                ColonyGait.Run     => Mathf.Clamp(LegSpeed(true), MinLegTravel, Mathf.Lerp(1.6f, 1.35f, Mathf.InverseLerp(0.4f, 2.5f, MemberSpan))),
                _                  => Mathf.Clamp(LegSpeed(false), MinLegTravel, Mathf.Lerp(1.2f, 0.95f, Mathf.InverseLerp(0.4f, 2.5f, MemberSpan))),
            },
            ColonyStyle.Soar  => 1.6f,
            ColonyStyle.Swarm => 1.3f,
            ColonyStyle.Swim  => 1.2f,
            ColonyStyle.Float => 1.0f,
            ColonyStyle.Drift => 0.75f,
            _                 => 1.1f,
        }) * (Definition != null && SlowGroups.Contains(Definition.group) ? SlowFactor : 1f);

        // Walkers and runners travel no faster than their legs carry them at a natural pace: their
        // longest stride (MaxWalkStride, or the gallop) at their comfortable stride rate
        // (Member.maxCadence), so a small animal doesn't scurry across a tile with tiny steps like
        // an insect; never slower than MinLegTravel, so a move doesn't drag
        private const float MaxWalkStride = 0.7f;
        private const float MinLegTravel  = 0.35f; // cells per second

        private float LegSpeed(bool run)
        {
            float v = float.MaxValue;
            foreach (var m in members)
            {
                if (m.strideAmplitude <= 0f || m.maxCadence <= 0f || m.jumps) continue;
                bool gallop = run && m.runAmplitude > 0f;
                float duty  = gallop ? 0.4f : m.legPairs == 2 ? 0.75f : 0.6f;
                float amp   = gallop ? m.runAmplitude : MaxWalkStride;
                v = Mathf.Min(v, 2f * m.legLength * Mathf.Tan(amp) / duty * m.maxCadence * (gallop ? 1.3f : 1f));
            }
            return v;
        }

        // Animals famous for being slow keep a slow pace on the map
        private static readonly HashSet<string> SlowGroups = new() { "Tree sloth", "Land snail", "Sea snail", "Sea star", "Tortoise", "Tardigrade" };
        private const float SlowFactor = 0.4f;

        private static Leg MakeLeg(List<Vector3> points, float speed)
        {
            var leg = new Leg { points = points, speed = speed };
            for (int i = 1; i < points.Count; i++)
                leg.length += Flat(points[i] - points[i - 1]).magnitude;
            leg.duration = leg.length / speed + RampTime;
            return leg;
        }

        private void Begin(Trip t)
        {
            float time = SetOffDelay + (t.fly ? FlyTakeOffDelay : 0f); // (a flier is off the ground before it goes)
            foreach (var leg in t.legs)
            {
                leg.startTime = time;
                time += leg.duration + leg.pauseAfter;
            }
            t.marchEnd = time - t.legs[t.legs.Count - 1].pauseAfter;
            t.started  = Time.time;

            var first = t.legs[0];
            heading = Yaw(first.points[1] - first.points[0]);
            AssignSlots();
            trip = t;
        }

        // A compact pack facing the travel direction; members already ahead take the front rows,
        // members on the left the left side, so nobody crosses through the group to get to its place.
        private void AssignSlots()
        {
            var toHeading = Quaternion.Euler(0f, -heading, 0f);
            if (Style is ColonyStyle.Swarm or ColonyStyle.Drift)
            {
                // clouds just tighten up around the centre
                foreach (var m in members) m.slot = toHeading * Flat(m.transform.localPosition) * 0.6f;
                return;
            }

            int n = members.Count;
            int cols = Mathf.CeilToInt(Mathf.Sqrt(n));
            int rows = Mathf.CeilToInt(n / (float)cols);
            float spacing = Mathf.Max(MemberSpan * (Style == ColonyStyle.Soar ? 1.1f : 0.8f), 0.08f);
            // keep the pack inside about one tile; big animals overlap a little
            spacing = Mathf.Min(spacing, 0.75f / Mathf.Max(1, Mathf.Max(cols, rows) - 1));

            var order = new List<Member>(members);
            order.Sort((a, b) => (toHeading * b.transform.localPosition).z.CompareTo((toHeading * a.transform.localPosition).z));
            for (int r = 0, i = 0; r < rows; r++)
            {
                int inRow = Mathf.Min(cols, n - i);
                var row = order.GetRange(i, inRow);
                row.Sort((a, b) => (toHeading * a.transform.localPosition).x.CompareTo((toHeading * b.transform.localPosition).x));
                for (int c = 0; c < inRow; c++, i++)
                {
                    float x = (c - (inRow - 1) * 0.5f) * spacing;
                    float z = ((rows - 1) * 0.5f - r) * spacing * 1.1f;
                    if (Style == ColonyStyle.Soar) z -= Mathf.Abs(x) * 0.6f; // loose V
                    // a little irregularity so it doesn't read as a parade
                    x += (float)(motionRng.NextDouble() - 0.5) * spacing * 0.25f;
                    z += (float)(motionRng.NextDouble() - 0.5) * spacing * 0.25f;
                    row[c].slot = new Vector3(x, 0f, z);
                }
            }
        }

        private void Update()
        {
            float t = Time.time, dt = Time.deltaTime;
            float w = 0f, lunge = 0f;
            float turnRate = 0f;

            if (trip != null)
            {
                float tt = t - trip.started;
                w = Mathf.SmoothStep(0f, 1f, tt / GatherTime) *
                    (1f - Mathf.SmoothStep(0f, 1f, (tt - trip.marchEnd) / SettleTime));
                // The path is relative to the start tile, so stop following it once the group has
                // been handed over to its destination tile (Arrive), or it lands one tile too far.
                if (!trip.arrived)
                {
                    float before = heading;
                    transform.localPosition = SamplePath(tt, dt, out lunge);
                    turnRate = dt > 0f ? Mathf.DeltaAngle(before, heading) / dt : 0f;
                    if (tt >= trip.marchEnd) Arrive();
                }
                if (tt >= trip.marchEnd + SettleTime)
                {
                    bool moved = trip.strikeTarget == null && tripFrom != null && tripFrom != Cell;
                    var from = tripFrom;
                    tripFrom = null;
                    trip = null;
                    w = 0f;
                    Arrived?.Invoke(this);
                    if (moved) Travelled?.Invoke(this, from);
                }
            }

            UpdateDefense(t);
            UpdateAction(t, dt);
            UpdateInk(t);
            UpdateAir(dt);
            UpdateSwim(dt);
            // Everything above is game logic and runs every frame. The members' poses below are only
            // for the eye: off screen they are refreshed twice a second (ColonyGroup.Culling).
            if (!ShouldPoseMembers(t, dt, out float poseDt)) return;
            UpdateLods(t);
            if (Style == ColonyStyle.Fixed) w = 0f; // colonies that can't move keep their places, even when striking
            var hq = Quaternion.Euler(0f, heading, 0f);
            var grid = HexGrid.Instance;
            bool onGround = (Style is ColonyStyle.Ground or ColonyStyle.Fixed) && grid != null && rootCell != null && Airborne < 0.999f;
            foreach (var m in members)
            {
                if (m.transform == null) continue;
                if (m.flapRate > 0f) Flap(m, t, poseDt, w);
                if (m.limbRate > 0f) Limbs(m, poseDt, w);

                Vector3 pos;
                Quaternion rot;
                if (w < 0.999f) IdlePose(m, t, poseDt, out pos, out rot);
                else { pos = m.transform.localPosition; rot = m.transform.localRotation; }
                if (w > 0.001f)
                {
                    TravelPose(m, t, hq, turnRate, AttackKind == AttackStyle.Charge ? lunge : 0f, out var tpos, out var trot);
                    pos = Vector3.Lerp(pos, tpos, w);
                    rot = Quaternion.Slerp(rot, trot, w);
                }
                var scale = Vector3.one;
                StrikePose(m, t, hq, Style == ColonyStyle.Fixed ? 1f : w, ref pos, ref rot, ref scale);
                DefensePose(m, t, ref pos, ref rot, ref scale);
                ActionPose(m, t, ref pos, ref rot, ref scale);
                m.coilDefense = DefenseKind == DefenseStyle.Coil ? defenseWeight : 0f;
                if (m.jumps && swimK < 0.5f) Jump(m, t, poseDt, ref pos, ref rot);
                else if (m.jumps) { m.hopInit = false; m.hopAir = 0f; } // afloat, it kicks instead of leaping (SwimPose)
                if (onGround) StandOnGround(m, grid, poseDt, ref pos, ref rot);
                FlightPose(m, t, Style == ColonyStyle.Fixed ? 0f : w, hq, turnRate, ref pos, ref rot); // in the sky view fliers are on the wing
                SwimPose(m, hq, w, ref pos, ref rot);
                IdleAction(m, ref pos, ref rot);
                pos.y += SlopeLift(grid, pos) * (onGround ? Airborne : 1f); // on the wing over a mountain (on foot StandOnGround has it)
                FlightModel(m, ref scale);
                RestModel(m, w);
                m.transform.localPosition = pos + Vector3.down * DepthOffset; // under view: down on the seabed
                m.transform.localRotation = rot;
                ApplyScale(m, scale);
                if (Airborne > 0.5f && m.strideAmplitude > 0f) { m.block.SetFloat(StrideId, 0f); m.renderer.SetPropertyBlock(m.block); m.hasLastPosition = false; } // legs still in flight
                else if (m.strideAmplitude > 0f || m.undulateAmplitude > 0f) { Locomote(m, poseDt, w); SwimLimbs(m, poseDt); IdleLife(m, t, poseDt, w); }
                if (m.hasJaw) Jaw(m, t, poseDt, w);
            }
        }

        // Turns the smooth pose position into jumps: sits until the pose is a jump ahead (or has
        // stopped somewhere else), then leaps to where the pose will be on landing, nose up on take-off
        // and down on landing. Works in world space so the group's own motion doesn't drag it along.
        private void Jump(Member m, float t, float dt, ref Vector3 pos, ref Quaternion rot)
        {
            var pose = transform.TransformPoint(new Vector3(pos.x, 0f, pos.z));
            pose.y = 0f;
            if (!m.hopInit || (pose - m.hopAt).sqrMagnitude > 4f) // first frame, or the map wrap moved everything
            {
                m.hopAt = m.poseAt = pose;
                m.poseVelocity = Vector3.zero;
                m.hopStart = -1f;
                m.hopInit = true;
            }
            if (dt > 0f) m.poseVelocity = Vector3.Lerp(m.poseVelocity, (pose - m.poseAt) / dt, 1f - Mathf.Exp(-dt * 6f));
            m.poseAt = pose;

            var at = m.hopAt;
            m.hopAir = 0f;
            if (m.hopStart >= 0f)
            {
                float k = (t - m.hopStart) / m.jumpTime;
                if (k >= 1f)
                {
                    m.hopAt = at = m.hopTo;
                    m.hopStart = -1f;
                    m.landedAt = t;
                }
                else
                {
                    m.hopAir = k;
                    at = Vector3.Lerp(m.hopFrom, m.hopTo, k); // steady speed through the air
                }
            }
            if (m.hopStart < 0f && t - m.landedAt >= m.jumpPause)
            {
                var lag   = pose - m.hopAt;
                float v   = m.poseVelocity.magnitude;
                bool still = v < 0.02f;
                // jump once the pose is far enough ahead that the leap (with where it will be by then)
                // is about one jump long; a pose that has stopped gets one last jump onto it
                float trigger = Mathf.Max(m.jumpLength - v * m.jumpTime, m.jumpLength * 0.3f);
                if (lag.magnitude > trigger || still && lag.magnitude > 0.01f)
                {
                    m.hopFrom  = m.hopAt;
                    m.hopTo    = still ? pose : pose + m.poseVelocity * m.jumpTime;
                    m.hopStart = t;
                }
            }

            var local = transform.InverseTransformPoint(at);
            pos.x = local.x;
            pos.z = local.z;
            if (m.hopAir > 0f)
            {
                float length = (m.hopTo - m.hopFrom).magnitude;
                pos.y += m.jumpHeight * Mathf.Min(1f, length / m.jumpLength) * 4f * m.hopAir * (1f - m.hopAir);
                rot *= Quaternion.Euler(-25f * Mathf.Sin(m.hopAir * Mathf.PI * 2f), 0f, 0f);
            }
        }

        // Poses give a ground animal's height above the ground (0 = feet down); this puts it on the
        // actual surface under its own position, which slopes between tiles of different height and
        // up a mountain's flanks (HexGrid.GroundHeight, slopes), and tilts the body to the slope so
        // its front or back doesn't dig into the hillside.
        private const float MaxGroundTilt = 25f; // degrees

        // How far a mountain's slopes rise above the tile's flat face under a member at `pos` (0 off
        // the mountains): fliers on the wing in the surface layer keep above them
        private float SlopeLift(HexGrid grid, Vector3 pos)
        {
            if (grid == null || rootCell == null || Layer != MapLayer.Surface || !(rootCell.IsMountain || Cell != null && Cell.IsMountain)) return 0f;
            var root = transform.localPosition;
            var at   = new Vector3(root.x + pos.x, 0f, root.z + pos.z);
            return grid.GroundHeight(rootCell, at, slopes: true) - grid.GroundHeight(rootCell, at);
        }

        private void StandOnGround(Member m, HexGrid grid, float dt, ref Vector3 pos, ref Quaternion rot)
        {
            var root = transform.localPosition;         // in rootCell's space (the root is not rotated or scaled)
            var at   = new Vector3(root.x + pos.x, 0f, root.z + pos.z);
            bool slopes = Layer == MapLayer.Surface; // (a mountain's slopes are in the surface layer)
            pos.y += grid.GroundHeight(rootCell, at, slopes) - root.y;
            // on the seabed (under view): its relief round the tile's depth (DepthOffset)
            float floor0 = OnSeabed ? grid.UnderSurface(rootCell) : 0f;
            float Ground(Vector3 p) => OnSeabed ? grid.UnderFloorAt(rootCell, new Vector2(p.x, p.z)) : grid.GroundHeight(rootCell, p, slopes);
            if (OnSeabed) pos.y += Ground(at) - floor0;

            // slope from samples about half a body length around the animal; no upper cap, so a
            // big animal's head and tail are actually sampled instead of only ever reading the flat
            // middle of its own tile (TileSolid) and tilting as if the ground around it were level -
            // GroundHeight already walks onto neighbouring tiles for a sample this far out
            float r  = Mathf.Max(m.span * 0.35f, 0.03f);
            float dx = Ground(at + Vector3.right * r)   - Ground(at - Vector3.right * r);
            float dz = Ground(at + Vector3.forward * r) - Ground(at - Vector3.forward * r);
            var normal = new Vector3(-dx / (2f * r), 1f, -dz / (2f * r)).normalized;
            var target = Quaternion.RotateTowards(Quaternion.identity, Quaternion.FromToRotation(Vector3.up, normal), MaxGroundTilt);
            // the slope changes direction at the tile rims; ease into it instead of snapping
            m.groundTilt = Quaternion.Slerp(m.groundTilt, target, 1f - Mathf.Exp(-dt * 8f));
            rot = m.groundTilt * rot;
        }

        // Animals inside a host lie still and twitch now and then: once every 5 to 9 seconds (each
        // member its own rhythm), a twist one way and back over a second; 0 the rest of the time
        private static float Twitch(float t, float phase)
        {
            float period = 5f + 4f * Mathf.Repeat(phase * 0.73f, 1f);
            float x = Mathf.Repeat(t / period + phase / (Mathf.PI * 2f), 1f) * period;
            return x < 1f ? Mathf.Sin(x * Mathf.PI * 2f) : 0f;
        }

        // The twitch as a turn of the body (worms that bend, mapUndulate, twitch by bending instead;
        // tapeworms only quiver at the ends, Member.quivers)
        private static Quaternion TwitchTurn(Member m, float t) =>
            m.undulateAmplitude > 0f || m.quivers ? Quaternion.identity : Quaternion.Euler(0f, Twitch(t, m.phase) * 12f, 0f);

        // Drives legs and body waves from the ground the animal actually covered since last frame,
        // so feet don't slide and a snake's body follows its own track.
        private static void Locomote(Member m, float dt, float travel)
        {
            var p = m.transform.position;
            float v = 0f;
            if (m.hasLastPosition && dt > 0f)
            {
                var d = p - m.lastPosition;
                d.y = 0f;
                v = d.magnitude / dt;
                if (v >= 5f) v = 0f; // the map wrap moved the whole tile, not the animal
                m.gaitSpeed = Mathf.Lerp(m.gaitSpeed, v, 1f - Mathf.Exp(-dt * 10f));
            }
            m.lastPosition    = p;
            m.hasLastPosition = true;

            if (m.jumps)
            {
                // legs kick back and trail through the air, folded under the body while sitting
                m.block.SetFloat(StrideId, m.strideAmplitude * Mathf.Sin(m.hopAir * Mathf.PI));
                m.block.SetFloat(StridePhaseId, -Mathf.PI * 0.5f);
            }
            else if (m.strideAmplitude > 0f)
            {
                // one leg cycle per stride: each foot is planted for `duty` of the cycle, sweeping
                // 2 · legLength · tan(amplitude) back as the body passes over it; full stride from
                // about one and a half leg lengths per second. Walkers keep most feet down (four
                // legs: three at a time); runners lengthen their stride into a gallop from about two
                // leg lengths per second, so their legs cycle slower instead of pattering, and are
                // airborne more.
                float amplitude = m.strideAmplitude;
                if (m.runAmplitude > 0f)
                {
                    float legsPerSecond = m.gaitSpeed / Mathf.Max(m.legLength, 1e-4f);
                    float target = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(1.8f, 3.2f, legsPerSecond));
                    m.runBlend = Mathf.Lerp(m.runBlend, target, 1f - Mathf.Exp(-dt * 4f));
                    amplitude  = Mathf.Lerp(m.strideAmplitude, m.runAmplitude, m.runBlend);
                }
                float duty = Mathf.Lerp(m.legPairs == 2 ? 0.75f : 0.6f, 0.4f, m.runBlend);
                m.block.SetVector(StrideModeId, new Vector4(m.legPairs, 0f, m.runBlend, duty));
                float strideLength = 2f * m.legLength * Mathf.Tan(amplitude) / duty;
                float cadence = m.maxCadence * (1f + 0.3f * m.runBlend);
                if (cadence > 0f && m.gaitSpeed > strideLength * cadence)
                {
                    // faster than its legs comfortably cycle: longer strides rather than pattering
                    float reach = Mathf.Max(amplitude, m.runAmplitude > 0f ? m.runAmplitude : MaxWalkStride);
                    amplitude    = Mathf.Min(reach, Mathf.Atan(m.gaitSpeed * duty / (2f * Mathf.Max(m.legLength, 1e-4f) * cadence)));
                    strideLength = 2f * m.legLength * Mathf.Tan(amplitude) / duty;
                }
                m.stridePhase += v * dt / Mathf.Max(strideLength, 1e-4f) * Mathf.PI * 2f;
                m.strideFactor = Mathf.Clamp01(m.gaitSpeed / Mathf.Max(m.legLength * 1.5f, 1e-4f));
                m.block.SetFloat(StrideId, amplitude * m.strideFactor);
                m.block.SetFloat(StridePhaseId, m.stridePhase);
            }

            if (m.undulateAmplitude > 0f)
            {
                // A snake's wave stays put on the ground: it advances one wavelength per wavelength
                // travelled, so every part of the body passes through the same curves, and a resting
                // snake keeps a gentle S (coiled up, see coils). An eel's or fish's wave slips back through the water faster
                // than it swims and keeps going while it hangs in place (undulateIdleBeat).
                float wavelength = Mathf.Max(m.bodyLength / m.undulateWaves, 1e-4f);
                float effort = Mathf.Clamp01(m.gaitSpeed / Mathf.Max(m.bodyLength * 0.5f, 1e-4f));
                float cycles = m.undulateInWater ? v * 1.4f / wavelength + m.undulateIdleBeat : v / wavelength;
                m.undulatePhase += cycles * dt * Mathf.PI * 2f;
                // (a worm crawling on land, which doesn't coil, lies nearly straight at rest)
                float rest = m.undulateInWater ? 0.6f : m.coils ? 0.4f : 0.15f;
                float amp = m.undulateAmplitude * (m.undulateRests ? 1f : rest + (1f - rest) * effort);
                if (m.still) amp *= Mathf.Abs(Twitch(Time.time, m.phase)); // a worm inside a host only wriggles now and then
                m.block.SetFloat(UndulateId, amp);
                m.block.SetFloat(UndulatePhaseId, m.undulatePhase);
                if (m.coils)
                {
                    // coiled while settled; uncoils as the group falls in to travel and curls back
                    // up as it settles on arrival (the shader blends the shapes, see ApplyUndulate)
                    var coil = m.coilShape;
                    coil.x = Mathf.Max(1f - travel, m.coilDefense);
                    coil.w *= 1f + 1.5f * m.coilDefense; // raises the head to face the attacker
                    m.block.SetVector(CoilId, coil);
                }
            }
            else if (m.tailWag > 0f)
            {
                // a lizard's tail swings with its steps, opposite the trunk's sway (the body wave
                // in time with the stride), as far as it is striding; standing, it keeps a slight bend
                m.block.SetFloat(UndulateId, m.tailWag * (0.25f + 0.75f * m.strideFactor));
                m.block.SetFloat(UndulatePhaseId, m.stridePhase + Mathf.PI * 2f * m.undulateWaves);
            }
            m.renderer.SetPropertyBlock(m.block);
        }

        // Where the group centre is at trip time tt (relative to the tile it set out from), turning
        // the heading towards the way it's going. lunge = 0..1 strike pose while holding at a border.
        private Vector3 SamplePath(float tt, float dt, out float lunge)
        {
            lunge = 0f;
            strikeP = -1f;
            Leg leg = trip.legs[0];
            foreach (var l in trip.legs)
            {
                leg = l;
                if (tt < l.startTime + l.duration + l.pauseAfter) break;
            }
            float into = tt - leg.startTime;
            if (into > leg.duration && leg.pauseAfter > 0f)
            {
                float p = (into - leg.duration) / leg.pauseAfter;
                lunge = Mathf.Sin(Mathf.Clamp01(p) * Mathf.PI);
                strikeP = Mathf.Clamp01(p);
                if (!trip.struck)
                {
                    trip.struck = true;
                    Struck?.Invoke(this, trip.strikeTarget);
                    Combat.Strike(this, trip.strikeTarget); // the blow lands: damage, or the prey is eaten
                }
            }
            float u = Mathf.Clamp01(into / leg.duration);

            float d = leg.length * Progress(u, Mathf.Min(0.5f, RampTime / leg.duration));
            var pts = leg.points;
            int seg = 1;
            float along = d;
            while (seg < pts.Count - 1 && along > Flat(pts[seg] - pts[seg - 1]).magnitude)
            {
                along -= Flat(pts[seg] - pts[seg - 1]).magnitude;
                seg++;
            }
            var a = pts[seg - 1];
            var b = pts[seg];
            float segLen = Flat(b - a).magnitude;
            float s = segLen > 1e-4f ? Mathf.Clamp01(along / segLen) : 1f;

            if (leg.faceForward && into >= 0f && into <= leg.duration)
            {
                // look ahead along the next segment once past the middle of a tile crossing
                var dir = s > 0.85f && seg < pts.Count - 1 ? pts[seg + 1] - b : b - a;
                heading = Mathf.MoveTowardsAngle(heading, Yaw(dir), TurnRate * dt);
            }

            var pos = Vector3.Lerp(a, b, s);
            // ease between the tiles' heights over the whole crossing (ground animals then follow
            // the actual slope, see StandOnGround; this is what swimmers and fliers go by)
            pos.y = Mathf.Lerp(a.y, b.y, Mathf.SmoothStep(0f, 1f, s));
            return pos;
        }

        // Fraction of the way along a leg at time fraction u: speed ramps up, cruises, ramps down.
        private static float Progress(float u, float ramp)
        {
            if (ramp <= 0f) return u;
            float vPeak = 1f / (1f - ramp);
            if (u < ramp)      return 0.5f * vPeak * u * u / ramp;
            if (u < 1f - ramp) return vPeak * (u - ramp * 0.5f);
            return 1f - 0.5f * vPeak * (1f - u) * (1f - u) / ramp;
        }

        // Settle into the destination tile: reparent there (the position doesn't change) and let
        // ground animals pick up their wandering from where they stand.
        private void Arrive()
        {
            trip.arrived = true;
            if (trip.destination != null && transform.parent != trip.destination.transform)
            {
                transform.SetParent(trip.destination.transform, true);
                transform.localPosition = Spot + Vector3.up * trip.destination.SurfaceHeight;
            }
            rootCell = trip.destination;
            if (Style != ColonyStyle.Ground) return;
            var hq = Quaternion.Euler(0f, heading, 0f);
            foreach (var m in members)
            {
                m.position  = m.target = hq * m.slot;
                m.heading   = heading;
                m.moving    = false;
                m.restUntil = Time.time + SettleTime + (float)(motionRng.NextDouble() * 2.5) * (m.span >= BigRestSpan ? 3f : 1f);
            }
        }

        // ---- Travelling poses ------------------------------------------------------------------

        private void TravelPose(Member m, float t, Quaternion hq, float turnRate, float lunge, out Vector3 pos, out Quaternion rot)
        {
            pos = hq * m.slot;
            pos.y = m.basePosition.y;
            rot = hq;
            float p = m.phase;
            var forward = hq * Vector3.forward;

            switch (Style)
            {
                case ColonyStyle.Ground:
                {
                    // a quicker, bouncier version of the wandering gait, in step with the legs
                    float step = GaitCycle(m, t, 9f);
                    float k    = GaitStrength(m);
                    float lift = 0f, roll = 0f, yaw = 0f, pitch = 0f;
                    switch (Gait)
                    {
                        case ColonyGait.Walk:
                            // a gentle bob twice a cycle and a sway onto the planted side; sprawlers'
                            // own S-curve (the body wave, ApplyUndulate/SpeciesColonies.tailWag) gives
                            // their trunk its sway now, not a yaw of the whole rigid mesh (which read
                            // as the body pivoting as one stiff block instead of a spine bending)
                            lift  = Mathf.Abs(Mathf.Cos(step)) * 0.015f * k;
                            roll  = Mathf.Sin(step) * (m.sprawls ? 1f : 2f) * k;
                            pitch = Mathf.Sin(step * 2f) * 0.5f * k;
                            break;
                        case ColonyGait.Hop:
                        {
                            if (m.jumps) break; // real jumps instead of a bob (see Jump)
                            float h = Mathf.Sin(step * 0.5f);
                            lift  = Mathf.Abs(h) * 0.22f * k;
                            pitch = -h * 8f * k; // nose up taking off, down on landing
                            break;
                        }
                        case ColonyGait.Slither:
                            if (m.undulateAmplitude > 0f) break; // the body wave does it (Locomote)
                            yaw = Mathf.Sin(step * 0.6f) * 22f;
                            pos += hq * Vector3.right * (Mathf.Sin(step * 0.6f - 1f) * 0.15f * m.span);
                            break;
                    }
                    pos += Vector3.up * (lift * m.span) + forward * (lunge * 0.12f * Mathf.Max(m.span, 0.4f));
                    rot = hq * Quaternion.Euler(pitch + lunge * 12f, yaw, roll);
                    break;
                }
                case ColonyStyle.Soar:
                {
                    // steady flight, banking into turns
                    float bank = Mathf.Clamp(-turnRate * 0.25f, -30f, 30f);
                    pos += Vector3.up * (Mathf.Sin(t * 1.2f + p) * 0.03f) + forward * (lunge * 0.2f);
                    pos.y -= lunge * 0.25f; // dive at the target
                    rot = hq * Quaternion.Euler(lunge * 25f, 0f, bank);
                    break;
                }
                case ColonyStyle.Swim:
                    pos += Vector3.up * (Mathf.Sin(t * 1.5f + p) * 0.006f) + forward * (lunge * 0.15f);
                    if (Backward && (trip == null || trip.strikeTarget == null))
                    {
                        // jetting tail first: surges with each mantle pulse instead of a tail wag
                        float pulse = Mathf.Sin(t * 4f + p);
                        pos += forward * (pulse * 0.02f * m.span);
                        rot = hq * Quaternion.Euler(pulse * 2f, 180f, 0f);
                    }
                    else if (m.undulateAmplitude > 0f || m.flapRate > 0f) // body wave (Locomote) or fin beat (Flap) instead of a wag
                        rot = hq;
                    else // attacks are made head first; a backward swimmer then backs off, still facing the target
                        rot = hq * Quaternion.Euler(0f, Mathf.Sin(t * 7f + p * 3f) * 10f, 0f);
                    break;
                case ColonyStyle.Float:
                    pos += Vector3.up * (Mathf.Sin(t * 2.2f + p) * 0.008f) + forward * (lunge * 0.1f);
                    rot = hq * Quaternion.Euler(Mathf.Sin(t * 2.2f + p) * 5f - 3f, 0f, Mathf.Sin(t * 1.7f + p) * 4f);
                    break;
                case ColonyStyle.Swarm:
                {
                    var jitter = new Vector3(Mathf.Sin(t * 2.3f + p), Mathf.Sin(t * 1.7f + p * 2f), Mathf.Cos(t * 2.9f + p)) * 0.03f;
                    pos += jitter + forward * (lunge * 0.15f);
                    rot = hq * Quaternion.Euler(0f, Mathf.Sin(t * 1.9f + p) * 15f, 0f);
                    break;
                }
                case ColonyStyle.Drift when m.microbe != Microbe.None:
                    MicrobeTravel(m, t, forward, ref pos, out rot);
                    break;
                case ColonyStyle.Drift when m.still:
                    // inside a host: carried along level, without tumbling
                    pos += forward * (lunge * 0.08f);
                    rot = TwitchTurn(m, t) * m.baseRotation;
                    break;
                case ColonyStyle.Drift:
                    // microbes don't face anywhere; they keep tumbling as they drift along
                    pos += Vector3.up * (Mathf.Sin(t * 0.8f + p) * 0.02f) + forward * (lunge * 0.08f);
                    rot = Quaternion.AngleAxis(t * 12f + p * 57f, m.axis) * m.baseRotation;
                    break;
            }
        }

        // ---- Idle poses (settled on the tile) --------------------------------------------------

        private void IdlePose(Member m, float t, float dt, out Vector3 pos, out Quaternion rot)
        {
            pos = m.basePosition;
            rot = m.baseRotation;
            switch (Style)
            {
                case ColonyStyle.Ground:
                    Wander(m, t, dt, out pos, out rot);
                    break;
                case ColonyStyle.Drift when m.microbe != Microbe.None:
                    MicrobeIdle(m, t, dt, out pos, out rot);
                    break;
                case ColonyStyle.Drift when m.still:
                    // inside a host: lies still, now and then giving a twitch
                    pos = m.basePosition;
                    rot = TwitchTurn(m, t) * m.baseRotation;
                    break;
                case ColonyStyle.Drift:
                    rot = Quaternion.AngleAxis(t * 12f + m.phase * 57f, m.axis) * m.baseRotation;
                    pos = m.basePosition + Vector3.up * (Mathf.Sin(t * 0.8f + m.phase) * 0.02f);
                    break;
                case ColonyStyle.Float:
                    rot = m.baseRotation * Quaternion.Euler(Mathf.Sin(t * 1.1f + m.phase) * 4f, 0f,
                                                            Mathf.Sin(t * 0.9f + m.phase * 2f) * 5f);
                    pos = m.basePosition + Vector3.up * (Mathf.Sin(t * 1.3f + m.phase) * 0.006f);
                    break;
                case ColonyStyle.Soar or ColonyStyle.Swarm when m.perched:
                    // sits on its perch, now and then turning a little to look about
                    pos = m.basePosition;
                    rot = m.baseRotation * Quaternion.Euler(0f, Mathf.Sin(t * 0.35f + m.phase * 3f) * 12f, 0f);
                    break;
                case ColonyStyle.Soar:
                {
                    float a   = m.phase + t * m.speed;
                    var ahead = new Vector3(-Mathf.Sin(a), 0f, Mathf.Cos(a)) * Mathf.Sign(m.speed);
                    pos = new Vector3(Mathf.Cos(a) * m.radius, m.basePosition.y + Mathf.Sin(t * 0.5f + m.phase) * 0.04f, Mathf.Sin(a) * m.radius);
                    rot = Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, 0f, 22f * Mathf.Sign(m.speed));
                    break;
                }
                case ColonyStyle.Swim when m.still:
                {
                    // hangs in the water where it is, rocking gently, instead of circling
                    float k = m.phase;
                    pos = new Vector3(Mathf.Cos(k) * m.radius, m.basePosition.y + Mathf.Sin(t * 0.7f + k) * 0.006f, Mathf.Sin(k) * m.radius);
                    rot = m.baseRotation * Quaternion.Euler(Mathf.Sin(t * 0.6f + k) * 3f, Mathf.Sin(t * 0.4f + k * 2f) * 5f, Mathf.Sin(t * 0.5f + k * 3f) * 2f);
                    break;
                }
                case ColonyStyle.Swim:
                {
                    float a   = m.phase + t * m.speed;
                    var ahead = new Vector3(-Mathf.Sin(a), 0f, Mathf.Cos(a)) * Mathf.Sign(m.speed);
                    pos = new Vector3(Mathf.Cos(a) * m.radius, m.basePosition.y + Mathf.Sin(t * 0.9f + m.phase) * 0.008f, Mathf.Sin(a) * m.radius);
                    rot = Backward
                        ? Quaternion.LookRotation(-ahead) * Quaternion.Euler(Mathf.Sin(t * 2f + m.phase) * 2f, 0f, 0f)
                        : Quaternion.LookRotation(ahead) * Quaternion.Euler(0f, m.undulateAmplitude > 0f || m.flapRate > 0f ? 0f : Mathf.Sin(t * 3f + m.phase * 3f) * 6f, 0f);
                    break;
                }
                case ColonyStyle.Swarm:
                {
                    float p = m.phase;
                    var jitter = new Vector3(Mathf.Sin(t * 2.3f + p) + 0.5f * Mathf.Sin(t * 5.1f + p * 3f),
                                             Mathf.Sin(t * 1.7f + p * 2f),
                                             Mathf.Cos(t * 2.9f + p) + 0.5f * Mathf.Cos(t * 4.3f + p * 5f)) * 0.05f;
                    pos = m.basePosition + jitter;
                    rot = m.baseRotation * Quaternion.Euler(0f, Mathf.Sin(t * 1.9f + p) * 40f, 0f);
                    break;
                }
            }
        }

        // Wing / fin beat. Soarers glide most of the time when settled and beat steadily when
        // travelling; everything beats a little faster on the move.
        private void Flap(Member m, float t, float dt, float w)
        {
            m.flapPhase += dt * m.flapRate * (1f + 0.4f * w);
            float burst = Style == ColonyStyle.Soar ? Mathf.SmoothStep(0f, 1f, (Mathf.Sin(t * 0.5f + m.phase) - 0.35f) * 3f) : 1f;
            burst = Mathf.Lerp(burst, 1f, w);
            m.block.SetFloat(FlapId, Mathf.Sin(m.flapPhase + m.phase) * FlapAmplitude(m) * burst);
            m.renderer.SetPropertyBlock(m.block);
        }

        // Legs step in their wave and antennae wave a little faster while the group travels
        private static void Limbs(Member m, float dt, float travel)
        {
            m.limbPhase = Mathf.Repeat(m.limbPhase + dt * m.limbRate * (1f + 0.8f * travel) * Mathf.PI * 2f, Mathf.PI * 2f);
            m.block.SetFloat(LashId, m.limbPhase + 1e-3f); // 0 would mean still
            m.renderer.SetPropertyBlock(m.block);
        }

        // Rests a few seconds, turns towards a nearby spot and walks, hops or slithers there.
        private void Wander(Member m, float t, float dt, out Vector3 pos, out Quaternion rot)
        {
            if (m.coils || m.sitMeshes != null)
            {
                // a resting snake lies still in its coil; one with a resting model sits where it is
                pos = m.position;
                rot = Quaternion.Euler(0f, m.heading, 0f);
                return;
            }
            bool big = m.span >= BigRestSpan;
            if (!m.moving)
            {
                if (t >= m.restUntil && !m.still) // snails stay put
                {
                    if (big && motionRng.NextDouble() < BigStayChance)
                        m.restUntil = t + (float)(5.0 + motionRng.NextDouble() * 10.0); // keeps standing
                    else
                        PickTarget(m);
                }
                if (m.still)
                {
                    pos = m.position;
                    rot = Quaternion.Euler(Mathf.Sin(t * 0.5f + m.phase) * 1.5f, m.heading + Mathf.Sin(t * 0.3f + m.phase) * 3f, 0f);
                    return;
                }
                // idle: glance around a little (big animals more slowly)
                pos = m.position;
                rot = Quaternion.Euler(0f, m.heading + Mathf.Sin(t * (big ? 0.25f : 0.4f) + m.phase) * (big ? 3f : 5f), 0f);
                return;
            }

            var to = m.target - m.position;
            to.y = 0f;
            float dist = to.magnitude;
            float turn = Mathf.DeltaAngle(m.heading, Mathf.Atan2(to.x, to.z) * Mathf.Rad2Deg);
            m.heading += Mathf.Clamp(turn, -70f * dt, 70f * dt);
            // turn mostly on the spot, then set off
            if (Mathf.Abs(turn) < 30f)
                m.position += Quaternion.Euler(0f, m.heading, 0f) * Vector3.forward * Mathf.Min(m.speed * dt, dist);
            if (dist < 0.005f)
            {
                m.moving    = false;
                m.restUntil = t + (float)(2.0 + motionRng.NextDouble() * 6.0) * (big ? 2f : 1f);
            }

            // gait: a small bob and sway while walking, bounds for hoppers, an S-wag for snakes
            float step = GaitCycle(m, t, 6f);
            float k    = GaitStrength(m);
            float lift = 0f, roll = 0f, yaw = 0f;
            switch (Gait)
            {
                case ColonyGait.Walk:    lift = Mathf.Abs(Mathf.Cos(step)) * 0.01f * k; roll = Mathf.Sin(step) * 1.5f * k; break; // sprawlers' own S-curve gives the sway (see TravelPose)
                case ColonyGait.Hop:     if (!m.jumps) lift = Mathf.Abs(Mathf.Sin(step * 0.5f)) * 0.18f * k; break;
                case ColonyGait.Slither: if (m.undulateAmplitude <= 0f) yaw = Mathf.Sin(step * 0.6f) * 14f; break;
            }
            pos = m.position + Vector3.up * (lift * m.span);
            rot = Quaternion.Euler(0f, m.heading + yaw, roll);
        }

        // A random spot around the animal's home, not too close to where its colony-mates are or are heading.
        private void PickTarget(Member m)
        {
            for (int attempt = 0; attempt < 6; attempt++)
            {
                float a = (float)(motionRng.NextDouble() * Mathf.PI * 2.0);
                float r = m.radius * Mathf.Sqrt((float)motionRng.NextDouble());
                var spot = m.basePosition + new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r);
                bool clear = true;
                foreach (var other in members)
                {
                    float room = (m.span + other.span) * 0.4f;
                    if (other != m && (Vector3.Distance(spot, other.position) < room || Vector3.Distance(spot, other.target) < room))
                    {
                        clear = false;
                        break;
                    }
                }
                if (!clear) continue;
                m.target = spot;
                m.moving = true;
                return;
            }
            m.restUntil = Time.time + 1f; // boxed in; try again shortly
        }

        // ---- Helpers ---------------------------------------------------------------------------

        // Where an animal is in its gait: the leg cycle for animals with legs, otherwise a steady
        // beat that is slower for big animals (rate = beats per second at span 1).
        private static float GaitCycle(Member m, float t, float rate) =>
            m.strideAmplitude > 0f ? m.stridePhase : t * rate / Mathf.Sqrt(Mathf.Max(m.span, 0.3f)) + m.phase;

        // How much the body bobs: with legs, only as much as it is actually striding
        private static float GaitStrength(Member m) => m.strideAmplitude > 0f ? m.strideFactor : 1f;

        private static bool AreNeighbors(HexCell a, HexCell b)
        {
            var grid = HexGrid.Instance;
            return grid != null && grid.GetNeighbors(a).Contains(b);
        }

        // Offset from one tile's centre to a neighbour's, taking the short way across the wrap seam
        private static Vector3 GridStep(HexCell from, HexCell to)
        {
            var d = Flat(to.transform.localPosition - from.transform.localPosition);
            var grid = HexGrid.Instance;
            if (grid != null) d.x -= Mathf.Round(d.x / grid.WrapWidth) * grid.WrapWidth;
            return d;
        }

        private static Vector3 Flat(Vector3 v) => new(v.x, 0f, v.z);
        private static float Yaw(Vector3 dir) => Mathf.Atan2(dir.x, dir.z) * Mathf.Rad2Deg;
    }
}
