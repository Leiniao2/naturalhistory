# DLC 计划：以后加新物种要提前准备什么

> 2026-12-09 新建。当时：1225 个物种全部在 `species.json`，模型 1.2 GB、立绘 125 MB 全在 `Assets/Resources/`，没有任何"内容包"的概念。
>
> **2026-12-09 发售前重构已完成**（第 1–6 节的代码部分，见文末"已做"）。DLC 打包工具（第 7 节的 `--pack` 和 bundle 打包）等第一个 DLC 开工再做。

## 目标

- 发售后能以 **Steam DLC** 的形式加一批物种（每包约 50–150 种，带模型、立绘、9 种语言文本、进化关系、食物关系）。
- 没买 DLC 的玩家：游戏完整、平衡，进化树不断链，存档不受影响。
- 买了 DLC 的玩家：新物种自然地长在原有的进化树上，原有的捕食者会吃它们。
- 加 DLC **不改代码**：新机制走免费更新进基础游戏，DLC 只带数据和资源。

## 现在的问题（按严重程度）

| 问题 | 现状 | 为什么影响 DLC |
|---|---|---|
| 新物种会改动老物种的记录 | `species.json` 里 629 个物种有 `prey` 列表；`evolution.json` 的 1222 条 `links` 都写在一个文件里；`species_regions`、`taxonomy`、`trait_rules` 都是整份重新生成 | DLC 不能只"追加"，它要给老的捕食者加猎物、给老物种加进化出口。需要"补丁"而不是覆盖整个文件 |
| C# 里写死物种 id | 217 处：`BioworkReefs` 79、`BioworkBanks` 52、`BioworkDens` 39、`BioworkNests` 19、`SpeciesColonies` 12、`EvolutionData` 7、`AnimalFur` 6、`TerritoryManager` 3 | 细看后：谁能造生物建筑本来就按类群定（`bioworks.json` 的 `groups`/`tags`），Bioworks 里的 id 只是个别物种的**专属外观**，没有专属外观的物种用类群的默认外观，不挡 DLC。真正要改的是 `SpeciesColonies` 和 `AnimalFur` 里的单物种动画、毛皮设置（已改成数据） |
| 资源全在 `Resources/` | `Resources.Load(species.model)`、`Portraits/{id}`、`_N`、`_Hero`（`SpeciesColonies.cs:814`、`SpeciesDetail.cs`、`SpeciesPortraits.cs`） | `Resources` 里的东西会打进基础包，DLC 的资源只能单独装（AssetBundle），所以要有一个统一的查找入口 |
| 存档不记录内容包 | `SaveData` 只有 `version`，存的是物种 id 列表 | 没装 DLC 的人打开有 DLC 物种的存档会出错或静默丢失 |
| 物种 id 会改 | 之前改过名字（Megalodon → Megalodon Clam，只改了显示名，没出事） | 发售后 id 就是存档格式的一部分，只能加不能改不能删 |

## 方案

### 1. 内容包（content pack）

每个包一个文件夹，基础游戏也是一个包（`base`）：

```
StreamingAssets/Packs/<pack>/
  pack.json            id、Steam DLC AppID、版本、依赖（总是含 base）
  species.json         新物种（完整记录）
  patches.json         对已有记录的增量：给某物种加 prey / hosts / tags；加进化 link；加地区
  evolution.json       新 links（from/to 至少一端是本包物种）
  localization/<lang>.json
  bundles/<platform>/<pack>   模型、法线、Hero、立绘的 AssetBundle
```

- 基础包仍放在 `Resources/` 里，不动；只有 DLC 用 `StreamingAssets` 和 AssetBundle。
- Steam 上每个 DLC 一个 **depot**，只装给买了的人。启动时检查 `SteamApps.BIsDlcInstalled(appId)` **且**文件夹存在，两者都满足才加载。

### 2. 数据加载：基础 + 补丁

`GameDataLoader.Initialize` 改为：读 base → 按固定顺序（pack.json 的 `order`）读每个已启用的包 → 合并 → 再建索引。

