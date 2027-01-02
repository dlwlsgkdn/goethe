#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""변경 조각(changes/)을 검사하고, 쌓인 조각을 버전 하나로 묶는다.

작업 PR은 모듈의 VERSION, CHANGELOG.md, 작업 문서의 문서 버전과 변경 기록, 상태 표를
고치지 않고 changes/<이름>.md 조각 하나만 더한다. 버전 번호는 병합 뒤의 묶음 PR에서
이 스크립트가 매긴다. 조각의 꼴은 changes/README.md 에 있다.

  python3 tools/changes.py check
      changes/ 의 조각을 모두 읽어 꼴과 가리키는 곳(모듈, 선별 표의 행, 문서, 상태 표의 행)을 본다.
  python3 tools/changes.py pending
      모듈마다 쌓인 조각과, 지금 묶으면 매겨질 버전을 보인다.
  python3 tools/changes.py bundle [--only 이름 ...] [--date YYYY-MM-DD]
      조각을 묶는다. 모듈마다 VERSION 을 올리고 CHANGELOG.md 에 항목을 쓰고,
      선별 표, 문서 버전과 변경 기록, 상태 표를 고친 뒤 묶은 조각을 지운다. 그 조각의 작업이 끝났으면
      작업 문서의 그 절과 맡는 파일의 행을 짝인 -done.md 로 글자 그대로 옮긴다.
  python3 tools/changes.py pr-check --base REV [--head REV] [--branch 이름] [--body-file 경로]
      PR 하나를 새 규칙으로 본다(scripts/check.sh 의 PR 규칙 검사). 브랜치가 bundle/ 로 시작하면 묶음 PR로 보고,
      그 PR의 내용과 파일의 모드가 묶음 전의 트리에서 이 스크립트를 다시 돌린 결과와 같은지 본다.

