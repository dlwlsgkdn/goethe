#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""저장소의 검사를 로컬에서 한 번에 돌린다. GitHub Actions 의 검사(ci.yml, changes.yml)를 대신한다.

  sh scripts/check.sh                 빠른 검사(기본). git 훅 pre-push 가 이것을 돌린다
  sh scripts/check.sh --changed       바뀐 모듈의 빠른 검사만(기준: origin/main 과의 병합 기준 + 작업 트리). PR을 올리기 전에
                                      돌리고 요약을 PR 본문의 "확인" 칸에 붙인다
  sh scripts/check.sh --full          전체 검사. PR마다 돌리지는 않는다(goethe-lang 의 결정 390)
  sh scripts/check.sh --module goethe-lang --module repo
  sh scripts/check.sh --list          무엇을 돌릴지만 보인다

빠른 검사: 검사기 회귀 테스트, 시연 재현, 적합성 묶음, 문서 출력 검사, 언어 안내서의 예, §8 표의
일치, 두 모듈의 VERSION 과 CHANGELOG 의 일치, 커밋된 site/ 와 원본의 일치, 변경 조각의 스크립트 시험과 꼴, PR 규칙(pr-check).
전체 검사: 빠른 검사에 더해 goethe-lang 단위 시험(조각으로 나눠 동시에), playground 빌드의 시험, 브라우저 selftest 를
돌린다. Playwright 가 없어 돌지 못한 selftest 는 "건너뜀"으로 요약에 남는다.
이 셋은 --full 에만 있다. --changed 만 주면 무엇을 고쳤든 셋은 돌지 않으므로, PR을 올리기 전에 고친 곳을 보는 시험 파일을
따로 돌린다(CONVENTIONS.md 의 "검사"). --full --changed 는 바뀐 모듈의 셋까지 돌린다.

모두 Python 3.14 하나로 돈다(goethe-lang 의 결정 373. 예전에는 --full 이 3.9, 3.13, 3.14 에서 되풀이했다). 3.14 는
check.sh 가 찾고, 찾지 못하면 아무것도 돌리지 않고 2 로 멈춘다. selftest 를 띄우는 Python 만 다른 판이어도 된다(3.14 에
Playwright 가 없으면 PATH 의 python3 와 python 을 보고, --selftest-python 으로 줄 수도 있다). 그 Python 은 브라우저를
부리기만 하고, 검사기는 브라우저 안의 Pyodide 에서 돈다.

검사마다 작업 트리(커밋하지 않은 변경과 추적하지 않는 새 파일을 포함하고, .gitignore 가 빼는 것과 저장소 안에
놓인 다른 작업 트리는 뺀다)의 사본을 따로 만들어 그 안에서 돌린다. 검사기가 진술 옆에 .goethe-evidence.json 을
쓰므로, 같은 폴더에서 동시에 돌리면 서로의 결과를 바꾼다. 변경 조각의 검사(repo)는 git 이력을 읽으므로 저장소
자리에서 돈다.

실패가 하나라도 있으면 1, 명령줄이나 환경의 문제는 2, 모두 통과하면(건너뜀이 있어도) 0 으로 끝난다.
--strict 를 주면 건너뜀, 커밋하지 않은 변경, 기준(origin/main)을 포함하지 않는 HEAD 도 실패로 센다.