- 补丁只允许**加**：加 prey、加 link、加 tag、加地区。不允许改老物种的数值和删东西，这样 DLC 关掉时基础平衡不变。
- 补丁指向的 id 不存在（依赖的包没装）就跳过，并记一条警告。
- `species_regions`、`taxonomy`、`trait_rules`、`model_visibility`：生成脚本按包分别输出，加载时合并。

### 3. 资源查找统一入口

新建 `ContentAssets.Load<T>(path)`：先查已加载的 DLC bundle，再查 `Resources`。把物种相关的 `Resources.Load` 全部换成它（模型、`_N`、`_Hero`、立绘、TraitIcons）。基础游戏的行为不变。

- bundle 里的材质用基础包里的 `Materials/MapFeatures`（运行时替换，`SpeciesColonies` 本来就在换共享材质），避免着色器在 bundle 里重复。
- 先异步加载 bundle 再进主菜单（loading 屏已有）。

### 4. 把写死的 id 改成数据

- 单物种的游动方式、身体弯曲、毛量、鲜艳羽色：改成 `species.json` 的新字段 `mapSwim`（`Tail`/`Fins`）、`mapFlex`、`mapFur`、`mapVivid`，18 个物种已迁过去。
- 生物建筑：谁能造已经由 `bioworks.json` 的 `groups`/`tags` 决定，DLC 物种属于已有类群就能造。`Bioworks*.cs` 里的 id 是专属外观（程序化建模代码），留在代码里；DLC 物种想要专属外观，就随免费更新加代码。
- `TerritoryManager.Starters`、`EvolutionData.Landmarks` 是基础游戏固定的起始物种和地标，属于基础包，不动。
- `tools/dlc/validate.py` 检查：除了上面这几个允许的文件，C# 里不能出现物种 id。

### 5. 存档

- `SaveData` 加 `packs`：存档时启用的包 id 和版本。
- 读档时缺包：弹提示"此存档需要 DLC：××"，不让读（不静默替换物种，免得进化树错乱）。
- 存档版本号随这个改动 +1；老存档视为只用了 `base`。
- **冻结 id**：发售后物种、形态、行为、生物建筑的 id 只增不改。显示名随便改。

### 6. 不买 DLC 也要完整

- 规则：基础包内部的进化树必须**自己连通**。DLC 物种只能挂成分支（基础物种 → DLC 物种 → DLC 物种），基础物种之间的 link 不能经过 DLC 物种。
- 没买的玩家：DLC 物种完全不出现（不当野生动物，也不在图鉴里）。可选：图鉴里显示一个锁住的剪影加商店链接（Civ 的做法），等第一个 DLC 时再决定。
- AI 玩家只用当前启用的包里的物种。

### 7. 工具链

已有的新物种流程（`tools/newspecies/merge.py` → `rules.py` → `links.py` → `regions.py` → `make_prompts.py`）加一个 `--pack <id>` 参数：

- 不写 `Assets/Resources/Data`，而是写 `StreamingAssets/Packs/<id>/`，对老物种的修改自动变成 `patches.json`。
- 模型和立绘放 `Assets/Packs/<id>/`（不在 `Resources` 下），由编辑器脚本 `Tools/Build Pack Bundles` 按平台（Win / Mac）打 bundle。
- 新增 `tools/dlc/validate.py`，每次合并后跑：
  - 每种包组合（只 base、base+A、base+A+B……）的进化树都连通，没有悬空的 link 和 prey；
  - 每个物种有模型、立绘、9 种语言的名字和描述；
  - id 没和别的包重复，基础包的 id 一个都没少；
  - C# 里没有写死的物种 id。

### 8. Steam 方面

- 每个 DLC 在 Steamworks 建一个 DLC App（有自己的 AppID 和商店页）和 depot。
- 成就：每个 DLC 可以有自己的一组（"用 ×× 包的物种……"）。
- 免费更新里加的物种直接进 `base`，不走 DLC，免得玩家觉得被切内容。

