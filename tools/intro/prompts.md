# 片头动画 — Google Flow 提示词

计划和分镜见 `docs/intro-cinematic.md`。每个段落先生成一张**定调图**（图像模型，16:9），再用"Frames to Video"以定调图为首帧生成第一个 8 秒片段；之后的片段用上一个片段的最后一帧作首帧（或 Extend），转场片段同时给首帧和尾帧（下一段的定调图）。

## 统一风格块（每个视频提示词末尾都加）

```
Continuous single-take nature documentary shot, photorealistic, cinematic lighting, shallow depth of field, slow smooth camera movement, scientifically accurate prehistoric life, 16:9, no text, no captions, no people, no dialogue, no narration
```

尾声用另一个（有人物）：

```
Continuous single-take museum documentary shot, photorealistic, cinematic lighting, shallow depth of field, slow smooth camera movement, 16:9, no text, no captions, one person only, no dialogue, no narration
```

## 统一风格块（定调图）

```
Photorealistic cinematic film still, nature documentary, 16:9 wide shot, natural lighting, shallow depth of field, scientifically accurate prehistoric life, no text, no people
```

---

## 序幕 · 前寒武纪（0:00–0:14，2 个片段）

**定调图**
```
The young Earth seen from low orbit 4 billion years ago: dark oceans, glowing volcanic island chains, towering thunderstorms lit by lightning, no green anywhere. + 定调图风格块
```

**P-1**（首帧 = 定调图）
```
Slow push-in from low orbit toward the young volcanic Earth; the camera descends through a thick layer of storm clouds lit from inside by lightning. Distant thunder and wind. + 统一风格块
```

**P-2**（接 P-1 末帧）
```
The camera breaks through the clouds over a vast empty grey-green ocean with steaming volcanic islands on the horizon, dives toward the waves and plunges under the surface; a cloud of fine sediment drifts and slowly clears into bright, sunlit shallow water. Ocean roar, then muffled underwater sound. + 统一风格块
```

## 1 · 寒武纪（0:14–0:30，2 个片段）

**定调图**
```
A sunlit Cambrian reef 520 million years ago: sponges and archaeocyathid reef mounds, small Olenellus trilobites on the sea floor, a large Anomalocaris swimming in the blue water above. + 定调图风格块
```

**C-1**
```
The camera glides forward over the sunlit Cambrian reef. Small Olenellus trilobites crawl across sponge-covered rocks. A large Anomalocaris with two spiny frontal appendages and rippling side flaps swims past close to the lens. Ambient underwater sound only. + 统一风格块
```

**C-2**（尾帧 = 段落 2 定调图）
```
The camera turns to follow a straight-shelled orthocone nautiloid jetting upward through the water toward the bright surface, joining a school of other nautiloids. Ambient underwater sound only. + 统一风格块
```

## 2 · 奥陶纪–志留纪（0:30–0:44，2 个片段）

**定调图**
```
Ordovician shallow sea: a school of long straight-shelled nautiloids over a meadow of crinoids and bryozoans, sunlight rippling through clear water. + 定调图风格块
```

**O-1**
```
The camera rises with the school of straight-shelled nautiloids over crinoid meadows toward the sunlit surface; the water gets shallower and brighter. Ambient underwater sound. + 统一风格块
```

**O-2**
```
The camera breaks through the water surface at a rocky Silurian shoreline: low tufts of the first tiny land plants (Cooksonia) and green mats on wet rocks, a bare landscape beyond, soft waves. Then the camera dips back under the water. Waves and wind. + 统一风格块
```

## 3 · 泥盆纪（0:44–1:00，2 个片段）

**定调图**
```
Devonian sea: an armoured placoderm Dunkleosteus with bony head plates and blade-like jaws cruising in green-blue water. + 定调图风格块
```

**D-1**
```
Underwater, an enormous Dunkleosteus glides toward the camera and opens its bony, blade-edged jaws, then turns away. Deep muffled underwater sound. + 统一风格块
```

