# 片头动画计划：Google Flow 长镜头 + 英语旁白

> 2026-12-07 初稿。目标：做一段 Civilization 式的开场动画，用一个不中断的长镜头穿过各个地质年代讲述生物演化，配英语旁白和配乐。

## 1. 定位

| 项目 | 决定 |
|---|---|
| 用途 | ① 游戏首次启动时播放，可以跳过（主菜单也能重看）② 剪成 60–90 秒，作为 Steam 的**第二支**预告片 |
| 时长 | 约 2:20 |
| 画面 | 写实的自然纪录片质感：电影级光线、浅景深、真实比例 |
| 镜头语言 | **一镜到底的错觉**。镜头一直向前或向上运动，每次换时代都用"转场动作"接上（潜入水下、穿过泥沙、跟随动物冲出水面、火山灰遮住画面、闪白），不用硬切 |
| 时代标题 | 每个时代开始时在画面左下角淡入"THE CAMBRIAN · 538 MILLION YEARS AGO"之类的字幕，**剪辑时加**，不让 Veo 画文字（它画的文字会是乱码） |
| 结尾 | 镜头升回太空看到地球，接游戏 logo |

> Steam 规定商店页的第一支预告片应该以实际游戏画面为主，所以这段动画要排在玩法预告之后，作为第二支。

## 2. 结构（13 个时代合成 9 个段落）

每个段落用 2–3 个 Veo 片段（每段 8 秒）。每个片段都从上一个片段的最后一帧接着生成，这样镜头才是连续的。

| # | 时间 | 时代 | 画面 | 转入下一段的方式 | 旁白 |
|---|---|---|---|---|---|
| 0 | 0:00–0:14 | 前寒武纪 | 黑屏 → 年轻的地球，火山、雷暴、空无一物的海洋；镜头从太空俯冲下去，穿过云层 | 镜头冲进海面 | V1 |
| 1 | 0:14–0:30 | 埃迪卡拉纪 | 昏暗的海床，Charnia 叶状体轻轻摇摆，Dickinsonia 贴着微生物席；一条细小的钻痕出现 | 跟着钻痕扬起一团泥沙，泥沙散开时画面变亮 | V2 |
| 2 | 0:30–0:46 | 寒武纪 | 明亮的礁石，Olenellus 三叶虫爬过，Anomalocaris 从镜头前掠过 | 镜头跟着一只鹦鹉螺向上游 | V3 |
| 3 | 0:46–1:00 | 奥陶纪–志留纪 | 鹦鹉螺群 → 浅海 → 镜头冲出水面，岸边出现最早的陆地植物 | 又沉回水下 | V4 |
| 4 | 1:00–1:16 | 泥盆纪 | Dunkleosteus 张开骨板颌；浅水里一条长着鳍足的鱼把头探出水面 | 跟着它越过水线 | V5 |
| 5 | 1:16–1:34 | 石炭纪 → 二叠纪 | 巨型蕨类森林，Meganeura 飞过；镜头跟着蜻蜓升到林冠之上，森林渐渐变成红色的盘古大陆荒漠，Dimetrodon 站在岩石上；远处火山喷发 | 火山灰吞没画面（大灭绝） | V6 |
| 6 | 1:34–1:52 | 三叠纪–侏罗纪 | 火山灰散去，阳光重新照进来，小型恐龙奔跑；镜头升起，看到一群蜥脚类在河谷里迁徙 | 沿着一只蜥脚类的长脖子向上 | V7 |
| 7 | 1:52–2:06 | 白垩纪 | 开花植物；Triceratops 和 Tyrannosaurus 对峙；天空中划过一道小行星的火光 | 撞击闪白 | V8 |
| 8 | 2:06–2:20 | 古近纪 → 第四纪 | 白光淡去变成草原，早期哺乳动物；季节加速变成冰原，猛犸象群在雪中前行；镜头一路升回太空 | 地球 → logo | V9 |

动物要选游戏里已有的物种，这样片头和游戏里的内容能对上。

## 3. 英语旁白稿（约 190 词，语速约 120 词/分钟时约 1:40，留出音乐呼吸的空间）

- **V1** Four billion years ago, the Earth was fire and water. For most of its long history, nothing moved.
- **V2** Then, in the quiet of the deep, life began to take shape. Soft. Slow. Rooted to the sea floor.
- **V3** And all at once, it learned to see. To hunt. To hide. The age of forms had begun.
- **V4** Life spread through the shallows, and reached, at last, toward the land.
- **V5** Jaws. Armour. And one bold fish that lifted its head into the air.
- **V6** Forests rose, and fell. Continents joined. And then the world burned, and nearly all of life was lost.
- **V7** But life never stops. From the ashes came the giants.
- **V8** For a hundred and fifty million years they ruled. Until the sky fell.
- **V9** Every creature alive today is the last link in an unbroken chain. Now, the chain is in your hands.

