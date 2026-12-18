# AI 生成素材记录

Steam 上架时的 AI 内容披露要用到这份记录。新增一类 AI 生成的素材时，在下表加一行；同一类的批量素材写一行即可，具体提示词保存在对应的工具目录里。

> 2026-12-03 按仓库现状补全。

| 素材 | 位置 | 工具 / 模型 | 输入 | 后期处理 | 披露类别 |
|---|---|---|---|---|---|
| 物种肖像（1,051 张） | `Assets/Resources/Portraits/` | Google Flow（Nano Banana） | `tools/portraits/prompts.json` | `recolor.py` 统一背景色 | 预先生成 |
| 性状卡片插图 | `Assets/Resources/TraitIcons/` | Google Flow（Nano Banana 3） | `tools/trait_icons/prompts.json` | 2026-12-08 起改版：形态只给器官上色、身体只留粗轮廓；行为用纯色剪影。原图存放在 `raw2/`（旧版在 `raw/`） | 预先生成 |
| 阵营徽章（25 个） | `Assets/Resources/Emblems/` | Google Flow | `tools/emblems/prompts.md` | `key_white.py` 抠白底，1024 px | 预先生成 |
| 地形贴图 | `Assets/Textures/Terrain/` | Google Flow | — | `Assets/Editor/TerrainSetup.cs` 导入 | 预先生成 |
| 海床覆盖贴图 | `Assets/Resources/TerrainSurfaces/` | Google Flow（以 Under* 基础贴图为输入） | — | `tools/terrain/seabed_covers.py` | 预先生成 |
| 生物奇观画（33 张，达成奇观时全屏显示） | `Assets/Resources/UI/Wonders/` | Google Flow（Nano Banana 3，16:9） | `tools/wonders/prompts.py` | `prompts.py import` 裁成 16:9、1920×1080 JPEG；原图在 `tools/wonders/raw/` | 预先生成 |
| 物种 3D 模型（约 1,065 个） | `Assets/Resources/Models/Species/` | AI 编程助手编写的 Blender Python 脚本，程序化生成 | `tools/blender/*.py` | 无，脚本直接导出 FBX | 预先生成（AI 辅助制作） |
| 时代背景音乐（目前 27 首：埃迪卡拉纪–侏罗纪，每纪 3 首） | `Assets/Resources/Music/`（OGG；WAV 原件在本地 `audio-src/suno/`，不入库） | Suno v6（Pro 会员，可商用） | `docs/music-suno.md`（提示词 + Suno 歌曲 ID：`audio-src/suno/manifest.tsv`） | — | 预先生成 |
| 片头动画视频（约 2:45） | 成片不进 git（片段在本地 `~/Downloads/NaturalHistory_intro_clips/`） | Google Flow（Nano Banana 定调图 + Omni 1.2 Flash 视频） | `tools/intro/prompts.md` | `tools/intro/make_intro.swift` 拼接、混音、加字幕和 logo | 预先生成 |
| 片头旁白（英语，9 句） | `steam/trailer/voiceover/`（整段原件 `vo_gemini_Algenib_full.wav`，逐句 `final/V1–V9.wav`） | Google Cloud Text-to-Speech，Gemini TTS（gemini-2.5-pro-tts），预置音色 Algenib，没有克隆任何真人声音 | `docs/intro-cinematic.md` 第 3 节的台词 + 风格说明 | 按语音识别给出的词时间点切成 9 句 | 预先生成 |
| 奇观、新时代和片头旁白（10 种语言，33 个奇观 + 12 个时代 + 片头 9 句） | `Assets/Resources/Voice/Wonders/<语言>/`、`Periods/<语言>/`、`Intro/<语言>/`（英语片头是上一行那条录音） | Google Cloud Text-to-Speech，Gemini TTS（gemini-2.5-pro-tts），预置音色 Algenib（与片头相同），没有克隆任何真人声音 | `tools/narration/scripts_<语言>.json` 和 `tools/intro/lines.json` 的台词（Claude 撰写并翻译）+ `tools/narration/make_voice.py` 里的风格说明 | ffmpeg 转成 96 kbps 单声道 MP3，首尾短淡入淡出 | 预先生成 |

**不是 AI 素材，不要披露：** 主菜单和加载画面上的画作（`Assets/Resources/UI/MainMenu/`）是 Charles R. Knight 的公有领域作品，来自 Wikimedia Commons，来源见同目录的 `CREDITS.txt`。如果用 Google Flow 让这些画动起来，生成出来的视频要在上表另加一行。
