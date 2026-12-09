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

## DLC 主题建议

按"一个主题 + 一个新机制（免费更新进基础游戏）"来做，物种数量 80–120：

- **冰期巨兽**：猛犸、披毛犀、大地懒、雕齿兽……配冰期气候和迁徙机制。
- **深海**：鮟鱇、大王乌贼、热泉生物群……配深海层和发光。
- **岛屿演化**：岛屿侏儒化 / 巨型化（侏儒象、恐鸟、象鸟、科莫多巨蜥）。
- **羽毛恐龙与早期鸟类**：基础游戏里已有的类群做深。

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
