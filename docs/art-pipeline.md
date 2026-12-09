# 美术与 3D 模型流程

> 最近更新：2026-12-03，已对照仓库代码核实（`origin/main` @ `25addc8`）。
> 2026-11-11 写的初版是以 Meshy 为主的规划，实际开发没有采用，那些结论压缩到第 6 节作为历史记录。

---

## 1. 现状一览

| 素材 | 数量 | 怎么做的 | 关键文件 |
|---|---|---|---|
| 物种 3D 模型 | 约 1,065 个 FBX，对应 1,051 个物种（1,021 动物 + 30 原生生物），覆盖埃迪卡拉纪到第四纪共 13 个时期 | **Blender Python 脚本程序化生成**，用 AI 编程助手写脚本，后台批量构建 | `tools/blender/`（1,143 个脚本），`Assets/Resources/Models/Species/` |
| 物种动画 | 全部物种 | **顶点着色器**加 C# 驱动，不绑骨 | `Assets/Shaders/MapFeature.shader`，`Assets/Scripts/World/SpeciesColonies.cs`，`ColonyGroup*.cs` |
| 物种肖像（演化树和 UI 用的静态画） | 1,051 张，全覆盖 | Google Flow（Nano Banana）生成 | `tools/portraits/`，`Assets/Resources/Portraits/` |
| 性状卡片插图 | 功能树和行为树的条目 | Google Flow 生成，和肖像同一风格 | `tools/trait_icons/` |
| 主菜单插画 | — | Google Flow 生成 | `Assets/Resources/UI/MainMenu/` |
| 阵营徽章 | 25 个阵营（2026-12-08 加入巨神海、瑞亚克、乌拉尔、莫桑比克洋、蒙古-鄂霍茨克洋） | Google Flow 生成，白底抠成透明 | `tools/emblems/`，`Assets/Resources/Emblems/` |
| 地形贴图、海床覆盖层 | 每种地形一张，另有多种海床覆盖 | Google Flow 生成（早期的程序化版本已经不用） | `Assets/Textures/Terrain/`，`Assets/Resources/TerrainSurfaces/`，`tools/terrain/` |
| UI 图标、边框 | — | Python 脚本处理 | `tools/ui/` |
| 植物 | 数百种 | 程序化生成 | `tools/flora/plants.py` |
| Meshy | 只试过 1 个模型（绿头鸭），模型文件不在仓库里 | 没有进入正式流程 | `scripts/download_meshy_model.py`；残留的 `Assets/Prefabs/Species/Mallard.meta` 可以删掉 |

---

## 2. 物种 3D 模型：程序化 Blender 脚本

### 2.1 流程

```
为物种写 tools/blender/<id>.py（复用共享模块的身体部件）
  → blender --background --python tools/blender/<id>.py -- --render <预览图.png>
  → 导出 Assets/Resources/Models/Species/<Model>.fbx
  → 看预览图确认像不像这个动物（体型、轮廓、配色）
  → 复制一份相似模型的 .fbx.meta，换一个新的 guid
  → 在 species.json 里填 model 和 mapStyle 等字段
```

- **共享模块**：`tools/blender/nh_model.py` 提供 `MeshBuilder`（逐顶点上色、把多个部件融合成一个无缝曲面）、`ellipsoid`、`tube`、`flat_panel`、眼睛、可张合的下颌（`cut_mouth` / `mark_jaw`）、导出和预览渲染。
- **按时期和体型的模块**：`nh_<时期>_<体型>.py`，例如 `nh_dev_trilobite.py`、`nh_cre_dino.py`、`nh_b2_cambrian_kit.py`，同一类动物共用。
- **批量加新物种**：给多个并行的 AI 会话的说明见 `tools/newspecies/BRIEF.md`，其中包括选物种的原则、战斗数值、数据字段、模型规范和 9 种语言的本地化。
- 本机需要安装 Blender，目前用的是 5.2，装在 `/Applications/Blender.app`。

### 2.2 模型规范（摘自 `nh_model.py`）

- Z 轴朝上，动物面朝 -Y。
- 枢轴：地面和水面上的动物放在接触面的最低点；微生物、会飞的、会游的放在身体中心。
- 绝对尺寸无所谓，`SpeciesColonies` 会按网格包围盒重新缩放，最长边保持在 1–2 个单位即可。
- **面数**：`nh_model.py` 注释里的目标是小动物 1k–5k、大型动物 15k–25k，但实际做得更高。2026-12-03 对 1,065 个 FBX 的实测：

  | 三角面 | 模型数 |
  |---|---|
  | 3k 以下 | 108 |
  | 3k–5k | 213 |
  | 5k–15k | 559 |
  | 15k 以上 | 185 |

  中位数约 7.7k，最少 324，最多约 33k。有机体的主体用 `fuse()` 做体素重建再减面，脚本里常见的 `max_tris` 是 5k–13k。
