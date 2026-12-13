// Field definitions for every dataset the editor knows about.
// Field types: id, string, text, number, int, bool, enum, multienum, refs, list, color, object, table
// Keep in sync with Assets/Scripts/Data/DataModels.cs (C# reads these files with JsonUtility,
// so field names must match exactly).

// Must match the GeologicalAge enum in Assets/Scripts/Core/AgeManager.cs
export const AGE_IDS = ['Ediacaran', 'Cambrian', 'Ordovician', 'Silurian', 'Devonian', 'Carboniferous', 'Permian',
  'Triassic', 'Jurassic', 'Cretaceous', 'Paleogene', 'Neogene', 'Quaternary'];
// TerrainKind enum (Assets/Scripts/World/TerrainType.cs)
export const TERRAINS = ['SaltWater', 'FreshWater', 'Plain', 'Hill', 'Mountain', 'Desert', 'Wetland', 'Tundra', 'IceSheet'];
// GeneCategory enum (Assets/Scripts/Biology/GeneMap.cs)
export const GENE_CATEGORIES = ['Locomotion', 'Diet', 'Reproduction', 'Defense', 'Perception', 'Thermoregulation'];
export const KINGDOMS = ['Animalia', 'Plantae', 'Fungi', 'Protista'];
// ColonyStyle enum (Assets/Scripts/World/SpeciesColonies.cs)
export const MAP_STYLES = ['Drift', 'Fixed', 'Float', 'Ground', 'Soar', 'Swarm', 'Swim'];
export const MAP_GAITS = ['Walk', 'Hop', 'Slither', 'Run'];
export const DIETS = ['Carnivore', 'Herbivore', 'Omnivore', 'Scavenger', 'Parasite', 'Filter feeder', 'Detritivore', 'Photosynthetic'];
export const ERAS = ['Paleozoic', 'Mesozoic', 'Cenozoic'];
export const FACTION_CATEGORIES = ['Modern realm', 'Paleocontinent', 'Ancient ocean'];

// Option helpers: ids (with labels) from another dataset
const idsOf = (dataset, labelKey) => (all) =>
  ((all[dataset] && all[dataset][DATASETS[dataset].arrayKey]) || []).map(x => ({ value: x.id, label: x[labelKey] || x.id }));
const ageOptions = (all) => {
  const ages = idsOf('ages', 'displayName')(all);
  return ages.length ? ages : AGE_IDS.map(a => ({ value: a, label: a }));
};

// Branches (sub-trees shown as tabs) are listed at the top of the tree file
export const branchesOf = (all, treeName) => (all[treeName] && all[treeName].branches) || [];
const branchName = (all, treeName, id) => (branchesOf(all, treeName).find(b => b.id === id) || {}).displayName || id || '—';

const treeFields = (treeName) => [
  { key: 'id', label: 'ID', type: 'id', help: 'Stable identifier (snake_case). Renaming updates prerequisites that point at it.' },
  { key: 'displayName', label: 'Name', type: 'string' },
  { key: 'branch', label: 'Branch', type: 'enum', options: (all) => branchesOf(all, treeName).map(b => ({ value: b.id, label: b.displayName })),
    help: 'Sub-tree (tab) the node is shown in. Column and row are positions within the branch.' },
  { key: 'tier', label: 'Column (tier)', type: 'int', min: 0, help: 'Left → right position. Prerequisites should be in earlier columns.' },
  { key: 'row', label: 'Row', type: 'int', min: 0 },
  { key: 'cost', label: 'Cost (EP)', type: 'int', min: 0, help: '0 with no prerequisites = known from the start.' },
  { key: 'age', label: 'Available from', type: 'enum', options: ageOptions },
  { key: 'prerequisites', label: 'Prerequisites', type: 'refs',
    options: (all, item) => ((all[treeName] && all[treeName].nodes) || [])
      .filter(n => n.id !== item.id)
      .sort((a, b) => (a.branch === item.branch ? 0 : 1) - (b.branch === item.branch ? 0 : 1))
      .map(n => ({ value: n.id, label: n.branch === item.branch ? n.displayName : `${n.displayName} (${branchName(all, treeName, n.branch)})` })),
    help: 'Same-branch prerequisites are listed first. Prerequisites in other branches are allowed; the game lists them on the node instead of drawing a line.' },
  { key: 'unlocksGenes', label: 'Unlocks genes', type: 'refs', options: idsOf('genes', 'displayName') },
  { key: 'description', label: 'Description', type: 'text' },
];

