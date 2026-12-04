# 提示词编译器 · 一句话 → 一张 4K 图

> 目标：用户说"雪夜里一盏便利店灯"，不追问任何问题，直接产出一张命中风格、可当 4K 壁纸的图。
> 这份文件是操作手册，不是灵感集。**按顺序执行，不要跳步。**

⚠️ 第 3 节里标了 **[实测校正]** 的地方，是踩过坑写下的：按直觉写会翻车，按这里的写法才对。

---

## 第 1 节 · 抽变量（30 秒内做完，不要提问）

从用户那句话里只抽 5 个变量。抽不到就用默认值，**绝不为缺失变量反问**。

| 变量 | 从哪抽 | 默认值 |
|------|--------|--------|
| **母题** `subject` | 名词：海 / 雪山 / 树 / 花 / 公路 / 加油站 / 月亮 / 房间 / 人 | 一片开阔水面 |
| **光位** `light` | "夜深 / 黄昏 / 蓝调时刻 / 灯下 / 逆光" | 蓝调时刻，光源在画面内偏上方 |
| **明度档** `key` | "亮 / 暗 / 雾 / 空" | 蓝调中间调（不是深夜） |
| **超现实手法** `device` | "悬空 / 巨大 / 发光 / 倒影 / 倒置 / 漂浮" | 自发光化（最安全的一手） |
| **画幅** `ratio` | "壁纸 / 锁屏 / 手机 / 头图 / 横版" | 竖版 3:4 → 4K 2160×2880 |

**抽不到就默认，这是硬规则。** 50 张样本里没有一张需要靠追问才能定下来——它们全部是"一个母题 + 一个发光点 + 大空域"。

---

## 第 2 节 · 选配方（7 选 1）

按 `显式主体 > 介质 > 情绪` 的优先级匹配。**一句话只用一个配方，不允许混。**

| # | 配方 | 触发词 | 画面骨架 | 样本依据 |
|---|------|--------|---------|---------|
| **01** | **蓝调地平线**（默认） | 海 / 湖 / 雪原 / 城市 / 山 / 公路 / 黄昏 / 辽阔 | 地平线压在下 1/3 或上 1/4，一条亮带（水面反光或余晖）横贯 | 12, 22, 24, 37 |
| **02** | **孤独光源** | 加油站 / 便利店 / 小屋 / 路灯 / 咖啡馆 / 车站 / 帐篷 | 70% 空的原野，人造发光体只占 2%–5%，暖光晕半径 ≤ 短边 1/6 | 05, 48, 49 |
| **03** | **发光植物** | 花 / 叶 / 蕨 / 铃兰 / 草丛 / 夜里开 | 几乎全暗，植物从下缘或单侧探入，花开处是零星冷白光点 | 14, 39 |
| **04** | **悬浮物** | 悬空 / 漂浮 / 吊着 / 失重 / 云在水里 | 大片单色背景，一个不该悬浮的物体静止在半空，投影缺失 | 44, 18 |
| **05** | **材质抽象** | 冰 / 晶体 / 丝绸 / 水波 / 玻璃 / 没有主体 / 极简 | 无主体，一种材质的连续起伏，5 阶明度分层 | 06, 15, 03 |
| **06** | **巨大天体** | 月亮 / 星球 / 银河 / 宇宙 / 星空 | 天体直径占画面宽度 60%–85%，成为"一堵墙" | 18, 43 |
| **07** | **克莱因蓝** | 时装 / 大片 / 设计感 / 人像 | 单色克莱因蓝满版，白与肤色是唯一例外 | 00, 42 |

**冲突处理**：
- 有"雪"且有人造物 → 02；有"雪"无人造物 → 01
- 有"月亮"且月亮是主角 → 06；只是背景 → 01
- 人必须是剪影/标尺 → 01 或 02（写 `a figure reduced to a 12-pixel silhouette`）；人穿蓝衣或身体是蓝的 → 07

---

## 第 3 节 · 编译（严格按此 8 段顺序，不增不减）

图片模型对**前面的词**更敏感。顺序错 = 风格散。

