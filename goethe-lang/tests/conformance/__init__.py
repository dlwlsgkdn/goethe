# -*- coding: utf-8 -*-
"""적합성 묶음: 참조 엔진 goethe.py 의 지금 동작을 기대 출력으로 고정한 사례들.

  cd goethe-lang
  python3 -m tests.conformance             모든 사례를 돌려 기대 출력과 비교한다
  python3 -m tests.conformance <이름>...   이름을 준 사례만 돌린다
  python3 -m tests.conformance --bless     실제 출력으로 기대 출력을 갱신한다

사례 하나는 이 폴더 아래의 폴더 하나다. 들어가는 파일은 README.md 에 있다.
사례마다 prototype/ 의 파일과 검사기 패키지 goethe_lang/ 을 임시 폴더에 복사하고 그 안에서
goethe.py 를 부르므로, 사례끼리 증거 장부를 나누지 않고 prototype/ 의 장부도 건드리지 않는다.
"""
import argparse
import difflib
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
GOETHE_LANG = os.path.dirname(os.path.dirname(HERE))
PROTOTYPE = os.path.join(GOETHE_LANG, "prototype")
LEDGER = ".goethe-evidence.json"
PACKAGE = "goethe_lang"   # goethe.py 가 부르는 검사기의 본체
TIMEOUT = 300   # 명령 하나의 시간 제한(초)
JOBS_ENV = "GOETHE_CHECK_JOBS"   # scripts/check.py 가 -j 의 수를 넘기는 환경 변수


def workers(least=1):
    """함께 띄울 명령의 수. 코어 수와 8 가운데 작은 것이고, JOBS_ENV 가 있으면 그 수를 넘지 않는다."""
    n = max(least, min(8, os.cpu_count() or 1))
    limit = os.environ.get(JOBS_ENV)
    return min(n, max(1, int(limit))) if limit else n


def command_lines(path):
    """빈 줄과 # 으로 시작하는 줄을 뺀 줄들. 파일이 없으면 빈 목록."""
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        return [ln.strip() for ln in fh if ln.strip() and not ln.lstrip().startswith("#")]


def place_inputs(case_dir, base, work):
    """사례의 inputs 파일들을 work 에 놓고, 놓지 못한 사정의 목록을 돌려준다.

    '<경로>' 는 work 의 맨 위에, '<경로> <놓을 곳>' 은 그 자리(하위 폴더 가능)에 놓는다. 놓을 곳은 diff 의 새 진술처럼
    다른 폴더의 어휘와 범위가 필요한 사례가 쓴다(발견 13).
    """
    problems = []
    for line in command_lines(os.path.join(case_dir, "inputs")):
        rel, _, dest = line.partition(" ")
        dest = dest.strip() or os.path.basename(rel)
        src = os.path.join(base, rel)
        if not os.path.isfile(src):
            problems.append(f"입력 파일이 없습니다: {rel}")
            continue
        if os.path.isabs(dest) or os.pardir in dest.replace("\\", "/").split("/"):
            problems.append(f"놓을 곳은 사례 폴더 안의 상대 경로여야 합니다: {dest}")
            continue
        os.makedirs(os.path.dirname(os.path.join(work, dest)), exist_ok=True)
        shutil.copy(src, os.path.join(work, dest))
    return problems


def copy_prototype(dest):
    """prototype/ 의 파일과 검사기 패키지 goethe_lang/ 을 dest 에 복사한다.

    증거 장부, 패키지의 바이트코드(__pycache__), 그 밖의 하위 폴더는 옮기지 않는다.
    """
    for fn in sorted(os.listdir(PROTOTYPE)):
        src = os.path.join(PROTOTYPE, fn)
        if os.path.isfile(src) and fn != LEDGER:
            shutil.copy(src, os.path.join(dest, fn))
    shutil.copytree(os.path.join(PROTOTYPE, PACKAGE), os.path.join(dest, PACKAGE),
                    ignore=shutil.ignore_patterns("__pycache__"))


def run_goethe(cwd, line, timeout=TIMEOUT):
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "goethe.py"] + shlex.split(line), cwd=cwd, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return p.returncode, p.stdout.decode("utf-8"), p.stderr.decode("utf-8")


class Result:
    def __init__(self, name):
        self.name, self.problems, self.code, self.stdout, self.stderr = name, [], None, "", ""


