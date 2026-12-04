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
| 阵营徽章 | 20 个阵营，外加 5 个计划中的海洋阵营 | Google Flow 生成，白底抠成透明 | `tools/emblems/`，`Assets/Resources/Emblems/` |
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
- **面数**：小动物约 1k–5k 三角面（地图上同时显示很多只）；大型动物（显示得更大、成群数量更少）约 15k–25k。
- **不用贴图**：颜色全部存在顶点色（`Col` 层）里，所有物种共用一个 `NaturalHistory/MapFeature` 材质，平面着色。

### 2.3 和 11 月定的方向不一致，待决定

2026-11-11 定的是"中等多边形是下限，不做低多边形"（地图单位每只 5k–15k 面，配正经贴图）。
实际的模型是**程序化的顶点色、平面着色风格**，小动物 1k–5k 面，`BRIEF.md` 里也写的是 "procedural low-poly"。

需要明确选一个：
- **认可现状**：把美术方向改成"程序化、顶点色、平面着色"，面数按 2.2 的规范。
- **保持中等多边形的目标**：确定一个提升计划，比如提高小动物的面数下限、加贴图或更细的着色，并评估对 1,000 多个模型和地图性能的影响。

---

## 3. 动画：顶点着色器，不绑骨

所有物种都是**一个静态网格**，动作全部由 `MapFeature.shader` 在顶点上完成，`ColonyGroup` 按每个渲染器设置参数：

| 着色器参数 | 作用 | 用在 |
|---|---|---|
| `_Stride` | 髋部以下的顶点前后摆动，当作腿；支持对角步态、四拍步态、跳跃、奔跑 | 地面行走的动物（`mapGait`：Walk、Hop、Slither、Run） |
| `_Undulate` / `_Coil` | 让笔直的身体变成行进的波浪，或者盘起来 | 蛇、鳗鱼、蠕虫 |
| `_Flap` | 身体两侧超过某个宽度的部分上下拍动 | 翅膀、鳍 |
| `_Lash` | 鞭毛、纤毛摆动 | 原生生物 |
| `_Jaw` | 张开预先标记好的下颌 | 攻击时咬合 |
| `_Sway` | 越往上摆得越多 | 海床植物 |
| `_Fur` | 程序化毛发和羽毛 | 哺乳动物、鸟类（`World/AnimalFur`） |

整体动作（沿路径移动、转身、攻击、防御、受击）由 C# 直接移动整个模型完成。每种动物的攻击和防御动作在 `species.json` 里用 `mapAttack` 和 `mapDefense` 配置。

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

1. **2D 图像**：肖像、性状卡片、徽章、地形和海床贴图都是 Google Flow 生成的，属于"预先生成的 AI 内容"，必须披露。
2. **3D 模型**：模型脚本是 AI 编程助手写的，再由 Blender 生成模型。保险起见也一并说明。
3. **主菜单插画**：来源待确认（`Assets/Resources/UI/MainMenu/`）。

[`ai-assets.md`](ai-assets.md) 已经按类别补上了这些素材的来源。

---

## 6. 历史：2026-11-11 的调研结论（没有采用）

当时的规划以 Meshy 生成为主，简要记录如下，以后要提升模型质量时可以参考：

- **Meshy 方案**：先开 Pro（$20/月，1,000 积分）试流程，量产时按月订 Premium（$40/月，3,000 积分）。每只动物约 100–150 积分。积分每月清零，所以不要年付；Free 版生成的素材要署名，不能用于正式素材。
- **Blender 完整流程**：手工重拓扑、展 UV 和烘焙、修贴图、绑骨，熟手每只 3–8 小时；配合 AI（Blender MCP 加批处理脚本）每只约 1–2 小时。可用工具：Quad Remesher Pro $109.90（Indie 版不能商用），Auto-Rig Pro 约 $50。
- **当时的结论**：第一版不用 Blender，靠 Meshy 加顶点着色器动画。

实际做法吸收了"顶点着色器动画、不绑骨"这一点。但模型改成了**由 AI 写 Blender 脚本、程序化生成**：不需要手动操作 Blender，没有积分成本，可以批量扩展到 1,000 多个物种，代价是风格限于顶点色、平面着色（见 2.3）。

### 参考链接

- [Meshy Pricing](https://www.meshy.ai/pricing)
- [Meshy Docs – Pricing and credits](https://docs.meshy.ai/en/webapp/pricing)
- [Quad Remesher – License types and pricing](https://exoside.com/quadremesher/quadremesher-buy/)
- [Auto-Rig Pro – Blender Market](https://blendermarket.com/products/auto-rig-pro)
- [ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp)
