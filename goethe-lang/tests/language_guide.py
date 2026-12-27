# -*- coding: utf-8 -*-
"""언어 안내서의 예 검사: 원고(docs/language/*.md)의 상자가 예시 파일, 검사기의 결과와 맞는지 본다(PG-16a).

  cd goethe-lang
  python3 -m tests.language_guide          모든 장을 본다. 어긋난 곳을 찍고 1로 끝난다
  python3 -m tests.language_guide <장>...  준 장(파일 이름)만 본다

원고의 상자(``` 로 연 코드 블록)마다 docs/language/examples/manifest.json 의 항목 하나가 차례대로 짝을 이룬다. 항목은
상자의 첫 줄이 starts 로 시작하는지로 짝을 확인하고, 종류는 다섯이다.

  file      상자가 예시 파일 하나의 글 전부와 같다. 상자 뒤에 '검사:' 문단이 있으면 그 파일이 든 폴더의 기능을 check 한다
  snippet   상자를 폴더(base) 파일 하나에 넣고 그 폴더의 기능을 check 한다. 넣는 법은 whole(파일 전부를 상자로),
            replace(적은 글을 상자로), before(적은 글 바로 앞에), append(파일 끝에) 가운데 하나다. 상자 뒤에 '검사:' 문단이
            꼭 있어야 한다. with_previous 가 참이면 바로 앞 snippet(과 그것이 함께 넣은 것)을 먼저 넣는다(두 파일을 함께
            고치는 예). whole 에 new 가 참이면 폴더에 없는 파일을 새로 둔다
  session   '$ ' 로 시작하는 줄은 폴더(base)의 사본에서 돌릴 명령이고, 나머지 줄은 바로 앞 명령의 출력에 같은 차례로
            나와야 한다(사이의 줄은 생략할 수 있다. tests/doc_outputs.py 와 같은 규칙). 명령마다의 종료 코드는 exits 에 적는다.
            after 가 previous 이면 바로 앞 snippet(과 그것이 함께 넣은 것)을 넣은 폴더에서 돌린다
  excerpt   상자가 예시 파일 하나의 한 토막과 글자까지 같다(파일 안에 그대로 있다). 뒤에 '검사:' 문단을 둘 수 없다
  text      검사기에 넣지 않는 상자(문법 요약, 꼴). why 에 까닭을 적는다. 뒤에 '검사:' 문단을 둘 수 없다

file 항목과 snippet 에 check 를 적으면 폴더의 기능 대신 그 파일(같은 폴더의 함수나 결정표)을 check 한다. 기능의 check 는 부른
함수와 결정표의 명제를 다시 보지 않으므로 그 파일의 상자에는 따로 적는다.

'검사:' 문단의 꼴은 '검사: 통과합니다(종료 코드 0).', '검사: 실패합니다(종료 코드 1).', '검사: 읽지 못합니다(종료 코드 2).'
뒤에 인용(`…`)을 빈칸으로 나눠 몇 개든 붙일 수 있다. 인용마다 check 의 출력 가운데 한 줄 안에 그대로 있어야 한다.

명령은 임시 폴더에서 돈다. 검사기(prototype/goethe.py 와 goethe_lang/)를 checker/ 에, 예시 폴더를 work/ 에 복사하고, work/ 에서
돌린다. 세션의 명령에서 $GOETHE 는 복사한 goethe.py 이고, python3 은 이 시험을 돌리는 인터프리터다. 그래서 장부는
docs/language/examples/ 에 남지 않는다.

그 밖에 다섯을 본다. folders 의 예시 폴더마다 기능의 check 의 종료 코드가 적은 대로이고, units 에 적은 함수와 결정표의
check 는 통과한다. 예시 파일은 모두 어느 폴더나 file 항목에 든다. goethe-playground/press/markdown.py 가 있으면 장마다 그
넓힌 구문(document(text, extended=True))으로 읽힌다. 부록 나(예약된 낱말)와 부록 다(명령)가 검사기 쪽의 목록(기능과 함수와
결정표의 첫 낱말과 절 이름, 증거의 낱말, 명령, 명령의 선택)을 빠짐없이 싣는다. 채택되지 않은 문법 제안의 구문(PROPOSED)이 든
상자는 검사기가 읽지 못한다는(종료 코드 2) '검사:' 문단을 단다.
"""
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

