# 片头动画计划：Google Flow 长镜头 + 英语旁白

> 2026-12-07 初稿。目标：做一段 Civilization 式的开场动画，用一个不中断的长镜头穿过各个地质年代讲述生物演化，配英语旁白和配乐。

## 1. 定位

| 项目 | 决定 |
|---|---|
| 用途 | ① 游戏首次启动时播放，可以跳过（主菜单也能重看）② 剪成 60–90 秒，作为 Steam 的**第二支**预告片 |
| 时长 | 约 2:30 |
| 画面 | 写实的自然纪录片质感：电影级光线、浅景深、真实比例 |
| 镜头语言 | **一镜到底的错觉**。镜头一直向前或向上运动，每次换时代都用"转场动作"接上（潜入水下、穿过泥沙、跟随动物冲出水面、火山灰遮住画面、闪白），不用硬切 |
| 时代标题 | 每个时代开始时在画面左下角淡入"THE CAMBRIAN · 538 MILLION YEARS AGO"之类的字幕，**剪辑时加**，不让 Veo 画文字（它画的文字会是乱码） |
| 结尾 | 冰原上的猛犸象被雪掩埋，镜头穿过一层层地层，落进一个标本盒。盒盖打开，一位现代古生物学家从里面取出猛犸的臼齿和象牙；镜头拉远，背后的展柜里陈列着前面出现过的动物的化石。最后接 logo 和游戏名 |

> Steam 规定商店页的第一支预告片应该以实际游戏画面为主，所以这段动画要排在玩法预告之后，作为第二支。

## 2. 结构（序幕 + 7 个时代段落 + 尾声）

2026-12-07 修订：删掉埃迪卡拉纪那一段；结尾不再升回太空，改成博物馆里的化石。

每个段落用 2–3 个 Veo 片段（每段 8 秒）。每个片段都从上一个片段的最后一帧接着生成，这样镜头才是连续的。

| # | 时间 | 时代 | 画面 | 转入下一段的方式 | 旁白 |
|---|---|---|---|---|---|
| 序幕 | 0:00–0:14 | 前寒武纪 | 黑屏 → 年轻的地球，火山、雷暴、空无一物的海洋；镜头从太空俯冲下去，穿过云层 | 镜头冲进海面，水下的泥沙散开时画面变亮 | V1 |
| 1 | 0:14–0:30 | 寒武纪 | 明亮的礁石，Olenellus 三叶虫爬过，Anomalocaris 从镜头前掠过 | 镜头跟着一只鹦鹉螺向上游 | V2 |
| 2 | 0:30–0:44 | 奥陶纪–志留纪 | 鹦鹉螺群 → 浅海 → 镜头冲出水面，岸边出现最早的陆地植物 | 又沉回水下 | V3 |
| 3 | 0:44–1:00 | 泥盆纪 | Dunkleosteus 张开骨板颌；浅水里一条长着鳍足的鱼把头探出水面 | 跟着它越过水线 | V4 |
| 4 | 1:00–1:18 | 石炭纪 → 二叠纪 | 巨型蕨类森林，Meganeura 飞过；镜头跟着蜻蜓升到林冠之上，森林渐渐变成红色的盘古大陆荒漠，Dimetrodon 站在岩石上；远处火山喷发 | 火山灰吞没画面（大灭绝） | V5 |
| 5 | 1:18–1:36 | 三叠纪–侏罗纪 | 火山灰散去，阳光重新照进来，小型恐龙奔跑；镜头升起，看到一群蜥脚类在河谷里迁徙 | 沿着一只蜥脚类的长脖子向上 | V6 |
| 6 | 1:36–1:50 | 白垩纪 | 开花植物；Triceratops 和 Tyrannosaurus 对峙；天空中划过一道小行星的火光 | 撞击闪白 | V7 |
| 7 | 1:50–2:06 | 古近纪 → 第四纪 | 白光淡去变成草原，早期哺乳动物；季节加速变成冰原，猛犸象群顶着暴风雪前行，一头老猛犸倒下，被雪慢慢盖住 | 镜头沉进雪里，穿过快速堆积的一层层地层，四周变暗 | V8 |
| 尾声 | 2:06–2:30 | 现代 | 黑暗中，头顶的盖子被掀开，光照进来：镜头原来在一个标本盒里。一双戴手套的手取出猛犸的臼齿和一段象牙；镜头跟着它们升起，拉远，看到一位古生物学家站在博物馆里，身后的玻璃展柜里依次是三叶虫、Anomalocaris、Dunkleosteus 的头骨、Dimetrodon 的骨架、Triceratops 的头骨 | 画面淡出 → logo 和游戏名 NATURAL HISTORY | V9 |

