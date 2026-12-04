# AI 生成素材记录

Steam 上架时的 AI 内容披露要用到这份记录。新增一类 AI 生成的素材时，在下表加一行；同一类的批量素材写一行即可，具体提示词保存在对应的工具目录里。

> 2026-12-03 按仓库现状补全。主菜单插画的来源还没确认。

| 素材 | 位置 | 工具 / 模型 | 输入 | 后期处理 | 披露类别 |
|---|---|---|---|---|---|
| 物种肖像（1,051 张） | `Assets/Resources/Portraits/` | Google Flow（Nano Banana） | `tools/portraits/prompts.json` | `recolor.py` 统一背景色 | 预先生成 |
| 性状卡片插图 | `Assets/Resources/TraitIcons/` | Google Flow | `tools/trait_icons/prompts.json` | — | 预先生成 |
| 阵营徽章（20 + 5 个） | `Assets/Resources/Emblems/` | Google Flow | `tools/emblems/prompts.md` | `key_white.py` 抠白底，1024 px | 预先生成 |
| 地形贴图 | `Assets/Textures/Terrain/` | Google Flow | — | `Assets/Editor/TerrainSetup.cs` 导入 | 预先生成 |
| 海床覆盖贴图 | `Assets/Resources/TerrainSurfaces/` | Google Flow（以 Under* 基础贴图为输入） | — | `tools/terrain/seabed_covers.py` | 预先生成 |
| 物种 3D 模型（约 1,065 个） | `Assets/Resources/Models/Species/` | AI 编程助手编写的 Blender Python 脚本，程序化生成 | `tools/blender/*.py` | 无，脚本直接导出 FBX | 预先生成（AI 辅助制作） |
| 主菜单插画 | `Assets/Resources/UI/MainMenu/` | **待确认** | — | `Assets/Editor/MainMenuArtImport.cs` 导入 | 待确认 |