const treeValidate = (treeName) => (items, all) => {
  const out = [];
  const byId = new Map(items.map(n => [n.id, n]));
  const cells = new Map();
  const branchIds = new Set(branchesOf(all || {}, treeName).map(b => b.id));
  items.forEach((n, i) => {
    if (!n.branch) out.push({ index: i, level: 'warn', msg: 'no branch (shown in an "Other" tab)' });
    else if (branchIds.size && !branchIds.has(n.branch)) out.push({ index: i, level: 'error', msg: `unknown branch "${n.branch}"` });
    for (const p of n.prerequisites || []) {
      const pre = byId.get(p);
      if (pre && pre.branch === n.branch && pre.tier >= n.tier) out.push({ index: i, level: 'warn', msg: `prerequisite "${pre.displayName || p}" is not in an earlier column` });
    }
    const key = `${n.branch},${n.tier},${n.row}`;
    if (cells.has(key)) out.push({ index: i, level: 'warn', msg: `same position as "${cells.get(key)}"` });
    else cells.set(key, n.displayName || n.id);
    if (AGE_IDS.indexOf(n.age) >= 0) {
      for (const p of n.prerequisites || []) {
        const pre = byId.get(p);
        if (pre && AGE_IDS.indexOf(pre.age) > AGE_IDS.indexOf(n.age))
          out.push({ index: i, level: 'warn', msg: `prerequisite "${pre.displayName}" becomes available later (${pre.age})` });
      }
    }
  });
  // Cycles
  const state = new Map();
  const visit = (id, path) => {
    if (state.get(id) === 1) { out.push({ index: items.findIndex(n => n.id === id), level: 'error', msg: `prerequisite cycle: ${[...path, id].join(' → ')}` }); return; }
    if (state.get(id) === 2) return;
    state.set(id, 1);
    for (const p of (byId.get(id)?.prerequisites || [])) if (byId.has(p)) visit(p, [...path, id]);
    state.set(id, 2);
  };
  items.forEach(n => visit(n.id, []));
  return out;
};