```
[1 画幅与摄影语言]
vertical 3:4 frame, medium-format digital, 35mm equivalent, deep focus, no distortion,

[2 母题与尺度]
<subject>, occupying <N>% of the frame, positioned <位置>,

[3 构图]
horizon line at <N>% from the bottom, <上部/下部> is an unbroken single-color field covering <N>% of the canvas,
foreground silhouette entering from <角/边> at the very edge, <引导线> leading into depth,

[4 明度key + 光]（这一段最容易写错，见下方校正）
the frame sits in blue hour, not deep night, <材质> still holds visible blue-grey tone,
single light source located <位置>, light comes from inside the frame not from the side,
the bright zone must burn to near-white #FFFFFF while the rest stays blue shadow,
everything else is silhouette with a thin rim of light along one edge, soft bloom, no hard shadow, no second light source,

[5 色]
palette locked to a single blue hue between 195 and 230 degrees: deep navy #0A1B2E in the shadows, blue-hour #1E5A96 in the mid-tones, cold white #BFDEFF only in the glow,
one small warm accent #FF9E5E no larger than 3% of the frame,
no purple, no teal-green, no magenta,

[6 材质与空气]
<材质描述>, atmospheric haze dissolving the far distance, fine film grain, gentle highlight rolloff,

[7 超现实手法]（只写一个）
<device>,

[8 排斥]（原样照抄，一字不改）
no text, no watermark, no logo, no UI, no phone mockup, no faces, no cartoon, no 3D render plastic sheen, no HDR halo, no oversaturation, no rainbow gradient, no busy detail, no collage, no split screen, no daylight
```

### 3.1 **[实测校正] 不要写"暗场百分比"**

三个真实失败案例（同一句话，只改这一段）：

| 写法 | 结果 | mean_v | 最亮 1% 亮度 |
|------|------|--------|-------------|
| `80% of the frame in near-black #05060F` | 整张压成灰黑泥，门禁 FAIL | 0.168 | 0.488 |
| `deep navy field occupying 75%` | 稍好，仍然闷 | 0.219 | 0.507 |
| **`the frame sits in blue hour, not deep night, snow still holds visible blue-grey tone`** | 一次过 | **0.412** | **0.785** |

原因：模型把"暗场 80%"理解成**整图降低曝光**，于是最亮的那块也跟着变暗——"小亮块压大暗场"直接失效。
**正确的写法是描述"key（中间调在哪一档）"，而不是"暗部占多少"。** 暗是结果，不是指令。

样本本身也证明这点：50 张的平均明度是 **0.55**，中位 0.58——它们一点都不黑，黑的是"亮块以外的地方"。

> `palette.md` 第 3 节的结构示范已同步改成本写法。任何形如"暗场占 75%"的提示词片段都是旧版本，见到就删。

### 3.2 **[实测校正] 用"最亮 1% 必须烧到近白"代替"高对比"**

写 `high contrast` 没用；写 `the bright zone must burn to near-white #FFFFFF while the rest stays blue shadow` 有用。
判断标准是脚本里的 `top1_bright`（最亮 1% 的平均明度）≥ 0.55；低于它，画面就是"灰糊"，不是"黑丝绒上的一颗珠子"。

### 3.3 常量与变量

**永远照抄的常量串**（改写就会漂）：

- 光：`single light source located inside the frame, light comes from within not from the side, everything else is silhouette with a thin rim of light`
- 色：`palette locked to a single blue hue between 195 and 230 degrees`
- 排斥：第 [8] 段整串

**必须替换的变量**：

| 占位 | 取值范围 | 备注 |
|------|---------|------|
| `<N>% of the frame` | 主体 2%–25%（01/02/03/06），40%–70%（04/05/07） | 超 30% 就从"辽阔"变"特写"，必须同步缩小空域 |
| `horizon line at <N>%` | 18%–35% 或 62%–78%，**不要 50%** | 亮点质心 0.46，但地平线从不切中 |
| `light located <位置>` | `upper third, slightly off-center` / `at the horizon, center` / `inside the subject itself` | 对应"天空是光源 / 地平线是光源 / 自体发光" |

---

## 第 4 节 · 三套即用模板（复制即改，已实测通过）

### 模板 1 · 02 孤独光源 ✅ 实测 mean_v 0.41 / top1 0.79