动物要选游戏里已有的物种，这样片头和游戏里的内容能对上。展柜里的化石要和前面段落里出现过的动物一一对应。

尾声的人物：拍背影、侧脸和手部特写为主，少给正脸，避免 AI 生成的人脸不自然。他是现代的古生物学家（paleontologist），提示词里不要写成 archaeologist，否则 Veo 可能画成挖古代遗址的场景。

## 3. 英语旁白稿（约 190 词，语速约 120 词/分钟时约 1:40，留出音乐呼吸的空间）

- **V1** Four billion years ago, the Earth was fire and water. For most of its long history, life was small, and silent.
- **V2** Then, all at once, it learned to see. To hunt. To hide. The age of forms had begun.
- **V3** Life spread through the shallows, and reached, at last, toward the land.
- **V4** Jaws. Armour. And one bold fish that lifted its head into the air.
- **V5** Forests rose, and fell. Continents joined. And then the world burned, and nearly all of life was lost.
- **V6** But life never stops. From the ashes came the giants.
- **V7** For a hundred and fifty million years they ruled. Until the sky fell.
- **V8** The ice came, and went. And one by one, the great beasts passed into the stone.
- **V9** Everything we know of them, the earth has kept for us. A story written in bone. Now, it is yours to write again.

**2026-12-07 定稿：Gemini TTS（gemini-2.5-pro-tts），音色 Algenib，en-GB。** 通过 Google Cloud Text-to-Speech 生成（GCP 项目 great-people-495704），整篇一次生成，风格说明如下：

> Read as a warm, deep, unhurried British nature-documentary narrator. Calm and awe-struck, with long pauses between sentences and a longer pause between paragraphs. Slightly slower than normal speech.

整段原件 `steam/trailer/voiceover/vo_gemini_Algenib_full.wav`（82.6 秒）已按词的时间点切成 `final/V1–V9.wav`，并按上表的时间轴摆成 `final/vo_timeline_2m30.wav`，剪辑时直接拖进时间线就行。各句在时间轴上的位置：

| 句 | 时长 | 时间轴 |
|---|---|---|
| V1 | 11.2 s | 0:02.0–0:13.2 |
| V2 | 11.6 s | 0:15.5–0:27.1 |
| V3 | 5.5 s | 0:31.5–0:37.0 |
| V4 | 7.0 s | 0:45.5–0:52.5 |
| V5 | 10.7 s | 1:01.5–1:12.2 |
| V6 | 6.5 s | 1:19.5–1:26.0 |
| V7 | 7.1 s | 1:37.5–1:44.6 |
| V8 | 8.3 s | 1:51.5–1:59.8 |
| V9 | 13.0 s | 2:08.0–2:21.0 |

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

### 示例：尾声（博物馆）

尾声有人物，所以统一风格块里的 `no people` 改成 `one person only`，并把开头的 `nature documentary` 换成 `museum documentary`。