export const DATASETS = {
  ages: {
    title: 'Ages', icon: '⏳', arrayKey: 'ages', idField: 'id',
    label: a => a.displayName || a.id,
    sub: a => `${a.era || ''} · ${a.startMillionYearsAgo}–${a.endMillionYearsAgo} Ma · ${a.turns || 0} turns`,
    views: ['form', 'timeline'],
    fixedIds: true,
    newItem: () => ({ id: 'NewAge', displayName: 'New Age', era: 'Paleozoic', startMillionYearsAgo: 0, endMillionYearsAgo: 0, turns: 20,
      description: '', keyEvents: [], vegetation: '', environmentalConditions: { globalTemp: '', seaLevel: '', oxygenLevel: '', landCoverage: '' },
      slotExpansionAmount: 0, availableTerrains: [] }),
    fields: [
      { key: 'id', label: 'ID', type: 'id', help: 'Must match a GeologicalAge enum value in AgeManager.cs. Adding a new period also needs a code change.' },
      { key: 'displayName', label: 'Name', type: 'string' },
      { key: 'era', label: 'Era', type: 'enum', options: ERAS.map(e => ({ value: e, label: e })) },
      { key: 'startMillionYearsAgo', label: 'Starts (Ma)', type: 'number', step: 0.01 },
      { key: 'endMillionYearsAgo', label: 'Ends (Ma)', type: 'number', step: 0.01 },
      { key: 'turns', label: 'Turns', type: 'int', min: 1, help: 'Game turns spent in this period; the date advances evenly through it.' },
      { key: 'description', label: 'Description', type: 'text' },
      { key: 'keyEvents', label: 'Key events', type: 'list', help: 'One per line.' },
      { key: 'vegetation', label: 'Vegetation', type: 'string' },
      { key: 'environmentalConditions', label: 'Environment', type: 'object', fields: [
        { key: 'globalTemp', label: 'Climate', type: 'string' },
        { key: 'seaLevel', label: 'Sea level', type: 'string' },
        { key: 'oxygenLevel', label: 'Oxygen', type: 'string' },
        { key: 'landCoverage', label: 'Continents', type: 'string' },
      ] },
      { key: 'slotExpansionAmount', label: 'Slot expansion', type: 'int', min: 0 },
      { key: 'availableTerrains', label: 'Available terrains', type: 'multienum', options: TERRAINS.map(t => ({ value: t, label: t })) },
    ],
    validate: (items) => {
      const out = [];
      items.forEach((a, i) => {
        if (!AGE_IDS.includes(a.id)) out.push({ index: i, level: 'error', msg: `id "${a.id}" is not a GeologicalAge enum value` });
        if (a.startMillionYearsAgo <= a.endMillionYearsAgo) out.push({ index: i, level: 'error', msg: 'start must be older (larger Ma) than end' });
        if (!(a.turns >= 1)) out.push({ index: i, level: 'error', msg: 'needs at least 1 turn' });
        const next = items[i + 1];
        if (next && Math.abs(a.endMillionYearsAgo - next.startMillionYearsAgo) > 1e-6)
          out.push({ index: i, level: 'warn', msg: `ends at ${a.endMillionYearsAgo} Ma but ${next.displayName} starts at ${next.startMillionYearsAgo} Ma` });
      });
      AGE_IDS.forEach((id, k) => {
        const at = items.findIndex(a => a.id === id);
        if (at < 0) out.push({ index: -1, level: 'error', msg: `missing period ${id}` });
        else if (at !== k) out.push({ index: at, level: 'warn', msg: `should be at position ${k + 1} (oldest first)` });
      });
      return out;
    },
  },

  climate_history: {
    title: 'Climate history', icon: '🌡️', arrayKey: 'keyframes', idField: null,
    label: k => `${k.ma} Ma`,
    sub: k => `${k.temperatureC} °C · ${k.co2ppm} ppm · ${k.note || ''}`,
    views: ['form', 'chart'],
    sortOnSave: (a, b) => b.ma - a.ma,
    newItem: (items, sel) => {
      const base = sel || items[items.length - 1] || {};
      return { ma: Math.max(0, (base.ma || 1) - 1), temperatureC: base.temperatureC ?? 14, co2ppm: base.co2ppm ?? 280,
        o2Percent: base.o2Percent ?? 21, seaLevelM: base.seaLevelM ?? 0, humidityOffset: 0, note: '' };
    },
    fields: [
      { key: 'ma', label: 'Date (Ma)', type: 'number', step: 0.001, help: 'Millions of years ago. Keyframes are sorted oldest first on save.' },
      { key: 'temperatureC', label: 'Global mean temperature (°C)', type: 'number', step: 0.1 },
      { key: 'co2ppm', label: 'CO2 (ppm)', type: 'number', step: 10 },
      { key: 'o2Percent', label: 'O2 (%)', type: 'number', step: 0.1 },
      { key: 'seaLevelM', label: 'Sea level vs today (m)', type: 'number', step: 1 },
      { key: 'humidityOffset', label: 'Humidity offset (pp)', type: 'number', step: 0.5, help: 'Game-only aridity nudge for dry/wet intervals.' },
      { key: 'note', label: 'Note / event', type: 'string' },
    ],
    validate: (items) => {
      const out = [];
      const seen = new Map();
      items.forEach((k, i) => {
        if (seen.has(k.ma)) out.push({ index: i, level: 'error', msg: `duplicate date ${k.ma} Ma` });
        seen.set(k.ma, i);
        if (k.ma < 0 || k.ma > 541) out.push({ index: i, level: 'warn', msg: 'date outside the Phanerozoic (0–538.8 Ma)' });
        if (k.co2ppm <= 0) out.push({ index: i, level: 'error', msg: 'CO2 must be positive' });
        if (k.o2Percent < 5 || k.o2Percent > 40) out.push({ index: i, level: 'warn', msg: 'O2 outside 5–40%' });
      });
      return out;
    },
  },

  genes: {
    title: 'Genes', icon: '🧬', arrayKey: 'genes', idField: 'id',
    label: g => g.displayName || g.id,
    sub: g => `${g.category} · from ${g.unlockAge}`,
    views: ['form'],
    groupBy: g => g.category,
    newItem: () => ({ id: 'new_gene', displayName: 'New Gene', category: 'Locomotion', defaultExpression: 0, description: '', unlockAge: 'Ediacaran' }),
    fields: [
      { key: 'id', label: 'ID', type: 'id', help: 'Renaming updates trees and species that reference it.' },
      { key: 'displayName', label: 'Name', type: 'string' },
      { key: 'category', label: 'Category', type: 'enum', options: GENE_CATEGORIES.map(c => ({ value: c, label: c })) },
      { key: 'defaultExpression', label: 'Default expression', type: 'number', min: 0, max: 1, step: 0.05, slider: true },
      { key: 'unlockAge', label: 'Unlocks in', type: 'enum', options: ageOptions },
      { key: 'description', label: 'Description', type: 'text' },
    ],
  },

  morphology: {
    title: 'Morphology tree', icon: '🦴', arrayKey: 'nodes', idField: 'id',
    label: n => n.displayName || n.id,
    sub: n => `col ${n.tier} · ${n.cost} EP · ${n.age}`,
    views: ['graph', 'form'],
    groupBy: (n, all) => branchName(all, 'morphology', n.branch),
    newItem: (list, sel) => ({ id: 'new_trait', displayName: 'New Trait', branch: (sel && sel.branch) || '', tier: 0, row: 0, cost: 10, age: 'Ediacaran', prerequisites: [], unlocksGenes: [], description: '' }),
    fields: treeFields('morphology'),
    validate: treeValidate('morphology'),
  },

  ethology: {
    title: 'Ethology tree', icon: '🐾', arrayKey: 'nodes', idField: 'id',
    label: n => n.displayName || n.id,
    sub: n => `col ${n.tier} · ${n.cost} EP · ${n.age}`,
    views: ['graph', 'form'],
    groupBy: (n, all) => branchName(all, 'ethology', n.branch),
    newItem: (list, sel) => ({ id: 'new_behavior', displayName: 'New Behavior', branch: (sel && sel.branch) || '', tier: 0, row: 0, cost: 10, age: 'Ediacaran', prerequisites: [], unlocksGenes: [], description: '' }),
    fields: treeFields('ethology'),
    validate: treeValidate('ethology'),
  },

  species: {
    title: 'Species', icon: '🦕', arrayKey: 'species', idField: 'id',
    label: s => s.commonName || s.id,
    sub: s => `${s.group || s.kingdom} · ${s.firstAge}${s.lastAge && s.lastAge !== s.firstAge ? '–' + s.lastAge : ''}${s.lastAge ? '' : '–today'}`,
    views: ['form'],
    groupBy: s => s.firstAge,
    newItem: () => ({ id: 'new_species', commonName: 'New Species', scientificName: '', kingdom: 'Animalia', group: '', firstAge: 'Ediacaran', lastAge: '',
      habitats: ['SaltWater'], diet: 'Detritivore', sizeCm: 5, startingPopulation: 100, playable: false, genes: [], description: '' }),
    fields: [
      { key: 'id', label: 'ID', type: 'id' },
      { key: 'commonName', label: 'Common name', type: 'string' },
      { key: 'scientificName', label: 'Scientific name', type: 'string', italic: true },
      { key: 'kingdom', label: 'Kingdom', type: 'enum', options: KINGDOMS.map(k => ({ value: k, label: k })) },
      { key: 'group', label: 'Group', type: 'string', help: 'e.g. Arthropod, Chordate, Nautiloid cephalopod' },
      { key: 'firstAge', label: 'First appears', type: 'enum', options: ageOptions },
      { key: 'lastAge', label: 'Last appears', type: 'enum', options: (all) => [{ value: '', label: '— still alive today —' }, ...ageOptions(all)] },
      { key: 'habitats', label: 'Habitats', type: 'multienum', options: TERRAINS.map(t => ({ value: t, label: t })) },
      { key: 'diet', label: 'Diet', type: 'enum', options: DIETS.map(d => ({ value: d, label: d })) },
      { key: 'prey', label: 'Prey', type: 'list', help: 'Carnivores/omnivores: species ids or groups it eats, one per line. "Small animals" = insects, plankton, small fish… found all over its habitat. Empty = any smaller animal. It can only live on or next to a tile with its prey.' },
      { key: 'hosts', label: 'Hosts', type: 'list', help: 'Parasites: species ids or groups it lives on, one per line. It can only live on the same tile as a host.' },
      { key: 'sizeCm', label: 'Body length (cm)', type: 'number', min: 0, step: 0.5 },
      { key: 'startingPopulation', label: 'Starting population', type: 'int', min: 0 },
      { key: 'playable', label: 'Playable', type: 'bool' },
      { key: 'model', label: 'Map model', type: 'string', help: 'Optional Resources path of the model shown on the map, e.g. Models/Species/ActinophrysSol' },
      { key: 'mapStyle', label: 'Map style', type: 'enum', options: [{ value: '', label: '— default (Drift) —' }, ...MAP_STYLES.map(m => ({ value: m, label: m }))],
        help: 'How the group sits and moves on its tile: Drift (microbes), Float (on water), Ground, Soar (circling birds), Swarm (insects), Swim (fish schools)' },
      { key: 'colonySize', label: 'Map group size', type: 'int', min: 0, help: 'Individuals shown on the map; 0 = the map style default' },
      { key: 'mapScale', label: 'Map scale', type: 'number', min: 0, step: 0.05, help: 'Size multiplier on the map, e.g. for a bird modelled on a tall perch; 0 = 1' },
      { key: 'mapGait', label: 'Map gait', type: 'enum', options: [{ value: '', label: '— default (Walk) —' }, ...MAP_GAITS.map(g => ({ value: g, label: g }))], help: 'How a Ground animal moves around its tile' },
      { key: 'wingBeat', label: 'Wing beat (Hz)', type: 'number', min: 0, step: 0.1, help: 'Wing/fin beats per second on the map (Soar, Swarm, Swim); 0 = no flapping' },
      { key: 'wingRoot', label: 'Wing root', type: 'number', min: 0, max: 1, step: 0.01, help: 'Body half-width as a fraction of the half-span; that part stays still. 0 = 0.15' },
      { key: 'mapLegs', label: 'Leg pairs', type: 'int', min: 0, max: 6, help: 'Ground walkers/hoppers: 1 = biped, 2 = quadruped, 3 = insect; 0 = 2' },
      { key: 'mapHip', label: 'Hip height', type: 'number', min: 0, max: 1, step: 0.05, help: 'Ground walkers/hoppers: everything below this fraction of the model height swings as legs; 0 = 0.45' },
      { key: 'mapLegFront', label: 'Front legs at', type: 'number', min: 0, max: 1, step: 0.01, help: 'Ground walkers with long necks/tails: front legs as a fraction of the model length from the snout; 0 = legs evenly spaced (25 % / 75 %). Needs Hind legs at' },
      { key: 'mapLegRear', label: 'Hind legs at', type: 'number', min: 0, max: 1, step: 0.01, help: 'Hind legs as a fraction of the model length from the snout (greater than Front legs at); 0 = evenly spaced' },
      { key: 'mapLegBand', label: 'Leg blend', type: 'number', min: 0, max: 0.5, step: 0.05, help: 'With leg positions set: half-width of the blend between hind and front legs, as a share of the gap; 0 = 0.2' },
      { key: 'mapBackward', label: 'Swims backward', type: 'bool', help: 'Moves tail first, like a squid or ammonite jetting' },
      { key: 'mapUndulate', label: 'Body wave', type: 'bool', help: 'Swims by bending the whole body in a wave, like an eel (Slither snakes always do); the model must be straight' },
      { key: 'mapAttack', label: 'Attack', type: 'enum', options: [{ value: '', label: '— default (from style and diet) —' }, ...['Charge', 'Bite', 'Pounce', 'Strike', 'Dive', 'Sting', 'Ram', 'Shock', 'Snap', 'Engulf', 'Lash'].map(v => ({ value: v, label: v }))], help: 'How the group strikes a neighbouring tile on the map' },
      { key: 'mapDefense', label: 'Defense', type: 'enum', options: [{ value: '', label: '— default (from style and size) —' }, ...['Brace', 'Rear', 'Scatter', 'Coil', 'Hide', 'Ink', 'Tighten', 'Mob', 'Puff'].map(v => ({ value: v, label: v }))], help: 'How the group reacts while it is attacked' },
      { key: 'genes', label: 'Starting genes', type: 'table', newRow: () => ({ gene: '', expression: 0.5 }), columns: [
        { key: 'gene', label: 'Gene', type: 'enum', options: (all) => [{ value: '', label: '—' }, ...idsOf('genes', 'displayName')(all)] },
        { key: 'expression', label: 'Expression', type: 'number', min: 0, max: 1, step: 0.05 },
      ] },
      { key: 'description', label: 'Description', type: 'text' },
    ],
    validate: (items) => {
      const out = [];
      items.forEach((s, i) => {
        if (s.lastAge && AGE_IDS.indexOf(s.lastAge) < AGE_IDS.indexOf(s.firstAge)) out.push({ index: i, level: 'error', msg: 'last age is before first age' });
        const genes = (s.genes || []).map(g => g.gene);
        if (new Set(genes).size !== genes.length) out.push({ index: i, level: 'warn', msg: 'a gene is listed twice' });
        if ((s.genes || []).some(g => !g.gene)) out.push({ index: i, level: 'warn', msg: 'a starting gene row has no gene' });
      });
      return out;
    },
  },

  factions: {
    title: 'Factions', icon: '🏳️', arrayKey: 'factions', idField: 'id',
    label: f => f.displayName || f.id,
    swatch: f => [f.primaryColor, f.secondaryColor], // colour band shown in the list
    sub: f => `${(f.iconicAnimals || []).length} iconic animals · ${[...new Set((f.iconicAnimals || []).map(a => a.age))].join(', ')}`,
    views: ['form'],
    groupBy: f => f.category,
    newItem: () => ({ id: 'new_faction', displayName: 'New Faction', category: 'Paleocontinent', realm: '', primaryColor: '#888888', secondaryColor: '#EEEEEE',
      description: '', iconicAnimals: [] }),
    fields: [
      { key: 'id', label: 'ID', type: 'id' },
      { key: 'displayName', label: 'Name', type: 'string', help: 'Default player name. Players can type their own in the new-game screen.' },
      { key: 'category', label: 'Category', type: 'enum', options: FACTION_CATEGORIES.map(c => ({ value: c, label: c })) },
      { key: 'realm', label: 'Bio-realm', type: 'enum', options: (all) => [{ value: '', label: '—' }, ...idsOf('realms', 'displayName')(all)] },
      { key: 'primaryColor', label: 'Band colour 1', type: 'color' },
      { key: 'secondaryColor', label: 'Band colour 2', type: 'color' },
      { key: 'description', label: 'Description', type: 'text' },
      { key: 'iconicAnimals', label: 'Iconic animals', type: 'records', addLabel: '+ Add animal',
        recordLabel: (a, i) => `${i + 1}. ${a.name || 'Unnamed'} — ${a.age || '?'}`,
        newRow: () => ({ name: '', scientificName: '', age: 'Ediacaran', description: '', bonusEvolutionPoints: 10 }),
        fields: [
          { key: 'name', label: 'Name', type: 'string' },
          { key: 'scientificName', label: 'Scientific name', type: 'string', italic: true },
          { key: 'age', label: 'Activates in', type: 'enum', options: ageOptions },
          { key: 'bonusEvolutionPoints', label: 'Bonus EP on activation', type: 'int', min: 0 },
          { key: 'description', label: 'Description', type: 'text' },
        ] },
    ],
    validate: (items) => {
      const out = [];
      const bands = new Map();
      items.forEach((f, i) => {
        const band = `${f.primaryColor}/${f.secondaryColor}`.toUpperCase();
        if (bands.has(band)) out.push({ index: i, level: 'warn', msg: `same colour band as "${bands.get(band)}"` });
        else bands.set(band, f.displayName);
        if ((f.primaryColor || '').toUpperCase() === (f.secondaryColor || '').toUpperCase()) out.push({ index: i, level: 'warn', msg: 'both band colours are the same' });
        const animals = f.iconicAnimals || [];
        if (animals.length === 0) out.push({ index: i, level: 'warn', msg: 'no iconic animals' });
        animals.forEach(a => { if (!a.name) out.push({ index: i, level: 'warn', msg: 'an iconic animal has no name' }); });
      });
      return out;
    },
  },

  realms: {
    title: 'Bio-realms', icon: '🗺️', arrayKey: 'realms', idField: 'id',
    label: r => r.displayName || r.id,
    sub: r => `${r.type}${r.thermalZone ? ' · ' + r.thermalZone : ''} · ${r.startingSlots} slots`,
    views: ['form'],
    groupBy: r => r.type,
    newItem: () => ({ id: 'new_realm', displayName: 'New Realm', type: 'Land', description: '', subrealms: [], dominantTerrains: [], startingSlots: 3, color: '#888888' }),
    fields: [
      { key: 'id', label: 'ID', type: 'id' },
      { key: 'displayName', label: 'Name', type: 'string' },
      { key: 'type', label: 'Type', type: 'enum', options: [{ value: 'Land', label: 'Land' }, { value: 'Marine', label: 'Marine' }] },
      { key: 'thermalZone', label: 'Thermal zone (marine)', type: 'enum', optional: true,
        options: [{ value: '', label: '—' }, ...['Polar', 'Temperate', 'Tropical'].map(z => ({ value: z, label: z }))] },
      { key: 'description', label: 'Description', type: 'text' },
      { key: 'subrealms', label: 'Subrealms', type: 'list', help: 'One per line.' },
      { key: 'dominantTerrains', label: 'Dominant terrains', type: 'multienum', options: TERRAINS.map(t => ({ value: t, label: t })) },
      { key: 'startingSlots', label: 'Starting slots', type: 'int', min: 0 },
      { key: 'color', label: 'Map color', type: 'color' },
    ],
  },
};