```
vertical 3:4 frame, medium-format digital, 35mm equivalent, deep focus,
the frame sits in blue hour, not deep night: the snowfield still holds visible blue-grey tone, not black,
a single small roadside store standing alone on the snowfield, occupying 4% of the frame, positioned slightly below center,
horizon line at 26% from the bottom, a wide band of pale blue-white sky light along the horizon, this band is the brightest zone,
two faint tyre tracks curving in from the lower right edge,
the store windows are warm #FF9E5E and burn bright, the snow around them catches a pool of warm light and lifts toward near-white,
single light source inside the frame, no side light, no hard shadow,
palette locked to a single blue hue between 195 and 230 degrees, deep navy in the foreground shadow, blue-hour #1E5A96 across the snow, cold white #BFDEFF in the horizon band and the glow, warm accent confined to the window glow at 3% of the frame, no purple, no teal, no magenta,
fine film grain, gentle highlight rolloff, hazy far distance,
the warm pool of light spills twenty meters onto the snow, further than its source could reach,
no text, no watermark, no logo, no UI, no phone mockup, no faces, no cartoon, no 3D render plastic sheen, no HDR halo, no oversaturation, no rainbow gradient, no busy detail, no collage, no split screen, no daylight
```

### 模板 2 · 03 发光植物 ✅ 实测 mean_v 0.08 / top1 0.69

```
vertical 3:4 frame, 85mm equivalent, one crisp plane of focus, the rest falls into darkness,
a cluster of small wild flowers growing up out of darkness, each flower head no larger than 2% of the frame, scattered from the lower edge up to the middle of the frame,
the frame is mostly near-black #05060F with faint blue noise rather than pure void, a fern frond silhouette enters at the top edge,
each flower emits its own pale blue light #BFDEFF from inside the petals, the tips glow brightest and bloom softly, there is no other light source in the frame at all,
palette locked to a single blue hue between 195 and 230 degrees, deep navy in the shadowed leaves, cold white only at the flower tips, no warm accent, no purple, no teal, no magenta,
the glow falls off fast, the flowers light themselves but do not light the ground,
fine film grain, gentle highlight rolloff, the darkness holds a slight blue cast,
the flowers are lit from inside their own petals, which no flower does,
no text, no watermark, no logo, no UI, no phone mockup, no faces, no cartoon, no 3D render plastic sheen, no HDR halo, no oversaturation, no rainbow gradient, no busy detail, no collage, no split screen, no daylight, no visible lamp, no bokeh balls
```

> 03 配方是个例外：它**确实**该是近黑的（mean_v 0.05–0.36）。暗场配方不适用 3.1 的校正，但仍要保证花尖烧到近白。

### 模板 3 · 01 蓝调地平线

```
vertical 3:4 frame, medium-format digital, 45mm equivalent, deep focus,
the frame sits in blue hour, not deep night, the water still holds a visible blue sheen,
a calm open sea, horizon line at 28% from the bottom, the upper 70% is an unbroken graded field from #1E5A96 to #0A1B2E with no clouds,
a thin band of reflected light along the water at the horizon, this band is the brightest zone and burns to near-white,
a dark headland silhouette entering from the lower left edge,
single light source at the horizon, slightly left of center, light comes from within the frame not from the side, everything else is silhouette with a thin rim of light along one edge, soft bloom, no hard shadow,
palette locked to a single blue hue between 195 and 230 degrees, deep navy in shadows, cold white #BFDEFF only in the glow, one warm accent #FF9E5E no larger than 2% of the frame,
atmospheric haze dissolving the far distance, fine film grain, gentle highlight rolloff,
the shoreline emits a faint cold light of its own,
no text, no watermark, no logo, no UI, no phone mockup, no faces, no cartoon, no 3D render plastic sheen, no HDR halo, no oversaturation, no rainbow gradient, no busy detail, no collage, no split screen, no daylight
```

---

## 第 5 节 · 出图与 4K

1. **生成**：`size` 取竖向最大档（`1536x2048` 优先），`quality` = high。**一次只出一张**，除非用户明确要"几张"。
2. **上采样到 4K**：
   ```bash
   python3 scripts/upscale_4k.py <输入图> <输出图> --long-edge 3840
   ```
   Lanczos → 反锐化 → 补细颗粒。三步缺一不可，纯 resize 会有塑料味。
   **不要在提示词里写 "8K / ultra detailed"**——模型会理解成堆细节，直接违反"空"。
