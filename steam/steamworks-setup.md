# Steamworks 后台设置（发布准备第 1 部分：账号和平台）

按顺序在 partner.steamgames.com 上操作。涉及身份、银行、税务的内容都由你本人填写。

> Steam 的规则是凭记忆写的（截至 2026-12），以 Steamworks 后台和文档为准。DLC 先不管。

账号：Steam 用户名 leiniao2016，PartnerID 491995，以个人身份（Hang Yin）注册。
2026-11-12 已完成：签署 SDA、支付 100 美元 Steam Direct 费用、填写银行和 W-9。**身份验证已于 2026-12-28 前通过**，第 1 步完成，直接从第 2 步开始。发售日期、倒排时间和素材清单见 `release-plan.md`。

## 1. 确认身份验证

在后台首页或"用户与权限 → 管理用户"查看状态。

- **已通过**：继续第 2 步。
- **还在审核（Identity Verification Pending）**：什么都提交不了，只能等。最长 45 个工作日，大约到 2027 年 1 月中下旬。在此期间可以先准备素材、文字和 Mac 公证（第 5 步）。

## 2. 创建 App，接入 App ID

1. 在后台首页点"创建新应用"，选用已付费的 Steam Direct 额度，填写游戏名 **Natural History**。这一步只是开一个空应用，不需要上传游戏版本。
2. 记下 App ID，写进项目根目录：`echo <AppID> > steam_appid.txt`
   - 这个文件已经被 `.gitignore` 排除，只在编辑器和本地测试时用
   - 不要把它放进上传的版本里，否则玩家可以不经过 Steam 直接启动
3. 告诉我 App ID。我会在 `SteamManager` 里加上 `SteamAPI.RestartAppIfNecessary`：没有从 Steam 启动时，让 Steam 重新拉起游戏。

## 3. 应用基本设置（App Admin）

| 项目 | 建议填写 | 说明 |
|---|---|---|
| 开发商 / 发行商 | **Hang Yin**（已定，Unity 的 companyName 也是它） | 商店页上会公开显示 |
| 类型 | Game | |
| 平台 | Windows 64 位、macOS（**首发带 Mac**，已定） | Mac 版需要先完成公证（第 5 步） |
| 发售日期 | 先选"即将推出"（Coming Soon），日期写 2027 年 2 月 | 商店页至少要公开 2 周才能发售。日期之后可以改 |
| 价格 | **19.99 美元**（建议） | 在"定价"里提交，Steam 会按地区给出建议价，直接用即可。见"待你决定"的第 2 条 |
| 首发折扣 | 10%–15%，持续一周 | 发售前要提前设置好 |
| 控制器 | 不支持 | 目前只能用键鼠操作 |
| 多人 | 无，单人（对战 AI） | |

### 语言（Supported Languages）

和游戏内的 10 种语言一致：

| 语言 | 界面 | 完整音频 | 字幕 |
|---|---|---|---|
| English | ✓ | — | ✓ |
| 简体中文 | ✓ | | ✓ |
| Deutsch、Español (Spain)、Français、Italiano、日本語、한국어、Português (Brasil)、Русский | ✓ | | ✓ |

- 片头旁白只有英语，其他语言靠字幕，所以"完整音频"一栏都不勾
- 葡萄牙语是巴西用法（`pt.json` 用 tela、você），选 Portuguese - Brazil
- `zh.json` 是简体，繁体中文不要勾

## 4. 内容问卷（Content Survey）

### 成人内容

| 类别 | 填写 | 理由 |
|---|---|---|
| 一些暴力 / 血腥 | 勾"一些暴力"，不勾"血腥" | 动物捕食、攻击、寄生和吸血，以文字和简单特效表现（攻击时会有一些黄色液滴），没有真实感的血腥画面 |
| 裸露 / 性内容 | 无 | |
| 仅限成人 | 无 | |
| 一般成人内容 | 无 | |

分级问卷（IARC 或 Steam 自己的问卷）按上面同样的口径填写。

### AI 生成内容披露

勾选**预先生成（Pre-Generated）**，不勾**实时生成（Live-Generated）**：游戏运行时不调用任何 AI 生成内容。

下面的英文说明可以直接贴进表单。数据来自 `docs/ai-assets.md`，那边有更新时这里要同步。

> AI tools were used during development to help create some of the game's assets. All of this content was generated before release, reviewed and edited by the developer, and ships as fixed files; the game does not generate any content with AI while it runs.
>
> - Species portraits, trait card illustrations, faction emblems and some terrain textures were generated with Google's image models and then edited (recoloured, cut out, resized).
> - The 3D species models are procedurally built by Blender Python scripts written with the help of an AI coding assistant, checked against real fossil and anatomical references.
> - The period background music was generated with Suno under a paid commercial-use plan.
> - The opening cinematic's video clips were generated with Google Flow, and its English narration uses a stock Google text-to-speech voice (no real person's voice was cloned).
>
> The paintings on the main menu and loading screens are public-domain works by Charles R. Knight and are not AI-generated. We do not use AI-generated content that infringes on others' rights, and we will keep this disclosure up to date.