- **不用贴图**：颜色全部存在顶点色（`Col` 层）里，所有物种共用一个 `NaturalHistory/MapFeature` 材质。主体是平滑着色，眼睛、牙齿、甲片等局部用硬边。

### 2.3 精度提升：LOD、法线贴图、特写模型（2026-12-03 起，试点中）

`tools/blender/nh_quality.py` 在导出地图模型时顺带生成以下文件。钩子在 `nh_model.export_fbx()` 里，所以所有物种脚本都能用：

| 文件 | 内容 | 游戏里怎么用 |
|---|---|---|
| `<Model>.fbx` | 地图模型，面数不变；新增第 2 套 UV（`Detail`） | 和以前一样 |
| `<Model>_N.png` | 切线空间法线贴图：把地图模型细分 2 次，叠加程序化表面细节（`skin` 皮肤褶皱、`scales` 鳞片、`shell` 生长纹），再烘焙回地图模型 | `MapFeature.shader` 的 `_DetailNormal`，由 `SpeciesDetail.ApplyNormalMap` 设置 |
| `<Model>_LOD1.fbx` / `_LOD2.fbx` | 减面到约 35% 和 12%（按 X 轴对称减面） | `ColonyGroup.Lod`：按动物在屏幕上的大小切换网格（低于屏高 8% 用 LOD1，低于 3% 用 LOD2） |
| `<Model>_Hero.fbx` | 细分 1 次，面数是地图模型的 2.5 倍，限制在 20k–60k | `SpeciesPortraits` 渲染特写时优先使用 |

- **用法**：`blender --background --python tools/blender/<id>.py -- --quality`，加 `--compare out.png` 可以输出对比图，加 `--out <dir>` 可以先写到别处试。
- **每个模型的设置**在 `tools/blender/quality.json`：细节风格、贴图尺寸、要不要做特写模型（只给明星物种做）。
- **没有这些文件的物种保持原样**。原生生物、头足类，以及有单独飞行模型的物种不使用这些文件，因为它们的网格会在运行时被改写或替换。
- **LOD 用的是换网格，不是 Unity 的 LODGroup**：每只动物只有一个渲染器，驱动腿、翅膀、下颌、毛发的材质参数照常生效；LODGroup 要给每只动物配 3 个渲染器，所有设置参数的地方都得改。
- **UV 通道**：通道 0 仍然存下颌铰点（没有下颌的模型放全 0 占位），细节 UV 固定在通道 1。
- **覆盖范围（2026-12-03）**：所有体长超过 10 cm 的动物，共 675 种（不含原生生物、头足类和有单独飞行模型的物种）。
  - 细节风格按类群自动分配：`scales` 给恐龙、爬行类、硬骨鱼；`shell` 给节肢动物、贝类、珊瑚、棘皮动物和披甲动物；其余用 `skin`（哺乳类、鸟类、两栖类、鲨鱼、鲸类等）。
  - 3 m 及以上的 192 种另外生成特写模型，用 1024px 法线贴图；其余用 512px。
  - `python3 tools/blender/assign_quality.py` 按 `species.json` 生成 `quality.json` 的设置和目标清单 `quality_targets.json`；手工调过的条目会保留。新增物种后重跑即可。
  - `python3 tools/blender/batch_quality.py --jobs 6` 并行跑所有目标脚本，日志写到 `Build/quality-logs/`。单只 6–20 秒，全量约 20–30 分钟。
  - 抽查确认重新构建不改变模型形状：三角面数和已提交的版本完全一致。