from tests.conformance import GOETHE_LANG, PACKAGE, PROTOTYPE, TIMEOUT

GUIDE = os.path.join(GOETHE_LANG, "docs", "language")
EXAMPLES = os.path.join(GUIDE, "examples")
MANIFEST = os.path.join(EXAMPLES, "manifest.json")
MARKDOWN = os.path.join(os.path.dirname(GOETHE_LANG), "goethe-playground", "press", "markdown.py")
CLAIM = re.compile(r"^검사: (통과합니다\(종료 코드 0\)\.|실패합니다\(종료 코드 1\)\.|읽지 못합니다\(종료 코드 2\)\.)"
                   r"((?: `[^`]+`)*)$")
CLAIM_EXIT = {"통과합니다": 0, "실패합니다": 1, "읽지 못합니다": 2}
KINDS = ("file", "snippet", "session", "excerpt", "text")
OPS = ("whole", "replace", "before", "append")
# 채택되지 않은 문법 제안의 구문. 2026-11-28의 제안 가운데 미룬 둘(next 칸의 same, handled by <기능> as <사건>.
# docs/reviews/2026-11-28-proposals-grammar-2-5.md, 결정 89. within 의 시간 단위는 결정 88로, either A or B 는 결정 97로 채택)과 어휘 문법 제안(docs/proposals/vocabulary-grammar.md)의
# 꼴: 찾기 낱말과 복수형, 역방향 개수, fixed·starts at·changed by, 이름 타입, effect: none, 타입을 단 사건의 인자,
# constraint, 경계 없음. 이름 붙은 열거 타입(type <이름> is one of …)은 2단계가 들여 목록에 없다.
PROPOSED = [re.compile(p, re.M) for p in (
    r"\|\s*same\s*\|", r"\bhandled by \w+ as\b",
    r"\(singular:", r"\bplural:", r"\beach \w+:", r",\s*fixed\s*$", r"\bstarts at\b", r"\bchanged by\b",
    r"^type \w+ is name\b", r"\beffect: none\b", r"^event \w+\(\w+ :", r"^constraint \w+",
    r"\bno (upper|lower) bound\b")]


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def load_manifest(path=MANIFEST):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def chapters():
    """원고의 장(docs/language/ 의 .md). 이름 차례."""
    return sorted(fn for fn in os.listdir(GUIDE) if fn.endswith(".md"))


class Box:
    """원고의 상자 하나. line 은 여는 줄의 번호(1부터), claim 은 바로 뒤 문단이 '검사:' 로 시작하면 (줄 번호, 글)."""

    def __init__(self, line, lines, claim):
        self.line, self.lines, self.claim = line, lines, claim
        self.text = "\n".join(lines)


def boxes(text):
    lines = text.split("\n")
    out, i = [], 0
    while i < len(lines):
        if lines[i].startswith("```"):
            j = i + 1
            while j < len(lines) and lines[j] != "```":
                j += 1
            k = j + 1
            while k < len(lines) and lines[k] == "":
                k += 1
            claim = (k + 1, lines[k]) if k < len(lines) and lines[k].startswith("검사:") else None
            out.append(Box(i + 1, lines[i + 1:j], claim))
            i = j + 1
        else:
            i += 1
    return out


def parse_claim(claim):
    """'검사:' 문단을 (종료 코드, [인용…]) 으로. 꼴이 틀리면 None."""
    m = CLAIM.match(claim)
    if not m:
        return None
    return CLAIM_EXIT[m.group(1).split("(")[0]], re.findall(r"`([^`]+)`", m.group(2))


