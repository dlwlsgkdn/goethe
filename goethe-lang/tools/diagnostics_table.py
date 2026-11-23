#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""docs/guide-ai.md §8 의 결과 표와 금지 목록을 검사기의 진단 레지스트리에서 생성한다.

  cd goethe-lang
  python3 tools/diagnostics_table.py           문서의 생성 구간을 레지스트리에서 다시 쓴다
  python3 tools/diagnostics_table.py --check   문서가 레지스트리와 다르면 차이를 보이고 1로 끝난다(scripts/check.sh 의 lang-diag-table)

생성 구간은 아래 두 표지 사이다. 그 밖의 글은 건드리지 않는다.
  <!-- generated: diagnostics-table --> … <!-- /generated -->
  <!-- generated: forbidden-repairs --> … <!-- /generated -->
레지스트리는 prototype/goethe_lang/registry.py 다. 표의 행과 금지 목록을 고치려면 그 파일을 고친다.
"""
import argparse
import difflib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GOETHE_LANG = os.path.dirname(HERE)
GUIDE = os.path.join(GOETHE_LANG, "docs", "guide-ai.md")
sys.path.insert(0, os.path.join(GOETHE_LANG, "prototype"))

from goethe_lang import registry  # noqa: E402

END = "<!-- /generated -->"


def cell(text):
    return text.replace("|", "\\|")


def diagnostics_table():
    lines = ["| 결과 | 코드 | 뜻 | 할 일 |", "| --- | --- | --- | --- |"]
    for g in registry.GUIDE.values():
        if not g.codes:
            continue
        codes = ", ".join(f"`{c}`" for c in g.codes)
        lines.append(f"| {cell(g.result)} | {codes} | {cell(g.meaning)} | {cell(g.action)} |")
    return lines


def forbidden_repairs():
    return [f"- {text} (`{fid}`)" for fid, text in registry.FORBIDDEN.items()]


BLOCKS = {"diagnostics-table": diagnostics_table, "forbidden-repairs": forbidden_repairs}


def generate(text):
    """text 의 생성 구간을 모두 다시 채운 글. 표지가 없거나 짝이 맞지 않으면 ValueError."""
    for name, make in BLOCKS.items():
        start = f"<!-- generated: {name} -->"
        i = text.find(start)
        if i < 0:
            raise ValueError(f"표지 {start} 가 없습니다")
        j = text.find(END, i)
        if j < 0:
            raise ValueError(f"표지 {start} 뒤에 {END} 가 없습니다")
        text = text[:i] + start + "\n" + "\n".join(make()) + "\n" + text[j:]
    return text


def main(argv=None):
    ap = argparse.ArgumentParser(description="guide-ai.md §8 의 표와 금지 목록을 진단 레지스트리에서 생성합니다")
    ap.add_argument("--check", action="store_true", help="문서를 고치지 않고 레지스트리와 같은지만 봅니다")
    ap.add_argument("--guide", default=GUIDE, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    with open(args.guide, encoding="utf-8") as fh:
        old = fh.read()
    try:
        new = generate(old)
    except ValueError as e:
        print(f"오류: {e}")
        return 2
    rel = os.path.relpath(args.guide, GOETHE_LANG)
    if args.check:
        if new == old:
            print(f"{rel} 의 생성 구간이 진단 레지스트리와 같습니다.")
            return 0
        sys.stdout.writelines(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                                   f"{rel} (지금)", f"{rel} (레지스트리에서 생성)"))
        print(f"\n{rel} 의 생성 구간이 진단 레지스트리와 다릅니다. "
              f"python3 tools/diagnostics_table.py 로 다시 생성하십시오.")
        return 1
    if new != old:
        with open(args.guide, "w", encoding="utf-8") as fh:
            fh.write(new)
        print(f"{rel} 의 생성 구간을 다시 썼습니다.")
    else:
        print(f"{rel} 은(는) 이미 레지스트리와 같습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
