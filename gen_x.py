#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
用字符 0 拼出字母 X。

核心是整数步长：每往下一行，笔画精确横向平移 STEP 列。
用整数而不是浮点斜率，笔画宽度全程恒定，不会出现 3~6 个 0 忽宽忽窄的抖动。

  python gen_x.py                    默认档（19 行，step=4，约 2.0:1）
  python gen_x.py --all              额外生成 step=3/5 与短版
  python gen_x.py --step 5 --stroke 6  更宽更粗
  python gen_x.py --rows 15 --step 3 --tag t15
  python gen_x.py --verify           渲染并按原生尺寸报告四周留白

每档产出四个文件（<tag> 为前缀）：
  <tag>-adaptive.svg   透明背景，GitHub 浅色深绿 / 深色亮绿
  <tag>-card.svg       深色圆角卡片 + 绿色发光
  <tag>-card-anim.svg  卡片版 + 逐字点亮
  <tag>-ascii.txt      纯文本版
"""
from __future__ import annotations

import argparse
import math
import os
import random
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

FONT_STACK = (
    "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,"
    "'Liberation Mono',monospace"
)

# 等宽字体：0 的 advance ≈ 0.6em，行高按 1.2em 排
CW_RATIO = 0.6
LH_RATIO = 1.2

# 配色：light / dark 两套取自 GitHub 原生中性色，card 用深底板 + 字色渐变
PALETTES = {
    "gray": {
        "light": "#57606a",
        "dark": "#b1bac4",
        "mid": "#7d8590",
        "card_stops": ("#d0d7de", "#adbac7", "#8b949e"),
        "glow": "#adbac7",
        "card_bg": ("#0d1117", "#161b22"),
        "border": "#30363d",
    },
    "green": {
        "light": "#1f883d",
        "dark": "#39d353",
        "mid": "#2da44e",
        "card_stops": ("#7ee787", "#39d353", "#26a641"),
        "glow": "#39d353",
        "card_bg": ("#0d1117", "#161b22"),
        "border": "#30363d",
    },
    "mono": {
        "light": "#1f2328",
        "dark": "#e6edf3",
        "mid": "#6e7781",
        "card_stops": ("#ffffff", "#e6edf3", "#b1bac4"),
        "glow": "#e6edf3",
        "card_bg": ("#0d1117", "#161b22"),
        "border": "#30363d",
    },
}
DEFAULT_PALETTE = "gray"


# --------------------------------------------------------------------------
# 1. 网格：整数步长，笔画恒定
# --------------------------------------------------------------------------
def make_x(rows: int = 25, step: float = 2, stroke: int = 1,
           binary: bool = True) -> list[str]:
    """返回 rows 行字符串。

    step    每下行横向平移的列数 —— 决定 X 的宽窄。可传半整数（2.5 / 3.5），
            步长取整后笔画宽度依然恒定，只是相邻行的横向差在 2、3 之间交替，
            视觉上仍是等距斜线。
    stroke  笔画宽度（每行连续字符的个数）—— 决定粗细
    binary  笔画里用 0 / 1 交替填充，做出二进制的观感

    宽高比 ≈ step / 2：step 2 → 1.1:1，2.5 → 1.35:1，3 → 1.6:1，4 → 2.1:1
    """
    if rows < 3:
        rows = 3
    if rows % 2 == 0:
        rows += 1
    cy = (rows - 1) // 2
    max_off = int(round(cy * step))
    cols = max_off * 2 + stroke + 2
    cx = (cols - 1) / 2.0
    half = (stroke - 1) / 2.0

    out: list[str] = []
    for r in range(rows):
        off = int(round(abs(r - cy) * step))
        buf = [" "] * cols
        for center in (cx + off, cx - off):
            lo = int(round(center - half))
            for k in range(lo, lo + stroke):
                if 0 <= k < cols:
                    # 二进制：按 (行 + 列) 奇偶交替，斜线两侧也错开
                    buf[k] = "1" if (binary and (r + k) % 2) else "0"
        out.append("".join(buf).rstrip())
    return out


def visual_ratio(grid: list[str]) -> float:
    """屏幕上的实际宽高比。"""
    return (max(len(l) for l in grid) * CW_RATIO) / (len(grid) * LH_RATIO)


# --------------------------------------------------------------------------
# 2. 网格 -> SVG 节点
# --------------------------------------------------------------------------
def cell_centers(grid: list[str], font_size: float, spread: float = 1.0,
                 spread_y: float | None = None):
    """每个 0 的中心坐标 + 单元格宽高。

    spread   ：横向格距倍数。调大后同排的 0 之间拉开空隙，近看更分明。
    spread_y ：纵向格距倍数，默认跟 spread 一致。想让远看成线时把它压到 1.0
               以下（0 纵向相接），同时用 spread 把横向拉开。
    """
    if spread_y is None:
        spread_y = spread
    cw = font_size * CW_RATIO * spread
    lh = font_size * LH_RATIO * spread_y
    pts: list[tuple[float, float]] = []
    for i, line in enumerate(grid):
        y = i * lh + lh / 2
        for j, ch in enumerate(line):
            if ch in "01":
                pts.append((j * cw + cw / 2, y))
    return pts, cw, lh


def text_nodes(grid: list[str], *, font_size: float, animated: bool = False,
               total: int = 0):
    """<text> 版本：依赖字体，GitHub 的 camo 代理会字体回退导致重叠。"""
    pts, cw, lh = cell_centers(grid, font_size)
    parts: list[str] = []
    idx = 0
    for i, line in enumerate(grid):
        y = i * lh + lh * 0.78
        for j, ch in enumerate(line):
            if ch not in "01":
                continue
            x = j * cw + cw / 2
            if animated:
                delay = round((idx / total) * 1.6, 3) if total else 0
                parts.append(f'    <text class="z" style="animation-delay:{delay}s" '
                             f'x="{x:.2f}" y="{y:.2f}">{ch}</text>')
            else:
                parts.append(f'    <text x="{x:.2f}" y="{y:.2f}">{ch}</text>')
            idx += 1
    return "\n".join(parts), pts


def vector_nodes(grid: list[str], *, font_size: float, animated: bool = False,
                 total: int = 0, color: str | None = None,
                 spread: float = 1.0, ring: float = 1.0,
                 spread_y: float | None = None, ring_y: float | None = None,
                 slash: float = 0.0, led: bool = False):
    """斜杠零 / LED 点阵两种字形。

    GitHub 会把 README 里的 SVG 经 camo 代理渲染，字体回退后 advance 不是 0.6em，
    逐字定位的 <text> 会互相重叠糊成一团。用几何图形就没有这个问题。

    spread / spread_y：横向 / 纵向格距倍数。
    ring / ring_y    ：字形相对基础格距的比例，控制 0 的大小。
    slash            ：斜杠长度（相对椭圆半高），0 = 不画斜杠。
    led              ：LED 点阵风格 —— 0 画成一圈发光圆点，1 画成 LED 竖条。

    color 不为 None 时把颜色写进每个图形的 presentation attribute，
    完全不依赖 <style>（camo / 各种 Markdown 渲染器可能剥离样式表）。
    """
    pts, cw, lh = cell_centers(grid, font_size, spread, spread_y)
    if ring_y is None:
        ring_y = ring
    base_cw = font_size * CW_RATIO
    base_lh = font_size * LH_RATIO
    rx = base_cw * 0.38 * ring
    ry = base_lh * 0.33 * ring_y
    sw = font_size * 0.09 * min(ring, ring_y)
    p_color = color
    style_attrs = f'fill="none" stroke="{color}"' if color else ""
    parts: list[str] = []
    idx = 0
    # 按格点顺序取出对应字符（cell_centers 只回坐标，字符要按同样顺序重建）
    chars: list[str] = []
    for line in grid:
        for ch in line:
            if ch in "01":
                chars.append(ch)

    def led_zero(cx, cy, rw, rh, dot, col, glow):
        """LED 点阵零：一圈圆点，点外再套一层半透明光晕。"""
        out = []
        n = max(14, int(rw / dot * 2.2))
        for i in range(n):
            a = 2 * math.pi * i / n
            px = cx + rw * math.cos(a)
            py = cy + rh * math.sin(a)
            if glow:
                out.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" '
                           f'r="{dot * 2.0:.2f}" fill="{col}" '
                           f'fill-opacity="0.15"/>')
            out.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" '
                       f'r="{dot:.2f}" fill="{col}"/>')
        return "".join(out)

    def led_one(cx, cy, rw, rh, dot, col, glow):
        """LED 点阵一：竖列圆点 + 顶部斜点 + 底部两个角点。"""
        out = []
        n = max(6, int(rh / dot * 1.4))
        stem_x = cx - rw * 0.30
        for i in range(1, n):
            py = cy - rh + rh * 2 * i / n
            if glow:
                out.append(f'<circle cx="{stem_x:.2f}" cy="{py:.2f}" '
                           f'r="{dot * 2.0:.2f}" fill="{col}" '
                           f'fill-opacity="0.15"/>')
            out.append(f'<circle cx="{stem_x:.2f}" cy="{py:.2f}" '
                       f'r="{dot:.2f}" fill="{col}"/>')
        # 顶部斜起笔
        ang = math.pi * 0.75
        px = stem_x + rw * 0.42 * math.cos(ang)
        py = cy - rh * 0.78 + rh * 0.30 * math.sin(ang)
        out.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="{dot:.2f}" fill="{col}"/>')
        # 底部左右角点
        for sx in (-1, 1):
            px = cx + rw * 0.62 * sx
            py = cy + rh
            if glow:
                out.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" '
                           f'r="{dot * 2.0:.2f}" fill="{col}" '
                           f'fill-opacity="0.15"/>')
            out.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" '
                       f'r="{dot:.2f}" fill="{col}"/>')
        return "".join(out)

    for (x, y), ch in zip(pts, chars):
        anim = ""
        if animated:
            delay = round((idx / total) * 1.6, 3) if total else 0
            anim = f'class="z" style="animation-delay:{delay}s" '
        if led:
            # LED 点阵：字形外接盒按 0.38/0.33 的基础比例算
            rw = rx
            rh = ry
            dot = max(1.4, font_size * 0.10 * min(ring, ring_y))
            if ch == "1":
                body = led_one(x, y, rw, rh, dot, color or p_color, True)
            else:
                body = led_zero(x, y, rw, rh, dot, color or p_color, True)
            parts.append(f'    <g {anim}>{body}</g>')
            idx += 1
            continue
        elif ch == "1":
            # 1：实心轮廓 —— 竖干 + 左上斜起笔 + 底横线合为一个 path，
            # 用 fill 而不是 stroke，小尺寸下不会缩成点
            top = y - ry
            bot = y + ry
            t = sw * 2.6          # 笔画厚度
            stem_x = x - rx * 0.02
            half_w = rx * 0.90    # 底横线半宽
            # path：从底横线左端 → 右端 → 上到竖干右侧 → 沿竖干上行 →
            #        斜起笔折点 → 竖干左侧 → 闭合
            d = (
                f'M {x - half_w:.2f} {bot:.2f} '
                f'L {x + half_w:.2f} {bot:.2f} '
                f'L {x + half_w:.2f} {bot - t:.2f} '
                f'L {stem_x + t:.2f} {bot - t:.2f} '
                f'L {stem_x + t:.2f} {top + t * 2.4:.2f} '
                f'L {x - rx * 0.85:.2f} {top + ry * 0.46:.2f} '
                f'L {x - rx * 0.85:.2f} {top + ry * 0.46 + t * 1.5:.2f} '
                f'L {stem_x - t:.2f} {top:.2f} '
                f'L {stem_x - t:.2f} {bot:.2f} '
                f'L {x - half_w:.2f} {bot:.2f} Z'
            )
            fill_attrs = f'fill="{color}"' if color else ""
            parts.append(
                f'    <path {anim}{fill_attrs} d="{d}"/>'
            )
        elif slash > 0:
            # 斜杠零：椭圆环 + 穿心斜线
            dy = ry * slash
            dx = dy * 0.55
            parts.append(
                f'    <g {anim}>'
                f'<ellipse {style_attrs} cx="{x:.2f}" cy="{y:.2f}" '
                f'rx="{rx:.2f}" ry="{ry:.2f}" stroke-width="{sw:.2f}"/>'
                f'<line {style_attrs} x1="{x - dx:.2f}" y1="{y - dy:.2f}" '
                f'x2="{x + dx:.2f}" y2="{y + dy:.2f}" '
                f'stroke-width="{sw:.2f}"/></g>'
            )
        else:
            parts.append(
                f'    <ellipse {anim}{style_attrs} cx="{x:.2f}" cy="{y:.2f}" '
                f'rx="{rx:.2f}" ry="{ry:.2f}" stroke-width="{sw:.2f}"/>'
            )
        idx += 1
    return "\n".join(parts), pts


def extent(pts, font_size: float, margin: float, vector: bool = True,
           spread: float = 1.0, ring: float = 1.0,
           spread_y: float | None = None, ring_y: float | None = None):
    """由节点实际范围算 viewBox，四周留白一致、不裁切。"""
    if spread_y is None:
        spread_y = spread
    if ring_y is None:
        ring_y = ring
    # 半宽按字形本身算（不是格距），否则 spread 变大时留白会过宽
    glyph_w = font_size * CW_RATIO * ring
    glyph_h = font_size * LH_RATIO * ring_y
    left = min(x for x, _ in pts) - glyph_w / 2
    right = max(x for x, _ in pts) + glyph_w / 2
    if vector:
        top = min(y for _, y in pts) - glyph_h / 2
        bottom = max(y for _, y in pts) + glyph_h / 2
    else:
        top = min(y for _, y in pts) - font_size * 0.80
        bottom = max(y for _, y in pts) + font_size * 0.20
    return (left - margin, top - margin,
            (right - left) + margin * 2, (bottom - top) + margin * 2)


# --------------------------------------------------------------------------
# 3. 背景层：低清晰度的代码 / 数字雨
# --------------------------------------------------------------------------
CODE_FRAGMENTS = [
    "0x00", "0x1f", "0xff", "0b1011", "10110100", "0110 1101", "0o755",
    "int i = 0;", "for (i = 0; i < n; i++)", "if (x == 0) return;",
    "while (n--) {}", "x ^= y;", "n <<= 1;", "0xdeadbeef", "0xc0ffee",
    "printf(\"%d\\n\", n);", "return 0;", "NULL", "0.0f", "1e-9",
    "SELECT * FROM t", "git commit -m \"\"", "npm i", "sudo !!",
    "01001110 01001111", "0x7fffffff", "uint32_t", "void *p = NULL;",
    "assert(n != 0);", "memset(buf, 0, n);", "sizeof(int)",
    "0x0041 0x0042", "1 << 31", "~0u", "0b00000000", "%.2f",
]

SYMBOL_POOL = "0123456789abcdef{}[]()<>;:=+-*/&|^~!?.,"


def bg_code_layer(w: float, h: float, color: str, *, seed: int = 7,
                  rows: int = 22, opacity: float = 0.10,
                  font_size: float = 11.0, blur: float = 1.1) -> str:
    """生成一层代码/数字背景。

    用固定 seed 的伪随机，重建结果稳定。所有颜色与透明度写在
    presentation attribute 上，不依赖 <style>，GitHub 上也能正常渲染。
    """
    rng = random.Random(seed)
    line_h = h / rows
    parts: list[str] = []
    for r in range(rows):
        y = r * line_h + line_h * 0.72
        # 每行起点随机左移，制造溢出感
        x = -rng.uniform(0, w * 0.18)
        chunks: list[str] = []
        while x < w:
            if rng.random() < 0.62:
                frag = rng.choice(CODE_FRAGMENTS)
            else:
                frag = "".join(rng.choice(SYMBOL_POOL)
                               for _ in range(rng.randint(4, 14)))
            chunks.append((x, frag))
            x += len(frag) * font_size * 0.62 + rng.uniform(8, 26)
        for cx, frag in chunks:
            esc = (frag.replace("&", "&amp;").replace("<", "&lt;")
                   .replace(">", "&gt;").replace('"', "&quot;"))
            parts.append(f'    <text x="{cx:.1f}" y="{y:.1f}">{esc}</text>')
    body = "\n".join(parts)
    return (
        f'  <defs>\n'
        f'    <filter id="bgblur" x="-5%" y="-5%" width="110%" height="110%">\n'
        f'      <feGaussianBlur stdDeviation="{blur}"/>\n'
        f'    </filter>\n'
        f'  </defs>\n'
        f'  <g fill="{color}" fill-opacity="{opacity}" filter="url(#bgblur)" '
        f'font-family="{FONT_STACK}" font-size="{font_size}" '
        f'xml:space="preserve">\n{body}\n  </g>\n'
    )


# --------------------------------------------------------------------------
# 4. SVG 输出
# --------------------------------------------------------------------------
def svg_adaptive(grid: list[str], *, font_size: float = 14.0,
                 margin: float = 18.0, palette: str = DEFAULT_PALETTE,
                 vector: bool = True, inline: bool = False,
                 color: str | None = None, background: bool = False,
                 bg_opacity: float = 0.20, bg_blur: float = 1.0,
                 bg_rows: int = 26, spread: float = 1.0,
                 ring: float = 1.0, spread_y: float | None = None,
                 ring_y: float | None = None, slash: float = 0.0,
                 led: bool = False) -> str:
    """透明背景 SVG。

    inline=False：用 <style> + prefers-color-scheme，深浅主题自动换色。
                  适合本地 / GitHub Pages / 自己的站点。
    inline=True ：把颜色写进每个图形的 presentation attribute，不依赖 <style>。
                  GitHub 渲染 README 里的 SVG 时会剥掉样式表，只有这个版本
                  在 GitHub 上能正确显示。
    color       ：指定单一颜色（配合 inline=True 生成固定色版本）。
                  在 GitHub 上要跟随主题，就用 <picture> 切换 -light / -dark 两个
                  固定色文件 —— media 查询由浏览器处理，不经过 SVG 样式表。
    background  ：在底层铺一层低透明度的代码 / 数字，降低整体清晰度。
    """
    p = PALETTES[palette]
    if inline or color:
        c = color or p.get("mid", p["light"])
        nodes, pts = vector_nodes(grid, font_size=font_size, color=c,
                                  spread=spread, ring=ring,
                                  spread_y=spread_y, ring_y=ring_y,
                                  slash=slash, led=led)
        group = f'  <g>\n{nodes}\n  </g>'
        style_block = ""
    elif vector:
        nodes, pts = vector_nodes(grid, font_size=font_size,
                                  spread=spread, ring=ring,
                                  spread_y=spread_y, ring_y=ring_y,
                                  slash=slash, led=led)
        group = f'  <g class="z">\n{nodes}\n  </g>'
        style_block = (
            "  <style>\n"
            f'    .z {{ fill: none; stroke: {p["light"]}; }}\n'
            f'    @media (prefers-color-scheme: dark) '
            f'{{ .z {{ fill: none; stroke: {p["dark"]}; }} }}\n'
            "  </style>\n"
        )
    else:
        nodes, pts = text_nodes(grid, font_size=font_size)
        group = (f'  <g class="z" font-family="{FONT_STACK}" '
                 f'font-size="{font_size}" font-weight="700" '
                 f'text-anchor="middle">\n{nodes}\n  </g>')
        style_block = (
            "  <style>\n"
            f'    .z {{ fill: {p["light"]}; }}\n'
            f'    @media (prefers-color-scheme: dark) '
            f'{{ .z {{ fill: {p["dark"]}; }} }}\n'
            "  </style>\n"
        )
    x, y, w, h = extent(pts, font_size, margin, vector, spread=spread, ring=ring,
                        spread_y=spread_y, ring_y=ring_y)
    bg = ""
    if background:
        bg = bg_code_layer(w, h, color or p["light"], opacity=bg_opacity,
                           rows=bg_rows, blur=bg_blur)
    led_bg = ""
    if led:
        # LED 风格自带深底板（青色字在浅背景上看不清）
        led_bg = (f'  <rect x="{x:.2f}" y="{y:.2f}" width="{math.ceil(w)}" '
                  f'height="{math.ceil(h)}" fill="{LED_COLORS["bg"]}" '
                  f'fill-opacity="0.88" rx="14"/>\n')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{math.ceil(w)}" \
height="{math.ceil(h)}" viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}" role="img" \
aria-label="The letter X drawn with zeros">
  <title>X made of 0</title>
{led_bg}{bg}{style_block}{group}
</svg>
"""