- **在游戏外查看**：`blender --background --python tools/blender/export_preview.py -- <Model> [--hero]` 导出 `.usdz` 和 `.glb` 到 `Build/previews/`（不进 git）。`.usdz` 在 Finder 里选中按空格就能旋转查看。
- **Unity 验证（2026-12-03，6000.5.10f1 批处理模式）**：C# 编译 0 错误；法线贴图按法线贴图导入；所有 LOD 和特写模型都带两套 UV 和切线，包围盒和地图模型一致；用真实着色器渲染，开法线贴图后能看到鳞片。帧率和 LOD 切换的实际观感还要在编辑器里实际玩一局确认。
- **渲染管线（2026-12-03 起为 URP 17.5）**：之前用的是 Built-in，已整体迁移到 URP，所有着色器只保留 URP 一套写法。
  - 管线资源在 `Assets/Settings/URP/`，由 `Assets/Editor/UrpSetup.cs` 生成；调参数改这个脚本再运行（菜单 Natural History → Set Up URP），不要直接在 Inspector 里改。
  - 受光照的着色器共用 `Assets/Shaders/NHLighting.hlsl`：Lambert 光照（主光源加阴影、点光源、环境光），和 Built-in 时的观感一致。
  - SSAO 由各着色器自己采样（不用 After Opaque 模式）。地面着色器在格子边缘把它淡掉，否则格子之间的缝会变成黑色描边。
  - 后处理：对比度 +8、饱和度 -6、轻微暗角；不开色调映射，因为项目是 Gamma 色彩空间，开了只会让画面发灰。
  - 战争迷雾由渲染功能 `FogOfWarFeature` 绘制，只作用于挂着并启用了 `FogOfWarEffect` 的相机。
- **地表（`HexTerrain.shader`，2026-12-03）**：
  - 所有格子都和相邻格子在边缘混合（陆地和陆地、水和水），以前只有荒漠和地下视图才混合。混合宽度由 `HexGrid.TileBlendWidth` 控制。
  - 按高度混合：用每张贴图相对自身平均亮度的明暗当作高度，交界跟着贴图纹理走。参数 `_BlendHeight`（0.7）、`_BlendSoft`（0.15）。数值调高，交界更碎；但像碎石这种"底子浅、石头深"的贴图，浅色底子会渗到邻居里形成白点。
  - 邻居贴图按邻居自己的平铺尺度和重新着色绘制（`_EdgeScale`、`_EdgeRecolor`，由 `HexGrid.UpdateEdgeBlendsSteps` 设置）。
  - 浮雕：把贴图明暗当作高度算出法线（`_Relief`，0.025 个世界单位），让贴图上的凹凸随太阳方向变化。
- **画面对比截图**：`Assets/Editor/LookDevShots.cs`（菜单 Natural History → Look-dev Shots，或批处理），固定种子和镜头，拍 4 个时期 × 山脉、森林、开阔地、海岸、荒漠，输出到 `Build/lookdev/`；加 `-lookdevBefore <目录>` 生成前后对比图。
- **仓库体积**：512px 的法线贴图每张约 0.4 MB，加上 LOD 和新增的 UV，全量大约增加 0.6–0.7 GB。全量生成前建议先启用 Git LFS。

### 2.4 美术方向（2026-12-03 定）

**认可现状**：模型采用程序化的顶点色、平滑着色风格，面数按 2.2 的实测水平；精度提升走 2.3 的流程。约 70% 的模型已经在 5k 三角面以上，基本达到原来"中等多边形"的要求。
这取代了 2026-11-11 定的"中等多边形是下限，不做低多边形"（当时计划地图单位每只 5k–15k 面，配正经贴图）。

---

## 3. 动画：顶点着色器，不绑骨

所有物种都是**一个静态网格**，动作全部由 `MapFeature.shader` 在顶点上完成，`ColonyGroup` 按每个渲染器设置参数：

| 着色器参数 | 作用 | 用在 |
|---|---|---|
| `_Stride` | 髋部以下的顶点前后摆动，当作腿；支持对角步态、四拍步态、跳跃、奔跑 | 地面行走的动物（`mapGait`：Walk、Hop、Slither、Run） |
| `_Undulate` / `_Coil` / `_UndulatePlane` | 让笔直的身体变成行进的波浪，或者盘起来；鱼类的波幅集中在尾部（`_UndulateBody.w` > 1），鲸和海牛的尾鳍上下摆（`_UndulatePlane` = 1） | 蛇、鳗鱼、蠕虫；靠尾巴游泳的鱼、鲨、鱼龙、沧龙、鲸（`SpeciesColonies.TailSwimmerGroups` / `FlukeSwimmerGroups`） |
| `_Flap` / `_FlapZone` | 身体两侧超过某个宽度（`wingRoot`）的部分上下拍动；`finZone` 可以只让身体前后某一段拍动（避开眼柄、步足） | 翅膀；鳐、企鹅、海龟、蛇颈龙、奇虾类、广翅鲎的鳍/鳍肢/桨足（`species.json`：`wingBeat`、`wingRoot`、`wingFlap`、`finZone`） |
| `_Lash` | 鞭毛、纤毛摆动 | 原生生物 |
| `_Jaw` | 张开预先标记好的下颌 | 攻击时咬合 |
| `_Sway` | 越往上摆得越多 | 海床植物 |
| `_Fur` | 程序化毛发和羽毛 | 哺乳动物、鸟类（`World/AnimalFur`） |