def run_case(case_dir, base):
    """사례 하나를 돌린다. 기대 출력과 비교하지 않고 실제 결과만 모은다."""
    r = Result(os.path.basename(case_dir))
    cmd = command_lines(os.path.join(case_dir, "cmd"))
    if len(cmd) != 1:
        r.problems.append(f"cmd 파일에는 명령이 한 줄 있어야 합니다 (지금 {len(cmd)}줄)")
        return r
    work = tempfile.mkdtemp(prefix="goethe-conformance-")
    try:
        copy_prototype(work)
        r.problems += place_inputs(case_dir, base, work)
        if r.problems:
            return r
        for line in command_lines(os.path.join(case_dir, "setup")):
            run_goethe(work, line)   # 준비 단계의 출력은 비교하지 않는다
        r.code, r.stdout, r.stderr = run_goethe(work, cmd[0])
    except subprocess.TimeoutExpired as e:
        r.problems.append(f"시간 제한 {TIMEOUT}초를 넘었습니다: {e.cmd}")
    finally:
        shutil.rmtree(work, True)
    return r


def read_expected(case_dir):
    p_out = os.path.join(case_dir, "expected_stdout")
    p_code = os.path.join(case_dir, "expected_code")
    out = code = None
    if os.path.exists(p_out):
        with open(p_out, encoding="utf-8", newline="") as fh:
            out = fh.read()
    if os.path.exists(p_code):
        with open(p_code, encoding="utf-8") as fh:
            code = int(fh.read().strip())
    return out, code


def write_expected(case_dir, r):
    with open(os.path.join(case_dir, "expected_stdout"), "w", encoding="utf-8", newline="") as fh:
        fh.write(r.stdout)
    with open(os.path.join(case_dir, "expected_code"), "w", encoding="utf-8") as fh:
        fh.write(f"{r.code}\n")


def compare(case_dir, r):
    """차이를 사람이 읽는 줄들로 돌려준다. 같으면 빈 목록."""
    out, code = read_expected(case_dir)
    lines = []
    if out is None or code is None:
        lines.append("기대 출력(expected_stdout, expected_code)이 없습니다. --bless 로 만듭니다.")
        return lines
    if code != r.code:
        lines.append(f"종료 코드: 기대 {code}, 실제 {r.code}")
    if out != r.stdout:
        rel = os.path.relpath(os.path.join(case_dir, "expected_stdout"), GOETHE_LANG)
        lines += [d.rstrip("\n") for d in difflib.unified_diff(
            out.splitlines(True), r.stdout.splitlines(True),
            fromfile=f"기대 표준 출력 ({rel})", tofile="실제 표준 출력")]
    return lines


def find_cases(root):
    return sorted(os.path.join(root, d) for d in os.listdir(root)
                  if os.path.isfile(os.path.join(root, d, "cmd")))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python3 -m tests.conformance",
                                 description="goethe.py 적합성 묶음")
    ap.add_argument("names", nargs="*", help="돌릴 사례의 이름. 주지 않으면 모두")
    ap.add_argument("--bless", action="store_true", help="실제 출력으로 기대 출력을 갱신합니다")
    ap.add_argument("--cases", default=HERE, help=argparse.SUPPRESS)
    ap.add_argument("--base", default=GOETHE_LANG, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    cases = find_cases(args.cases)
    if args.names:
        known = {os.path.basename(c): c for c in cases}
        missing = [n for n in args.names if n not in known]
        if missing:
            print(f"오류: 그런 사례가 없습니다: {', '.join(missing)}")
            return 2
        cases = [known[n] for n in args.names]

    with ThreadPoolExecutor(max_workers=workers()) as pool:
        results = list(pool.map(lambda c: run_case(c, args.base), cases))

    failed = blessed = 0
    for case_dir, r in zip(cases, results):
        if r.problems:
            failed += 1
            print(f"실패  {r.name}")
            for p in r.problems:
                print(f"  {p}")
            continue
        diff = compare(case_dir, r)
        if diff and args.bless:
            write_expected(case_dir, r)
            blessed += 1
            print(f"갱신  {r.name}")
        elif diff:
            failed += 1
            print(f"실패  {r.name}")
            for d in diff:
                print(f"  {d}")
            if r.stderr:
                print("  표준 오류:")
                for ln in r.stderr.splitlines():
                    print(f"    {ln}")
        else:
            print(f"통과  {r.name}")

    summary = f"\n적합성 사례 {len(cases)}개: 통과 {len(cases) - failed - blessed}, 실패 {failed}"
    if args.bless:
        summary += f", 갱신 {blessed}"
    print(summary)
    return 1 if failed else 0