3. **平台水印**：部分生成后端会在右下角打 `AI生成` 水印，提示词去不掉。交付时如实说明，并给出裁剪参数（水印区约在右下 12%×4%）。
4. **交付如实**：原生 1536×2048 + Lanczos 到 2880×3840（3:4）。不要称"原生 4K"。

---

## 第 6 节 · 出图后自检门禁

### 6.1 机器门禁（先跑，客观）

```bash
python3 scripts/check_style.py <图> --recipe <01-07>
```

| 指标 | 判定 | 不合格说明 |
|------|------|-----------|
| `blue_share` ≥ 0.45 | 软 | 近黑帧色相未定义会失真，需人工确认 |
| `warm_share` ≤ 0.12 | **硬** | 超了就是暖色成片，退化成日落片 |
| `top1_bright` ≥ 0.55 | **硬** | 最亮 1% 不够亮 = 没有"珠子"，加亮部，**不要加饱和** |
| `mean_v` 按配方 | **硬** | 见脚本内 `KEY_RANGE`：01/02 约 0.24–0.82，03 约 0.05–0.36，05/07 约 0.40–0.92 |
| `contrast` ≥ 0.10 | 软 | 03/06 合理落在 0.10–0.20 |
| `shadow_hue` 195–265° | 提示 | 暗部发褐/发绿 → 加 `the darkness holds a blue cast` |

门禁对 50 张真实样本的通过率是 **41/50（蓝主调子集 20/22）**，被拒的 9 张里 6 张是已排除的艺术史/画册帖。它只做旁证，不替代看图。

### 6.2 人眼门禁（必须真的看图，不能凭提示词想象）

| # | 检查项 | 通过标准 | 不合格 → 只改这一个变量 |
|---|--------|---------|----------------------|
| 1 | **单色** | 全图色相落在 195–240°，暖色面积 < 5% | 强化 `palette locked to a single blue hue`，删掉任何 "golden / orange sky" |
| 2 | **单光源** | 能指出光从哪来；没有第二个亮斑 | 补 `no second light source`，把光位写死 |
| 3 | **亮块真的亮** | 最亮处烧到近白，不是"灰亮" | 加 `must burn to near-white #FFFFFF`（见 3.2） |
| 4 | **空域是空的** | 大空域元素总数 ≤ 2（云、星、鸟各算一个） | 删装饰词，加 `unbroken field` |
| 5 | **只有一个超现实点** | 能一句话说出"哪里不对" | 删掉多余的超现实描写，只留一个 |
| 6 | **没有产品壳** | 无手机框、时间戳、文字、logo | 强化第 [8] 段 |

**改图规则**：不合格只允许改**一个**变量重出一次。两次不过就如实说"这张没压住"、指出哪条没过，让用户决定换不换配方——不要无限重试烧钱。

---

## 第 7 节 · 常见失败与对症

| 症状 | 原因 | 处方 |
|------|------|------|
| 灰糊、闷、像蒙了层雾 | 写了暗场百分比，整图被压暗 | 换成 `blue hour, not deep night`（3.1） |
| 太黑但没亮点 | 只写了"暗"，没写"亮到什么程度" | 加 `the bright zone must burn to near-white`（3.2） |
| 出来是"紫粉梦核" | 色相漂到 250°+ | 加 `no purple, no magenta`，把 hex 写进提示词 |
| 出来是"青绿极光" | 色相漂到 180° 以下 | 写 `195 to 230 degrees` 而不是 "blue" |
| 出来是"日落大片" | 暖色成了主色 | 暖色压到 3%，`dusk` 只留地平线一条窄带 |
| 画面太满、像插画 | 元素超过 3 个 / 缺 `unbroken field` | 删元素，主体缩到 10% 以下 |
| 暗部发褐、发脏 | 暗部色相没被约束 | `the darkness holds a blue cast`，删掉"warm shadow" |
| 雾感变整体模糊 | 把 haze 和 blur 混为一谈 | 只让远景区雾化，前景留 `one crisp plane in the foreground` |
| 出现 HDR 假光晕 | 模型默认审美 | 加强 `no HDR halo, gentle highlight rolloff` |
| 人出现了正脸 | 未禁脸 | `a figure reduced to a silhouette, face not visible` |
| 4K 后变糊/变塑料 | 上采样没补颗粒 | 跑 `upscale_4k.py`，不要用纯 resize |