整体动作（沿路径移动、转身、攻击、防御、受击）由 C# 直接移动整个模型完成。大型动物（地图上 ≥ 0.9 格）休息时多半原地站着，不会不停地换位置走动（`ColonyGroup.BigRestSpan`）。每种动物的攻击和防御动作在 `species.json` 里用 `mapAttack` 和 `mapDefense` 配置。

---

## 4. 2D 图像：Google Flow

- **肖像**的风格在 2026-11-17 确定：参考 Humankind 的文化插画，是英雄感的厚涂概念画，色彩饱和、日光明亮，不要棕褐色调。
  - 流程：`make_prompts.py` 生成 `prompts.json`，`batch.py next` 每次生成 8 个物种的指令交给 Flow，`fetch.js` 和 `collect.sh` 下载到 `raw/`，`palette.py` 和 `recolor.py` 统一背景色，最后导入 Unity。
  - 背景色按谱系区分：三个初始原生生物的后代分别用红、绿、蓝，海水和淡水物种用不同的水色。
- **性状卡片**用同一套流程（`tools/trait_icons/`），画面是带这个性状的典型动物。
- **徽章**：提示词在 `tools/emblems/prompts.md`。Flow 不能输出透明背景，所以统一画在纯白底上，再用 `key_white.py` 抠掉白底，输出 1024 px。
- **地形贴图**：Flow 生成，由 `Assets/Editor/TerrainSetup.cs` 导入。

---

## 5. 合规：AI 内容披露

Steam 要求披露 AI 生成内容。按目前的做法，至少需要披露：

1. **2D 图像**：肖像、性状卡片、徽章、主菜单插画、地形和海床贴图都是 Google Flow 生成的，属于"预先生成的 AI 内容"，必须披露。
2. **3D 模型**：模型脚本是 AI 编程助手写的，再由 Blender 生成模型。保险起见也一并说明。

[`ai-assets.md`](ai-assets.md) 已经按类别补上了这些素材的来源。

---

## 6. 历史：2026-11-11 的调研结论（没有采用）

当时的规划以 Meshy 生成为主，简要记录如下，以后要提升模型质量时可以参考：

- **Meshy 方案**：先开 Pro（$20/月，1,000 积分）试流程，量产时按月订 Premium（$40/月，3,000 积分）。每只动物约 100–150 积分。积分每月清零，所以不要年付；Free 版生成的素材要署名，不能用于正式素材。
- **Blender 完整流程**：手工重拓扑、展 UV 和烘焙、修贴图、绑骨，熟手每只 3–8 小时；配合 AI（Blender MCP 加批处理脚本）每只约 1–2 小时。可用工具：Quad Remesher Pro $109.90（Indie 版不能商用），Auto-Rig Pro 约 $50。
- **当时的结论**：第一版不用 Blender，靠 Meshy 加顶点着色器动画。

实际做法吸收了"顶点着色器动画、不绑骨"这一点。但模型改成了**由 AI 写 Blender 脚本、程序化生成**：不需要手动操作 Blender，没有积分成本，可以批量扩展到 1,000 多个物种，代价是没有贴图，细节只能靠几何形状和顶点色。这个风格已在 2026-12-03 认可（见 2.4）。

### 参考链接