Python 3.14 의 표준 라이브러리만 쓴다.
"""
import argparse
import concurrent.futures
import difflib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULES = ("goethe-lang", "goethe-playground", "repo")

# 검사가 도는 판 하나(goethe-lang 의 결정 373). 브라우저의 Pyodide 도 3.14 다. 바꾸면 check.sh 의 want, .github/workflows/ 의
# python-version, 판을 약속하는 글을 함께 바꾼다(test_check.py 의 test_the_version_is_the_same_everywhere 가 본다).
PYTHON = "3.14"

# 바뀐 파일의 자리 → 검사할 모듈. playground 의 빌드는 goethe-lang 의 prototype 과 guide-ai.md 를 싣고,
# 검사 스크립트 자신이 바뀌면 모두 돌린다.
ALL = set(MODULES)


def modules_for(path):
    top = path.split("/", 1)[0]
    if top == "goethe-lang":
        return {"goethe-lang", "goethe-playground", "repo"}
    if path.startswith("goethe-playground/research/"):
        # goethe-lang 의 단위 시험(c21 의 97종 대조)이 research/bad-inputs-97/ 을 읽는다.
        return {"goethe-lang", "goethe-playground", "repo"}
    if top == "goethe-playground":
        return {"goethe-playground", "repo"}
    if top in ("scripts", ".githooks"):
        return set(ALL)
    return {"repo"}


def die(msg):
    """명령줄이나 환경의 문제. 검사의 실패(1)와 가르려고 2 로 끝낸다."""
    print("오류: " + msg, file=sys.stderr)
    sys.exit(2)


class Check(object):
    """검사 하나. argv 의 {py} 는 그 판의 인터프리터로 바뀐다."""

    def __init__(self, cid, module, title, argv=None, cwd=".", tier="fast", runs="each",
                 func=None, cost=10, in_repo=False, warn_only=False, after=None, min_timeout=None):
        self.cid = cid
        self.module = module
        self.title = title
        self.argv = argv
        self.cwd = cwd
        self.tier = tier
        self.runs = runs          # "each": 돌릴 인터프리터마다, "one": 판과 상관없이 한 번, "selftest": Playwright 가 있는 것 하나
        self.func = func
        self.cost = cost          # 대략의 초. 오래 걸리는 것부터 띄워 벽시계 시간을 줄인다
        self.in_repo = in_repo
        self.warn_only = warn_only
        self.after = after or []
        self.min_timeout = min_timeout   # 이 검사만의 시간 제한의 아래 끝(분). --timeout 이 더 길면 그것을 쓴다

    def timeout(self, args):
        """이 검사의 시간 제한(분)."""
        return max(args.timeout, self.min_timeout or 0)


class Task(object):
    def __init__(self, check, py, label, argv=None, skip=None, after=None, cost=None):
        self.check = check
        self.py = py                       # Interp 또는 None
        self.label = label
        self.argv = argv if argv is not None else check.argv
        self.skip = skip
        self.after = after or []
        self.cost = check.cost if cost is None else cost
        self.status = None                 # 통과, 실패, 경고, 건너뜀
        self.seconds = 0.0
        self.log = None
        self.note = ""


class Interp(object):
    def __init__(self, path, version):
        self.path = path
        self.version = version             # "3.9" 꼴

    def __repr__(self):
        return "%s(%s)" % (self.version, self.path)


# ---------------------------------------------------------------- 판 보기


def probe(path):
    try:
        out = subprocess.run([path, "-c", "import sys; print('%d.%d' % sys.version_info[:2])"],
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return out.stdout.decode().strip() or None


def running_version():
    return "%d.%d" % sys.version_info[:2]


def has_playwright(path):
    r = subprocess.run([path, "-c", "import playwright.sync_api"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return r.returncode == 0


# ---------------------------------------------------------------- 검사의 목록


def version_match(root):
    """모듈의 VERSION 이 CHANGELOG.md 에 '## <버전> ' 항목으로 있는지(ci.yml 의 grep 과 같다)."""
    def run(cwd, log):
        version = open(os.path.join(cwd, root, "VERSION"), encoding="utf-8").read().strip()
        text = open(os.path.join(cwd, root, "CHANGELOG.md"), encoding="utf-8").read()
        ok = re.search(r"^## %s " % re.escape(version), text, re.M) is not None
        log.write("%s/VERSION = %s, CHANGELOG.md 에 '## %s ' 항목이 %s\n" % (
            root, version, version, "있습니다" if ok else "없습니다"))
        return 0 if ok else 1
    return run


def demo_matches(timeout):
    """sh run_demo.sh 의 표준 출력이 demo_output.txt 와 바이트까지 같은지(옛 ci.yml 처럼 표준 출력만 견준다)."""
    def run(cwd, log, env):
        proto = os.path.join(cwd, "goethe-lang", "prototype")
        r = subprocess.run(["sh", "run_demo.sh"], cwd=proto, env=env, timeout=timeout,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if r.stderr:
            log.write("표준 오류(견주지 않음):\n%s\n" % r.stderr.decode("utf-8", "replace"))
        want = open(os.path.join(proto, "demo_output.txt"), "rb").read()
        if r.stdout == want:
            log.write("run_demo.sh 의 출력이 demo_output.txt 와 같습니다 (%d바이트)\n" % len(want))
            return 0
        diff = difflib.unified_diff(want.decode("utf-8", "replace").splitlines(),
                                    r.stdout.decode("utf-8", "replace").splitlines(),
                                    "demo_output.txt", "run_demo.sh 의 출력", lineterm="", n=2)
        log.write("run_demo.sh 의 출력이 demo_output.txt 와 다릅니다\n")
        log.write("\n".join(list(diff)[:200]) + "\n")
        return 1
    return run


def checks():
    return [
        # goethe-lang: ci.yml 의 goethe-lang 작업
        Check("lang-regress", "goethe-lang", "검사기 회귀 테스트",
              ["{py}", "-m", "unittest", "test_goethe"], cwd="goethe-lang/prototype", cost=15),
        Check("lang-demo", "goethe-lang", "시연 재현", func="demo", cost=15),
        Check("lang-conformance", "goethe-lang", "적합성 묶음",
              ["{py}", "-m", "tests.conformance"], cwd="goethe-lang", cost=60),
        Check("lang-doc-outputs", "goethe-lang", "문서 출력 검사",
              ["{py}", "-m", "tests.doc_outputs"], cwd="goethe-lang", cost=8),
        Check("lang-guide", "goethe-lang", "언어 안내서(docs/language/)의 예와 검사기의 결과",
              ["{py}", "-m", "tests.language_guide"], cwd="goethe-lang", cost=45),
        Check("lang-diag-table", "goethe-lang", "guide-ai.md §8 의 표와 진단 레지스트리의 일치",
              ["{py}", "tools/diagnostics_table.py", "--check"], cwd="goethe-lang", cost=2),
        # 3.9 의 조각 c21-bad-inputs 가 홀로 499초, --full 안에서는 더 걸린다. 기본 설정으로 --full 이 통과하게 조각마다
        # 40분까지 기다린다(199-0 의 답 (가), 사용자가 2026-12-20 에 정함, goethe-lang 의 결정 282)
        Check("lang-unit", "goethe-lang", "단위 시험(적합성 묶음, 문서 출력 검사, 진단 레지스트리 따위)",
              None, cwd="goethe-lang", tier="full", func="shards", min_timeout=40),
        Check("lang-version", "goethe-lang", "VERSION과 CHANGELOG의 일치", func="version",
              runs="one", cost=1, in_repo=True),
        # goethe-playground: ci.yml 의 goethe-playground 작업
        # (아래의 제한은 3.9 판이 돌던 때에 그 판의 시간으로 정했다. 3.9 를 돌리지 않게 된 뒤에도(결정 373) 다시 재지 않고 그대로 둔다)
        Check("pg-version", "goethe-playground", "VERSION과 CHANGELOG의 일치", func="version",
              runs="one", cost=1, in_repo=True),
        # 3.9 판이 --full 안에서 1491초(2026-12-18)에서 2384초(2026-12-25, PR #214)까지 늘었고, PR #213 의 한 실행은 40분을
        # 넘겼다. 60분까지 기다린다(사용자가 2026-12-25 에 정함, 결정 324. 그 전에는 40분, 결정 282)
        Check("pg-site", "goethe-playground", "커밋된 site/ 와 원본의 일치",
              ["{py}", "goethe-playground/press/build.py", "--check"], cost=60, min_timeout=60),
        Check("pg-press", "goethe-playground", "빌드의 테스트",
              ["{py}", "-m", "unittest", "test_press"], cwd="goethe-playground/press",
              # 연습 7~9(PG-07e)의 증명이 questions 를 서른 번 남짓 돌려, 3.9 판이 --full 안에서 20분을 넘는다(2026-11-29.
              # 그 전에도 1172초로 제한에 가까웠다). 40분까지 기다리다가, 3.9 판이 --full 안에서 3568초(2026-12-20, PR #199)까지
              # 걸려 기본 설정으로 --full 이 통과하게 90분으로 늘렸다(199-0 의 답 (가), goethe-lang 의 결정 282)
              tier="full", cost=180, min_timeout=90),
        Check("pg-selftest", "goethe-playground", "브라우저의 Pyodide 로 작업실 자체 검사",
              None, tier="full", runs="selftest", func="selftest", cost=150, min_timeout=60),
        # repo: changes.yml
        Check("repo-tools", "repo", "변경 조각 스크립트의 테스트",
              ["{py}", "-m", "unittest", "discover", "-s", "tools", "-t", "."],
              cost=20, in_repo=True),
        Check("repo-scripts", "repo", "검사 스크립트의 테스트",
              ["{py}", "-m", "unittest", "discover", "-s", "scripts", "-t", "."],
              cost=5, in_repo=True),
        Check("repo-fragments", "repo", "쌓인 조각의 꼴",
              ["{py}", "tools/changes.py", "check"], cost=2, in_repo=True),
        Check("repo-pending", "repo", "쌓인 조각과 매겨질 버전",
              ["{py}", "tools/changes.py", "pending"], cost=2, in_repo=True),
        Check("repo-pr", "repo", "PR의 규칙(pr-check)", None, func="pr",
              cost=5, in_repo=True),
    ]


# ---------------------------------------------------------------- 계획


def git(*args):
    r = subprocess.run(["git", "-C", ROOT] + list(args), stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    if r.returncode != 0:
        return None
    return r.stdout.decode("utf-8", "replace")


def changed_files(base):
    files = set()
    mb = git("merge-base", base, "HEAD")
    if mb is None:
        return None
    # 옮긴 파일은 옛 자리와 새 자리를 함께 센다.
    for out in (git("diff", "--name-only", "--no-renames", mb.strip(), "HEAD"),
                git("diff", "--name-only", "--no-renames", "HEAD"),
                git("ls-files", "--others", "--exclude-standard")):
        if out:
            files.update(l for l in out.splitlines() if l)
    return sorted(files)


def shard_names():
    """조각 이름은 scripts/unit_shards.py 의 SHARDS 에서 읽는다."""
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    try:
        import unit_shards
    finally:
        sys.path.pop(0)
    return [name for name, _ in unit_shards.SHARDS]


# 조각마다 대략의 초(3.9 로컬, 2026-11-23). 긴 것부터 띄운다. evidence 는 2027-01-01 에 잰 rest 와의 비(350초쯤과 780초쯤)로 맞췄다.
SHARD_COST = {"c21-bad-inputs": 190, "no-bypass": 105, "rest": 130, "c21-cases": 58, "evidence": 58}


def plan(args):
    if args.python:
        interps = []
        for path in args.python:
            # 검사는 사본 안에서 돌므로 상대 경로를 절대 경로로 바꾼다. venv 가 살도록 링크는 풀지 않는다.
            full = os.path.abspath(shutil.which(path) or path)
            v = probe(full)
            if v is None:
                die("--python %s 를 실행하지 못했습니다" % path)
            if any(i.version == v for i in interps):
                die("--python 에 같은 판(%s)이 둘입니다" % v)
            interps.append(Interp(full, v))
    else:
        if running_version() != PYTHON:
            die("검사는 Python %s 로만 돌립니다(지금은 %s, %s). %s 를 찾아 주는 sh scripts/check.sh 로 돌리십시오"
                % (PYTHON, running_version(), sys.executable, PYTHON))
        interps = [Interp(sys.executable, PYTHON)]
    if args.selftest_python:
        full = os.path.abspath(shutil.which(args.selftest_python) or args.selftest_python)
        if probe(full) is None:     # 예전에는 Playwright 를 찾다가 FileNotFoundError 의 Traceback 으로 끝났다(goethe-lang 의 C-67)
            die("--selftest-python %s 를 실행하지 못했습니다(%s). Playwright 가 깔린 Python 의 경로를 "
                "주십시오. 판은 상관없습니다"
                % (args.selftest_python, "Python 으로 돌지 않는 파일입니다" if os.path.exists(full) else "그 경로에 파일이 없습니다"))

    def interps_for(runs):
        if runs == "one":
            return interps[:1]
        if runs == "selftest":
            cands = [args.selftest_python] if args.selftest_python else [i.path for i in interps]
            if not args.selftest_python and not args.python:
                cands += [p for p in (shutil.which("python3"), shutil.which("python")) if p]
            for path in cands:
                full = os.path.abspath(shutil.which(path) or path)
                if has_playwright(full):
                    return [Interp(full, probe(full) or "?")]
            return []
        return interps

    mods = set(args.module) if args.module else set(ALL)
    if args.changed is not None:
        files = changed_files(args.changed)
        if files is None:
            die("--changed 의 기준 %s 를 찾지 못했습니다. git fetch origin main 을 먼저 하십시오" % args.changed)
        sel = set()
        for f in files:
            sel |= modules_for(f)
        mods &= sel | {"repo"}

    tasks = []
    for c in checks():
        if c.module not in mods:
            continue
        if c.tier == "full" and not args.full:
            continue
        if args.only and c.cid not in args.only:
            continue
        if c.cid in args.skip:
            continue
        got = interps_for(c.runs)
        if not got:
            tasks.append(Task(c, None, "%s: %s (Playwright)" % (c.module, c.title),
                              skip="Playwright 가 있는 Python 을 찾지 못했습니다(--selftest-python)"))
        for py in got:
            if c.func == "shards":
                tasks.extend(shard_tasks(c, py))
            elif c.func == "selftest":
                for b in args.browser:
                    t = Task(c, py, "%s: %s (%s, Python %s)" % (c.module, c.title, b, py.version),
                             argv=["{py}", "goethe-playground/tools/selftest_browser.py",
                                   "--browser", b])
                    if b != "chromium":
                        t.note = "Chromium 밖의 브라우저는 기록만 한다(설계 8.4)"
                    tasks.append(t)
            else:
                label = c.title if c.runs == "one" else "%s (Python %s)" % (c.title, py.version)
                tasks.append(Task(c, py, "%s: %s" % (c.module, label)))
    return tasks


def shard_tasks(c, py):
    """조각마다 검사 하나, 그리고 조각들이 모든 시험을 한 번씩 돌렸는지 보는 검사 하나.

    조각은 돌린 시험의 id 를 {ids}/<판>/<판>/<조각>.ids 에, 그 판이 발견한 시험을 <조각>.expected 에 쓰고,
    마지막 검사가 {ids}/<판> 을 읽는다.
    """
    out = []
    root = os.path.join("{ids}", py.version)
    for name in shard_names():
        out.append(Task(c, py, "goethe-lang: 단위 시험 [%s] (Python %s)" % (name, py.version),
                        argv=["{py}", "../scripts/unit_shards.py", "run", name,
                              "--ids-out", os.path.join(root, py.version, name + ".ids"),
                              "--expected-out", os.path.join(root, py.version, name + ".expected")],
                        cost=SHARD_COST.get(name, 60)))
    deps = list(out)
    out.append(Task(c, py, "goethe-lang: 단위 시험이 빠짐없이 한 번씩 (Python %s)" % py.version,
                    argv=["{py}", "../scripts/unit_shards.py", "check", root, "--versions", py.version],
                    after=deps, cost=5))
    return out


# ---------------------------------------------------------------- 실행


def snapshot_files():
    out = git("ls-files", "-z", "--cached", "--others", "--exclude-standard")
    if out is None:
        die("git ls-files 가 실패했습니다. 저장소 안에서 돌리십시오")
    # 끝에 '/' 가 붙은 항목은 저장소 안에 놓인 다른 작업 트리나 저장소다(.claude/worktrees/<이름>/ 따위). git 이 그 안으로
    # 들어가지 않고 폴더 하나로 낸 것이고, 이 작업 트리의 파일이 아니므로 뺀다. make_snapshot 이 폴더를 건너뛰게 하면
    # '/' 없이 나오는 서브모듈까지 말없이 빠지므로 여기서 거른다.
    return [p for p in out.split("\0") if p and not p.endswith("/")]


def make_snapshot(files, dest):
    for rel in files:
        src = os.path.join(ROOT, rel)
        if not os.path.lexists(src):     # 작업 트리에서 지운 파일
            continue
        dst = os.path.join(dest, rel)
        d = os.path.dirname(dst)
        if not os.path.isdir(d):
            os.makedirs(d)
        if os.path.islink(src):
            os.symlink(os.readlink(src), dst)
        else:
            shutil.copy2(src, dst)


def git_local_env_vars():
    out = git("rev-parse", "--local-env-vars")
    names = set((out or "").split())
    # git 이 판에 따라 빠뜨릴 수 있는 것도 함께 뺀다.
    names |= {"GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_COMMON_DIR",
              "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_PREFIX", "GIT_NAMESPACE", "GIT_CEILING_DIRECTORIES"}
    return names


GIT_LOCAL = None
JOBS_ENV = "GOETHE_CHECK_JOBS"   # 명령을 여럿 띄우는 검사가 위 한도로 읽는다(goethe-lang/tests/conformance 의 workers)


def shim_env(py, tmp, jobs):
    """그 판이 python3 과 python 으로 불리게 한다(run_demo.sh 와 build.py 의 하위 프로세스).

    git 훅 안에서는 git 이 GIT_DIR 따위를 넘긴다. 그대로 두면 시험이 임시 폴더에서 부르는 git 이
    이 저장소를 고친다. 그래서 저장소를 가리키는 GIT_* 변수를 뺀다.
    -j 의 수(jobs)도 넘긴다. 검사 하나가 안에서 함께 띄우는 명령의 위 한도다.
    """
    env = dict(os.environ)
    for name in GIT_LOCAL or ():
        env.pop(name, None)
    env["PYTHONUTF8"] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env[JOBS_ENV] = str(max(1, jobs))
    if py is None:
        return env
    bindir = os.path.join(tmp, "bin")
    os.makedirs(bindir)
    for name in ("python3", "python"):
        os.symlink(py.path, os.path.join(bindir, name))
    env["PATH"] = bindir + os.pathsep + env.get("PATH", "")
    return env


def pr_argv(args):
    branch = args.branch or os.environ.get("GITHUB_HEAD_REF") or \
        (git("rev-parse", "--abbrev-ref", "HEAD") or "").strip()
    if branch in ("", "HEAD"):
        branch = os.environ.get("GITHUB_REF_NAME", "")
    if not branch:
        return None, "브랜치 이름을 알 수 없습니다(HEAD 가 떨어져 있음). --branch 로 주십시오"
    if branch == "main":
        return None, "main 에서는 PR 규칙을 보지 않습니다. 작업은 브랜치에서 합니다"
    if git("rev-parse", "--verify", "--quiet", args.base) is None:
        return None, "기준 %s 가 없습니다. git fetch origin main 을 먼저 하십시오" % args.base
    mb = (git("merge-base", args.base, "HEAD") or "").strip()
    head = (git("rev-parse", "HEAD") or "").strip()
    if not mb or mb == head:
        return None, "HEAD 가 %s 의 조상이라 볼 PR이 없습니다" % args.base
    argv = ["{py}", "tools/changes.py", "pr-check", "--base", args.base, "--head", "HEAD",
            "--branch", branch]
    if args.pr_body:
        argv += ["--body-file", os.path.abspath(args.pr_body)]
    return argv, None


class Runner(object):
    def __init__(self, args, tasks, base, work):
        self.args = args
        self.tasks = tasks
        self.base = base
        self.work = work
        self.lock = threading.Lock()
        self.done = 0
        self.total = len([t for t in tasks if t.skip is None])

    def fill(self, argv, ids, py):
        out = []
        for a in argv:
            if a == "{py}":
                out.append(py.path)
            else:
                out.append(a.replace("{ids}", ids))
        return out

    def run_one(self, i, t):
        start = time.time()
        tmp = None
        t.log = os.path.join(self.work, "%02d-%s.log" % (i, t.check.cid))
        ids = os.path.join(self.work, "unit-ids")
        try:
            tmp = tempfile.mkdtemp(prefix="t%02d-" % i, dir=self.work)
            env = shim_env(t.py, tmp, self.args.jobs)
            with open(t.log, "w", encoding="utf-8") as log:
                log.write("# %s\n" % t.label)
                if t.check.in_repo:
                    cwd = ROOT
                else:
                    # 처음에 한 번 뜬 작업 트리(self.base)를 검사마다 따로 복사한다.
                    cwd = os.path.join(tmp, "tree")
                    shutil.copytree(self.base, cwd, symlinks=True)
                if t.check.func == "version":
                    root = "goethe-lang" if t.check.module == "goethe-lang" else "goethe-playground"
                    code = version_match(root)(cwd, log)
                elif t.check.func == "demo":
                    try:
                        code = demo_matches(self.args.timeout * 60)(cwd, log, env)
                    except subprocess.TimeoutExpired:
                        log.write("\n시간 제한 %d분을 넘겨 멈췄습니다\n" % self.args.timeout)
                        code = 124
                else:
                    argv = t.argv
                    if t.check.func == "pr":
                        argv, why = pr_argv(self.args)
                        if argv is None:
                            t.status, t.note = "건너뜀", why
                            log.write("건너뜀: %s\n" % why)
                            return
                    argv = self.fill(argv, ids, t.py)
                    for a in argv:
                        if a.startswith(os.path.join(ids, "")) and a.endswith((".ids", ".expected")):
                            os.makedirs(os.path.dirname(a), exist_ok=True)
                    log.write("$ (cd %s && %s)\n" % (os.path.relpath(os.path.join(cwd, t.check.cwd), cwd)
                                                     if not t.check.in_repo else t.check.cwd,
                                                     " ".join(argv)))
                    log.flush()
                    try:
                        r = subprocess.run(argv, cwd=os.path.join(cwd, t.check.cwd), env=env,
                                           stdout=log, stderr=subprocess.STDOUT,
                                           timeout=t.check.timeout(self.args) * 60)
                        code = r.returncode
                    except subprocess.TimeoutExpired:
                        log.write("\n시간 제한 %d분을 넘겨 멈췄습니다\n" % t.check.timeout(self.args))
                        code = 124
            if code == 0:
                t.status = "통과"
            elif t.check.cid == "pg-selftest" and "Chromium 밖" in t.note:
                t.status = "경고"
            else:
                t.status = "실패"
        except Exception as e:  # 검사 스크립트 자신의 문제도 실패로 남긴다
            t.status = "실패"
            t.note = "검사를 돌리지 못했습니다: %r" % (e,)
            try:
                with open(t.log, "a", encoding="utf-8") as log:
                    log.write("\n%s\n" % t.note)
            except OSError:
                pass
        finally:
            t.seconds = time.time() - start
            if tmp:
                shutil.rmtree(tmp, ignore_errors=True)
            with self.lock:
                self.done += 1
                print("[%2d/%d] %-4s %6.1f초  %s" % (self.done, self.total, t.status, t.seconds, t.label),
                      flush=True)

    def run(self):
        todo = [t for t in self.tasks if t.skip is None]
        for t in self.tasks:
            if t.skip is not None:
                t.status, t.note = "건너뜀", t.skip
        jobs = max(1, self.args.jobs)
        pending = sorted(todo, key=lambda t: -t.cost)
        running = {}
        index = {id(t): n for n, t in enumerate(self.tasks)}
        with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
            while pending or running:
                ready = [t for t in pending if all(d.status is not None for d in t.after)]
                while ready and len(running) < jobs:
                    t = ready.pop(0)
                    pending.remove(t)
                    running[pool.submit(self.run_one, index[id(t)], t)] = t
                if not running:
                    break
                fin, _ = concurrent.futures.wait(list(running), return_when=concurrent.futures.FIRST_COMPLETED)
                for f in fin:
                    running.pop(f)
                    f.result()


# ---------------------------------------------------------------- 요약


def tail(path, n):
    try:
        lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    except OSError:
        return ""
    return "\n".join(lines[-n:])


def filtered(args):
    return bool(args.only or args.skip or args.module or args.changed is not None or args.python)


def summarize(args, tasks, elapsed, dirty, behind, head):
    counts = {}
    for t in tasks:
        counts[t.status] = counts.get(t.status, 0) + 1
    mode = "전체 검사(--full)" if args.full else "빠른 검사"
    if filtered(args):
        mode += ", 일부만(--only/--skip/--module/--changed/--python)"
    lines = []
    lines.append("scripts/check.sh %s: 커밋 %s%s, %s" % (
        " ".join(args.argv) or "(기본)", head, " + 커밋하지 않은 변경" if dirty else "", mode))
    runnable = len([t for t in tasks if t.skip is None])
    lines.append("통과 %d, 실패 %d, 경고 %d, 건너뜀 %d (검사 %d개, %.0f초, 동시에 %d개)" % (
        counts.get("통과", 0), counts.get("실패", 0), counts.get("경고", 0), counts.get("건너뜀", 0),
        len(tasks), elapsed, max(1, min(args.jobs, runnable))))
    if behind:
        lines.append("주의: HEAD 가 %s 를 포함하지 않습니다. main 위로 다시 쌓은 뒤 다시 돌리십시오" % args.base)
    rows = []
    for t in tasks:
        secs = "" if t.status == "건너뜀" else "%.0f초" % t.seconds
        rows.append("| %s | %s | %s | %s |" % (t.status, t.label, secs, t.note.replace("|", "/")))
    return lines, rows


def write_summary_md(path, lines, rows):
    with open(path, "w", encoding="utf-8") as f:
        f.write("```\n%s\n```\n\n" % "\n".join(lines))
        f.write("| 결과 | 검사 | 시간 | 메모 |\n| --- | --- | --- | --- |\n")
        f.write("\n".join(rows) + "\n")


def main(argv=None):
    p = argparse.ArgumentParser(prog="scripts/check.sh", description=__doc__.split("\n")[0])
    p.add_argument("--full", action="store_true", help="전체 검사(단위 시험, 빌드 시험, selftest 를 더함)")
    p.add_argument("--changed", nargs="?", const="origin/main", default=None, metavar="기준",
                   help="바뀐 모듈만. 기준(기본 origin/main)과의 병합 기준부터의 커밋과 작업 트리의 변경을 본다. "
                        "--full 없이는 빠른 검사만 돌고 단위 시험, 빌드 시험, selftest 는 돌지 않는다")
    p.add_argument("--module", action="append", choices=MODULES, help="이 모듈만(여러 번 줄 수 있음)")
    p.add_argument("--only", action="append", default=[], metavar="ID", help="이 검사만(--list 의 ID)")
    p.add_argument("--skip", action="append", default=[], metavar="ID", help="이 검사를 뺀다")
    p.add_argument("--python", action="append", metavar="경로",
                   help="%s 대신 이 인터프리터로 돌린다. 여러 번 줄 수 있음. PR 본문에 붙일 요약에는 쓰지 않는다" % PYTHON)
    p.add_argument("--selftest-python", metavar="경로", help="Playwright 가 깔린 인터프리터(판은 상관없음)")
    p.add_argument("--browser", action="append", choices=["chromium", "firefox", "webkit"],
                   help="selftest 의 브라우저(기본 chromium). Chromium 밖은 실패해도 경고로만 센다")
    p.add_argument("--base", default="origin/main", help="PR 규칙을 볼 기준(기본 origin/main)")
    p.add_argument("--branch", help="PR 규칙을 볼 브랜치 이름(기본: 지금 브랜치)")
    p.add_argument("--pr-body", metavar="파일", help="PR 본문('조각 없음:' 줄을 찾는다)")
    p.add_argument("-j", "--jobs", type=int, default=os.cpu_count() or 2, help="동시에 돌릴 검사 수. 검사 하나가 안에서 함께 띄우는 명령의 수도 이것을 넘지 않는다")
    p.add_argument("--timeout", type=int, default=20, help="검사 하나의 시간 제한(분, 기본 20)")
    p.add_argument("--strict", action="store_true",
                   help="건너뜀, 커밋하지 않은 변경, 기준을 포함하지 않는 HEAD 도 실패로 센다")
    p.add_argument("--summary-md", metavar="파일", help="PR 본문에 붙일 요약을 Markdown 으로 쓴다")
    p.add_argument("--keep", action="store_true", help="통과해도 로그 폴더를 남긴다")
    p.add_argument("--list", action="store_true", help="돌릴 검사만 보이고 끝낸다")
    args = p.parse_args(argv)
    args.argv = list(sys.argv[1:] if argv is None else argv)
    args.browser = args.browser or ["chromium"]
    known = {c.cid for c in checks()}
    for cid in args.only + args.skip:
        if cid not in known:
            p.error("모르는 검사 %s. 아는 검사: %s" % (cid, ", ".join(sorted(known))))
    full_only = {c.cid for c in checks() if c.tier == "full"}
    if not args.full and set(args.only) & full_only:
        p.error("%s 는 전체 검사의 것입니다. --full 과 함께 주십시오" % ", ".join(sorted(set(args.only) & full_only)))
    if git("rev-parse", "--show-toplevel") is None:
        p.error("git 저장소 안에서 돌리십시오")
    global GIT_LOCAL
    GIT_LOCAL = git_local_env_vars()

    tasks = plan(args)
    if args.list:
        for t in tasks:
            print("%-16s %-8s %s%s" % (t.check.cid, t.check.tier, t.label,
                                     "  (건너뜀: %s)" % t.skip if t.skip else ""))
        return 0
    if not tasks:
        die("고른 조건(--only, --skip, --module, --changed)에 맞는 검사가 없습니다")

    # 커밋은 작업 트리를 뜨는 때에 읽는다. 검사가 도는 동안 커밋해도 요약은 검사한 커밋을 적는다.
    head = (git("rev-parse", "--short", "HEAD") or "?").strip()
    dirty = bool((git("status", "--porcelain") or "").strip())
    behind = (git("rev-parse", "--verify", "--quiet", args.base) is not None
              and git("merge-base", "--is-ancestor", args.base, "HEAD") is None)
    work = tempfile.mkdtemp(prefix="goethe-check-")
    print("검사 %d개를 동시에 %d개씩 돌립니다. 로그: %s" % (len(tasks), args.jobs, work), flush=True)
    if dirty:
        print("알림: 커밋하지 않은 변경이 있습니다. 검사는 작업 트리를 보고, PR 규칙(pr-check)은 커밋만 봅니다. "
              "PR 본문에 붙일 요약은 깨끗한 작업 트리에서 돌립니다.", flush=True)
    if behind:
        print("알림: HEAD 가 %s 를 포함하지 않습니다. 옛 CI 는 PR을 main 에 합친 결과를 봤습니다." % args.base,
              flush=True)
    # 작업 트리를 처음에 한 번 떠 둔다. 검사가 도는 동안 트리가 바뀌어도 모든 검사가 같은 내용을 본다.
    base = os.path.join(work, "base")
    os.makedirs(base)
    make_snapshot(snapshot_files(), base)
    start = time.time()
    try:
        Runner(args, tasks, base, work).run()
    except KeyboardInterrupt:
        print("\n중단했습니다. 로그: %s" % work, file=sys.stderr)
        return 130
    shutil.rmtree(base, ignore_errors=True)
    elapsed = time.time() - start

    failed = [t for t in tasks if t.status == "실패"]
    for t in failed:
        print("\n──── 실패: %s (로그 %s, 끝 40줄)" % (t.label, t.log))
        print(tail(t.log, 40))
    lines, rows = summarize(args, tasks, elapsed, dirty, behind, head)
    print("\n" + "\n".join(lines))
    for t in tasks:
        if t.status in ("건너뜀", "경고"):
            print("  %s: %s%s" % (t.status, t.label, (" — " + t.note) if t.note else ""))
    if args.summary_md:
        write_summary_md(args.summary_md, lines, rows)
        print("요약을 %s 에 썼습니다." % args.summary_md)
    bad = failed or (args.strict and (dirty or behind or any(t.status == "건너뜀" for t in tasks)))
    if bad or args.keep:
        print("로그를 남겼습니다: %s" % work)
    else:
        shutil.rmtree(work, ignore_errors=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