class Work:
    """임시 폴더 하나: checker/ 에 검사기, work/ 에 예시 폴더의 사본, bin/python3 은 지금의 인터프리터."""

    def __init__(self, base):
        self.root = tempfile.mkdtemp(prefix="goethe-guide-")
        self.checker = os.path.join(self.root, "checker")
        self.dir = os.path.join(self.root, "work")
        os.makedirs(self.checker)
        shutil.copy(os.path.join(PROTOTYPE, "goethe.py"), self.checker)
        shutil.copytree(os.path.join(PROTOTYPE, PACKAGE), os.path.join(self.checker, PACKAGE),
                        ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(os.path.join(EXAMPLES, base), self.dir,
                        ignore=shutil.ignore_patterns("__pycache__", ".goethe-evidence.json"))
        bindir = os.path.join(self.root, "bin")
        os.makedirs(bindir)
        with open(os.path.join(bindir, "python3"), "w", encoding="utf-8") as fh:
            fh.write('#!/bin/sh\nexec "%s" "$@"\n' % sys.executable)
        os.chmod(os.path.join(bindir, "python3"), 0o755)
        self.env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1",
                        GOETHE=os.path.join(self.checker, "goethe.py"),
                        PATH=bindir + os.pathsep + os.environ.get("PATH", ""))

    def close(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def path(self, name):
        return os.path.join(self.dir, *name.split("/"))

    def shell(self, cmd):
        p = subprocess.run(["sh", "-c", cmd], cwd=self.dir, env=self.env, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=TIMEOUT)
        return p.returncode, p.stdout.decode("utf-8")

    def check(self, folder, target=None):
        """폴더의 기능(target 을 주면 그 파일)을 check 한 (종료 코드, 출력)."""
        cmd = "python3 \"$GOETHE\" check " + (target or folder["feature"])
        if folder.get("world"):
            cmd += " --world " + folder["world"]
        return self.shell(cmd)


def place(work, snippet, box_text):
    """상자를 work 의 파일 하나에 넣는다. 문제가 있으면 그 글을 돌려준다."""
    ops = [k for k in OPS if k in snippet]
    if len(ops) != 1:
        return "넣는 법(%s)을 하나만 적어야 합니다" % ", ".join(OPS)
    target, op, new = work.path(snippet["file"]), ops[0], snippet.get("new")
    if new and op != "whole":
        return "new 는 whole 과 함께만 적습니다"
    if os.path.isfile(target) == bool(new):
        return ("새로 둘 파일 %s 이(가) 폴더 %s 에 이미 있습니다" if new else
                "넣을 파일 %s 이(가) 폴더 %s 에 없습니다") % (snippet["file"], snippet["base"])
    text = "" if new else read(target)
    if op == "whole":
        out = box_text + "\n"
    elif op == "append":
        out = text.rstrip("\n") + "\n\n" + box_text + "\n"
    else:
        old = snippet[op]
        n = text.count(old)
        if n != 1:
            return "%s 의 글이 %s 에 %d번 나옵니다 (한 번이어야 합니다): %r" % (op, snippet["file"], n, old[:60])
        out = text.replace(old, box_text if op == "replace" else box_text + "\n" + old)
    with open(target, "w", encoding="utf-8") as fh:
        fh.write(out)
    return None


def compare_claim(claim, code, out):
    """'검사:' 문단과 check 의 결과를 견준다. 어긋나면 그 글을 돌려준다."""
    want = parse_claim(claim)
    if want is None:
        return "'검사:' 문단의 꼴이 틀렸습니다: %r" % claim
    if want[0] != code:
        last = [ln for ln in out.splitlines() if ln.strip()][-1:] or ["(빈 출력)"]
        return "원고는 종료 코드 %d 라고 하지만 check 는 %d 입니다. 마지막 줄: %s" % (want[0], code, last[0].strip())
    for quote in want[1]:
        if not any(quote in ln for ln in out.splitlines()):
            return "인용 %r 이(가) check 의 출력에 없습니다" % quote
    return None


def first_unmatched(expected, actual):
    """expected 의 줄들이 actual 에 같은 차례로 나오는지. 처음 못 찾은 줄의 번호, 다 찾으면 None."""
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


def run_session(work, box, entry):
    """세션 상자 하나를 돌린다. 문제의 글 목록."""
    groups = []
    for k, ln in enumerate(box.lines):
        if ln.startswith("$ "):
            groups.append((ln[2:], box.line + 1 + k, []))
        elif groups:
            groups[-1][2].append((box.line + 1 + k, ln))
        elif ln.strip():
            return ["%d행: 세션의 첫 줄은 '$ ' 로 시작하는 명령이어야 합니다" % (box.line + 1 + k)]
    exits = entry.get("exits")
    if exits is None or len(exits) != len(groups):
        return ["%d행: 세션의 명령 %d개마다 종료 코드를 exits 에 적어야 합니다" % (box.line, len(groups))]
    problems = []
    for (cmd, no, expected), want in zip(groups, exits):
        code, out = work.shell(cmd)
        if code != want:
            problems.append("%d행: %s 의 종료 코드가 %d 입니다 (원고는 %d)" % (no, cmd, code, want))
        miss = first_unmatched([t for _, t in expected], out.splitlines())
        if miss is not None:
            problems.append("%d행: 출력에서 찾지 못한 줄: %r" % (expected[miss][0], expected[miss][1]))
    return problems


def check_chapter(name, entries, manifest, text=None):
    """장 하나의 상자들을 manifest 의 항목과 견주고 돌린다. 문제의 글 목록(앞에 '<장>:<줄>').

    text 를 주면 원고의 파일 대신 그 글을 본다(시험이 원고를 일부러 틀리게 고쳐 볼 때)."""
    text = read(os.path.join(GUIDE, name)) if text is None else text
    bs = boxes(text)
    problems = []
    if len(bs) != len(entries):
        problems.append("%s: 상자가 %d개인데 manifest 의 항목은 %d개입니다" % (name, len(bs), len(entries)))
    chain = []   # 바로 앞 snippet 이 넣은 것: [(snippet, 상자의 글)] (with_previous, session 의 after: previous)
    for box, entry in zip(bs, entries):
        where = "%s:%d" % (name, box.line)
        first = box.lines[0] if box.lines else ""
        if not first.startswith(entry.get("starts", "\0")):
            problems.append("%s: 상자의 첫 줄 %r 이(가) 항목의 starts %r 로 시작하지 않습니다 (차례가 어긋났습니다)"
                            % (where, first[:40], entry.get("starts")))
            break
        kinds = [k for k in KINDS if k in entry]
        if len(kinds) != 1:
            problems.append("%s: 항목의 종류(%s)를 하나만 적어야 합니다" % (where, ", ".join(KINDS)))
            continue
        kind = kinds[0]
        claim = box.claim[1] if box.claim else None
        if kind == "text":
            if claim is not None:
                problems.append("%s: text 상자 뒤에 '검사:' 문단이 있습니다" % where)
            continue
        if kind == "excerpt":
            path = os.path.join(EXAMPLES, *entry["excerpt"].split("/"))
            if not os.path.isfile(path):
                problems.append("%s: 예시 파일 %s 이(가) 없습니다" % (where, entry["excerpt"]))
            elif box.text not in read(path):
                problems.append("%s: 상자의 글이 예시 파일 %s 의 한 토막이 아닙니다" % (where, entry["excerpt"]))
            if claim is not None:
                problems.append("%s: excerpt 상자 뒤에 '검사:' 문단이 있습니다" % where)
            continue
        if kind == "file":
            path = os.path.join(EXAMPLES, *entry["file"].split("/"))
            if not os.path.isfile(path):
                problems.append("%s: 예시 파일 %s 이(가) 없습니다" % (where, entry["file"]))
                continue
            if read(path) != box.text + "\n":
                problems.append("%s: 상자의 글이 예시 파일 %s 과(와) 다릅니다" % (where, entry["file"]))
            if claim is not None:
                base = entry["file"].split("/")[0]
                folder = manifest["folders"].get(base)
                if folder is None:
                    problems.append("%s: 폴더 %s 이(가) folders 에 없어 check 할 수 없습니다" % (where, base))
                    continue
                work = Work(base)
                try:
                    bad = compare_claim(claim, *work.check(folder, entry.get("check")))
                finally:
                    work.close()
                if bad:
                    problems.append("%s: %s" % (where, bad))
            continue
        if kind == "snippet":
            sn = entry["snippet"]
            chain = (chain if sn.get("with_previous") else []) + [(sn, box.text)]
            if claim is None:
                problems.append("%s: snippet 상자 뒤에 '검사:' 문단이 없습니다" % where)
                continue
            folder = manifest["folders"].get(sn["base"])
            if folder is None:
                problems.append("%s: 폴더 %s 이(가) folders 에 없습니다" % (where, sn["base"]))
                continue
            if any(s["base"] != sn["base"] for s, _ in chain):
                problems.append("%s: with_previous 의 snippet 들은 같은 폴더(base)에 넣어야 합니다" % where)
                continue
            work = Work(sn["base"])
            try:
                bad = place_all(work, chain) or compare_claim(claim, *work.check(folder, sn.get("check")))
            finally:
                work.close()
            if bad:
                problems.append("%s: %s" % (where, bad))
            continue
        # session
        if claim is not None:
            problems.append("%s: 세션 상자 뒤에는 '검사:' 문단을 두지 않습니다(출력이 상자 안에 있습니다)" % where)
        se = entry["session"]
        work = Work(se["base"])
        try:
            if se.get("after") == "previous":
                if not chain or chain[-1][0]["base"] != se["base"]:
                    problems.append("%s: after: previous 인데 앞에 같은 폴더의 snippet 이 없습니다" % where)
                    continue
                bad = place_all(work, chain)
                if bad:
                    problems.append("%s: %s" % (where, bad))
                    continue
            problems += ["%s: %s" % (name, p) for p in run_session(work, box, se)]
        finally:
            work.close()
    return problems


def place_all(work, chain):
    """[(snippet, 상자의 글)] 을 차례로 넣는다. 처음 난 문제의 글, 없으면 None."""
    for sn, text in chain:
        bad = place(work, sn, text)
        if bad:
            return bad
    return None


def check_folders(manifest):
    problems = []
    for base, folder in sorted(manifest["folders"].items()):
        if not os.path.isdir(os.path.join(EXAMPLES, base)):
            problems.append("folders: 폴더 %s 이(가) 없습니다" % base)
            continue
        work = Work(base)
        try:
            for target in [None] + folder.get("units", []):     # None 은 기능이다. 단위는 모두 통과해야 한다
                want = 0 if target else folder.get("exit", 0)
                code, out = work.check(folder, target)
                if code != want:
                    last = [ln for ln in out.splitlines() if ln.strip()][-1:] or ["(빈 출력)"]
                    problems.append("folders: %s 의 check 종료 코드가 %d 입니다 (적은 것은 %d). %s"
                                    % ("/".join([base] + ([target] if target else [])), code, want, last[0].strip()))
        finally:
            work.close()
    return problems


def check_coverage(manifest):
    """예시 파일이 모두 folders 의 폴더나 file 항목에 드는지."""
    used = {e.get("file") or e.get("excerpt") for es in manifest["chapters"].values() for e in es
            if "file" in e or "excerpt" in e}
    problems = []
    for dirpath, dirnames, filenames in os.walk(EXAMPLES):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for fn in filenames:
            rel = os.path.relpath(os.path.join(dirpath, fn), EXAMPLES).replace(os.sep, "/")
            if rel in ("manifest.json", "README.md") or fn == ".goethe-evidence.json":
                continue
            if rel.split("/")[0] not in manifest["folders"] and rel not in used:
                problems.append("예시 파일 %s 이(가) 어느 폴더(folders)에도, 어느 file 항목에도 들지 않습니다" % rel)
    missing = sorted(set(chapters()) - set(manifest["chapters"]))
    extra = sorted(set(manifest["chapters"]) - set(chapters()))
    problems += ["manifest 의 chapters 에 장 %s 이(가) 없습니다" % n for n in missing]
    problems += ["manifest 의 chapters 에 원고에 없는 장 %s 이(가) 있습니다" % n for n in extra]
    return problems


def check_lists():
    """부록 나, 다가 검사기의 목록을 빠짐없이 싣는지. 낱말은 인라인 코드(`…`)로 있어야 한다."""
    sys.path.insert(0, PROTOTYPE)
    try:
        from goethe_lang import decision, function
        from goethe_lang.cli import arg_parser
        from goethe_lang.ir import SECTIONS
        from goethe_lang.lint import EVIDENCE
    finally:
        sys.path.remove(PROTOTYPE)
    words = read(os.path.join(GUIDE, "appendix-b-words.md"))
    commands = read(os.path.join(GUIDE, "appendix-c-commands.md"))
    codes = lambda text: set(re.findall(r"`([^`]+)`", text))
    problems = []
    units = [w for kind, mod in (("function", function), ("decision", decision)) for w in (kind,) + mod.SECTIONS]
    for w in ["feature"] + list(SECTIONS) + units + list(EVIDENCE):
        if w not in codes(words):
            problems.append("appendix-b-words.md: 검사기의 낱말 %s 이(가) 없습니다" % w)
    sub = arg_parser()._subparsers._group_actions[0].choices
    for name, p in sub.items():
        if name not in codes(commands):
            problems.append("appendix-c-commands.md: 명령 %s 이(가) 없습니다" % name)
        for a in p._actions:
            for opt in a.option_strings:
                if opt in ("-h", "--help"):
                    continue
                if not any(c == opt or c.startswith(opt + " ") for c in codes(commands)):
                    problems.append("appendix-c-commands.md: %s 의 선택 %s 이(가) 없습니다" % (name, opt))
    return problems


def check_proposals(names):
    """채택되지 않은 제안의 구문이 든 상자는 '검사: 읽지 못합니다(종료 코드 2).' 를 단다."""
    problems = []
    for name in names:
        for box in boxes(read(os.path.join(GUIDE, name))):
            if any(p.search(box.text) for p in PROPOSED):
                claim = parse_claim(box.claim[1]) if box.claim else None
                if claim is None or claim[0] != 2:
                    problems.append("%s:%d: 채택되지 않은 문법 제안의 구문이 든 상자인데, 읽지 못한다는 '검사:' 문단이 없습니다"
                                    % (name, box.line))
    return problems


def markdown_module():
    """goethe-playground 의 조판기(press/markdown.py). 없으면 None."""
    if not os.path.isfile(MARKDOWN):
        return None
    spec = importlib.util.spec_from_file_location("press_markdown", MARKDOWN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_markdown(names):
    md = markdown_module()
    if md is None:
        return []
    problems = []
    for name in names:
        try:
            md.document(read(os.path.join(GUIDE, name)), extended=True)
        except md.MarkdownError as e:
            problems.append("%s: 조판기(press/markdown.py)가 읽지 못합니다: %s" % (name, e))
    return problems


def problems(names=None, jobs=None):
    """모든 검사의 문제 목록. 장마다(와 예시 폴더의 검사) 따로 돌 수 있어 jobs 개의 스레드로 나눠 돌린다.

    장 안의 상자는 차례대로 돈다(session 의 after: previous 가 앞 상자에 기댄다)."""
    manifest = load_manifest()
    everything = not names
    names = names or chapters()
    out = check_coverage(manifest) + check_markdown(names) + check_proposals(names)
    if everything:
        out += check_lists()
    jobs = jobs or min(8, os.cpu_count() or 1)
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = [pool.submit(check_chapter, name, manifest["chapters"].get(name, []), manifest)
                   for name in names]
        folders = pool.submit(check_folders, manifest) if everything else None
        for f in futures:
            out += f.result()
        if folders is not None:
            out += folders.result()
    return out


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    found = problems(argv or None)
    for p in found:
        print(p)
    n = sum(len(load_manifest()["chapters"].get(c, [])) for c in (argv or chapters()))
    print("언어 안내서: 상자 %d개, 문제 %d개" % (n, len(found)))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