- [Meshy Pricing](https://www.meshy.ai/pricing)
- [Meshy Docs – Pricing and credits](https://docs.meshy.ai/en/webapp/pricing)
- [Quad Remesher – License types and pricing](https://exoside.com/quadremesher/quadremesher-buy/)
- [Auto-Rig Pro – Blender Market](https://blendermarket.com/products/auto-rig-pro)
- [ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp)

## 海面（`Water.shader`，2026-12-03）

- **适用范围**：海（SaltWater）和湖（FreshWater）两种材质都用这个着色器，由 `UrpSetup.ConfigureWater` 设置。调参请改着色器里的默认值，`UrpSetup` 会把材质上保存的数值重置成这些默认值。
- **颜色**：每个格子的深浅色（`HexGrid.TileTint` 传进 `_BaseTint`）和六个邻格的颜色按距离平滑混合，所以整片海是连续的浅滩、大陆架和深海，而不是一块块拼起来的。
- **波浪**：同一张波浪贴图叠两层，大小、角度和漂移方向都不同，因此看不出重复，海面也在缓慢移动。贴图明暗被当作法线，用来做光照和太阳反光。
- **海底和泡沫**：浅水里能隐约看到海底（`_Seabed`：海用海床贴图，湖用湖床贴图）。靠陆地的边上有一圈会动的泡沫，由 `_EdgeTint.a = -1` 标出哪些边是陆地。
- **格子形状**：海的格子是满尺寸、没有倒角的平面，连成一整片，格子之间只画一条很淡的线（`_GridLine`）。湖仍是带倒角的小板块。

## 动物模型（`MapFeature.shader`，2026-12-03）

- **缺失的顶点通道**：`MapFeature` 会读取 uv2（岩石条纹）和 uv3（风吹弯曲）。物种模型只有 uv0 和 uv1（细节法线贴图的 UV）。在 Metal 上，缺失的通道不是零，而是读到了 uv1 的内容，于是带细节法线的物种（约 680 个）身上出现成块的黑斑，并被当成植物受风弯曲。`SpeciesColonies.CreatureFlags` 通过 `_Creature.y/z` 告诉着色器网格缺哪个通道，`NHMissingChannels` 会忽略缺失的通道。以后新增读取顶点通道的效果，也要考虑这个问题。
- **腿部摆动**（`MapFeatureFlap.cginc` 中的 `ApplyStride`）：左右腿的摆动在身体中线附近平滑过渡，过渡范围是腿长的 ±8%；前后两对腿之间也一样平滑过渡。这样臀部和肚皮不会被撕开。
- **羽毛**（`FeatherShade`）：羽毛排从中线向后呈人字形，并加了噪声扰动，不再是一圈圈竖直的环。每片羽毛只有柔和的明暗起伏，不画深色边线，否则看起来像缝合线。地面行走的鸟，羽毛在胫部以上结束；顶点 alpha 为 0.3 的裸露部位（喙、腿，由 `nh_pal_bird.mark_bare` 标记）也不画羽毛。带羽毛的鸟不使用烘焙的细节法线（`SpeciesDetail.Strength`），因为烘的是皮肤褶皱。
- **古近纪鸟类模型**（`tools/blender/nh_pal_bird.py`）：喙是一整段楔形角质，上缘弯向尖端，没有噪声，额外平滑过；脖子根部用一个椭球过渡到胸部；头颈颜色沿脖子渐变到身体颜色。目前重新生成了冠恐鸟和石鸟，其他用这个脚本的鸟要等下次重新生成才会更新。
- **光照**：动物身上自己投下的阴影只保留约 55% 的强度，避免出现锯齿状的黑斑。羽毛也使用柔和的包裹光照。
- **检查工具**：`Assets/Editor/SpeciesPoseShots.cs`，用游戏场景的光照和走路参数，渲染动物在步伐四个时刻的样子。

## 草本花卉（`HerbShapes.cs`，2026-12-04）

`plants.json` 里 form 为 `Flower` 的草本，过去全部用同一个雏菊花头绘制（`AddFlowers`），所以后期时代满地都是向日葵、雏菊一类。现在每种草本通过 `shape` 选择自己的造型，由 `HerbShapes.cs` 程序化生成，共 34 种：
- 穗状：羽扇豆、鼠尾草、千屈菜（Spike），毛蕊花（Mullein），火炬花（Torch），狮耳花（Tiers）
- 钟形、杯形：毛地黄（Bells），龙胆（Trumpet），郁金香（Tulip），罂粟（Poppy），毛茛（Buttercup），百合（Lily）
- 花序：当归的伞形花序（Umbel），蓍草的平顶花序（Corymb），三叶草（Clover），野葱（Allium），一枝黄花（Plume），蓟（Thistle），酸模（Dock）
- 垫状、团簇：蝇子草、虎耳草（Cushion），仙女木（Mat），羊胡子草（Cotton）
- 热带：蝎尾蕉（Heliconia），鹤望兰（Strelitzia），姜（Ginger），天南星（Arum），兰花（Orchid），凤梨（Bromeliad），大王花（Rafflesia），帝王花（Protea）
- 食虫植物：瓶子草（Pitcher），猪笼草（Nepenthes）
- 其他：白垩纪早期的无瓣小花（Sprig），荨麻（Nettle），混合野花（Meadow），向日葵（Sunflower）

没有 shape 的仍画雏菊。`tools/flora/plants.py` 会检查每个 Flower 都有 shape。花的颜色取 `blossom`，没有就取 `tint`。花瓣是双面三角形，因为地图材质会剔除背面。

同时新增 18 种草本（三叶草、蓍草、毛茛、蓟、野葱、百合、鼠尾草、毛蕊花、一枝黄花、酸模、荨麻、北极罂粟、火炬花、狮耳花、早期豆科等），其中古近纪 3 种，其余为新近纪起。9 种语言的名称和说明都已补上。