## 什么时候做

| 时间 | 做什么 | 原因 |
|---|---|---|
| **发售前（现在）** | 冻结 id；存档加 `packs` 字段；`ContentAssets` 入口；数据加载拆成"base + 补丁"（此时只有 base）；把写死的 id 改成 tag 和数据 | 这些改动涉及存档格式和核心加载，发售后改风险大；而现在做只是重构，不影响玩法 |
| 发售后第 1 个月 | `--pack` 工具链、bundle 打包、`validate.py`、Steam DLC 检查 | 等第一个 DLC 真正开工再做，但流程要在内部先跑通一个 5 种的测试包 |
| 第一个 DLC | 选主题、加物种、试玩平衡 | 见下 |

## DLC 路线（2026-12-09 定的方向）

分三层：**免费更新**、**小 DLC（$4.99，约 200 种生物）**、**大 DLC（$14.99，新机制）**。基础游戏定价 $19.99。

### 1. 小 DLC：每包约 200 种

现有 1225 种按类别数（按 `trait_rules.json` 的类群标签；2026-12-09）：

| 小 DLC | 现有数量 | 加 200 后 | 分析 |
|---|---|---|---|
| 1）鸟 | 60（含早期鸟类） | 260 | 现有最薄的大类，加得最"显眼"。第四纪现生鸟种多、立绘好画、玩家熟悉。可以把"岛屿演化"（恐鸟、象鸟、渡渡鸟的近亲、岛屿侏儒/巨型化）放进来做卖点。注意：鸟的地图动画（`wingBeat`、`flightModel`、`AnimalFur.Feathered`）要逐个调，比走兽费工 |
| 2）兽 | 157（第四纪 51、新近纪 49、古近纪 46；中生代只有 11） | 357 | 卖点可以是"冰期巨兽"（猛犸、披毛犀已有，还可加洞熊、大角鹿近亲、短面袋鼠、雷兽……）。和"龙兽争霸"有重叠：中生代哺乳动物放龙兽包，兽包只做新生代 |
| 3）鱼 | 129（泥盆纪 36、志留纪 21；第四纪只有 10） | 329 | 古生代鱼已经较多，缺的是现代鱼和**深海**（鮟鱇、皇带鱼、宽咽鱼……）。可以配一个免费的深海层/发光机制更新。现代鱼外形相似，要靠体型、颜色、动画差异化 |
| 4）昆虫 | 103（刚补到 102 的第 4 批） | 303 | 类群（目）已基本补齐，再加 200 容易出现"同目同样子"。体型小，地图上看不清，建议配合放大（`mapScale`）和独特的生物建筑（蚁巢、蜂巢已有程序化外观可复用） |
| 5）龙兽争霸（三叠纪–白垩纪） | 182（恐龙 82、中生代哺乳 11） | ~380 | **最有商业号召力**，恐龙是最大卖点。但这也意味着基础游戏里恐龙不能太少，否则会被说"切内容卖 DLC"。建议基础游戏保持现有 82 种恐龙，DLC 加更多"二线"恐龙、翼龙、海生爬行动物和中生代哺乳动物 |
| 6）植物 | 763 种植物（目前是地图上的食物和风景，不在进化树里） | ~960 | 单独加 200 种植物，玩家能感到的变化只有地图更丰富、可发现的植物更多，作为 $4.99 的内容**偏弱**。建议放到大 DLC A（植物进化）之后，或者并入 A。技术上还要让 `plants.json` 也支持内容包叠加（`PlantCatalog` 目前还没改） |
| 7）冷门动物与古生物 | 无脊椎和原生生物 506 | 706 | 本作的特色（埃迪卡拉、寒武纪……），核心玩家最爱，但大众吸引力最弱。适合做成"收藏家包"，或者作为最后一个小 DLC |

