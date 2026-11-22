# -*- coding: utf-8 -*-
"""문서 출력 검사: 문서에 옮긴 도구 출력이 실제 출력과 맞는지 본다(결정 16).

  cd goethe-lang
  python3 -m tests.doc_outputs             README.md 와 docs/guide-*.md 를 본다
  python3 -m tests.doc_outputs <파일>...   준 파일만 본다

규칙
  - 검사하는 것은 바로 앞 줄에 <!-- goethe-output --> 표지가 붙은 코드 블록뿐이다.
  - 블록 안에서 '$ ' 로 시작하는 줄은 prototype/ 에서 실행할 명령이다.
  - 나머지 줄은 바로 앞 명령의 실제 표준 출력에 같은 순서로 나타나야 한다.
    사이의 줄은 생략할 수 있고, 줄 끝 공백은 무시한다. 줄의 일부만 옮긴 것은 맞지 않는다.
  - 블록마다 prototype/ 을 새 임시 폴더에 복사해서 명령을 차례로 실행한다.
    블록 안의 명령은 같은 폴더를 쓰므로, 앞 명령이 쌓은 증거를 뒤 명령이 본다.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import tempfile

from tests.conformance import GOETHE_LANG, TIMEOUT, copy_prototype

MARKER = "<!-- goethe-output -->"


class Block:
    def __init__(self, marked, start, lines):
        # start: 블록 안 첫 줄의 줄 번호(1부터). lines: 블록 안의 줄들.
        self.marked, self.start, self.lines = marked, start, lines


def blocks(lines):
    out, i = [], 0
    while i < len(lines):
        if lines[i].lstrip().startswith("```"):
            marked = i > 0 and lines[i - 1].strip() == MARKER
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith("```"):
                j += 1
            out.append(Block(marked, i + 2, lines[i + 1:j]))
            i = j + 1
        else:
            i += 1
    return out


def orphan_markers(lines):
    """다음 줄이 코드 블록의 시작이 아닌 표지의 줄 번호."""
    return [i + 1 for i, ln in enumerate(lines)
            if ln.strip() == MARKER and not (i + 1 < len(lines) and lines[i + 1].lstrip().startswith("```"))]


def first_unmatched(expected, actual):
    """expected 의 줄들이 actual 에 같은 순서로 나타나는지 본다. 처음 못 찾은 줄의 번호, 다 찾으면 None."""
    pos = 0
    actual = [a.rstrip() for a in actual]
    for k, want in enumerate(expected):
        want = want.rstrip()
        while pos < len(actual) and actual[pos] != want:
            pos += 1
        if pos == len(actual):
            return k
        pos += 1
    return None


def run_shell(cwd, cmd):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(["sh", "-c", cmd], cwd=cwd, env=env, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=TIMEOUT)
    return p.stdout.decode("utf-8").splitlines()


def check_block(path, b):
    """표지가 붙은 블록 하나를 검사한다. 문제를 줄들로 돌려준다. 통과면 빈 목록."""
    groups, problems = [], []   # groups: [(명령, 명령의 줄 번호, [(줄 번호, 기대 줄)])]
    for k, ln in enumerate(b.lines):
        no = b.start + k
        if ln.startswith("$ "):
            groups.append((ln[2:].strip(), no, []))
        elif not groups:
            if ln.strip():
                problems.append(f"{path}:{no}: 앞에 실행할 명령('$ ' 줄)이 없는 출력 줄입니다: {ln!r}")
        else:
            groups[-1][2].append((no, ln))
    if problems:
        return problems
    if not groups:
        return [f"{path}:{b.start}: 표지가 붙었지만 실행할 명령('$ ' 줄)이 없습니다"]
    work = tempfile.mkdtemp(prefix="goethe-docs-")
    try:
        copy_prototype(work)
        for cmd, cno, want in groups:
            actual = run_shell(work, cmd)
            k = first_unmatched([w for _, w in want], actual)
            if k is not None:
                no, ln = want[k]
                problems.append(f"{path}:{no}: 실제 출력에서 이 줄을 앞 줄들 다음 순서로 찾지 못했습니다: {ln.rstrip()!r}")
                problems.append(f"  명령 ({path}:{cno}): $ {cmd}")
                problems.append("  실제 출력:")
                problems += [f"    {a}" for a in actual]
    finally:
        shutil.rmtree(work, True)
    return problems


def default_docs():
    return [os.path.join(GOETHE_LANG, "README.md")] + sorted(
        glob.glob(os.path.join(GOETHE_LANG, "docs", "guide-*.md")))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m tests.doc_outputs",
                                 description="문서에 옮긴 도구 출력과 실제 출력의 일치 검사")
    ap.add_argument("files", nargs="*", help="볼 문서. 주지 않으면 README.md 와 docs/guide-*.md")
    args = ap.parse_args(argv)

    failed = checked = 0
    for f in args.files or default_docs():
        rel = os.path.relpath(f, GOETHE_LANG) if os.path.abspath(f).startswith(GOETHE_LANG) else f
        with open(f, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        for no in orphan_markers(lines):
            failed += 1
            print(f"실패  {rel}:{no}: 표지 다음 줄이 코드 블록의 시작이 아닙니다")
        for b in blocks(lines):
            if not b.marked:
                cmds = [ln for ln in b.lines if ln.startswith("$ ")]
                if cmds:
                    print(f"참고  {rel}:{b.start}: 표지 없음, 검사하지 않았습니다 ({cmds[0]})")
                continue
            checked += 1
            problems = check_block(rel, b)
            if problems:
                failed += 1
                print(f"실패  {rel}:{b.start}")
                for p in problems:
                    print(f"  {p}")
            else:
                print(f"통과  {rel}:{b.start}")
    print(f"\n표지가 붙은 블록 {checked}개를 검사했습니다. 실패 {failed}건.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
