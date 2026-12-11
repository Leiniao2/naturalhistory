# 平衡模拟器（离线网页）

直接双击 `index.html` 用浏览器打开即可，不需要联网，也不需要服务器。头像读取的是 `Assets/Resources/Portraits/*.jpg`，所以这个文件夹要留在仓库里原来的位置。

- `export_data.py`：把 species / abilities / evolution / trait_rules 和中文翻译导出成 `data.js`。**改了游戏数据之后要重新运行**：`python3 tools/balance-sim/export_data.py`
- `engine.js`：移植的战斗规则，和 `CombatStats.cs`、`Combat.cs`、`ColonyGroup.Stats.cs`、`FoodWeb.cs`、`TerrainStress.cs`、`Niches.cs` 对应。C# 那边改了公式，这里也要同步改。
- `ui.js` / `index.html`：界面。
- `scripts/snapshots.js`：每个时代取早/中/晚三个时间点，当时活着的动物两两单挑，对照真实生物学（体型、猎物清单、祖先后代）标出不平衡，输出 `snapshots.md` / `snapshots.json`；`--try` 试改数值，`--base` 和上一次对比。流程见 `.claude/skills/stat-balance/SKILL.md`。
- `apply_stats.py`：把试好的 attack/defense/hp/moves 写回 species.json，只改这几行，不动文件格式。

## 四个页面

1. **战棋沙盒**：5–12 格的六边形地图，地块用颜色表示。可以刷地形、放置红蓝两方的动物，手动对战或交给 AI 对战。点击地块或动物会显示它的数据；悬停在敌方单位上会显示攻击预测。“批量模拟”会把同一套阵容打 N 局（可选随机布阵，先手轮换）。
2. **时代对阵矩阵**：同一时代的物种两两单挑，给出强度排行、胜率热力图，并标出“过强”（胜率超过 80%）和“过弱”的物种。点击热力图的格子可以看完整的战斗过程。
3. **组合锦标赛**：随机组队，在随机地图上循环对战，统计每个物种的“出场胜率”，用来找出放进任何组合都占优的物种。
4. **参数与数值**：调整全局常量，或覆盖单个物种的 attack/defense/hp/moves（species.json 里的原始值），可以导出成 JSON 贴回 species.json。

## 没有模拟的部分

功能树和行为树的道具加成（野生动物本来也没有）、生物界能力、难度系数、EP、繁殖、战争迷雾、天空层（升空和下潜）、纪元地貌（苔原地等按现代地形处理）。默认所有能力都已生效，可以在参数页勾选“锁定需解锁能力”。