注意：
- 截至 12 月 3 日只记录了 27 首音乐。白垩纪到第四纪的 12 首（12 月 24 日以后下载）也是 Suno 生成的，上面的说法已经包括它们
- 如果用 Google Flow 让 Knight 的画动起来做成预告片，也要算 AI 素材，届时要更新这段

## 5. Mac 公证

没有公证的 App，从 Steam 下载后 macOS 会直接拦截（"无法验证是否包含恶意软件"）。

本机现在只有两张 **Apple Development** 证书，不能用来公证。需要的是 **Developer ID Application** 证书。

1. 加入 Apple Developer Program（个人，每年 99 美元）：developer.apple.com/programs。审核通常 1–2 天。
2. 在 Xcode → Settings → Accounts → Manage Certificates 里点"+"，新建一张 **Developer ID Application** 证书。
3. 在 appleid.apple.com 生成一个 App 专用密码，再在终端运行一次：
   ```sh
   xcrun notarytool store-credentials NH_NOTARY --apple-id <你的 Apple ID> --team-id <Team ID> --password <App 专用密码>
   ```
4. 以后每次要发到 Steam 的 Mac 版，打包和公证一步完成（只有上传 Steam 的版本需要，自己测试的包不用）：
   - 关掉 Unity 时，在终端运行 `tools/mac/build_notarized.sh`（20–60 分钟）；
   - 开着 Unity 时，点菜单 **NaturalHistory → Build → Mac, signed and notarized (for Steam)**，公证在后台跑，完成后控制台会报结果；
   - 已经打好包、只想补做公证：`tools/mac/notarize.sh`。

   公证脚本会签名所有插件和 App 本身，提交给 Apple 公证，等待结果后把公证票据附到 App 上，最后自检一遍；日志在 `Builds/Mac/notarize.log`。签名用的权限在 `tools/mac/entitlements.plist`：Mono 的 JIT 和 Steam、Burst 插件需要。

   **已完成（2026-12-28）**：会员已续费（个人，Team ID `ZHCK9HQLZW`），证书 *Developer ID Application: Hang Yin (ZHCK9HQLZW)* 已装进本机登录钥匙串，有效期到 2028-01-27；备份在桌面 `DeveloperID_Application_HangYin.p12`。换电脑：双击 .p12 导入，再重新运行一次第 3 步的 `store-credentials`。

## 5½. 成就（Stats & Achievements）

共 89 个，清单见 `steam/achievements/README.md`。游戏里的规则在 `Assets/Scripts/Steam/Achievements.cs`：只有玩家本人能拿；先记在本机的 `achievements.json`，Steam 可用时再同步上去，所以离线拿到的成就以后也会补到 Steam。

1. 重新生成（物种、势力、奇观等数据改了以后）：`python3 tools/steam/achievements.py`
2. 在 Steamworks 的 App Admin → Stats & Achievements → Achievements 里逐个新建：
   - **API Name** 必须和 `README.md` 里的完全一致（例如 `PERIOD_CAMBRIAN`），游戏靠它解锁
   - 名称和描述填英文，其他 9 种语言在每个成就的语言下拉里填，内容都在 `achievements.json`（按 Steam 的语言名：schinese、japanese、koreana、german、french、spanish、italian、brazilian、russian）
   - 图标：`icons/<API Name>.jpg`（已解锁）和 `icons/<API Name>_locked.jpg`（未解锁），256×256
   - 都不设为隐藏成就
3. 填完后点 **Publish** 发布改动，否则游戏里读不到

89 个手填很费时间。你登录 Steamworks 后，可以让我用浏览器按 `achievements.json` 逐个填，每一步你都看得到。

## 6. 其他后台设置（有版本以后再做）

- **SteamPipe**：建 Windows 和 Mac 两个 depot，用 steamcmd 上传。上传时不要带 `*_BurstDebugInformation_DoNotShip` 文件夹
- **Steam 云存档**：用 Auto-Cloud，Mac 指向 `~/Library/Application Support/Hang Yin/Natural History/Saves`，Windows 指向 `%USERPROFILE%/AppData/LocalLow/Hang Yin/Natural History/Saves`
- **启动选项**：Windows 启动 `Natural History.exe`；Mac 启动 `Natural History.app`
- **商店页和版本**：两样分别送审，各需要 3–5 个工作日。圣诞到元旦期间 Valve 的审核会变慢

## 待你决定

1. ~~公司名~~：**已定为 Hang Yin**（2026-12-28）。Mac 包名 `com.hangyin.naturalhistory`；`DefaultCompany` 目录下的旧存档和成就在启动时自动复制过去（`SaveSystem.CopyFromOldCompanyFolder`）。
2. **价格**：建议 19.99 美元。类比的是同类的单人策略 / 模拟游戏，内容量（13 个纪、一千多个物种）撑得起这个价位。如果想先低价积累评价，14.99 美元也合理。
3. ~~Mac 版~~：**首发带 Mac**（2026-12-28），所以第 5 步的公证必须在交构建审核前做完。
