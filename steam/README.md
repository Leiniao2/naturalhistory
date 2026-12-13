# Steam 上线素材

这里放 Steam 商店页、库页面和预告片要用的全部素材。它在 `Assets/` 之外，所以 Unity 不会导入这些文件，也不会生成 `.meta`。

> 尺寸按 2026-12 的 Steamworks 要求整理（凭记忆，未逐项核对），上传前以 Steamworks 后台显示的为准。
> AI 生成的素材要同时记到 `docs/ai-assets.md`。

## 目录

| 目录 | 放什么 |
|---|---|
| `logo/` | 游戏 logo 源文件（分层 PSD / SVG）和导出的透明 PNG，其他素材都从这里取 logo |
| `store/capsules/` | 商店页封面 |
| `store/screenshots/` | 商店页截图 |
| `store/background/` | 商店页背景（可选） |
| `library/` | Steam 库页面的素材 |
| `icons/` | 社区图标、客户端图标 |
| `trailer/` | 预告片的剪辑工程、字幕、旁白稿。视频文件被 `.gitignore` 排除，太大不放进 git |
| `text/` | 商店页文字：简短介绍、详细介绍、标签、系统需求，各语言一个文件 |

每个目录里的源文件用 `*_src.*` 命名，最终上传的文件按下表命名。

## Logo（`logo/`）

设计稿在画布上：https://claude.ai/artifact/R8VhphcxanJrMvjNzwvKw5 。徽记是一枚菊石，外环 13 个点代表游戏的 13 个纪；字标用 Cinzel，宣传语用 Cormorant Garamond Italic，两种字体都在 `logo/fonts/`（SIL OFL，可以商用，也可以随游戏发布）。

- `*_src.svg`：源文件，所有文字都已转成路径，打开不需要装字体
- 同名 `.png`：透明背景的 2 倍图，其他素材从这里取
  - `logo_primary`：徽记在上，单行字标，下面是宣传语，用在封面和预告片结尾
  - `logo_wordmark`：同上，不带宣传语
  - `logo_horizontal`：徽记在左，两行字标在右，带宣传语；`_ink` 是浅色底用的深色版，`_notag` 不带宣传语
  - `logo_emblem`：只有徽记
- 宣传语：Write the history of life. / 由你书写生命的历史。商店封面规定不能放宣传语，所以封面用 `logo_wordmark` 或 `logo_horizontal_notag`
- 重新生成：`python3 tools/logo/build_logo.py steam/logo`（需要 `pip install fonttools`），再运行 `tools/logo/render_png.sh`（用本机的 Chrome 出图，同时更新库页面 logo、应用图标、社区图标、`client_icon.ico`、Unity 的游戏图标和游戏标题画面用的 `Assets/Resources/UI/Logo/main_menu_logo.png`）

## 素材清单

### 商店页（提交商店页审核前必须有）

| 状态 | 文件 | 尺寸 | 要求 |
|---|---|---|---|
| ☐ | `store/capsules/header_capsule.png` | 920×430 | 最重要的一张；只能有 logo 和画面 |
| ☐ | `store/capsules/small_capsule.png` | 462×174 | 缩小后 logo 仍要看得清 |
| ☐ | `store/capsules/main_capsule.png` | 1232×706 | 首页大推荐位 |
| ☐ | `store/capsules/vertical_capsule.png` | 748×896 | 特卖活动页 |
| ☐ | `store/screenshots/01.png` … `05.png` | 1920×1080 | 至少 5 张，**必须是实际游戏画面** |
| ☐ | `store/background/page_background.png` | 1438×810 | 可选 |

封面规则：只能放 logo 和画面，不能写宣传语、评分、获奖信息或 "Early Access" 之类的字样。

### 库页面（发售前必须有）

| 状态 | 文件 | 尺寸 | 要求 |
|---|---|---|---|
| ☐ | `library/library_capsule.png` | 600×900 | |
| ☐ | `library/library_hero.png` | 3840×1240 | 不能有文字或 logo |
| ☑ | `library/library_logo.png` | 最大约 1280×720 | 透明背景 PNG（1280×363，徽记 + 字标，由 `tools/logo` 生成） |
| ☐ | `library/library_header.png` | 920×430 | 可以直接复用页眉封面 |

### 图标

| 状态 | 文件 | 尺寸 |
|---|---|---|
| ☑ | `icons/community_icon.jpg` | 184×184（方形，不带圆角：JPEG 没有透明） |
| ☑ | `icons/client_icon.ico` | 包含 16、32、48、256 四种尺寸（256 是完整徽记；32、48 是加粗简化版 `app_icon_small`，16 只留螺旋 `app_icon_tiny`，原版缩到这么小会糊成一团） |
| ☑ | `icons/app_icon_1024.png` | 1024×1024 源图，用来导出上面两个，也作为 Unity 的 Player Settings 图标（已设为 Player Settings 的默认图标：`Assets/Textures/AppIcon/app_icon.png`） |

### 文字（`text/`）

| 状态 | 文件 | 内容 |
|---|---|---|
| ☐ | `text/en.md` | 简短介绍（≤300 字符）、详细介绍、标签（≤20 个）、系统需求 |
| ☐ | `text/<lang>.md` | 9 种翻译：de es fr it ja ko pt ru zh，和游戏的本地化语言一致 |

### 预告片（`trailer/`）

| 状态 | 内容 | 说明 |
|---|---|---|
| ☐ | 玩法预告片（第一支） | 30–90 秒，5 秒内就要出现实际玩法 |
| ☐ | 片头动画 / 第二支预告片 | 计划见 `docs/intro-cinematic.md` |
| ☐ | 商店页详细介绍里用的 GIF | 3–4 个，可以放 `trailer/gifs/`，每个控制在 5 MB 以内 |

视频文件不进 git；成片存放在什么位置记在这里：

| 视频 | 存放位置 |
|---|---|
| 片头动画 v18（2026-12-08 定稿候选，带烧录英文字幕；`.en.srt` 是外挂字幕） | 本机 `~/Downloads/NaturalHistory_intro_clips/intro_v18.mp4`，由 `tools/intro/make_intro.swift` 合成。游戏里播放的是复制到 `Assets/StreamingAssets/Intro/intro.mp4` 的那份（不进 git，打包前要放好） |

## 可复用的现有素材

- `Assets/Resources/UI/MainMenu/`：Charles R. Knight 的公有领域画作（来源见 `CREDITS.txt`），可以作为封面和库大图的底图
  - **署名**：法律上不要求，但要在游戏的制作人员名单和商店页详细介绍的末尾写上 "Paintings by Charles R. Knight (public domain)"
  - **不要暗示和博物馆有关系**：很多画原本是给菲尔德博物馆、美国自然历史博物馆画的。不要用博物馆的名字或 logo，也不要写"官方授权""博物馆合作"之类的话
  - 这些画不是 AI 生成的，不进 `docs/ai-assets.md` 的披露表；但用 Google Flow 让它们动起来以后，生成的视频要算 AI 素材
- `Assets/Resources/Emblems/`：阵营徽章，可以作为图标的候选
- `Assets/Resources/Portraits/`：物种肖像，可以用在封面拼贴和 GIF 上