**D-2**
```
In a shallow, weedy Devonian stream mouth, a lobe-finned fish with sturdy fins (Tiktaalik-like) props itself up and slowly lifts its flat head above the water surface; the camera rises with it across the waterline into humid air with early fern-like plants. Water lapping, insects. + 统一风格块
```

## 4 · 石炭纪 → 二叠纪（1:00–1:18，3 个片段）

**定调图**
```
A dense Carboniferous coal swamp forest: giant Lepidodendron scale trees and tree ferns in humid mist, a huge Meganeura dragonfly in flight. + 定调图风格块
```

**K-1**
```
The camera follows a giant Meganeura dragonfly weaving between the tall scale-trees of a misty Carboniferous swamp forest, rising toward the canopy. Wing buzz, dripping water. + 统一风格块
```

**K-2**
```
The camera rises above the forest canopy; in a seamless time-lapse the green swamp dries out and turns into a vast red Permian desert of Pangaea. On a rock in the foreground a Dimetrodon with a tall sail stands in the sun. Wind. + 统一风格块
```

**K-3**
```
Wide shot of the red Permian desert; only distant volcanoes far away on the horizon erupt, the ground near the camera stays completely still (no bulging, no uplift, no new mountains rising); a wall of dark ash rolls across the landscape toward the camera until it fills the whole frame. Deep rumble, no birdsong. + 统一风格块
```

第一版让地面隆起成火山，看起来很怪，已用上面的提示词重做（2026-12-07）。

## 5 · 三叠纪–侏罗纪（1:18–1:36，2 个片段）

**定调图**
```
Jurassic river valley with conifer and cycad forest, a herd of long-necked sauropods (Brachiosaurus and Diplodocus-like) migrating along the river at golden hour. + 定调图风格块
```

**J-1**（首帧 = K-3 末帧的灰黑画面）
```
The dark ash slowly clears and sunlight breaks through; in a recovering Triassic landscape of ferns and conifers, small agile early dinosaurs (Coelophysis) run past the camera. Birds-free soundscape, wind, footsteps. + 统一风格块
```

**J-2**
```
The camera rises steadily to reveal a herd of enormous long-necked sauropods migrating along a wide Jurassic river valley; it climbs alongside the neck of the nearest sauropod toward the sky. Deep footsteps, distant calls. + 统一风格块
```

## 6 · 白垩纪（1:36–1:50，2 个片段）

**定调图**
```
Late Cretaceous plain with early flowering magnolia trees: a Triceratops faces a Tyrannosaurus rex, tense standoff, dramatic sky. + 定调图风格块
```

**R-1**
```
On a Late Cretaceous plain dotted with flowering magnolia trees, a Triceratops lowers its horns as a Tyrannosaurus rex steps forward; the camera circles slowly around the standoff. Low growls, wind. + 统一风格块
```

**R-2**
```
Both dinosaurs look up as a bright fireball streaks across the sky; the camera tilts up to follow it to the horizon, where a blinding white flash fills the entire frame. Rising roar, then silence. + 统一风格块
```

## 7 · 古近纪 → 第四纪（1:50–2:06，2–3 个片段）

**定调图**
```
Ice Age tundra in a blizzard: a herd of woolly mammoths walking through deep snow. + 定调图风格块
```

**Q-1**（首帧 = 纯白画面）
```
The white light fades into a green grassland under a clear sky with early mammals grazing; in a seamless time-lapse the seasons speed up, the grass turns gold, then snow falls and covers everything into an icy tundra. Wind changing over time. + 统一风格块
```

**Q-2**
```
A herd of woolly mammoths walks through a blizzard on the tundra; an old mammoth slows, kneels and lies down in the snow, and the snow slowly covers it. Howling wind. + 统一风格块
```

**Q-3**（尾帧 = 全黑）
```
The camera sinks down into the snow over the buried mammoth, then down through a fast time-lapse of sediment layers forming, rock strata passing upward, until everything goes dark. Deep muffled rumble. + 统一风格块
```