def svg_card(grid: list[str], *, animated: bool = False, font_size: float = 14.0,
             margin: float = 26.0, palette: str = DEFAULT_PALETTE,
             glow: bool = False, vector: bool = True,
             spread: float = 1.0, ring: float = 1.0,
             spread_y: float | None = None, ring_y: float | None = None,
             slash: float = 0.0) -> str:
    p = PALETTES[palette]
    total = sum(line.count("0") for line in grid)
    if vector:
        nodes, pts = vector_nodes(grid, font_size=font_size, animated=animated,
                                  total=total, spread=spread, ring=ring,
                                  spread_y=spread_y, ring_y=ring_y, slash=slash)
    else:
        nodes, pts = text_nodes(grid, font_size=font_size, animated=animated,
                                total=total)
    x, y, w, h = extent(pts, font_size, margin, vector, spread=spread, ring=ring,
                        spread_y=spread_y, ring_y=ring_y)
    style = ""
    if animated:
        style = (
            "  <style>\n"
            "    .z { opacity: 0; animation: pop .45s ease-out forwards; }\n"
            "    @keyframes pop { from { opacity: 0 } to { opacity: 1 } }\n"
            "  </style>\n"
        )
    stops = "".join(
        f'<stop offset="{off}" stop-color="{col}"/>'
        for off, col in zip(("0%", "50%", "100%"), p["card_stops"])
    )
    glow_filter = ""
    glow_attr = ""
    if glow:
        glow_filter = """    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.2" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
"""
        glow_attr = ' filter="url(#glow)"'
    if vector:
        group = (f'  <g class="z" fill="none" stroke="url(#fg)"{glow_attr}>\n'
                 f'{nodes}\n  </g>')
    else:
        group = (f'  <g class="z" fill="url(#fg)"{glow_attr} '
                 f'font-family="{FONT_STACK}" font-size="{font_size}" '
                 f'font-weight="700" text-anchor="middle">\n{nodes}\n  </g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{math.ceil(w)}" \
height="{math.ceil(h)}" viewBox="{x:.2f} {y:.2f} {w:.2f} {h:.2f}" role="img" \
aria-label="The letter X drawn with zeros">
  <title>X made of 0</title>
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{p['card_bg'][0]}"/>\
<stop offset="100%" stop-color="{p['card_bg'][1]}"/>
    </linearGradient>
    <linearGradient id="fg" x1="0" y1="0" x2="1" y2="1">{stops}</linearGradient>
{glow_filter}  </defs>
  <rect x="{x + 0.5:.2f}" y="{y + 0.5:.2f}" width="{w - 1:.2f}" height="{h - 1:.2f}" \
rx="14" fill="url(#bg)" stroke="{p['border']}"/>
{style}{group}
</svg>
"""


# --------------------------------------------------------------------------
# 4. 渲染与自检
# --------------------------------------------------------------------------
def find_edge() -> str | None:
    for p in EDGE_CANDIDATES:
        if os.path.exists(p):
            return p
    return None


def svg_size(svg_path: str):
    try:
        with open(svg_path, encoding="utf-8") as f:
            head = f.readline()
    except OSError:
        return None
    m = re.search(r'width="(\d+)"\s+height="(\d+)"', head)
    return (int(m.group(1)), int(m.group(2))) if m else None


def render(svg_path: str, png_path: str, size=None,
           vtb: int | None = None, bg: str | None = None) -> bool:
    """用 Edge 无头截图。

    直接把 .svg 当页面打开时，浏览器会把视口高度截到内容高度，导致下半部分
    空白被裁掉、量边距失真。所以统一包一层 HTML，把 img 钉成精确像素尺寸；
    同时把窗口开大一圈（--headless=old 的视口高度会被浏览器界面占掉一部分），
    截完再裁回 (w, h)。
    """
    edge = find_edge()
    if not edge:
        return False
    if size is None:
        size = svg_size(svg_path) or (480, 480)
    w, h = size
    win_w, win_h = w + 40, h + 240
    page = os.path.join(os.path.dirname(png_path), "_render.html")
    with open(page, "w", encoding="utf-8") as f:
        f.write(
            "<!doctype html><html><head><meta charset=\"utf-8\"><style>"
            "html,body{margin:0;padding:0;background:transparent;overflow:hidden}"
            f"img{{display:block;width:{w}px;height:{h}px}}"
            f"</style></head><body><img src=\"file:///{svg_path.replace(chr(92), '/')}\">"
            "</body></html>"
        )
    raw = png_path + ".raw.png"
    cmd = [edge, "--headless=old", "--disable-gpu", "--hide-scrollbars",
           f"--screenshot={raw}", f"--window-size={win_w},{win_h}"]
    if bg:
        cmd.append(f"--default-background-color={bg}")
    if vtb:
        cmd.append(f"--virtual-time-budget={vtb}")
    cmd.append("file:///" + page.replace("\\", "/"))
    try:
        subprocess.run(cmd, capture_output=True, timeout=120)
    finally:
        try:
            os.remove(page)
        except OSError:
            pass
    if not os.path.exists(raw):
        return False
    try:
        from PIL import Image
        with Image.open(raw) as im:
            im.crop((0, 0, min(w, im.width), min(h, im.height))).save(png_path)
    except Exception:
        os.replace(raw, png_path)
        return True
    finally:
        try:
            os.remove(raw)
        except OSError:
            pass
    return os.path.exists(png_path)


def glyph_bbox(png_path: str, mode: str = "adaptive", bg_tol: int = 18):
    """找字形包围盒，适配任意配色。

    mode="adaptive"：透明/白底，取四角像素为背景，与背景差异大的算字形。
    mode="card"    ：深色底板铺满画布，取亮度阈值把浅色字形从暗底板里分出来。
    """
    try:
        from PIL import Image
    except Exception:
        return None
    im = Image.open(png_path).convert("RGB")
    w, h = im.size
    px = im.load()

    def is_glyph(x: int, y: int) -> bool:
        r, g, b = px[x, y]
        if mode == "card":
            # 底板 #0d1117~#161b22 亮度 <30，字形 #8b949e~#f0f6fc 亮度 100~250。
            # 圆角处的透明像素会被渲染成白色，靠外圈 inset 排除。
            lum = (r * 299 + g * 587 + b * 114) // 1000
            return 100 < lum < 250
        bg = px[0, 0]
        return (abs(r - bg[0]) > bg_tol or abs(g - bg[1]) > bg_tol
                or abs(b - bg[2]) > bg_tol)

    inset = 16 if mode == "card" else 0
    xs: list[int] = []
    ys: list[int] = []
    for y in range(inset, h - inset):
        for x in range(inset, w - inset):
            if is_glyph(x, y):
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys), w, h


# --------------------------------------------------------------------------
# 5. 一档 = 一套文件
# --------------------------------------------------------------------------
# 默认档用单排笔画 + 竖长椭圆：远看连成线，近看每个 0 都能分辨。
# ring / ring_y 分别控制字形横向、纵向大小；spread 拉大横向间距。
STYLE_LINE = dict(ring=1.00, ring_y=1.00, spread=1.0, spread_y=1.0, slash=0.60)

# LED 数字屏配色（深底青色发光），参考老式 LED 显示屏
LED_COLORS = {"color": "#22d3ee", "bg": "#08131f"}

PRESETS = {
    "std":   dict(rows=25, step=2, stroke=1),   # ≈1.10:1 —— 默认（单排笔画）
    "mid":   dict(rows=19, step=2, stroke=5),   # 19 行粗笔画
    "wide":  dict(rows=19, step=3, stroke=5),   # ≈1.58:1
    "xwide": dict(rows=19, step=3.5, stroke=5),  # ≈1.84:1
    "xxwide": dict(rows=19, step=4, stroke=5),  # ≈2.05:1
    "small": dict(rows=13, step=2, stroke=1),   # 短版
    "huge":  dict(rows=25, step=2, stroke=1),   # 大版
}


def emit(tag: str, grid: list[str], outdir: str, verify: bool = False,
         palette: str = DEFAULT_PALETTE, glow: bool = False,
         background: bool = False, style: dict | None = None) -> dict:
    """产出一档的全部文件。

    style 里放 ring / ring_y / spread / spread_y / slash / led。
    默认 STYLE_LINE：单排笔画 + 斜杠零。
    """
    os.makedirs(outdir, exist_ok=True)
    st = dict(STYLE_LINE)
    if style:
        st.update(style)

    def dump(name: str, text: str) -> None:
        with open(os.path.join(outdir, name), "w", encoding="utf-8",
                  newline="\n") as f:
            f.write(text)

    def adaptive(**kw) -> str:
        return svg_adaptive(grid, palette=palette, **st, **kw)

    dump(f"{tag}-ascii.txt", "\n".join(grid) + "\n")
    dump(f"{tag}-adaptive.svg", adaptive())
    # GitHub 会剥离 README 里 SVG 的 <style>，所以给出固定色的两份，
    # 由 README 里的 <picture> + prefers-color-scheme 切换
    dump(f"{tag}-light.svg", adaptive(color=PALETTES[palette]["light"]))
    dump(f"{tag}-dark.svg", adaptive(color=PALETTES[palette]["dark"]))
    # LED 数字屏风格（深底青色发光圆点）
    dump(f"{tag}-led.svg", adaptive(color=LED_COLORS["color"], led=True))
    # 带代码背景的版本（背景层不依赖 <style>，GitHub 上同样有效）
    dump(f"{tag}-light-bg.svg",
         adaptive(color=PALETTES[palette]["light"], background=True))
    dump(f"{tag}-dark-bg.svg",
         adaptive(color=PALETTES[palette]["dark"], background=True))
    # LED + 代码背景：数字屏质感的一版
    dump(f"{tag}-led-bg.svg",
         adaptive(color=LED_COLORS["color"], led=True, background=True,
                  bg_opacity=0.14, bg_blur=1.2))
    dump(f"{tag}-card.svg", svg_card(grid, palette=palette, glow=glow, **st))
    dump(f"{tag}-card-anim.svg",
         svg_card(grid, animated=True, palette=palette, glow=glow, **st))

    info = {
        "tag": tag,
        "rows": len(grid),
        "cols": max(len(line) for line in grid),
        "ratio": round(visual_ratio(grid), 2),
        "zeros": sum(line.count("0") for line in grid),
        "palette": palette,
    }
    if verify:
        with tempfile.TemporaryDirectory() as td:
            for name, mode in ((f"{tag}-adaptive.svg", "adaptive"),
                               (f"{tag}-card.svg", "card")):
                shot = os.path.join(td, name.replace(".svg", ".png"))
                if not render(os.path.join(outdir, name), shot):
                    info["verify"] = "renderer unavailable"
                    continue
                bb = glyph_bbox(shot, mode)
                if not bb:
                    info["verify"] = "no glyph pixels"
                    continue
                x0, y0, x1, y1, w, h = bb
                info["margins"] = (x0, w - 1 - x1, y0, h - 1 - y1)
    return info


def report(info: dict) -> None:
    print(f"  {info['tag']}: {info['rows']}x{info['cols']} "
          f"ratio {info['ratio']}:1 zeros {info['zeros']}"
          + (f" margins {info['margins']}" if "margins" in info else ""))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=int, default=25)
    ap.add_argument("--step", type=float, default=2,
                    help="每行横向平移列数，越大越宽扁（默认 2）")
    ap.add_argument("--stroke", type=int, default=1,
                    help="笔画宽度（一行里连续 0 的个数），默认 1 = 单排")
    ap.add_argument("--ring", type=float, default=None,
                    help="字形横向比例，默认 0.78（配合 ring_y 得到竖长椭圆）")
    ap.add_argument("--ring-y", type=float, default=None,
                    help="字形纵向比例，默认 1.85（上下相接，远看连成线）")
    ap.add_argument("--spread", type=float, default=None, help="横向格距倍数")
    ap.add_argument("--spread-y", type=float, default=None, help="纵向格距倍数")
    ap.add_argument("--tag", default="x-zeros")
    ap.add_argument("--out", default=None, help="输出目录，默认本目录")
    ap.add_argument("--palette", default=DEFAULT_PALETTE,
                    choices=sorted(PALETTES), help="配色：gray / green / mono")
    ap.add_argument("--glow", action="store_true", help="卡片版加发光（默认不加）")
    ap.add_argument("--all", action="store_true",
                    help="额外生成 mid/wide/xwide/xxwide/small/huge")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    style = {}
    if args.ring is not None:
        style["ring"] = args.ring
    if args.ring_y is not None:
        style["ring_y"] = args.ring_y
    if args.spread is not None:
        style["spread"] = args.spread
    if args.spread_y is not None:
        style["spread_y"] = args.spread_y

    grid = make_x(args.rows, args.step, args.stroke)
    report(emit(args.tag, grid, args.out or HERE, args.verify,
                args.palette, args.glow, style=style))

    if args.all:
        for name, cfg in PRESETS.items():
            if name == "std":
                continue
            g = make_x(cfg["rows"], cfg["step"], cfg["stroke"])
            inf = emit(name, g, os.path.join(HERE, "variants", name), args.verify,
                       args.palette, args.glow, style=style)
            print("  variants/" + name + ": "
                  f"{inf['rows']}x{inf['cols']} ratio {inf['ratio']}:1 "
                  f"zeros {inf['zeros']}"
                  + (f" margins {inf['margins']}" if "margins" in inf else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
