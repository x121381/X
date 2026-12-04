# X

用字符 `0` 拼出来的字母 X。25 行，单排笔画，每个 `0` 是竖长椭圆环。

**远看是一条连续的斜线，近看能分辨出每个 `0`。**

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./x-zeros-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./x-zeros-light.svg">
    <img src="./x-zeros-light.svg" alt="X made of zeros" width="300">
  </picture>
</p>

<p align="center">
  <img src="./x-zeros-card.svg" alt="X made of zeros" width="360">
</p>

---

## 怎么做到「远看是线、近看是 0」

两个相互拉扯的要求，靠**横纵分离**解决：

| 参数 | 值 | 作用 |
| --- | --- | --- |
| `stroke` | 1 | 笔画只占一排，远看才细 |
| `ring` | 0.68 | 横向压窄，0 之间留出空隙 → 近看能分辨 |
| `ring_y` | 3.30 | 纵向拉长，斜向相邻的 0 相接 → 远看连成线 |

判断相接的公式（沿对角线方向的椭圆支撑距离）：

```
gap = 相邻中心距 - 2 × sqrt((rx·ux)² + (ry·uy)²)
```

`gap ≤ 0` 时相邻的 0 在视觉上重叠，线就连起来了。当前配置 `gap ≈ -3.1px`，
略有重叠，远看是实线，近看仍是独立的椭圆环。

> 试过纯靠 `spread` 拉开间距，远看会变成虚线；也试过加粗笔画，远看成了色块。
> 只有「单排 + 竖长椭圆」这一组同时满足两个条件。

## 文件

| 文件 | 说明 |
| --- | --- |
| `x-zeros-light.svg` | 浅色主题，`#57606a`，颜色内联不依赖 `<style>` |
| `x-zeros-dark.svg` | 深色主题，`#b1bac4` |
| `x-zeros-adaptive.svg` | 单文件自动跟随深浅色（靠 `<style>` + media query） |
| `x-zeros-light-bg.svg` | 浅色 + 低透明度代码背景 |
| `x-zeros-dark-bg.svg` | 深色 + 代码背景 |
| `x-zeros-card.svg` | 深色圆角卡片 |
| `x-zeros-card-anim.svg` | 卡片版 + 逐字点亮 |
| `x-zeros-ascii.txt` | 纯文本版 |
| `variants/` | 其余六档 |
| `index.html` | GitHub Pages 预览页 |
| `gen_x.py` | 生成脚本 |

## 为什么分 light / dark 两个文件

**GitHub 渲染 README 里的 SVG 时会剥掉 `<style>` 块。** 所以靠
`@media (prefers-color-scheme: dark)` 写样式的单文件方案在 GitHub 上不生效。

绕开的办法是让 HTML 决定用哪张图 —— `<picture>` + `prefers-color-scheme`
由浏览器处理，在请求图片之前就完成判断：

```html
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./x-zeros-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./x-zeros-light.svg">
  <img src="./x-zeros-light.svg" alt="X made of zeros" width="300">
</picture>
```

两份文件都把 `fill="none" stroke="<色值>"` 写进每个 `<ellipse>`，完全没有
`<style>`，所以在 GitHub、GitHub Pages、本地浏览器里渲染一致。

## 背景层

`-light-bg.svg` / `-dark-bg.svg` 在字形后面铺了一层低透明度的代码文本
（`0xdeadbeef`、`for (i = 0; i < n; i++)`、`git commit` 等）：

| 参数 | 值 |
| --- | --- |
| 不透明度 | 0.20 |
| 高斯模糊 | 1.0 |
| 行数 | 26 |

背景层同样只用 presentation attribute，GitHub 上有效。

## 配色

| 用途 | 色值 |
| --- | --- |
| 浅色主题 | `#57606a` |
| 深色主题 | `#b1bac4` |
| 卡片版渐变 | `#d0d7de → #adbac7 → #8b949e` |

换色：`python gen_x.py --palette mono`（纯黑白）或 `--palette green`（贡献图绿）。

## 自己改

```bash
python gen_x.py                              # 重生成默认档
python gen_x.py --all                        # 重生成全部档位
python gen_x.py --ring 0.72 --ring-y 2.9     # 微调字形比例
python gen_x.py --stroke 3                   # 加粗笔画（远看会变粗线）
python gen_x.py --spread 1.2                 # 横向拉开间距（远看会变虚线）
python gen_x.py --verify                     # 渲染并报告四周留白
```

主要参数：

- `--rows` 行数，默认 25
- `--step` 每下行横向平移列数，控制宽窄，默认 2
- `--stroke` 笔画宽度（连续 0 的个数），默认 1
- `--ring` / `--ring-y` 字形横向 / 纵向比例，默认 0.68 / 3.30
- `--spread` / `--spread-y` 横向 / 纵向格距倍数，默认 1.0

## 原理

第 `r` 行的笔画中心横向偏移 `round(|r - cy| × step)` 列，两条对角线各画
`stroke` 个 `0`。偏移量取整后每行严格等差，笔画宽度恒定不抖动。

每个 `0` 画成 `<ellipse fill="none" stroke="...">`，`rx` / `ry` 分别由
`ring` / `ring_y` 决定。用几何图形而不是 `<text>0</text>`，是因为 GitHub 的
渲染环境字体回退后 advance 不是 0.6em，逐字定位会互相重叠糊成一团。

## 维护

```bash
python gen_x.py --all --verify   # 重新生成 + 渲染自检
python make_readme.py            # 由 ASCII 文件重拼 ASCII.md
python check_readme.py           # 校验内嵌 ASCII 与文件逐字一致
python make_index.py             # 重建 index.html
```

## License

MIT