## 尾声 · 现代博物馆（2:06–2:30，3 个片段）

**定调图**
```
A quiet natural history museum gallery at evening: lit glass display cases with a trilobite fossil, an Anomalocaris fossil, a Dunkleosteus skull, a Dimetrodon skeleton and a Triceratops skull; a paleontologist in a work apron seen from behind holding a fossil mammoth molar. Photorealistic cinematic film still, 16:9, warm museum lighting, shallow depth of field, no text.
```

**E-1**（首帧 = 全黑）
```
Darkness, then the lid of a wooden specimen box opens above the camera and warm light pours in. Gloved hands of a modern paleontologist carefully lift out a fossil woolly mammoth molar and a section of tusk. Soft room tone only. + 尾声风格块
```

**E-2**
```
The camera rises with the fossil molar and slowly pulls back to reveal a quiet natural history museum gallery; behind the paleontologist, lit glass display cases hold a trilobite fossil, an Anomalocaris fossil, a Dunkleosteus skull, a Dimetrodon skeleton and a Triceratops skull. The paleontologist is seen from behind and in profile. Soft room tone only. + 尾声风格块
```

**E-3**
```
The camera keeps pulling back slowly down the length of the museum gallery, the paleontologist small in the distance among the glowing display cases, the image gently darkening toward the end. Soft room tone only. + 尾声风格块
```

E-3 最后 4–6 秒在剪辑时淡出，接 logo 和游戏名 NATURAL HISTORY。

---

## 过渡镜头 T1–T5（一镜到底）

第一版各段之间仍有跳变，所以用"首帧 + 尾帧"各生成一段 8 秒的过渡，替换原来每段的第二个片段：首帧是上一片段在 7.96 秒处的画面（在 Flow 编辑器里点时间轴定位后用 Save frame 保存；用脚本改 `video.currentTime` 不会移动编辑器的播放头，存下来的会是第 0 秒），尾帧是下一段的定调图。

所有过渡都加：
```
one continuous single take with continuous camera movement, no cuts, no dissolves, no fades, the first and last frames must match exactly, photorealistic nature documentary, no text, no people, no dialogue, no narration, no birds and no birdsong
```

| 片段 | 首帧 → 尾帧 | 提示词 |
|---|---|---|
| T1 | P-1 @7.96 → 寒武纪定调图 | The camera glides low over the stormy grey ocean past the volcanic coast, dives through the waves under the surface, the water clears and brightens and the camera arrives over the sunlit Cambrian reef with the Anomalocaris. Ocean roar, then underwater ambience. |
| T2 | C-1 @7.96 → 奥陶纪定调图 | The camera follows a straight-shelled nautiloid as it swims past; more nautiloids join and the reef gives way to a crinoid meadow under a school of nautiloids. Underwater ambience. |
| T3 | O-1 @7.96 → 泥盆纪定调图 | The camera rises to break the surface for a moment at a bare rocky shoreline with tiny first land plants, then dips back down into deeper green-blue water where an armoured Dunkleosteus approaches. Waves, then underwater ambience. |
| T4 | D-1 @7.96 → 石炭纪定调图 | The camera swims toward bright weedy shallows, a lobe-finned fish lifts its head above the water, the camera rises with it across the waterline into a misty coal-swamp forest of giant scale trees where a giant dragonfly flies. Water, insects buzzing, no birds. |
| T5 | 侏罗纪定调图 → 白垩纪定调图 | The camera flies slowly forward over the sauropod river valley; the forest thins and early flowering magnolia trees appear as the camera descends onto the open plain where the Triceratops faces the Tyrannosaurus rex. Wind, distant calls, no birds. |

T5 从侏罗纪定调图（也就是 J-2 的第一帧）开始，所以它替换掉 J-2，接在 J-1 后面。剪辑顺序见 `make_intro.swift`。
