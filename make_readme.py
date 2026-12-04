#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""由生成好的 ASCII 文件拼出 ASCII.md（全部档位纯文本）。"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))

BLOCKS = [
    ("x-zeros-ascii.txt", "默认档 std — 25×50，单排笔画"),
    ("variants/mid/mid-ascii.txt", "mid — 19×42"),
    ("variants/wide/wide-ascii.txt", "wide — 19×60"),
    ("variants/xwide/xwide-ascii.txt", "xwide — 19×70"),
    ("variants/xxwide/xxwide-ascii.txt", "xxwide — 19×78"),
    ("variants/small/small-ascii.txt", "small — 13×26"),
    ("variants/huge/huge-ascii.txt", "huge — 25×50"),
]


def read(rel: str) -> str:
    return open(os.path.join(HERE, rel), encoding="utf-8").read().rstrip("\n")


def main() -> int:
    body = "\n\n".join(
        f"### {title}\n\n```text\n{read(rel)}\n```"
        for rel, title in BLOCKS
    )

    doc = f"""# 纯文本版

各档的 ASCII 图。复制对应代码块贴进 README 即可，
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
