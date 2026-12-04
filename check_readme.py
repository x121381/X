#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
校验内嵌 ASCII 图与实际 .txt 文件逐字一致。

README.md 只放 SVG，纯文本集中在 ASCII.md；若 README 里也有 text 代码块，
会一并校验。找不到代码块不算错误。
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

ALL = [
    "x-zeros-ascii.txt",
    "variants/mid/mid-ascii.txt",
    "variants/wide/wide-ascii.txt",
    "variants/xwide/xwide-ascii.txt",
    "variants/xxwide/xxwide-ascii.txt",
    "variants/small/small-ascii.txt",
    "variants/huge/huge-ascii.txt",
]


def load(rel: str) -> str:
    return open(os.path.join(HERE, rel), encoding="utf-8").read().rstrip("\n")


def compare(label: str, rel: str, block: str) -> bool:
    want = load(rel)
    got = block.rstrip("\n")
    if want == got:
        print(f"  {label} {rel}: MATCH ({len(got.splitlines())} lines)")
        return True
    print(f"  {label} {rel}: DIFF")
    wl, gl = want.split("\n"), got.split("\n")
    if len(wl) != len(gl):
        print(f"    line count: file={len(wl)} doc={len(gl)}")
    for i, (a, c) in enumerate(zip(wl, gl), 1):
        if a != c:
            print(f"    line {i}: file={a!r}")
            print(f"             doc ={c!r}")
            break
    return False


def main() -> int:
    ok = True

    ascii_path = os.path.join(HERE, "ASCII.md")
    if not os.path.exists(ascii_path):
        print("ASCII.md 不存在，先运行 python make_readme.py")
        return 1

    doc = open(ascii_path, encoding="utf-8").read()
    blocks = re.findall(r"```text\n(.*?)```", doc, re.S)
    print(f"ASCII.md: {len(blocks)} block(s), expected {len(ALL)}")
    if len(blocks) != len(ALL):
        ok = False
    for rel, block in zip(ALL, blocks):
        ok &= compare("ASCII.md", rel, block)

    readme_path = os.path.join(HERE, "README.md")
    if os.path.exists(readme_path):
        readme = open(readme_path, encoding="utf-8").read()
        rb = re.findall(r"```text\n(.*?)```", readme, re.S)
        print(f"README.md: {len(rb)} text block(s)")
        for block in rb:
            ok &= compare("README.md", ALL[0], block)

    print("ALL OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
