#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
校验内嵌 ASCII 图与实际 .txt 文件逐字一致。

检查两处：
  README.md  首段代码块 == x-zeros-ascii.txt
  ASCII.md   七段代码块 == 七份 .txt

运行：
  python check_readme.py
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

    readme_path = os.path.join(HERE, "README.md")
    if os.path.exists(readme_path):
        readme = open(readme_path, encoding="utf-8").read()
        blocks = re.findall(r"```text\n(.*?)```", readme, re.S)
        print(f"README.md: {len(blocks)} text block(s)")
        if blocks:
            ok &= compare("README.md", ALL[0], blocks[0])
        else:
            print("  README.md: 没有 text 代码块")
            ok = False

    ascii_path = os.path.join(HERE, "ASCII.md")
    if os.path.exists(ascii_path):
        doc = open(ascii_path, encoding="utf-8").read()
        blocks = re.findall(r"```text\n(.*?)```", doc, re.S)
        print(f"ASCII.md: {len(blocks)} block(s), expected {len(ALL)}")
        if len(blocks) != len(ALL):
            ok = False
        for rel, block in zip(ALL, blocks):
            ok &= compare("ASCII.md", rel, block)
    else:
        print("ASCII.md 不存在，先运行 python make_readme.py")
        ok = False

    print("ALL OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
