# NH I 发售计划和上架资料清单

更新于 2026-12-28。素材尺寸说明见 `README.md`，后台操作步骤见 `steamworks-setup.md`，DLC 时间表见 `docs/dlc-plan.md` 第 5 节。

## 一、已定的决定（2026-12-28）

| 事项 | 决定 |
|---|---|
| 发售平台 | **只上 Steam**。Epic 暂不考虑（调研结果见第四节，以后要上可直接参考） |
| 新品节 | **不参加** |
| 发售时间 | **2027 年 1 月中旬**正式发售（不走抢先体验） |
| 身份验证 | **2026-12-28 完成**，可以建 App 和商店页了 |
| 定价 | 本体 $19.99（建议，见第三节）；小 DLC $4.99，大 DLC $14.99 |
| 首发折扣 | **15%**（首发期 $16.99） |
| 首发赠礼 | **送一些物种和一个 Realm 势力**（具体哪些待定，做法见第三节） |

## 二、1 月中旬发售的倒排时间

Steam 规定商店页以"即将推出"状态公开满 **2 周**才能发售；商店页和构建版本**分别送审**，各需约 3–5 个工作日，圣诞到元旦期间审核更慢。

| 最晚日期 | 要完成的事 |
|---|---|
| **12-30** | 建 App、填基本设置、内容问卷（含 AI 披露）；商店页素材和文字交审 |
| **约 01-06** | 商店页审核通过，**立即公开"即将推出"**（从这天开始数 2 周） |
| **约 01-08** | 发售用的构建版本上传并交审 |
| **约 01-20** | 最早的发售日 |

商店页晚公开一天，发售就晚一天。1 月 15 日发售需要商店页在 **01-01** 前公开，按审核时间几乎赶不上，所以实际是 **1 月 20 日前后**。冬季特卖结束后的 1 月下旬竞争也少。

## 三、调研结果：定价和收入（2026-12-28）

- **$19.99 合适。** 同类的单人开发回合制策略游戏常见 $15–25。内容量（13 个纪、1,200 多种动物）撑得起这个价。但画面是简化模型，AI 素材要公开披露，定到 $24.99 容易引来"不值这个价"的差评。
- **影响总收入最大的是愿望单数量，不是价格。** 不参加新品节，愿望单只能靠商店页公开后的 2 周多、社交媒体和 Steam 首页曝光，所以：
  - 商店页一过审就公开，越早越好；
  - 首发折扣定为 **15%**，把愿望单转成首周销量和首周排名；
  - **首发赠礼**：送一些物种和一个 Realm 势力。可行的做法有两种：
    1. 做成一个免费 DLC（"首发礼包"）。实现简单，但通常是永久免费，以后买的人也能领；
    2. 首发期限时免费领取、领了永久保留，之后转为付费或并入本体。限时免费领取要在 Steamworks 后台确认是否允许、需不需要 Valve 批准。
    
    赠送的物种和势力要在游戏里走 DLC 归属检查（和以后的小 DLC 同一套内容包机制），商店页和首发公告里写明。
  - 地区价格直接用 Steam 推荐价，中国区价格低但有完整中文，量会大；
  - 小 DLC 推出合集，避免"DLC 加起来比本体贵"的差评；之后每次大特卖打 20–35% 折扣。
- Steam 分成 30%，单个游戏收入超过 1000 万美元后是 25%。

## 四、调研结果：Epic（暂不上，留作参考）

- **和 Steam 不互斥**，可以两边同时卖。只有参加 Epic 的 "First Run" 独占计划（6 个月只在 Epic 卖，换 6 个月收入全归开发者）才互斥。
- **分成**：2025 年 6 月起，每个游戏每年的前 100 万美元收入全归开发者，超过部分按 88/12 分；这个门槛从 2026 年起每年 1 月 1 日重新计算。因此 First Run 对我们没有额外好处。
- **$100 提交费**：每个游戏一份，Epic 称为可回收（recoupable）。按 $19.99 算卖 5–6 份就回本。有第三方说要等这个游戏的收入满 $1,000 才回收，Epic 官方页面上没找到这个数字。
- **要求**：
  - 如果 Steam 版有成就，Epic 版必须有同样的成就（需接 Epic Online Services SDK）；
  - 多人游戏必须能和其他 PC 商店的玩家跨平台联机。我们是单机，不受影响。
- **实际销量要有心理准备**：一位独立开发者公开过一年的数据，Steam 收入 $136,195，Epic 只有 $916。真正的成本是多维护一个构建和一套商店页。
- 以后要上 Epic：等 Steam 发售稳定后再上，不用和 Steam 同一天。

## 五、调研结果：新品节（不参加，留作参考）