```
Darkness, then the lid of a wooden specimen box opens above the camera and warm light
pours in. Gloved hands of a modern paleontologist carefully lift out a fossil woolly mammoth
molar and a section of tusk. The camera rises with them and slowly pulls back to reveal a quiet
natural history museum gallery; behind the paleontologist, lit glass display cases hold a
trilobite fossil, an Anomalocaris fossil, a Dunkleosteus skull, a Dimetrodon skeleton and a
Triceratops skull. The paleontologist is seen from behind and in profile. Soft room tone only.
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

## 6½. 剪辑（`tools/intro/`）

当前版本（2026-12-07，v4，约 2:45）：

- 片段：Google Flow 的 Omni 1.2 Flash，720p，下载到本地 `~/Downloads/NaturalHistory_intro_clips/`（不进 git）。各段的第二个片段换成了用"首帧 + 尾帧"生成的过渡镜头 T1–T5，所以各段之间是连续的一个镜头，提示词见 `tools/intro/prompts.md`
- 合成：`swift tools/intro/make_intro.swift <片段目录> steam/trailer/voiceover/final <输出.mp4> music=<音乐.m4a> logo=<透明 PNG>`。脚本按顺序拼片段，按 `voCues` 放旁白，旁白时环境音和音乐自动压低
- 字幕：`tools/intro/subtitles_en.json`，每句旁白拆成 2–3 条，时间来自语音识别的词时间点（相对每句旁白的开头）。烧进画面，同时输出同名 `.en.srt`。进游戏时用 `subs=none` 导出无字幕版，由游戏按语言显示字幕
- **各语言配音（2026-12-17）**：游戏里用的片子加 `voice=game` 导出：片子里不放旁白、不烧字幕，环境音和音乐仍在旁白处压低（按各语言里最长的那句算），并在输出旁边写 `<输出>.cues.json`（每句旁白从第几秒开始）。把片子复制成 `Assets/StreamingAssets/Intro/intro.mp4`，cues 文件复制成同目录的 `intro.cues.json`。游戏（`UI/IntroVideo.cs`）看到 cues 文件就按玩家语言播 `Assets/Resources/Voice/Intro/<语言>/V1–V9`，字幕来自 `Assets/Resources/Data/intro_subtitles.json`；没有 cues 文件时当作旧片子（英语旁白和字幕在片子里）。台词在 `tools/intro/lines.json`（10 种语言，每句拆成的字幕条数与英语相同），配音用 `python3 -I tools/narration/make_intro_voice.py <token 文件>` 生成：英语用片头原来那一整条录音，其他语言逐条字幕合成、按英语的停顿拼接，所以字幕时间是准的。配音的原件在 `tools/narration/intro_voice/` 和 `tools/narration/intro_subtitles_raw.json`。
- **按语言拟合（2026-12-18）**：其他语言普遍比英语长（中文 V2 15.3 秒，英语 11.1 秒），`voice=game` 导出时逐语言拟合：每句有一个“锚点”字幕条（V2 “To hunt” 对海蝎捕食，V3 “toward the land” 对镜头出水，V4 “one bold fish” 对肉鳍鱼，V5 “the world burned” 对火山，V7 “Until the sky fell” 对火球，V8 “passed into the stone” 对下沉），各语言的锚点条对齐英语锚点的时刻；放不下时先把上一句、再把这一句最多加速 10%（ffmpeg atempo，不变调），仍放不下才顺延。加速后的配音写到 `Assets/Resources/Voice/Intro/`，字幕按同样比例缩放写到 `Data/intro_subtitles.json`，cues 文件里每种语言有自己的时间表（`IntroVideo` 按玩家语言取）。寒武纪到泥盆纪（C7、O1、T3、D1）的画面放慢到 0.85–0.9 倍，给这一段多 3.5 秒左右。目前最大的偏差在 V3：法语晚 3 秒，德语、中文晚 2 秒左右，其余都在 1 秒以内
- 结尾：博物馆画面在最后一句旁白后约 4 秒淡到黑，logo 淡入并停留约 6 秒。不传 `logo=` 时用文字 "NATURAL HISTORY" 占位
- 鸟叫：侏罗纪之前不能有鸟。石炭纪片段的环境音里有鸟叫，用低通滤波去掉后放在片段旁边的 `<片段名>.ambient.m4a`，脚本会优先用它
- 检查衔接：`swift tools/intro/frames.swift <视频> <输出.jpg> <秒> …` 拼出指定时间点的画面

## 7. 预算和排期

- 大约 9 个段落 × 2–3 个片段 × 3 版 ≈ **60–80 次生成**。先用 Veo Fast 模式试镜头运动和构图，定稿的镜头再用 Quality 模式重新生成。每次生成要花多少积分、每月套餐有多少积分，以 Flow 界面显示为准。
- 排期（约 1–1.5 周，可以和商店页准备同时进行）：
  1. 第 1 天：定旁白稿，做 9 个段落（序幕 + 7 段 + 尾声）的定调图
  2. 第 2–5 天：逐段生成视频片段，粗排
  3. 第 6 天：生成 TTS 旁白，用 Suno 做配乐
  4. 第 7 天：精剪、混音、加字幕和时代标题，导出完整版和 60–90 秒的预告版

## 8. AI 内容披露

已记在 `docs/ai-assets.md`：片头视频（Google Flow）和旁白（Gemini TTS，预置音色）各一行。
