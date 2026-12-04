# X

用字符 `0` 拼出来的字母 X。19 行，视觉比例 1.11 : 1，灰色。每个 `0` 是一个矢量椭圆环，不依赖字体。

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

<p align="center">
  <sub>纯文本版 —— 复制下面代码块即可粘贴到任何地方</sub>
</p>

```text
 00000                               00000
   00000                           00000
     00000                       00000
       00000                   00000
         00000               00000
           00000           00000
             00000       00000
               00000   00000
                 000000000
                   00000
                 000000000
               00000   00000
             00000       00000
           00000           00000
         00000               00000
       00000                   00000
     00000                       00000
   00000                           00000
 00000                               00000
```

---

## 预览页

打开 **<https://x121381.github.io/X/>** —— 七档比例实时切换，纯文本一键复制。

## 文件

| 文件 | 说明 |
| --- | --- |
| `x-zeros-light.svg` | 浅色主题用，固定色 `#57606a`，颜色内联不依赖 `<style>` |
| `x-zeros-dark.svg` | 深色主题用，固定色 `#b1bac4` |
| `x-zeros-adaptive.svg` | 单文件自动跟随深浅色（靠 `<style>` + media query） |
| `x-zeros-card.svg` | 深色圆角卡片 + 浅灰渐变字 |
| `x-zeros-card-anim.svg` | 卡片版 + 逐字点亮动画 |
| `x-zeros-card.png` | 794×744 横版海报 |
| `x-zeros-avatar.png` | 512×512 方形头像，无底板 |
| `x-zeros-ascii.txt` | 纯文本版 |
| `variants/` | 其余六档，每档五个文件 |
| `index.html` | GitHub Pages 预览页 |
| `gen_x.py` | 生成脚本 |

## 七档比例

宽高比 ≈ `step ÷ 2`，`step` 是每往下一行笔画横向平移的列数。

| 档位 | 行×列 | 宽高比 | step | 路径 |
| --- | --- | --- | --- | --- |
| **`std`（默认）** | 19×42 | 1.11 : 1 | 2 | 根目录 |
| `huge` | 25×55 | 1.10 : 1 | 2 | `variants/huge/` |
| `small` | 13×29 | 1.12 : 1 | 2 | `variants/small/` |
| `mid` | 19×50 | 1.32 : 1 | 2.5 | `variants/mid/` |
| `wide` | 19×60 | 1.58 : 1 | 3 | `variants/wide/` |
| `xwide` | 19×70 | 1.84 : 1 | 3.5 | `variants/xwide/` |
| `xxwide` | 19×78 | 2.05 : 1 | 4 | `variants/xxwide/` |

## 配色

默认灰色，取 GitHub 原生中性色：

| 用途 | 色值 |
| --- | --- |
| 浅色主题（`-light.svg`） | `#57606a` |
| 深色主题（`-dark.svg`） | `#b1bac4` |
| 单文件自适应（`-adaptive.svg`） | 上面两个值按 media query 切换 |
| 卡片版渐变 | `#d0d7de → #adbac7 → #8b949e` |

### 为什么分 light / dark 两个文件

**GitHub 渲染 README 里的 SVG 时会剥掉 `<style>` 块。** 所以靠
`@media (prefers-color-scheme: dark)` 写样式的 `-adaptive.svg` 在 GitHub 上
不生效，颜色会退回默认黑。

绕开的办法是让 **HTML** 决定用哪张图 —— `<picture>` + `prefers-color-scheme`
由浏览器处理，不经过 SVG 样式表：

```html
<picture>
  <source media="(prefers-color-scheme: dark)"  srcset="./x-zeros-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="./x-zeros-light.svg">
  <img src="./x-zeros-light.svg" alt="X made of zeros" width="300">
</picture>
```

`-light.svg` / `-dark.svg` 把 `fill="none" stroke="<色值>"` 写进每个
`<ellipse>` 的 presentation attribute，完全没有 `<style>`，所以在 GitHub、
GitHub Pages、本地浏览器里渲染结果一致。

`-adaptive.svg` 留给自己的站点用 —— 那边不会被剥样式，单文件更省事。

## 用法

GitHub README 里引用（跟随主题）：

```html
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)"  srcset="./x-zeros-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./x-zeros-light.svg">
    <img src="./x-zeros-light.svg" alt="X made of zeros" width="300">
  </picture>
</p>
```

不需要跟随主题时，直接用单张：

```html
<p align="center">
  <img src="./x-zeros-light.svg" alt="X made of zeros" width="300">
</p>
```

raw 直链：

```markdown
![X made of zeros](https://raw.githubusercontent.com/x121381/X/main/x-zeros-light.svg)
```

## 自己改

```bash
python gen_x.py                          # 重生成默认档（灰色，step=2，1.11:1）
python gen_x.py --all                    # 重生成全部七档
python gen_x.py --palette mono           # 纯黑白
python gen_x.py --palette green          # 贡献图绿
python gen_x.py --step 2.5               # 加宽到 1.32:1
python gen_x.py --step 2 --stroke 7      # 加粗，比例不变
python gen_x.py --rows 15 --step 2 --tag t15
python gen_x.py --verify                 # 渲染并报告四周留白
```

参数：

- `--rows` 行数，默认 19（偶数会自增到奇数，保证有正中一行）
- `--step` 每下行横向平移列数，**控制宽窄的唯一旋钮**，可传 2.5 / 3.5，默认 2
- `--stroke` 笔画宽度，即一行里连续 `0` 的个数，默认 5
- `--palette` 配色：`gray`（默认）/ `mono` / `green`
- `--glow` 卡片版加发光
- `--tag` / `--out` 输出前缀 / 目录

宽高比换算：`宽 = 列数 × 0.6`，`高 = 行数 × 1.2`（等宽字体 `0` 的 advance 约 0.6em，行高 1.2em）。

## 原理

从中心行出发，第 `r` 行的笔画中心横向偏移 `round(|r - cy| × step)` 列，两条对角线各画 `stroke` 个 `0`。偏移量取整后每行严格等差，笔画宽度恒定不抖动。

`step` 传半整数（2.5）时，相邻行的横向差在 2 和 3 之间交替，视觉上仍是等距斜线，但整体比例落在整数档之间，可以微调宽窄。

## 维护

```bash
python gen_x.py --all --verify   # 重新生成 + 渲染自检
python make_readme.py            # 由 ASCII 文件重拼 README
python check_readme.py           # 校验 README 内嵌图与文件逐字一致
python make_index.py             # 重建 index.html
```

`--verify` 会包一层 HTML 把图片钉成精确尺寸再截图（直接开 `.svg` 会被浏览器把视口高度截到内容高度，量出来不准），然后按背景色差异找字形包围盒。正常情况四周留白应当接近相等。

## License

MIT
