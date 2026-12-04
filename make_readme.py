#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
由生成好的 ASCII 文件拼出 ASCII.md（全部七档纯文本），
保证内嵌图与 .txt 文件逐字一致。

README.md 是手写的仓库首页，不由本脚本覆盖。

运行：
  python make_readme.py
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))

BLOCKS = [
    ("x-zeros-ascii.txt", "默认档 std — 19×42，视觉 1.11:1"),
    ("variants/mid/mid-ascii.txt", "中档 mid — 19×50，1.32:1"),
    ("variants/wide/wide-ascii.txt", "宽 wide — 19×60，1.58:1"),
    ("variants/xwide/xwide-ascii.txt", "更宽 xwide — 19×70，1.84:1"),
    ("variants/xxwide/xxwide-ascii.txt", "很宽 xxwide — 19×78，2.05:1"),
    ("variants/small/small-ascii.txt", "短版 small — 13×29，1.12:1"),
    ("variants/huge/huge-ascii.txt", "大版 huge — 25×55，1.10:1"),
]


def read(rel: str) -> str:
    return open(os.path.join(HERE, rel), encoding="utf-8").read().rstrip("\n")


def main() -> int:
    body = "\n\n".join(
        f"### {title}\n\n```text\n{read(rel)}\n```"
        for rel, title in BLOCKS
    )

    doc = f"""# 纯文本版

七档比例的全部 ASCII 图。复制对应代码块贴进 README 即可，
必须用 ```` ```text ```` 包起来 —— 直接当正文贴会因字体不等宽而歪。

返回 [README](./README.md)。

{body}
"""
    with open(os.path.join(HERE, "ASCII.md"), "w", encoding="utf-8",
              newline="\n") as f:
        f.write(doc)
    print("wrote ASCII.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