风格：温暖、低沉、从容的英式纪录片旁白。**不要模仿任何真实的旁白者或演员**，用 TTS 工具自带的通用音色，不要克隆别人的声音。

字幕用游戏自己的本地化系统显示，旁白稿要加进 `Localization/*.json` 的 9 种翻译里。

## 4. Google Flow 制作流程

1. **先做定调图（style frame）。** 在 Flow 里用图像模型为每个段落生成 1–2 张起始画面，先把整体色调、光线、镜头高度统一下来。物种可以用 `Assets/Resources/Portraits/` 里对应的肖像作为参考素材（Ingredients），保证外形和游戏里一致。
2. **生成第一个片段**：用"Frames to Video"，把段落 0 的定调图作为首帧。
3. **接力生成**：每个片段生成完后，用 Extend（或者把它的最后一帧导出，作为下一个片段的首帧），保证镜头连续。
4. **转场片段用首尾帧模式**：同时给出首帧（上一段的最后一帧）和尾帧（下一段的定调图），让 Veo 补出中间的转场动作。
5. 每个镜头生成 2–4 版，挑最好的一版。在 Flow 的 Scenebuilder 里先粗排看看节奏，最终在剪辑软件里精剪。
6. 导出 1080p，需要的话在 Flow 里升到 4K（Steam 预告片用 1080p 就够了）。

### 每个提示词都加的统一风格块

```
Continuous single-take nature documentary shot, photorealistic, cinematic lighting,
shallow depth of field, slow smooth camera movement, scientifically accurate prehistoric life,
16:9, no text, no captions, no people, no dialogue, no narration
```

### 示例：段落 2（寒武纪）

```
The camera glides forward over a sunlit Cambrian reef 520 million years ago. Small trilobites
(Olenellus) crawl across sponge-covered rocks. A large Anomalocaris with two spiny frontal
appendages swims past close to the lens, then the camera turns to follow a straight-shelled
nautiloid swimming upward toward the bright surface. Ambient underwater sound only.
+ 统一风格块
```

其他段落都按"镜头运动 + 场景 + 动物 + 结尾转场动作 + 统一风格块"这个格式写，提示词定稿后记到 `tools/intro/prompts.md`。

## 5. 声音

| 轨道 | 来源 |
|---|---|
| 环境音效 | 保留 Veo 自带生成的音效（水声、风声、脚步声）；里面如果出现人声就剪掉 |
| 旁白 | TTS 单独生成，**不用 Veo 生成配音**，因为 Veo 每个片段生成的声音都不一样。可以用 ElevenLabs（付费套餐才能商用）或 Google AI Studio 的 Gemini TTS（商用条款要先确认），选定一个音色后整篇一次生成，再按段落切开 |
| 配乐 | 用 Suno 单独做一首片头主题曲：在 `docs/music-suno.md` 的通用基础提示上加"opening cinematic, journey through ages, builds to a triumphant finale"，时长约 2:30。曲子要按画面节奏卡点，大灭绝那段音乐收住，恐龙出场时再起来 |

剪辑和混音用 DaVinci Resolve（免费版就够）：旁白压在 −14 LUFS 左右，旁白出现时音乐自动压低（ducking）。

## 6. 进游戏

- 用 Unity `VideoPlayer` 播放 1080p 的 MP4/WebM，体积控制在 60 MB 以内。
- 首次启动自动播放，按 Esc、空格或鼠标点击可以跳过；在主菜单加一个"片头"选项，可以重看。
- 字幕走本地化系统，按旁白时间轴显示。

## 7. 预算和排期

- 大约 9 个段落 × 2–3 个片段 × 3 版 ≈ **60–80 次生成**。先用 Veo Fast 模式试镜头运动和构图，定稿的镜头再用 Quality 模式重新生成。每次生成要花多少积分、每月套餐有多少积分，以 Flow 界面显示为准。
- 排期（约 1–1.5 周，可以和商店页准备同时进行）：
  1. 第 1 天：定旁白稿，做 9 个段落的定调图
  2. 第 2–5 天：逐段生成视频片段，粗排
  3. 第 6 天：生成 TTS 旁白，用 Suno 做配乐
  4. 第 7 天：精剪、混音、加字幕和时代标题，导出完整版和 60–90 秒的预告版

## 8. AI 内容披露

完成后在 `docs/ai-assets.md` 加两行：

- 片头视频：Google Flow（Veo），预先生成
- 旁白：所用的 TTS 工具，预先生成，通用音色，没有克隆真人声音