export const DATASET_ORDER = ['ages', 'climate_history', 'morphology', 'ethology', 'species', 'factions', 'genes', 'realms'];

// Cross-dataset references: used for validation and to update references when an id is renamed.
// kind: 'value' = field holds one id, 'array' = list of ids, 'table' = list of rows, `column` holds the id
export const REFERENCES = [
  { from: 'morphology', field: 'prerequisites', kind: 'array', to: 'morphology' },
  { from: 'ethology', field: 'prerequisites', kind: 'array', to: 'ethology' },
  { from: 'morphology', field: 'unlocksGenes', kind: 'array', to: 'genes' },
  { from: 'ethology', field: 'unlocksGenes', kind: 'array', to: 'genes' },
  { from: 'species', field: 'genes', kind: 'table', column: 'gene', to: 'genes' },
  { from: 'genes', field: 'unlockAge', kind: 'value', to: 'ages' },
  { from: 'morphology', field: 'age', kind: 'value', to: 'ages' },
  { from: 'ethology', field: 'age', kind: 'value', to: 'ages' },
  { from: 'species', field: 'firstAge', kind: 'value', to: 'ages' },
  { from: 'species', field: 'lastAge', kind: 'value', to: 'ages', optional: true },
  { from: 'factions', field: 'realm', kind: 'value', to: 'realms', optional: true },
  { from: 'factions', field: 'iconicAnimals', kind: 'table', column: 'age', to: 'ages' },
];