**生产量估算**：最近每批约 20 种（模型、数值、进化关系、捕食关系、9 种语言），立绘另外一批。200 种约 10 批，加上立绘、平衡试玩，一个小 DLC 大约 3–4 周的集中工作。7 个小 DLC 合计 1400 种，比基础游戏还多，要分批发售。

**定价分析**：
- 7 × $4.99 = $34.93，超过基础游戏价格。Steam 上的模拟/策略游戏这很常见（P 社模式），但要防"DLC 比游戏贵"的差评：建议推出 **合集或季票**（例如前 3 个小 DLC 打包 $11.99），并且基础游戏本身内容要足（现在 1225 种已经够厚）。
- 每个包加 200 种约等于基础游戏的 16%，$4.99（基础价的 25%）是合理区间。
- Steam 分成 30%（超过 1000 万美元后降到 25%），各地区定价由 Steam 建议价自动换算，中国区和俄区价格会低很多，要计入预期。
- 平衡：DLC 物种不能明显强于同期同类，否则是"付费变强"。按同期同类的数值范围定，每个包组合都要用 `balance-sim` 跑一遍。

**顺序建议**：龙兽争霸（号召力最大）→ 鸟（现有最薄、补得最明显）→ 兽（冰期）→ 鱼（深海）→ 昆虫 → 冷门 → 植物（等大 DLC A）。第一个 DLC 最好在发售后 2–3 个月内出，趁热度。

### 2. 大 DLC（$14.99）或 Natural History II

大 DLC 带的是**新机制**，所以和小 DLC 不同：**代码必须进基础游戏**（DLC 不带代码），按是否拥有 DLC 来开放（`ContentPacks.IsEnabled("<id>")`）。没买的人也要能和买了的人一起玩，联网时以房主的包为准。

| 方向 | 和现有系统的关系 | 工作量 | 分析 |
|---|---|---|---|
| A. 植物、真菌进化树 | 已有 763 种植物和 `PlantCatalog`、食物关系；但植物没有玩家控制、没有形态和行为树 | 大 | 等于半个新游戏：植物不移动、不攻击，需要新的玩法（扩散、授粉、和动物的共生），新的形态和行为页签。适合做 NH II 的核心卖点，或最大的一个 DLC |
| B. 沙盒模式 | 已有固定气候（`climate_history`）、新游戏选项、起始物种选择（`StarterChoices`） | 小–中 | 最便宜的一个：关掉进化和复活，固定地图和气候，开局选 10–20 种。但它更像一个**游戏模式**，单独卖 $14.99 偏贵，可能被认为"把功能锁起来"。建议做成免费更新，或者和 C 合在一起 |
| C. 美景系统 | 已有地形地貌（`LandformMeshes`）、发现新地貌的卡片和奖励（`Discoveries`）、栖息地中心 | 中 | 有现成基础，视觉上好宣传（截图、预告片好看）。地质美景（喀斯特、火山、峡谷……）纳入栖息地中心给额外奖励，和 Civ 的自然奇观类似，玩家容易理解 |
| D. 元素资源 | 无（地图上目前只有地形、气候、植物） | 中–大 | 铁、镁等作为进化前提条件，有科学依据（血红蛋白要铁、叶绿素要镁），但要新加一层地图资源和 UI，还要重做一部分进化平衡。最像 Civ 的战略资源，策略深度最大 |
| E. 环境改造 | 已有野火烧过的土地（`BurntLand`）、生物建筑（`Bioworks`：河狸坝、礁） | 中 | 部分已有。移除植被、改变地貌要考虑地图重建、存档和 AI 会不会乱改地图 |

**建议**：B 做成免费更新；C + E 合成一个大 DLC（"大地"：美景和改造，都是改地图）；D 单独做一个（"元素"）；A 留给 Natural History II。这样大 DLC 是 2 个，和"2～3 个"的目标一致。

### 3. 免费更新

