# blue-surreal-pic-design

> 一句话，出一张冷蓝超现实的 4K 图。不是提示词模板，是一套从 50 张真实样本里量出来的**决策规则**。

一个用于 AI 图像生成的风格 Skill（Claude Code / WorkBuddy 等 agent 可直接加载）。你给一句场景，它编译提示词、出图、跑客观门禁、上采样到 4K，全程不追问。

![lonely beacon](examples/02-lonely-beacon.jpg)
![glow flora](examples/03-glow-flora.jpg)

<sub>上面两张是本文档作者用同一句「雪原上最后一家便利店」和「夜里自行发光的花」实际生成并跑过门禁的图，非样本搬运。</sub>

---

**English TL;DR** — A style skill for generating cold-blue surreal images (blue hour + exactly one impossible detail). Distilled from 50 real Xiaohongshu posts via programmatic color quantization, composition statistics, and frame-by-frame inspection — not from one designer's taste. Ships 6 mental models, 7 recipes, an 8-slot prompt compiler, and an objective `check_style.py` gate calibrated on the sample set. MIT licensed, covers excluded.

---

## 它蒸馏了什么

在小红书搜「蓝调超现实主义」，取默认综合排序前 50 条，然后：

1. 下载 50 张封面 → 6 色量化 + HSV 统计（蓝占比、暗部、浅色、对比度）
2. 计算构图统计（三分区亮度、亮点质心、暗部质心、左右亮度偏置）
3. 24 张逐张目视（2×2 高清拼图），按画面性质分类
4. 把数字和目视结论对齐，只保留两边都成立的部分

**先说一个诚实的前提**：50 条里只有约 **34 条真的属于这个风格**。约 20% 是壁纸贩售页（手机模型 + 9:41 时间戳），约 12% 是艺术史/画册帖（马格里特、达利、米罗、克莱因蓝产品图，暖色、多色）。这些在 `references/research/01-visual-analysis.md` 里显式标为排除项 —— 风格判断只用剩下 34 条。把它们混进去，会得到一个"什么都是"的风格。

## 三条只能靠量出来的规则

这三条是这套 skill 和"再加个蓝色滤镜"的区别所在。

| 事实（50 样本实测） | 推出的规则 |
|---|---|
| 左右亮度偏置 **0.504**，几乎完全对称 | **没有侧向主光**。光只能在画内：天空本体 / 地平线 / 物体自体。禁侧光、禁补光、禁两侧轮廓光 |
| 最亮 5% 只占 **9.4%** 面积，明度对比却达 **0.65** | 「黑丝绒上的一颗珠子」：光是小面积高密度的存在，其余退成剪影。要更戏剧 → **让亮块更亮**，不是加饱和 |
| 色相桶权重 **210–225° : 9.48 / 195–210° : 5.86 / 225–240° : 2.76** | 蓝是 **195–240° 的 45° 窗口**，不是"一种颜色"。出窗即变质：<185° 变青绿极光，>250° 变紫粉梦核 |

第四条更微妙，也是最容易做错的一条：

> **"暗"是结果，不是指令。** 实测三次：提示词里写 `80% 的暗场` / `near-black field`，模型会理解为"整图降曝光"，连亮块一起压暗 —— `top1_bright` 从 0.785 掉到 0.488，画面变成灰糊。正确做法是描述 **key 在哪一档** + **亮块要烧到多亮**。50 张样本平均明度是 **0.55**，它们一点都不黑；黑的是"亮块以外的地方"。

这条禁令在 SKILL.md 里出现了两次，因为它值 3 张废图。

## 安装

```bash
git clone https://github.com/LAY177/blue-surreal-pic-design.git \
  ~/.workbuddy/skills/blue-surreal-pic-design

# Claude Code 用户改路径即可：
#   ~/.claude/skills/blue-surreal-pic-design

pip install -r requirements.txt
python3 ~/.workbuddy/skills/blue-surreal-pic-design/scripts/fetch_covers.py
```

`fetch_covers.py` 只在你想复现统计或做回归测试时需要 —— 50 张样本封面属于各自作者，本仓库不分发（见 `.gitignore`），脚本按 `00-search-raw.json` 里记录的 URL 重新拉一遍。远程 URL 可能过期，失败不影响使用：统计结果 JSON 已经提交在仓库里。

不想装成 skill 也能用：`references/prompt-compiler.md` 本身就是一份可手抄的提示词手册，`SKILL.md` 是要点速查。

## 用法

对 agent 说一句就行：

```
一张雪原上最后一家便利店的图
月亮大得不合理，悬在麦田上方
夜里自行发光的铃兰，特写
```

零追问契约：**不反问主体、画幅、明暗、要不要加星星**。默认竖版 3:4、4K、1 张、无文字、色相锁 195–240°、蓝调中间调（不是深夜）。只有你主动改口才改。

出图后的客观门禁：

```bash
python3 scripts/check_style.py out.jpg --recipe 02
python3 scripts/upscale_4k.py out.jpg out-4k.jpg --long-edge 3840
```

`check_style.py` 的阈值不是拍脑袋定的，是 50 个样本蓝主调子集（n=21）的分位数（p05/p25/med/p75/p95），并且**按配方分档判 `mean_v`** —— 用同一套明度区间去判 `02 孤独光源`（0.40–0.60）和 `03 发光植物`（0.06–0.25），只会把好图"修"成坏图。

门禁在真实样本上的表现：**任配方通过 41/50**，蓝主调子集 **20/22**。被拒的 6 张正是那批艺术史帖 —— 也就是说这条门禁在替我们做风格边界判定，而不只是判"图好不好看"。