Python 3.14 의 표준 라이브러리만 쓴다.
"""
import argparse
import datetime
import difflib
import io
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAG_DIR = "changes"
FRAG_NAME = re.compile(r"^[a-z0-9][a-z0-9-]*\.md$")
NOT_FRAGMENTS = {"README.md"}
BUNDLE_PREFIX = "bundle/"

# 올림 종류. 1.0.0 전의 뜻은 CONVENTIONS.md 의 "버전 규칙"에 있다.
KINDS = {"끝자리": 1, "가운데": 2, "앞자리": 3}
KIND_NAMES = {v: k for k, v in KINDS.items()}
KIND_PROSE = {"끝자리": "끝자리", "가운데": "가운데 자리", "앞자리": "앞자리"}

HEADER_KEYS = ("작업", "제목", "약화", "상태")
REQUIRED_KEYS = ("작업", "제목", "약화")
TASK = re.compile(r"^(?:[A-Z]+-\d+(?: \S.*)?|없음(?:\(.+\))?)$")
STATE = re.compile(r"^([A-Z]+-\d+) (\S.*)$")
SEC_MODULE = re.compile(r"^## 모듈: (\S+) \((\S+)\)\s*$")
SEC_ROW = re.compile(r"^## 선별 표: (\S+) (\d+)\s*$")
SEC_DOC = re.compile(r"^## 문서: (\S+)\s*$")
EXEMPT = re.compile(r"^조각 없음:[ \t]*([^\s<(（].*)$", re.M)  # '<이유>' 같은 자리표시는 받지 않는다

VERSION_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
RELEASED = re.compile(r"^## \d+\.\d+\.\d+ \(\d{4}-\d{2}-\d{2}\)")
DOC_HEADER = re.compile(r"^문서 버전 (\d+) \((\d{4}-\d{2}-\d{2})\)")
DOC_LOG = re.compile(r"^## \d+\. 변경 기록\s*$")


class Problem(Exception):
    """조각이나 저장소가 규칙에 맞지 않는다. 글은 사람에게 보인다."""


# ---------------------------------------------------------------- 저장소의 모양


def modules(root):
    """최상위에서 VERSION 과 CHANGELOG.md 를 함께 가진 폴더가 모듈이다."""
    out = []
    for name in sorted(os.listdir(root)):
        d = os.path.join(root, name)
        if (os.path.isfile(os.path.join(d, "VERSION"))
                and os.path.isfile(os.path.join(d, "CHANGELOG.md"))):
            out.append(name)
    return out


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def doc_header_index(lines):
    """문서 버전 줄의 위치. 문서의 머리(처음 열 줄)에만 있다."""
    for i, line in enumerate(lines[:10]):
        if DOC_HEADER.match(line):
            return i
    return None


def versioned_docs(root):
    """머리에 '문서 버전 N (날짜)' 줄이 있는 마크다운 문서. 경로는 root 에서 / 로 잇는다."""
    out = []
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if not x.startswith(".") and x != "node_modules")
        for f in sorted(files):
            if not f.endswith(".md"):
                continue
            p = os.path.join(d, f)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            if rel.split("/")[0] == FRAG_DIR:
                continue
            try:
                head = read(p).split("\n")[:10]
            except (UnicodeDecodeError, OSError):
                continue
            if doc_header_index(head) is not None:
                out.append(rel)
    return out


def split_doc(text):
    """작업 문서를 (문서 버전 줄, 변경 기록 절, 나머지)로 나눈다. 작업 PR은 앞의 둘을 고치지 않는다."""
    lines = text.split("\n")
    h = doc_header_index(lines)
    header = lines[h] if h is not None else ""
    log_at = None
    for i, line in enumerate(lines):
        if DOC_LOG.match(line):
            log_at = i
    log = "\n".join(lines[log_at:]) if log_at is not None else ""
    end = log_at if log_at is not None else len(lines)
    body = [line for i, line in enumerate(lines[:end]) if i != h]
    return header, log, "\n".join(body)


# ---------------------------------------------------------------- 조각


class Fragment:
    def __init__(self, name):
        self.name = name
        self.fields = {}
        self.states = []    # [(작업 ID, 새 상태)]
        self.modules = {}   # 모듈 -> (올림 종류, 본문)
        self.rows = []      # [(모듈, 발견 번호, 덧붙일 글)]
        self.docs = {}      # 문서 경로 -> 본문
        self.pr = None      # 조각을 들인 병합 커밋의 PR 번호(알 수 있을 때)

    @property
    def task(self):
        return self.fields["작업"]


def _sections(lines, start, where):
    """'## ' 머리로 나뉜 절. 울타리(```) 안의 줄은 머리로 보지 않는다."""
    out = []
    fence = False
    cur = None
    for n, line in enumerate(lines[start:], start + 1):
        if line.startswith("```"):
            fence = not fence
        if not fence and line.startswith("#"):
            if line.startswith("## "):
                cur = (n, line, [])
                out.append(cur)
                continue
            if not line.startswith("####"):
                raise Problem("%s:%d: 본문의 제목은 '####'부터 씁니다. "
                              "'#', '##', '###'는 조각과 변경 기록의 틀이 씁니다: %s" % (where, n, line))
        if cur is None:
            if line.strip():
                raise Problem("%s:%d: 머리 다음에는 '## 모듈:', '## 선별 표:', "
                              "'## 문서:' 절만 옵니다: %s" % (where, n, line))
            continue
        cur[2].append(line)
    if fence:
        raise Problem("%s: 닫히지 않은 ``` 가 있습니다" % where)
    return out


def _body(lines):
    while lines and not lines[0].strip():
        lines = lines[1:]
    while lines and not lines[-1].strip():
        lines = lines[:-1]
    return "\n".join(line.rstrip() for line in lines)


def parse_fragment(name, text):
    where = "%s/%s" % (FRAG_DIR, name)
    if not FRAG_NAME.match(name):
        raise Problem("%s: 조각의 이름은 영어 소문자, 숫자, '-'로 쓰고 .md 로 끝납니다" % where)
    frag = Fragment(name)
    lines = text.replace("\r\n", "\n").split("\n")
    i = 0
    while i < len(lines) and lines[i].strip():
        m = re.match(r"^([^:\s]+):[ \t]*(.*)$", lines[i])
        if not m:
            raise Problem("%s:%d: 머리는 '키: 값' 줄입니다: %s" % (where, i + 1, lines[i]))
        key, value = m.group(1), m.group(2).strip()
        if key not in HEADER_KEYS:
            raise Problem("%s:%d: 모르는 키 '%s'. 쓸 수 있는 키: %s"
                          % (where, i + 1, key, ", ".join(HEADER_KEYS)))
        if not value:
            raise Problem("%s:%d: '%s'의 값이 비었습니다" % (where, i + 1, key))
        if key == "상태":
            m2 = STATE.match(value)
            if not m2 or "|" in value:
                raise Problem("%s:%d: 상태는 '상태: <작업 ID> <새 상태>' 꼴입니다(예: 상태: C-24 완료)"
                              % (where, i + 1))
            frag.states.append((m2.group(1), m2.group(2)))
        else:
            if key in frag.fields:
                raise Problem("%s:%d: '%s'가 두 번 나옵니다" % (where, i + 1, key))
            frag.fields[key] = value
        i += 1
    for key in REQUIRED_KEYS:
        if key not in frag.fields:
            raise Problem("%s: 머리에 '%s:'가 없습니다" % (where, key))
    if not TASK.match(frag.task):
        raise Problem("%s: 작업은 작업 번호(예: C-24, PG-03, P-05, 'C-20 모델')나 '없음(<사정>)'입니다: %s"
                      % (where, frag.task))
    for key in ("제목", "약화"):
        if "\n" in frag.fields[key]:
            raise Problem("%s: '%s'는 한 줄입니다" % (where, key))
    for n, head, body_lines in _sections(lines, i, where):
        body = _body(body_lines)
        if not body:
            raise Problem("%s:%d: 절의 본문이 비었습니다: %s" % (where, n, head))
        m = SEC_MODULE.match(head)
        if m:
            mod, kind = m.group(1), m.group(2)
            if kind not in KINDS:
                raise Problem("%s:%d: 올림은 %s 가운데 하나입니다: %s"
                              % (where, n, ", ".join(KINDS), kind))
            if mod in frag.modules:
                raise Problem("%s:%d: 모듈 %s의 절이 두 번 나옵니다" % (where, n, mod))
            frag.modules[mod] = (kind, body)
            continue
        m = SEC_ROW.match(head)
        if m:
            if "\n" in body or "|" in body:
                raise Problem("%s:%d: 선별 표에 덧붙일 글은 '|' 없는 한 줄입니다" % (where, n))
            frag.rows.append((m.group(1), int(m.group(2)), body))
            continue
        m = SEC_DOC.match(head)
        if m:
            path = m.group(1)
            if path in frag.docs:
                raise Problem("%s:%d: 문서 %s의 절이 두 번 나옵니다" % (where, n, path))
            if body.lstrip().startswith(("- ", "* ")):
                raise Problem("%s:%d: 문서 절은 문장으로 시작합니다. 목록은 그 문장 아래에 둡니다" % (where, n))
            frag.docs[path] = body
            continue
        raise Problem("%s:%d: 모르는 절입니다. '## 모듈: <모듈> (<올림>)', "
                      "'## 선별 표: <모듈> <발견 번호>', '## 문서: <경로>' 가운데 하나입니다: %s"
                      % (where, n, head))
    if not frag.modules:
        raise Problem("%s: '## 모듈: <모듈> (<올림>)' 절이 하나는 있어야 합니다" % where)
    for mod, _, _ in frag.rows:
        if mod not in frag.modules:
            raise Problem("%s: 선별 표의 모듈 %s에 '## 모듈:' 절이 없습니다" % (where, mod))
    for path in frag.docs:
        mod = path.split("/")[0]
        if mod not in frag.modules:
            raise Problem("%s: 문서 %s의 모듈 %s에 '## 모듈:' 절이 없습니다" % (where, path, mod))
    return frag


def fragment_names(root):
    d = os.path.join(root, FRAG_DIR)
    if not os.path.isdir(d):
        return []
    return sorted(f for f in os.listdir(d)
                  if f.endswith(".md") and f not in NOT_FRAGMENTS)


def load_fragments(root, only=None):
    names = fragment_names(root)
    if only:
        missing = [n for n in only if n not in names]
        if missing:
            raise Problem("없는 조각: %s" % ", ".join(missing))
        names = [n for n in names if n in only]
    return [parse_fragment(n, read(os.path.join(root, FRAG_DIR, n))) for n in names]


# ---------------------------------------------------------------- 표


def _cells(line):
    s = line.strip()
    if not (s.startswith("|") and s.endswith("|")):
        return None
    return [c.strip() for c in s[1:-1].split("|")]


def _row_line(cells):
    return "| " + " | ".join(cells) + " |"


def find_table_row(lines, key, lo=0, hi=None, column="상태"):
    """첫 칸이 key 인 표의 행과, 그 표에서 이름에 column 이 든 첫 열을 찾는다.

    돌려주는 것은 [(행의 위치, 열의 위치)]. 그 열이 없는 표의 행은 넣지 않는다.
    """
    hi = len(lines) if hi is None else hi
    out = []
    for i in range(lo, hi):
        cells = _cells(lines[i])
        if not cells or cells[0] != key:
            continue
        top = i
        while top - 1 >= lo and _cells(lines[top - 1]) is not None:
            top -= 1
        header = _cells(lines[top])
        if top == i or not header:
            continue
        exact = [k for k, c in enumerate(header) if c == column]
        loose = [k for k, c in enumerate(header) if column in c]
        cols = exact or loose
        if not cols:
            continue
        if len(cells) != len(header):
            raise Problem("표의 행 '%s'의 칸 수(%d)가 머리(%d)와 다릅니다. 칸 안의 '|'를 확인하십시오"
                          % (key, len(cells), len(header)))
        out.append((i, cols[0]))
    return out


def pending_section(lines, where):
    """'## X.Y.Z (준비 중)' 절의 (머리 위치, 끝 위치). 없으면 None."""
    starts = [i for i, l in enumerate(lines) if re.match(r"^## \d+\.\d+\.\d+ \(준비 중\)\s*$", l)]
    if not starts:
        return None
    if len(starts) > 1:
        raise Problem("%s: '(준비 중)' 절이 둘 이상입니다" % where)
    s = starts[0]
    e = len(lines)
    for j in range(s + 1, len(lines)):
        if lines[j].startswith("## "):
            e = j
            break
    return s, e


def _section_end(lines, start):
    return next((j for j in range(start + 1, len(lines)) if lines[j].startswith("## ")), len(lines))


def _triage_tables(lines, lo, hi):
    """[lo, hi) 안의 선별 표들의 (머리 위치, 끝 위치).

    선별 표는 머리 행에 이름이 '결정'인 열과 이름에 '상태'가 든 열이 있는 표다(발견마다 수용, 보류, 기각을
    정한 표). 묶음이 옮겨 실은 본문의 결과 표('| 발견 | 실험 | … | 상태 |' 따위)는 '결정' 열이 없어 들지 않고,
    코드 울타리(``` 나 ~~~) 안의 표도 예시이므로 들지 않는다.
    """
    out = []
    fence = None
    i = lo
    while i < hi:
        mark = lines[i].lstrip()[:3]
        if mark in ("```", "~~~") and fence in (None, mark):
            fence = None if fence else mark
            i += 1
            continue
        cells = _cells(lines[i])
        if cells is None or fence:
            i += 1
            continue
        top = i
        while i < hi and _cells(lines[i]) is not None:
            i += 1
        if "결정" in cells and any("상태" in c for c in cells):
            out.append((top, i))
    return out


def _triage_rows(lines, key, lo, hi):
    """[lo, hi) 안의 선별 표에서 첫 칸이 key 인 행들. find_table_row 와 같은 꼴로 돌려준다."""
    out = []
    for top, end in _triage_tables(lines, lo, hi):
        out += find_table_row(lines, key, top, end)
    return out


def triage_row(lines, num, where):
    """조각의 '## 선별 표: <모듈> <num>' 절이 가리키는 행. (행의 위치, 열의 위치).

    '(준비 중)' 절이 있으면 먼저 전처럼 그 절 전체에서 find_table_row 로 찾는다(이름에 '상태'가 든 열이 있는
    표면 무엇이든). 거기서 행이 나오면 전과 같고, 여럿이면 멈춘다. 행이 없을 때, 그 절에 선별 표
    (_triage_tables)가 있으면 전처럼 멈춘다. 곧 전에 행을 찾던 경우는 하나도 바뀌지 않는다.
    그 절이 없거나, 행도 선별 표도 없으면 나온 항목('## X.Y.Z (YYYY-MM-DD)')을 위에서부터(최신 버전이 위에
    온다) 보아 선별 표에 그 발견의 행이 있는 첫 항목, 곧 가장 최근 항목의 행을 쓴다(C-29). 나온 항목에서는
    선별 표가 아닌 표(묶음이 옮겨 실은 결과 표 따위)를 보지 않는다. 어디에도 없거나 한 항목에 여럿이면 멈춘다.
    """
    key = str(num)
    sec = pending_section(lines, where)
    if sec is not None:
        found = find_table_row(lines, key, sec[0], sec[1])
        if len(found) > 1:
            raise Problem("%s의 '(준비 중)' 절의 표에 발견 %d의 행이 여럿입니다" % (where, num))
        if found:
            return found[0]
        if _triage_tables(lines, sec[0], sec[1]):
            raise Problem("%s의 '(준비 중)' 절의 선별 표에 발견 %d의 행이 없습니다" % (where, num))
    for s, line in enumerate(lines):
        if not RELEASED.match(line):
            continue
        found = _triage_rows(lines, key, s, _section_end(lines, s))
        if len(found) > 1:
            raise Problem("%s의 %s 항목의 선별 표에 발견 %d의 행이 여럿입니다" % (
                where, line[3:].split(" ")[0], num))
        if found:
            return found[0]
    raise Problem("%s의 %s 나온 항목의 선별 표 어디에도 발견 %d의 행이 없습니다" % (
        where, "'(준비 중)' 절에 선별 표가 없고" if sec is not None else "'(준비 중)' 절이 없고", num))


def state_targets(root, docs):
    """상태 표의 행이 있는 곳. 작업 ID -> [(문서, 행, 열)]"""
    out = {}
    for doc in docs:
        lines = read(os.path.join(root, doc)).split("\n")
        keys = {c[0] for c in (_cells(l) for l in lines) if c and re.match(r"^[A-Z]+-\d+$", c[0])}
        for key in sorted(keys):
            for i, col in find_table_row(lines, key):
                out.setdefault(key, []).append((doc, i, col))
    return out


# ---------------------------------------------------------------- 검사


def validate(root, frags):
    """조각들이 가리키는 곳이 저장소에 있는지 본다."""
    mods = modules(root)
    docs = versioned_docs(root)
    targets = None
    seen_states = {}
    for f in frags:
        where = "%s/%s" % (FRAG_DIR, f.name)
        for mod, (kind, _) in f.modules.items():
            if mod not in mods:
                raise Problem("%s: 모듈 %s가 없습니다. 있는 모듈: %s" % (where, mod, ", ".join(mods)))
            if kind == "앞자리":
                raise Problem("%s: 앞자리 올림은 아직 쓸 수 없습니다. 1.0.0의 조건을 소유자가 "
                              "정하지 않았습니다(CONVENTIONS.md의 버전 규칙)" % where)
        for mod, num, _ in f.rows:
            path = os.path.join(root, mod, "CHANGELOG.md")
            try:
                triage_row(read(path).split("\n"), num, "%s/CHANGELOG.md" % mod)
            except Problem as e:
                raise Problem("%s: %s" % (where, e))
        for path in f.docs:
            if path not in docs:
                raise Problem("%s: %s는 '문서 버전' 줄이 있는 문서가 아닙니다. 그런 문서: %s"
                              % (where, path, ", ".join(docs) or "없음"))
        if f.states and targets is None:
            targets = state_targets(root, docs)
        for key, _ in f.states:
            found = (targets or {}).get(key, [])
            if len(found) != 1:
                raise Problem("%s: 상태 표에서 %s의 행을 %s" % (
                    where, key, "찾지 못했습니다" if not found else "여럿 찾았습니다"))
            if key in seen_states:
                raise Problem("%s: %s의 상태를 조각 %s도 바꿉니다. 묶음 안에서는 하나만 바꿉니다"
                              % (where, key, seen_states[key]))
            seen_states[key] = f.name


# ---------------------------------------------------------------- 버전


def bump(version, kind):
    m = VERSION_RE.match(version.strip())
    if not m:
        raise Problem("VERSION의 꼴이 X.Y.Z가 아닙니다: %r" % version)
    major, minor, patch = (int(x) for x in m.groups())
    if KINDS[kind] == 3:
        raise Problem("앞자리 올림은 아직 쓸 수 없습니다(CONVENTIONS.md의 버전 규칙)")
    if KINDS[kind] == 2:
        return "%d.%d.0" % (major, minor + 1)
    return "%d.%d.%d" % (major, minor, patch + 1)


def git_bytes(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise Problem("git %s: %s" % (" ".join(args), p.stderr.decode("utf-8", "replace").strip()))
    return p.stdout


def git(repo, *args):
    return git_bytes(repo, *args).decode("utf-8")


def git_fields(repo, *args):
    """-z 를 준 git 의 출력의 칸들. -z 가 없으면 한글 따위가 든 이름을 git 이 따옴표와 \\355 꼴로 바꾸어 그 파일을 찾지
    못한다(C-62). 이름은 UTF-8 이 아닐 수도 있어 바이트를 잃지 않게 푼다. 찍을 때는 shown 을 거친다."""
    return git_bytes(repo, *args).decode("utf-8", "surrogateescape").split("\0")[:-1]


def shown(text):
    """찍을 수 있는 글. git_fields 가 푼 이름에 UTF-8 이 아닌 바이트가 있으면 \\udc.. 꼴로 적는다."""
    return text.encode("utf-8", "backslashreplace").decode("utf-8")


def history(repo, rev):
    """rev 의 첫 부모 이력에서 조각이 들어온 순서와 PR 번호. 이름 -> (순번, PR 번호 또는 None)"""
    if not repo or not rev:
        return {}
    try:
        out = git(repo, "log", rev, "--first-parent", "-m", "--reverse", "--diff-filter=A",
                  "--name-only", "--format=%x00%s", "--", FRAG_DIR + "/")
    except Problem:
        return {}
    found = {}
    for n, rec in enumerate(out.split("\x00")[1:]):
        parts = rec.split("\n")
        subject = parts[0]
        m = re.match(r"^Merge pull request #(\d+) ", subject)
        pr = int(m.group(1)) if m else None
        for p in parts[1:]:
            p = p.strip()
            if p.startswith(FRAG_DIR + "/"):
                found.setdefault(p[len(FRAG_DIR) + 1:], (n, pr))
    return found


def order(frags, hist):
    big = 10 ** 9
    for f in frags:
        if f.name in hist:
            f.pr = hist[f.name][1]
    return sorted(frags, key=lambda f: (hist.get(f.name, (big, None))[0], f.name))


def plan(root, frags):
    """모듈마다 (지금 버전, 올림 종류, 새 버전, 그 모듈의 조각들)."""
    out = {}
    for mod in modules(root):
        mine = [f for f in frags if mod in f.modules]
        if not mine:
            continue
        kind = KIND_NAMES[max(KINDS[f.modules[mod][0]] for f in mine)]
        old = read(os.path.join(root, mod, "VERSION")).strip()
        out[mod] = (old, kind, bump(old, kind), mine)
    return out


# ---------------------------------------------------------------- 묶음


def tagged(task, text):
    """'<작업>: <글>'. 글이 이미 '<작업>:'으로 시작하면 접두를 다시 붙이지 않는다.

    접두는 작업 칸 전체다. 다른 작업 ID로 시작하는 글이나 접두가 없는 글은 늘 접두를 받는다.
    """
    if text.startswith(task + ":"):
        return text
    return "%s: %s" % (task, text)


def _title(f):
    t = "### " + tagged(f.task, f.fields["제목"])
    if f.pr:
        t += " (PR #%d)" % f.pr
    return t


# 묶음 항목의 끝부분(상태 표의 변경과 약화)의 작은 제목. 조각마다의 작은 제목과 같은 '###'에 두어,
# 마지막 조각의 본문에 붙어 그 조각의 일부처럼 읽히지 않게 한다.
TRAILER_TITLE = "묶음 전체"


def changelog_body(mod, kind, mine, states_here):
    out = ["변경 조각 %d개를 묶은 버전입니다(`tools/changes.py bundle`). 올림은 묶인 조각 가운데 "
           "가장 큰 것을 따라 %s입니다." % (len(mine), KIND_PROSE[kind]), ""]
    for f in mine:
        out += [_title(f), "", f.modules[mod][1], ""]
    out += ["### " + TRAILER_TITLE, ""]
    if states_here:
        out += ["작업 문서의 상태 표: " + ", ".join("%s `%s`" % s for s in states_here) + ".", ""]
    weak = [f for f in mine if f.fields["약화"] != "없음"]
    if weak:
        out += ["**약화.** 보증이 약해지는 변경입니다.", ""]
        out += ["- " + tagged(f.task, f.fields["약화"]) for f in weak]
        out += [""]
    else:
        out += ["보증의 약화는 없습니다.", ""]
    return out


def insert_changelog(text, new, date, body, where):
    lines = text.split("\n")
    if any(re.match(r"^## %s \(" % re.escape(new), l) and "(준비 중)" not in l for l in lines):
        raise Problem("%s: %s 항목이 이미 있습니다" % (where, new))
    sec = pending_section(lines, where)
    if sec is not None and re.match(r"^## %s \(준비 중\)" % re.escape(new), lines[sec[0]]):
        s, e = sec
        lines[s] = "## %s (%s)" % (new, date)
        chunk = lines[s + 1:e]
        while chunk and not chunk[-1].strip():
            chunk.pop()
        lines[s + 1:e] = chunk + [""] + body
    else:
        at = next((i for i, l in enumerate(lines) if RELEASED.match(l)), None)
        entry = ["## %s (%s)" % (new, date), ""] + body
        if at is None:
            while lines and not lines[-1].strip():
                lines.pop()
            lines += [""] + entry
        else:
            lines[at:at] = entry
    text = "\n".join(lines)
    return text if text.endswith("\n") else text + "\n"


def apply_rows(text, rows, new, where):
    lines = text.split("\n")
    for f, num, add in rows:
        i, col = triage_row(lines, num, where)
        cells = _cells(lines[i])
        cur = cells[col].rstrip()
        sep = " " if cur.endswith(".") else ". "
        cells[col] = cur + sep + "%s(%s): %s" % (new, f.task, add)
        lines[i] = _row_line(cells)
    return "\n".join(lines)


def doc_entry(text, mod, new, date, items, where):
    lines = text.split("\n")
    h = doc_header_index(lines)
    m = DOC_HEADER.match(lines[h])
    num = int(m.group(1)) + 1
    lines[h] = "문서 버전 %d (%s)" % (num, date) + lines[h][m.end():]
    if not any(DOC_LOG.match(l) for l in lines):
        raise Problem("%s: '## N. 변경 기록' 절이 없습니다" % where)
    while lines and not lines[-1].strip():
        lines.pop()
    lines.append("- 버전 %d (%s): %s %s에 묶은 변경이다." % (num, date, mod, new))
    for f, body in items:
        body_lines = body.split("\n")
        lines.append("  - " + tagged(f.task, body_lines[0]))
        lines += [("    " + l) if l.strip() else "" for l in body_lines[1:]]
    return "\n".join(lines) + "\n", num


def apply_states(root, frags):
    docs = versioned_docs(root)
    targets = state_targets(root, docs)
    by_doc = {}
    for f in frags:
        for key, value in f.states:
            found = targets.get(key, [])
            if len(found) != 1:
                raise Problem("상태 표에서 %s의 행을 찾지 못했습니다" % key)
            doc, i, col = found[0]
            by_doc.setdefault(doc, []).append((i, col, value, key))
    applied = []
    for doc, edits in by_doc.items():
        path = os.path.join(root, doc)
        lines = read(path).split("\n")
        for i, col, value, key in edits:
            cells = _cells(lines[i])
            cells[col] = value
            lines[i] = _row_line(cells)
            applied.append((doc, key, value))
        write(path, "\n".join(lines))
    return applied


# ---------------------------------------------------------------- 끝난 작업의 기록

NAMED = re.compile(r"(?:(?:, |~)?[A-Z]+-\d+[a-z]?(?:~[a-z])?)+")
FILES_HEADER = ["작업", "맡는 파일"]


def named_tasks(text):
    """절의 제목이나 행의 첫 칸이 대는 작업들. 작업 번호로 시작하는 이름만 본다.

    'PG-06a', 'PG-08a~e', 'C-20의 단위'는 그 작업의 단위이고, 'PG-13~PG-15'는 그 사이의 작업도 모두 댄다.
    """
    m = NAMED.match(text)
    out = []
    for upto, kind, num in re.findall(r"(~?)([A-Z]+)-(\d+)", m.group() if m else ""):
        first = int(out[-1].split("-")[1]) + 1 if upto else int(num)
        out += ["%s-%02d" % (kind, n) for n in range(first, int(num) + 1)]
    return out


def _plain_lines(lines):
    """코드 울타리(``` 나 ~~~) 밖의 줄의 위치들."""
    out = []
    fence = None
    for i, line in enumerate(lines):
        m = re.match(r"\s*(`{3,}|~{3,})(.*)$", line)
        if fence is None and not m:
            out.append(i)
        elif fence is None:
            fence = m.group(1)
        elif m and m.group(1).startswith(fence) and not m.group(2).strip():
            fence = None
    return out


def _record_places(lines, where):
    """작업 문서에서 기록이 있는 두 자리: '## 작업' 절의 끝, 그 안의 '### ' 절마다의 (처음, 끝), 맡는 파일의 표의
    행들의 (처음, 끝). 둘 가운데 하나라도 꼭 하나가 아니면 멈춘다."""
    plain = _plain_lines(lines)
    tops = [i for i in plain if lines[i].startswith("## ")]
    works = [i for i in tops if re.match(r"^## (?:\d+\. )?작업\s*$", lines[i])]
    tables = [i for i in plain if _cells(lines[i]) == FILES_HEADER]
    if len(works) != 1 or len(tables) != 1:
        raise Problem("%s: '작업' 절과 '%s' 표가 하나씩 있어야 합니다(절 %d개, 표 %d개)"
                      % (where, _row_line(FILES_HEADER), len(works), len(tables)))
    end = next((i for i in tops if i > works[0]), len(lines))
    heads = [i for i in plain if works[0] < i < end and lines[i].startswith("### ")]
    row = last = tables[0] + 2
    while last < len(lines) and _cells(lines[last]) is not None:
        last += 1
    return end, list(zip(heads, heads[1:] + [end])), (row, last)


def move_finished(root, tasks):
    """tasks 가운데 끝난 작업의 절과 맡는 파일의 행을 작업 문서(X.md)에서 짝인 기록(X-done.md)으로 글자 그대로 옮긴다.

    끝난 작업은 상태 표에서 `완료`이고 changes/ 에 묶이지 않은 조각이 없는 작업이다. 절이나 행이 대는 작업이 모두
    끝났을 때만 옮긴다. 줄을 통째로 옮길 뿐이라, 두 문서의 줄을 모은 것은 옮기기 전과 같다. 짝이 없는 문서와 옮길 것이
    없는 문서는 쓰지 않는다. 돌려주는 것: [(문서, 기록, 옮긴 절의 이름들, 옮긴 행의 이름들)].
    """
    waiting = set()
    for name in fragment_names(root):
        head = read(os.path.join(root, FRAG_DIR, name)).split("\n\n")[0]
        waiting |= set(re.findall(r"^(?:작업|상태):[ \t]*([A-Z]+-\d+)", head, re.M))
    moved = []
    for doc in versioned_docs(root):
        done = doc[:-len(".md")] + "-done.md"
        if not os.path.isfile(os.path.join(root, done)):
            continue
        old, new = (read(os.path.join(root, p)).split("\n") for p in (doc, done))
        finished = {key for key, places in state_targets(root, [doc]).items()
                    if all(_cells(old[i])[col] == "완료" for _, i, col in places)} - waiting

        def goes(name):
            named = set(named_tasks(name))
            return bool(named & set(tasks)) and named <= finished

        _, sections, (row, last) = _record_places(old, doc)
        end, _, (_, bottom) = _record_places(new, done)
        sections = [(a, b) for a, b in sections if goes(old[a][len("### "):])]
        rows = [i for i in range(row, last) if goes(_cells(old[i])[0])]
        if not sections and not rows:
            continue
        taken = [i for a, b in sections for i in range(a, b)]
        for at, lines in sorted([(end, taken), (bottom, rows)], reverse=True):     # 뒤에서부터 끼워 앞의 자리가 밀리지 않게
            new[at:at] = [old[i] for i in lines]
        gone = {*taken, *rows}
        write(os.path.join(root, doc), "\n".join(line for i, line in enumerate(old) if i not in gone))
        write(os.path.join(root, done), "\n".join(new))
        moved.append((doc, done, [NAMED.match(old[a][len("### "):]).group() for a, _ in sections],
                      [_cells(old[i])[0] for i in rows]))
    return moved


def bundle(root, only=None, date=None, repo=None, rev=None):
    """root 의 트리에서 조각을 묶는다. repo 와 rev 를 주면 이력에서 순서와 PR 번호를 읽는다.

    돌려주는 것: 요약 사전(modules, fragments, docs, states, moved, touched).
    """
    date = date or datetime.date.today().isoformat()
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", date):
        raise Problem("날짜는 YYYY-MM-DD 입니다: %s" % date)
    frags = load_fragments(root, only)
    if not frags:
        raise Problem("묶을 조각이 없습니다(%s/)" % FRAG_DIR)
    validate(root, frags)
    frags = order(frags, history(repo, rev))
    plans = plan(root, frags)
    touched = set()
    docs = versioned_docs(root)
    targets = state_targets(root, docs)
    state_doc = {}
    for f in frags:
        for key, value in f.states:
            state_doc.setdefault(targets[key][0][0].split("/")[0], []).append((key, value))
    for mod, (old, kind, new, mine) in plans.items():
        where = "%s/CHANGELOG.md" % mod
        path = os.path.join(root, mod, "CHANGELOG.md")
        text = read(path)
        rows = [(f, num, add) for f in mine for (m, num, add) in f.rows if m == mod]
        text = apply_rows(text, rows, new, where)
        body = changelog_body(mod, kind, mine, state_doc.get(mod, []))
        write(path, insert_changelog(text, new, date, body, where))
        write(os.path.join(root, mod, "VERSION"), new + "\n")
        touched |= {"%s/CHANGELOG.md" % mod, "%s/VERSION" % mod}
    doc_versions = {}
    for doc in sorted({p for f in frags for p in f.docs}):
        mod = doc.split("/")[0]
        items = [(f, f.docs[doc]) for f in frags if doc in f.docs]
        path = os.path.join(root, doc)
        text, num = doc_entry(read(path), mod, plans[mod][2], date, items, doc)
        write(path, text)
        doc_versions[doc] = num
        touched.add(doc)
    states = apply_states(root, frags)
    touched |= {d for d, _, _ in states}
    for f in frags:
        os.remove(os.path.join(root, FRAG_DIR, f.name))
        touched.add("%s/%s" % (FRAG_DIR, f.name))
    moved = move_finished(root, [key for f in frags for key in named_tasks(f.task) + [k for k, _ in f.states]])
    touched |= {p for m in moved for p in m[:2]}
    return {
        "date": date,
        "modules": {m: (p[0], p[1], p[2], [f.name for f in p[3]]) for m, p in plans.items()},
        "fragments": [(f.name, f.task, f.fields["제목"], f.pr) for f in frags],
        "docs": doc_versions,
        "states": states,
        "moved": moved,
        "touched": sorted(touched),
    }


def moved_line(moved, path="%s"):
    doc, done, sections, rows = moved
    return "%s → %s: 절 %s / 행 %s" % (path % doc, path % done, ", ".join(sections) or "없음", ", ".join(rows) or "없음")


def summary_title(s):
    vers = ", ".join("%s %s" % (m, p[2]) for m, p in s["modules"].items())
    tasks = ", ".join(dict.fromkeys(t for _, t, _, _ in s["fragments"]))
    return "버전 묶음: %s (%s)" % (vers, tasks)


def summary_markdown(s):
    out = ["## 요약", "",
           "`main`에 쌓인 변경 조각 %d개를 `tools/changes.py bundle`로 묶었습니다(날짜 %s). "
           "이 PR의 내용은 스크립트의 출력 그대로이고, PR 규칙 검사(`pr-check`, `changes.yml`과 "
           "`scripts/check.sh`)가 묶음 전의 트리에서 스크립트를 다시 돌려 같은지 확인합니다." % (len(s["fragments"]), s["date"]), "",
           "## 버전", "", "| 모듈 | 이전 | 이후 | 올림 | 조각 |", "| --- | --- | --- | --- | --- |"]
    for m, (old, kind, new, names) in s["modules"].items():
        out.append("| %s | %s | %s | %s | %s |" % (m, old, new, kind, ", ".join("`%s`" % n for n in names)))
    out += ["", "## 묶은 조각", ""]
    for name, task, title, pr in s["fragments"]:
        out.append("- `%s`: %s, %s%s" % (name, task, title, " (PR #%d)" % pr if pr else ""))
    if s["docs"]:
        out += ["", "## 문서 버전", ""]
        out += ["- `%s`: 문서 버전 %d" % (d, n) for d, n in s["docs"].items()]
    if s["states"]:
        out += ["", "## 상태 표", ""]
        out += ["- `%s`: %s `%s`" % st for st in s["states"]]
    if s["moved"]:
        out += ["", "## 옮긴 기록", "", "끝난 작업의 절과 맡는 파일의 행을 글자 그대로 옮겼습니다.", ""]
        out += ["- " + moved_line(m, "`%s`") for m in s["moved"]]
    out += ["", "## 확인", "",
            "묶음 PR을 연 쪽이 이 브랜치에서 `sh scripts/check.sh --changed`를 돌려 요약을 여기에 붙입니다"
            "(`CONVENTIONS.md`의 \"검사\"). 단위 시험, playground 빌드의 시험, 브라우저 selftest는 여기에 들지 않습니다.",
            "", "```", "(요약)", "```"]
    out += ["", "## 병합 뒤", "",
            "병합은 소유자의 승인 뒤에만 합니다. 병합된 커밋에 모듈마다 태그 `<모듈>/v<버전>`을 답니다."]
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- PR 검사


def extract(repo, rev, dest):
    data = subprocess.run(["git", "-C", repo, "archive", "--format=tar", rev],
                          stdout=subprocess.PIPE, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        if hasattr(tarfile, "data_filter"):
            t.extractall(dest, filter="data")
        else:  # 3.9~3.11 의 이른 판. git archive 가 만든 tar 만 푼다.
            t.extractall(dest)


def changed(repo, a, b):
    out = git_fields(repo, "diff", "--no-renames", "--name-status", "-z", a, b)
    return [(status[0], path) for status, path in zip(out[::2], out[1::2])]


def tree(repo, rev):
    """rev 의 파일마다 (git 의 모드, 개체의 해시). 모드는 100644, 실행 권한이 있으면 100755, 심볼릭 링크는 120000, 서브모듈은
    160000 이다."""
    out = {}
    for entry in git_fields(repo, "ls-tree", "-r", "-z", rev):
        meta, path = entry.split("\t", 1)
        mode, _, sha = meta.split()
        out[path] = mode, sha
    return out


def blob(repo, mode, sha):
    """tree 가 준 파일의 내용. 심볼릭 링크는 가리키는 이름이고, 서브모듈은 커밋의 해시다."""
    return sha.encode("ascii") if mode == "160000" else git_bytes(repo, "cat-file", "blob", sha)


def is_fragment_path(path):
    parts = path.split("/")
    return (len(parts) == 2 and parts[0] == FRAG_DIR and parts[1].endswith(".md")
            and parts[1] not in NOT_FRAGMENTS)


def show(repo, rev, path):
    try:
        return git(repo, "show", "%s:%s" % (rev, path))
    except Problem:
        return None


def check_work_pr(repo, base, head, body, report):
    """작업 PR: VERSION, CHANGELOG.md, 문서 버전과 변경 기록, 상태 표를 고치지 않고 조각 하나를 더한다."""
    errors = report["errors"]
    warnings = report["warnings"]
    files = changed(repo, base, head)
    tmp = tempfile.mkdtemp()
    try:
        extract(repo, head, tmp)
        mods = modules(tmp)
        docs_base = set()
        btmp = tempfile.mkdtemp()
        try:
            extract(repo, base, btmp)
            docs_base = set(versioned_docs(btmp))
            states_base = state_targets(btmp, sorted(docs_base))
        finally:
            shutil.rmtree(btmp)
        added, doc_body_changed = [], []
        touched_mods = set()
        for status, path in files:
            top = path.split("/")[0]
            if top in mods and not is_fragment_path(path):
                touched_mods.add(top)
            if path in ("%s/VERSION" % m for m in mods):
                errors.append("%s: 작업 PR은 VERSION을 고치지 않습니다. 버전은 묶음 PR이 매깁니다. "
                              "올림 종류는 조각의 '## 모듈:' 절에 적습니다" % path)
            elif path in ("%s/CHANGELOG.md" % m for m in mods):
                errors.append("%s: 작업 PR은 CHANGELOG.md를 고치지 않습니다. 변경 내용은 조각에, "
                              "선별 표의 상태는 조각의 '## 선별 표:' 절에 적습니다" % path)
            elif is_fragment_path(path):
                if status == "A":
                    added.append(path)
                elif status == "D":
                    errors.append("%s: 조각은 묶음 PR만 지웁니다" % path)
                else:
                    warnings.append("%s: 이미 있던 조각을 고쳤습니다. 그 조각을 낸 작업과 맞는지 확인하십시오" % path)
            elif path in docs_base and status == "M":
                old, new = show(repo, base, path), show(repo, head, path)
                oh, ol, ob = split_doc(old)
                nh, nl, nb = split_doc(new)
                if oh != nh:
                    errors.append("%s: 작업 PR은 '문서 버전' 줄을 고치지 않습니다. 묶음 PR이 올립니다" % path)
                if ol != nl:
                    errors.append("%s: 작업 PR은 문서의 변경 기록 절을 고치지 않습니다. "
                                  "조각의 '## 문서: %s' 절에 적습니다" % (path, path))
                if ob != nb:
                    doc_body_changed.append(path)
                    st = _state_cells(old, states_base, path)
                    if st != _state_cells(new, states_base, path):
                        errors.append("%s: 작업 PR은 상태 표의 상태 칸을 고치지 않습니다. "
                                      "조각의 머리에 '상태: <작업 ID> <새 상태>'로 적습니다" % path)
        frag = None
        if len(added) > 1:
            errors.append("조각은 PR마다 하나입니다. 더한 조각: %s" % ", ".join(added))
        elif len(added) == 1:
            name = added[0].split("/")[1]
            try:
                frag = parse_fragment(name, read(os.path.join(tmp, FRAG_DIR, name)))
                validate(tmp, [frag])
                plan(tmp, [frag])
            except Problem as e:
                errors.append(str(e))
                frag = None
        exempt = EXEMPT.search(body or "")
        if not added:
            if doc_body_changed:
                errors.append("작업 문서(%s)를 고친 PR은 조각이 있어야 합니다. 문서의 변경 기록은 조각의 "
                              "'## 문서:' 절에서 옵니다" % ", ".join(doc_body_changed))
            elif exempt:
                report["notes"].append("조각 없음: %s" % exempt.group(1).strip())
            else:
                errors.append("변경 조각이 없습니다. changes/<이름>.md 하나를 더하십시오(changes/README.md). "
                              "조각이 필요 없는 PR이면 PR 본문에 '조각 없음: <이유>' 줄을 적습니다")
        if frag is not None:
            if exempt:
                warnings.append("조각이 있는데 PR 본문에 '조각 없음:' 줄도 있습니다")
            for path in doc_body_changed:
                if path not in frag.docs:
                    errors.append("%s를 고쳤는데 조각에 '## 문서: %s' 절이 없습니다" % (path, path))
            for mod in sorted(touched_mods - set(frag.modules)):
                warnings.append("%s의 파일을 고쳤는데 조각에 '## 모듈: %s' 절이 없습니다" % (mod, mod))
            report["notes"].append("조각 %s: %s" % (frag.name, ", ".join(
                "%s %s" % (m, k) for m, (k, _) in frag.modules.items())))
    finally:
        shutil.rmtree(tmp)


def _state_cells(text, targets, doc):
    """그 문서의 상태 표에서 (작업 ID, 상태) 들."""
    lines = text.split("\n")
    out = []
    for key, places in targets.items():
        for d, _, _ in places:
            if d != doc:
                continue
            for i, col in find_table_row(lines, key):
                out.append((key, _cells(lines[i])[col]))
    return sorted(out)


def check_bundle_pr(repo, base, head, report):
    """묶음 PR: 조각을 더하지 않고 지우기만 하며, 내용이 스크립트의 출력 그대로다."""
    errors = report["errors"]
    files = changed(repo, base, head)
    added = [p for s, p in files if s == "A" and is_fragment_path(p)]
    removed = [p.split("/")[1] for s, p in files if s == "D" and is_fragment_path(p)]
    if added:
        errors.append("묶음 PR은 조각을 더하지 않습니다: %s" % ", ".join(added))
    if not removed:
        errors.append("묶음 PR이 지운 조각이 없습니다")
        return
    a = tempfile.mkdtemp()
    try:
        extract(repo, base, a)
        date = None
        for mod in modules(a):
            new = (show(repo, head, mod + "/VERSION") or "").strip()
            if new == read(os.path.join(a, mod, "VERSION")).strip():
                continue
            m = re.search(r"^## %s \((\d{4}-\d{2}-\d{2})\)" % re.escape(new),
                          show(repo, head, mod + "/CHANGELOG.md") or "", re.M)
            if m:
                date = m.group(1)
                break
        if date is None:
            errors.append("묶음 PR인데 버전이 오른 모듈이 없거나, 새 버전의 CHANGELOG 항목에 날짜가 없습니다")
            return
        try:
            s = bundle(a, only=removed, date=date, repo=repo, rev=base)
        except Problem as e:
            errors.append("묶음을 다시 만들지 못했습니다: %s" % e)
            return
        # 파일이 있는지, 모드, 내용은 모두 git 에서 읽고, 스크립트가 고치거나 지운 파일만 다시 돌린 결과를 읽는다(C-62).
        # 예전에는 푼 트리의 내용만 견주어, 실행 권한만 바뀐 묶음과 가리키는 파일이 없는 심볼릭 링크를 더한 묶음을 받았다.
        # 스크립트는 모드를 바꾸지 않으므로 묶음 전의 모드 그대로여야 한다. 바뀐 파일도 두 트리를 견주어 찾는다(git diff 는
        # 설정에 따라 서브모듈의 변경을 숨긴다)
        before, after = tree(repo, base), tree(repo, head)
        differ = {p for p in set(before) | set(after) if before.get(p) != after.get(p)}
        for p in sorted(differ | set(s["touched"])):
            ma, sha = before.get(p, (None, None))
            mb, shb = after.get(p, (None, None))
            made = os.path.join(a, p) if p in s["touched"] else None
            if made and ma not in ("100644", "100755"):
                errors.append("%s: 스크립트가 고치는 파일이 심볼릭 링크이거나 링크를 거칩니다. 보통 파일로 두십시오" % p)
                continue
            if made and not os.path.exists(made):
                ma = None
            if ma is None or mb is None:
                if ma != mb:
                    errors.append("%s: 스크립트의 결과에서는 %s, 이 PR에서는 %s" % (
                        p, "없음" if ma is None else "있음", "없음" if mb is None else "있음"))
                continue
            if ma != mb:
                errors.append("%s: 파일의 모드가 스크립트의 결과와 다릅니다(스크립트 %s, 이 PR %s). "
                              "묶음 PR은 실행 권한도 바꾸지 않습니다" % (p, ma, mb))
            ta, tb = read_bytes(made) if made else blob(repo, ma, sha), blob(repo, mb, shb)
            if ta == tb:
                continue
            try:
                ta, tb = ta.decode("utf-8"), tb.decode("utf-8")
            except UnicodeDecodeError:
                # 글꼴 따위의 글이 아닌 파일(평가 반복 13바퀴의 오류 4, C-57). 예전에는 UTF-8 로 읽다가 Traceback 으로 멈췄다
                errors.append("%s: 글이 아닌 파일이 스크립트의 결과와 다릅니다(묶음 PR은 스크립트가 고친 파일만 바꿉니다)" % p)
                continue
            diff = list(difflib.unified_diff(ta.split("\n"), tb.split("\n"),
                                             "스크립트/" + p, "이 PR/" + p, lineterm="", n=1))
            errors.append("%s: 스크립트의 결과와 다릅니다\n%s" % (p, "\n".join(diff[:40])))
        report["notes"].append("묶음: " + ", ".join(
            "%s %s → %s" % (m, v[0], v[2]) for m, v in s["modules"].items()))
    finally:
        shutil.rmtree(a)


def pr_check(repo, base, head="HEAD", branch="", body=""):
    report = {"errors": [], "warnings": [], "notes": []}
    mb = git(repo, "merge-base", base, head).strip()
    if branch.startswith(BUNDLE_PREFIX):
        report["notes"].append("브랜치 %s: 묶음 PR로 봅니다" % branch)
        check_bundle_pr(repo, mb, head, report)
    else:
        check_work_pr(repo, mb, head, body, report)
    return report


# ---------------------------------------------------------------- 명령줄


def cmd_check(args):
    frags = load_fragments(args.root)
    validate(args.root, frags)
    plan(args.root, frags)
    print("조각 %d개가 맞습니다." % len(frags))
    return 0


def cmd_pending(args):
    frags = load_fragments(args.root)
    validate(args.root, frags)
    frags = order(frags, history(args.root, "HEAD"))
    plans = plan(args.root, frags)
    if not plans:
        print("쌓인 조각이 없습니다.")
        return 0
    for mod, (old, kind, new, mine) in plans.items():
        print("%s %s → %s (%s)" % (mod, old, new, kind))
        for f in mine:
            print("  %s  %s: %s%s" % (f.name, f.task, f.fields["제목"],
                                      " (PR #%d)" % f.pr if f.pr else ""))
    return 0


def cmd_bundle(args):
    s = bundle(args.root, only=args.only or None, date=args.date, repo=args.root, rev="HEAD")
    for mod, (old, kind, new, names) in s["modules"].items():
        print("%s %s → %s (%s): %s" % (mod, old, new, kind, ", ".join(names)))
    for d, n in s["docs"].items():
        print("%s: 문서 버전 %d" % (d, n))
    for d, key, value in s["states"]:
        print("%s: %s %s" % (d, key, value))
    for m in s["moved"]:
        print(moved_line(m))
    if args.summary_file:
        write(args.summary_file, summary_markdown(s))
    if args.title_file:
        write(args.title_file, summary_title(s) + "\n")
    return 0


def cmd_pr_check(args):
    body = read(args.body_file) if args.body_file else ""
    r = pr_check(args.root, args.base, args.head, args.branch or "", body)
    for n in r["notes"]:
        print(shown(n))
    for w in map(shown, r["warnings"]):
        print("::warning::" + w.replace("\n", "%0A") if args.github else "주의: " + w)
    for e in map(shown, r["errors"]):
        print("::error::" + e.replace("\n", "%0A") if args.github else "오류: " + e)
    if r["errors"]:
        print("새 규칙(CONVENTIONS.md의 '변경 조각과 버전 묶음')에 맞지 않습니다.")
        return 1
    print("새 규칙에 맞습니다.")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="changes.py", description=__doc__.split("\n")[0])
    p.add_argument("--root", default=ROOT, help="저장소의 최상위(기본: 이 스크립트의 위 폴더)")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("check", help="조각의 꼴과 가리키는 곳을 본다")
    sub.add_parser("pending", help="쌓인 조각과 매겨질 버전을 보인다")
    b = sub.add_parser("bundle", help="조각을 버전 하나로 묶는다")
    b.add_argument("--only", action="append", default=[], metavar="이름",
                   help="묶을 조각(여러 번 줄 수 있음). 주지 않으면 모두")
    b.add_argument("--date", help="변경 기록에 적을 날짜(기본: 오늘)")
    b.add_argument("--summary-file", help="묶음 PR 본문의 초안을 쓸 파일")
    b.add_argument("--title-file", help="묶음 PR 제목(커밋 메시지 첫 줄)을 쓸 파일")
    c = sub.add_parser("pr-check", help="PR 하나를 새 규칙으로 본다(scripts/check.sh 가 부름)")
    c.add_argument("--base", required=True, help="PR의 기준 브랜치(예: origin/main)")
    c.add_argument("--head", default="HEAD")
    c.add_argument("--branch", default="", help="PR의 브랜치 이름. bundle/ 로 시작하면 묶음 PR")
    c.add_argument("--body-file", help="PR 본문을 담은 파일('조각 없음:' 줄을 찾는다)")
    c.add_argument("--github", action="store_true", help="GitHub Actions의 주석 꼴로 찍는다")
    args = p.parse_args(argv)
    if not args.cmd:
        p.print_help()
        return 2
    try:
        return {"check": cmd_check, "pending": cmd_pending, "bundle": cmd_bundle,
                "pr-check": cmd_pr_check}[args.cmd](args)
    except Problem as e:
        print("오류: %s" % e)
        return 1


if __name__ == "__main__":
    sys.exit(main())