| 主题 | 现状 | 备注 |
|---|---|---|
| 1. bug 修复 | — | 常规 |
| 2. 平衡调整 | 有 `tools/balance-sim` | 每次 DLC 发售时也要调基础游戏 |
| 3. 性能优化 | 模型 1.2 GB 在 `Resources` 里 | 可以顺便把模型移出 `Resources`，加快启动 |
| 4. 免费势力、物种 | 25 个势力 | 免费物种直接进 base，不走包；每次大更新带几个，让不买 DLC 的玩家也有新东西 |
| 5. 联网 | **目前没有任何网络代码** | 工作量最大的一项。如果希望发售时就有，现在就要定：回合制策略用"房主权威 + 同步指令"较合适；所有随机数要可复现（世界生成已是确定性的）。存档和内容包机制要考虑多人：所有人的包取交集，或者房主有、客人没有时不许加入 |
| 6. 真实地图 | 世界生成是随机的（按种子） | 按各时期古地理（古大陆位置）做固定地图，很有特色，也是沙盒模式的好搭配 |
| 7. 成就 | `SteamManager.UnlockAchievement` 已有，但还没有任何地方调用 | 发售前应该做好，成就对 Steam 曝光有帮助；每个 DLC 带自己的一组成就 |

### 原来的四个主题放在哪

- 冰期巨兽 → 兽 DLC；深海 → 鱼 DLC（配深海机制的免费更新）；岛屿演化 → 鸟 DLC；羽毛恐龙与早期鸟类 → 龙兽争霸 DLC。

## 已做（2026-12-09）

| 项 | 代码 |
|---|---|
| 内容包：发现、Steam 所有权、按顺序叠加数据、从 bundle 读资源 | `Data/ContentPacks.cs`（`Texts`/`Layers`/`PackLayers`/`Load`） |
| 叠加加载：物种、补丁、地区、分类、进化 links、trait_rules、模型可见度、翻译；包不能覆盖基础记录（基础文件内仍是后者优先） | `GameDataLoader`、`EvolutionData`、`Taxonomy`、`SpeciesColonies.Visibility`、`Loc` |
| 补丁格式：`Data/patches.json` 的 `species: [{id, addPrey, addHosts, addHabitats, addTags, addRegions}]` | `DataModels.SpeciesPatch` |
| 物种资源统一入口：模型、`_N`、`_Hero`、`_LOD`、立绘 | `ContentPacks.Load`（`SpeciesColonies`、`SpeciesDetail`、`SpeciesPortraits`、`BioworkMeshes`） |
| 存档记录包（版本 2）；缺包的存档在列表里显示"需要 DLC：××"，不给读 | `SaveSystem`、`GameMenus` |
| 写死的 id 改成数据 | `mapSwim`/`mapFlex`/`mapFur`/`mapVivid` |
| 冻结 id 快照、校验工具 | `tools/dlc/frozen_ids.json`、`tools/dlc/validate.py` |
| 加了引擎模块 `com.unity.modules.assetbundle` | `Packages/manifest.json` |

- `validate.py` 现在对基础游戏：0 错误；警告：89 个物种的法、德、西、意、葡、俄语描述缺（描述改过但这 6 种语言没跟上）。
- 改名规则：发售前如果确实要删或改某个 id，改完运行 `python3 tools/dlc/validate.py --freeze` 更新快照；发售那天最后冻结一次，之后不再改。
- 还没在 Unity 里实际跑过一个测试包（需要先有 bundle 打包工具），只用 Roslyn 编译过，校验工具用临时测试包验过。

## 风险

- 安装包大小：模型已有 1.2 GB 在 `Resources` 里，每个 DLC 约 +100–200 MB。可以考虑趁这次也把基础物种的模型移出 `Resources`（Resources 会在启动时建立全部索引），但不是必须。
- 平衡：DLC 物种如果明显更强，会被说"付费变强"。DLC 物种数值按同期同类的范围来定，`balance-sim` 每个包组合都跑一遍。
- 并行开发：多个会话同时改 `species.json` 的问题，到了包结构下会少很多（每个包自己的文件）。