## 七套配方

| 配方 | 一句话里出现 | 画面 |
|---|---|---|
| 01 · 蓝调地平线（默认） | 海 / 湖 / 雪原 / 山 / 城市 / 辽阔 / 黄昏 | 地平线偏侧，大空域单色渐变，一条亮带横贯 |
| 02 · 孤独光源 | 加油站 / 便利店 / 小屋 / 路灯 / 车站 / 帐篷 | 70% 空野 + 一个 2%–5% 的暖光小建筑 |
| 03 · 发光植物 | 花 / 叶 / 蕨 / 铃兰 / 夜里开 | 整体近黑场（提示词写 `mostly near-black`，不写百分比），花自体内透出冷白光 |
| 04 · 悬浮物 | 悬空 / 漂浮 / 失重 / 吊着 / 云在水里 | 单色背景 + 一个不该悬空的物体静止在半空 |
| 05 · 材质抽象 | 冰 / 晶体 / 丝绸 / 水波 / 玻璃 / 无主体 | 全画面一种材质的连续起伏，5 阶明度 |
| 06 · 巨大天体 | 月亮 / 星球 / 银河 / 宇宙 | 天体占宽度 60%–85%，成为"一堵墙" |
| 07 · 克莱因蓝 | 时装 / 大片 / 设计感 / 人像 | 单色克莱因蓝满版，白与肤色是唯一例外 |

选配方的优先级：`显式主体 > 介质 > 情绪`。有雪有人造物 → 02；有雪无人造物 → 01；月亮是主角 → 06。

## 目录

```
SKILL.md                        入口：零追问契约、工作流、6 个心智模型、决策启发式
references/
  prompt-compiler.md            8 段式提示词编译器 + 7 套配方 + 6 条人眼门禁 + 对症修改表
  palette.md                    5 阶明度阶梯、3 条明度结构 A/B/C、暖色例外规则
  research/
    00-search-raw.json          50 条原始清单（note id / 标题 / 作者 / 点赞 / 封面 URL）
    01-color-stats.json         50 样本 × 6 色量化 + HSV 统计
    02-composition-stats.json   三分区亮度、亮点质心、暗部质心、左右偏置
    01-visual-analysis.md       逐张目视分析 + 四类分组 + 排除项说明
scripts/
  fetch_covers.py               按 URL 重建本地样本集
  analyze_covers.py             量化取色 + contact sheet
  analyze_composition.py        构图与光位统计
  check_style.py                出图门禁（按配方分档，阈值来自样本分位数）
  upscale_4k.py                 Lanczos + 反锐化 + 补颗粒
examples/                       两张实测 4K 成图
```

## 自我验证记录

这个 skill 不是写完就交的。同一句话跑了 4 版，配方 03 跑了 1 版，逐版跑门禁：

| 版本 | 关键改动 | mean_v | top1_bright | 门禁 | 人眼 |
|---|---|---|---|---|---|
| v1 | 初版，写"75% 暗场" | 0.219 | 0.507 | FAIL | 氛围对，但闷、无亮点 |
| v2 | 加地平线亮带 | 0.207 | 0.789 | FAIL | 亮块有了，整体仍黑 |
| v3 | 改"80% near-black" | 0.168 | 0.488 | FAIL | 更糟：整图降曝光 |
| **v4** | **改"blue hour, not deep night"** | **0.412** | **0.785** | **PASS** | 命中，可交付 |
| 03 | 发光植物（暗场配方） | 0.082 | 0.689 | PASS | 命中样本 14 的气质 |

结论写回了 `references/prompt-compiler.md` 第 3.1 / 3.2 节。

## 诚实边界

- **不适合热闹**：50 张样本里没有一张是多人、多物、多色。元素超过 3 个，这个风格就散。
- **不适合白天**：最亮的那批样本仍是"蓝调时刻的亮"，不是正午光。硬套会变成普通风景照。
- **不适合表达温暖**：暖色只能以 <5% 的点/条出现，做不了节庆、团圆、烟火气。
- **不适合信息层**：样本里的文字全是壁纸时间戳和账号水印（产品壳），不是风格。带排版需求请走别的 skill。
- **分辨率诚实**：生成模型原生约 1.5K–2K 长边，4K 是 Lanczos 上采样 + 补颗粒。不要对外称"原生 4K"，也不要在提示词里写 `8K ultra detailed`（模型会堆细节，直接毁掉"空"）。
- **水印**：部分生成后端会在右下角打 `AI生成` 水印，提示词去不掉，只能裁（约右下 12%×4%）。
- **不复刻具体艺术家**：提取的是公共视觉语法（蓝调时刻 + 超现实手法），不模拟任何在世艺术家的签名风格。有人点名某位艺术家时，应说明这是"近似的公共语法"。

## 数据来源与版权

- 平台：小红书，关键词「蓝调超现实主义」，默认综合排序前 50 条，2026-12-04 采集。
- 50 张封面图**属于各自作者**，本仓库**不分发**（`.gitignore` 已排除），仅在 `00-search-raw.json` 中以 note id / 作者 / 原链接的形式作为研究索引记录，用于说明统计口径可追溯。
- 本仓库的文本、代码与**派生统计数字**（色相分布、明度分位数等）以 MIT 授权。
- 生成图（`examples/`）由本文档作者使用 AI 生成，可自由参考。
- 如需用于商业项目，请自行确认生成平台的服务条款；本仓库只提供风格方法与工具。

## License

MIT © 2026 LAY177 (lay_qiu) — 见 [LICENSE](LICENSE)。
