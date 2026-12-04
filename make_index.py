#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成 index.html —— GitHub Pages 的预览页。

页面内容：
  - 大图展示由 0 组成的 X（直接用 SVG，随深浅色主题自动换灰阶）
  - 比例滑块，实时切换 1.11:1 ~ 2.05:1 七档
  - 纯文本版一键复制
  - 用法说明

运行：
  python make_index.py
"""
from __future__ import annotations

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

# (键, 标题, 行数, 列数, 宽高比, svg 路径)
# 页面用 -light.svg：颜色内联，不依赖 <style>，任何渲染器结果一致
VARIANTS = [
    ("std",    "默认 · 斜杠零", 25, 50, "1.00", "x-zeros-light.svg"),
    ("huge",   "大版",        25, 50, "1.00", "variants/huge/huge-light.svg"),
    ("small",  "短版",        13, 26, "1.00", "variants/small/small-light.svg"),
    ("mid",    "19 行",       19, 42, "1.11", "variants/mid/mid-light.svg"),
    ("wide",   "宽",          19, 60, "1.58", "variants/wide/wide-light.svg"),
    ("xwide",  "更宽",        19, 70, "1.84", "variants/xwide/xwide-light.svg"),
    ("xxwide", "很宽",        19, 78, "2.05", "variants/xxwide/xxwide-light.svg"),
]


def read_art(rel: str) -> str:
    path = os.path.join(HERE, rel.replace("/", os.sep))
    return open(path, encoding="utf-8").read().rstrip("\n")


def collect() -> dict:
    arts = {
        "std": read_art("x-zeros-ascii.txt"),
        "huge": read_art("variants/huge/huge-ascii.txt"),
        "small": read_art("variants/small/small-ascii.txt"),
        "mid": read_art("variants/mid/mid-ascii.txt"),
        "wide": read_art("variants/wide/wide-ascii.txt"),
        "xwide": read_art("variants/xwide/xwide-ascii.txt"),
        "xxwide": read_art("variants/xxwide/xxwide-ascii.txt"),
    }
    return arts


def main() -> int:
    arts = collect()
    cards = "\n".join(
        f'''      <button class="tab" data-key="{key}" aria-pressed="{'true' if key == 'std' else 'false'}">
        <span class="tab-label">{label}</span>
        <span class="tab-meta">{rows}×{cols} · {ratio}:1</span>
      </button>'''
        for key, label, rows, cols, ratio, _ in VARIANTS
    )

    svg_map = json.dumps({v[0]: v[5] for v in VARIANTS}, ensure_ascii=False)
    art_map = json.dumps(arts, ensure_ascii=False, indent=2)
    meta_map = json.dumps(
        {v[0]: {"rows": v[2], "cols": v[3], "ratio": v[4]} for v in VARIANTS},
        ensure_ascii=False,
    )

    html = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X made of 0</title>
<style>
  :root {{
    --bg: #ffffff;
    --bg-soft: #f6f8fa;
    --border: #d0d7de;
    --text: #1f2328;
    --text-soft: #59636e;
    --accent: #0969da;
    --code-bg: #f6f8fa;
    --art: #57606a;
    --shadow: 0 1px 3px rgba(31,35,40,.08), 0 8px 24px rgba(31,35,40,.06);
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{
      --bg: #0d1117;
      --bg-soft: #161b22;
      --border: #30363d;
      --text: #e6edf3;
      --text-soft: #9198a1;
      --accent: #4493f8;
      --code-bg: #161b22;
      --art: #b1bac4;
      --shadow: 0 1px 3px rgba(1,4,9,.5), 0 8px 24px rgba(1,4,9,.4);
    }}
  }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; }}
  body {{
    background: var(--bg);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans",
                 Helvetica, Arial, "PingFang SC", "Microsoft YaHei", sans-serif;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
  }}
  .wrap {{ max-width: 940px; margin: 0 auto; padding: 48px 20px 72px; }}

  header {{ text-align: center; margin-bottom: 36px; }}
  h1 {{
    margin: 0 0 8px;
    font-size: 15px;
    font-weight: 600;
    letter-spacing: .14em;
    text-transform: uppercase;
    color: var(--text-soft);
  }}
  .sub {{ margin: 0; font-size: 13px; color: var(--text-soft); }}
  .sub code {{
    background: var(--code-bg);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 1px 6px;
    font-size: 12px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  }}

  .stage {{
    background: var(--bg-soft);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 32px 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 380px;
    box-shadow: var(--shadow);
    transition: background .2s ease;
  }}
  .stage img {{
    display: block;
    max-width: 100%;
    max-height: 460px;
    width: auto;
    height: auto;
    image-rendering: -webkit-optimize-contrast;
  }}

  .tabs {{
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: center;
    margin: 24px 0 0;
  }}
  .tab {{
    appearance: none;
    background: var(--bg-soft);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 9px 14px;
    cursor: pointer;
    color: var(--text);
    font: inherit;
    font-size: 13px;
    line-height: 1.25;
    text-align: left;
    transition: border-color .15s, background .15s, transform .1s;
  }}
  .tab:hover {{ border-color: var(--accent); }}
  .tab:active {{ transform: scale(.98); }}
  .tab[aria-pressed="true"] {{
    border-color: var(--accent);
    background: color-mix(in srgb, var(--accent) 10%, var(--bg-soft));
  }}
  .tab-label {{ display: block; font-weight: 600; }}
  .tab-meta {{
    display: block;
    font-size: 11px;
    color: var(--text-soft);
    font-variant-numeric: tabular-nums;
  }}

  .panel {{ margin-top: 32px; }}
  .panel-head {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 10px;
  }}
  .panel-head h2 {{
    margin: 0;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: .1em;
    text-transform: uppercase;
    color: var(--text-soft);
  }}
  .copy {{
    appearance: none;
    background: var(--bg-soft);
    border: 1px solid var(--border);
    border-radius: 8px;
    color: var(--text);
    cursor: pointer;
    font: inherit;
    font-size: 12px;
    padding: 5px 12px;
    transition: border-color .15s, color .15s;
  }}
  .copy:hover {{ border-color: var(--accent); color: var(--accent); }}
  .copy.done {{ border-color: #1a7f37; color: #1a7f37; }}

  pre {{
    margin: 0;
    background: var(--code-bg);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px 20px;
    overflow-x: auto;
    font-family: ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas,
                 "Liberation Mono", monospace;
    font-size: 12px;
    line-height: 1.15;
    font-weight: 700;
    color: var(--art);
    tab-size: 2;
  }}
  pre.ascii {{ white-space: pre; letter-spacing: 0; }}

  .usage {{ margin-top: 32px; }}
  .usage h2 {{
    font-size: 12px;
    font-weight: 600;
    letter-spacing: .1em;
    text-transform: uppercase;
    color: var(--text-soft);
    margin: 0 0 10px;
  }}
  .usage pre {{ font-weight: 400; line-height: 1.6; font-size: 12.5px; }}
  .usage pre .k {{ color: var(--accent); }}
  .usage pre .c {{ color: var(--text-soft); }}

  footer {{
    margin-top: 48px;
    padding-top: 20px;
    border-top: 1px solid var(--border);
    text-align: center;
    font-size: 12px;
    color: var(--text-soft);
  }}
  footer a {{ color: var(--accent); text-decoration: none; }}
  footer a:hover {{ text-decoration: underline; }}
</style>
</head>
<body>
<div class="wrap">

  <header>
    <h1>X · made of zeros</h1>
    <p class="sub">25 行斜杠零 <code>0</code> · 视觉比例 <code id="ratioLabel">1.00 : 1</code> · 每个 0 环内一条斜线</p>
  </header>

  <div class="stage">
    <img id="art" src="x-zeros-light.svg" alt="The letter X drawn with 0">
  </div>

  <div class="tabs" id="tabs">
{cards}
  </div>

  <section class="panel">
    <div class="panel-head">
      <h2>纯文本版</h2>
      <button class="copy" id="copyAscii" type="button">复制</button>
    </div>
    <pre class="ascii" id="ascii"></pre>
  </section>

  <section class="usage">
    <h2>用在 GitHub 页面</h2>
    <pre><span class="c">&lt;!-- README 里引用：GitHub 上必须用 -github.svg --&gt;</span>
&lt;p align="center"&gt;
  &lt;img src="./x-zeros-light.svg" alt="X made of zeros" width="280"&gt;
&lt;/p&gt;

<span class="c"># 自己的站点可以用 -adaptive.svg，跟随深浅色自动换色</span>
&lt;img src="./x-zeros-adaptive.svg" width="280"&gt;

<span class="c"># 重新生成某一档</span>
<span class="k">python</span> gen_x.py --step 2 --stroke 5
<span class="k">python</span> gen_x.py --all --verify</pre>
  </section>

  <footer>
    <a href="https://github.com/x121381/X">x121381/X</a> · 由 <code>gen_x.py</code> 生成
  </footer>

</div>

<script>
const SVGS = {svg_map};
const ARTS = {art_map};
const META = {meta_map};

const art = document.getElementById('art');
const ascii = document.getElementById('ascii');
const ratioLabel = document.getElementById('ratioLabel');
const tabs = [...document.querySelectorAll('.tab')];

function select(key) {{
  const meta = META[key];
  art.src = SVGS[key];
  ascii.textContent = ARTS[key];
  ratioLabel.textContent = meta.ratio + ' : 1';
  tabs.forEach(t => t.setAttribute('aria-pressed', String(t.dataset.key === key)));
  history.replaceState(null, '', '#' + key);
}}

tabs.forEach(t => t.addEventListener('click', () => select(t.dataset.key)));

const initial = (location.hash || '').slice(1);
select(SVGS[initial] ? initial : 'std');

document.getElementById('copyAscii').addEventListener('click', async (e) => {{
  const btn = e.currentTarget;
  try {{
    await navigator.clipboard.writeText(ascii.textContent);
    btn.textContent = '已复制';
  }} catch {{
    const r = document.createRange();
    r.selectNodeContents(ascii);
    const sel = getSelection();
    sel.removeAllRanges();
    sel.addRange(r);
    btn.textContent = '已选中，Ctrl+C';
  }}
  btn.classList.add('done');
  setTimeout(() => {{
    btn.textContent = '复制';
    btn.classList.remove('done');
  }}, 1600);
}});
</script>
</body>
</html>
'''
    with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8",
              newline="\n") as f:
        f.write(html)
    print("wrote index.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