- **2027 年 2 月的新品节已被 Valve 取消**（2026-11-30 宣布），不会补办。
- 下一届是 **2027-06-14 至 06-21**：04-25 前报名，05-24 前交齐全部素材和 Demo；条件是商店页已公开、有可玩 Demo、游戏在 06-21 之后才发售。
- **已经发售的游戏不能参加新品节。** 1 月发售的 NH I 不会再有机会参加；NH II 按计划参加 2028 年 10 月那一届。

## 六、上架资料清单

☑ = 已有，◐ = 有草稿或有一部分，☐ = 还没有。

### 后台

| 状态 | 项目 | 说明 |
|---|---|---|
| ☑ | 身份验证、银行 | 已完成 |
| ◐ | 税务（W-9） | 已提交，确认后台状态 |
| ☐ | 建 App、填 App ID、基本设置、10 种语言 | `steamworks-setup.md` 第 2、3 节 |
| ☐ | 内容问卷 + **AI 生成内容披露** | 模型、立绘、音乐（Suno）、配音和旁白都要如实写；清单在 `docs/ai-assets.md` |
| ☐ | 价格（含各地区）和首发折扣 | 见第三节 |
| ☑ | 公司名 **Hang Yin**、首发**带 Mac 版** | 2026-12-28 定；Unity 已改，旧存档自动搬 |
| ☑ | Mac 公证 | 2026-12-28 跑通：Developer ID 证书已装，试打的包公证通过（Accepted）。正式包用 `tools/mac/build_notarized.sh` 或菜单 Build → Mac, signed and notarized |

### 商店页素材（交商店页审核前必须有）

| 状态 | 素材 | 尺寸 |
|---|---|---|
| ☑ | Logo（透明 PNG，含 9 种语言标题） | — |
| ☐ | 页眉封面 header capsule | 920×430 |
| ☐ | 小封面 small capsule | 462×174 |
| ☐ | 主封面 main capsule | 1232×706 |
| ☐ | 竖版封面 vertical capsule | 748×896 |
| ☐ | 截图 ≥5 张（实际游戏画面） | 1920×1080，用 `tools/steam/store_shots.sh` 自动拍 |
| ☐ | 商店页背景（可选） | 1438×810 |
| ◐ | 英文商店文字 `text/en.md` | 简短介绍和详细介绍已有；物种数等数字发售前再核对一遍 |
| ☐ | 9 种翻译 de es fr it ja ko pt ru zh | — |
| ☐ | 标签（≤20 个）、系统需求（最低 / 推荐） | 系统需求要在低配机器上实测 |
| ☐ | 玩法预告片（30–90 秒，5 秒内出现玩法） | 旁白已在 `trailer/voiceover/final/`；商店页可以先不放视频，但强烈建议有 |

封面上只能有 logo 和画面，不能放宣传语、评分或奖项。

### 库页面和图标（发售前必须有）

| 状态 | 素材 | 尺寸 |
|---|---|---|
| ☐ | library capsule | 600×900 |
| ☐ | library hero（不能有字和 logo） | 3840×1240 |
| ☑ | library logo | 1280×363 |
| ☐ | library header | 920×430（可复用页眉封面） |
| ☑ | 社区图标、客户端图标、1024 应用图标 | — |

### 游戏本体（交构建审核前）

| 状态 | 项目 | 说明 |
|---|---|---|
| ☐ | 正式版构建，SteamPipe depot 上传 | `steamworks-setup.md` 第 6 节 |
| ☐ | 接入 App ID（`SteamAPI.RestartAppIfNecessary`） | 拿到 App ID 后由我改 |
| ◐ | 成就 | 89 个，游戏里已接好（`Steam/Achievements.cs`），名称、10 种语言和图标在 `steam/achievements/`；还要在 Steamworks 后台逐个建好并发布（`steamworks-setup.md` 第 5½ 节） |
| ☐ | Steam 云存档（Auto-Cloud） | 路径 `Hang Yin/Natural History/Saves` |

## 来源

- [Epic：每个游戏每年前 100 万美元收入全归开发者](https://store.epicgames.com/en-US/news/epic-games-store-updates-revenue-share-keep-100-of-the-first-1m-per-product-per-year)
- [Epic 发行页（$100 可回收提交费）](https://store.epicgames.com/en-US/publish)
- [Epic First Run 独占计划](https://store.epicgames.com/features/epic-first-run-program)
- [Epic 自助发行工具公告（跨平台联机、成就要求）](https://store.epicgames.com/en-US/news/epic-games-store-launches-self-publishing-tools-for-game-developers-and-publishers)
- [独立开发者：Steam $136K，Epic $916](https://www.timesofgames.com/news/indie-developer-steam-epic-games-store/)
- [Steamworks：2027 年 2 月新品节（已取消）](https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest/feb_2027)
- [Insider Gaming：Steam 取消 2027 年 2 月新品节](https://insider-gaming.com/steam-cancels-next-fest-february-2027/)
- [Steamworks：2027 年 6 月新品节](https://partner.steamgames.com/doc/marketing/upcoming_events/nextfest/june_2027?l=english)
