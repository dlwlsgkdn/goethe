"""goethe-lang 의 단위 시험(unittest discover -s tests -t .)을 조각으로 나눠 돌리고, 빠짐없이 한 번씩 돌았는지 본다.

scripts/check.py --full 이 부른다. 조각들을 프로세스 여럿으로 동시에 돌려 로컬 검사의 벽시계 시간을 줄이려는
것이다. 한 번에 돌리면 오래 걸린다(2026-11-23 에 Python 3.9 에서 8분 가까이). goethe-lang/ 에서 돌린다.
PR #28 이 CI 의 행렬로 나누려고 .github/scripts/ 에 둔 것을, Actions 의 자동 검사를 끄면서 이리 옮겼다.

  python3 ../scripts/unit_shards.py plan
      발견한 시험마다 어느 조각에 드는지 보인다. 규칙이 낡았으면(어느 시험에도 맞지 않는 접두사,
      두 조각에 함께 맞는 시험) 실패한다.
  python3 ../scripts/unit_shards.py run <조각> --ids-out <파일> [--expected-out <파일>] [--times-out <파일>]
      그 조각의 시험만 돌린다. 돌린 시험의 id 를 한 줄에 하나씩 적고(--ids-out), 그 판에서 발견한 시험
      전체의 id 를 적고(--expected-out), 시험마다 걸린 시간을 적는다(--times-out). setUpClass 나
      setUpModule 이 실패하거나 SkipTest 를 내어 unittest 가 시작하지 않은 시험도 돌린 것으로 적는다.
      그 성패(오류나 건너뜀)는 unittest 의 결과가 알린다.
  python3 ../scripts/unit_shards.py check <폴더> --versions "3.14"
      <폴더>/<판>/<조각>.ids 와 <조각>.expected 를 읽어, 적은 판이 모두 있고, 판마다 모든 조각이 있고,
      판마다 조각들이 돌린 id 를 합치면 그 판에서 발견한 시험과 (같은 id 가 여러 번 발견되면 그 횟수까지)
      같은지 본다.

조각 규칙(SHARDS): 앞의 조각은 시험 id 의 접두사로 고른다. 마지막 조각 rest 는 접두사가 없고, 앞의
조각에 들지 않은 시험을 모두 맡는다. 그래서 새 시험 파일은 따로 적지 않아도 rest 에서 돈다.
나눈 기준과 잰 시간은 goethe-lang/tests/README.md 의 "단위 시험을 조각으로 나눠 돌림"에 있다.
check.py 는 조각의 이름을 이 파일의 SHARDS 에서 읽으므로, 조각을 바꿔도 다른 곳을 고칠 것은 없다.

Python 3.14 로 돈다. 표준 라이브러리만 쓴다.
"""

import argparse
import collections
import os
import sys
import time
import unittest

# (조각 이름, 시험 id 접두사들). 접두사는 모듈(tests.test_x)이나 클래스(tests.test_x.SomeTest)까지 쓴다.
# 나눈 기준(2026-11-23 에 잼. goethe-lang/tests/README.md 의 "단위 시험을 조각으로 나눠 돌림"): 오래 걸리는
# 시험 셋이 조각 하나씩을 맡는다. 셋은 모두 적합성 사례나 97종 입력을 프로세스로 돌리므로 사례가 늘면
# 함께 는다. CI 에서는 2코어 로컬보다 1.1~2배 느리다(NoBypassRunTest 가 가장 크다).
SHARDS = [
    # 97종 대조. 시험 하나로는 가장 길다. 시험 안을 나누지 않는 한 이보다 짧은 조각은 없다.
    ("c21-bad-inputs", ["tests.test_c21_contract.RenderIsTheCliTest.test_bad_inputs_97"]),
    # 적합성 사례를 모두 run 과 render 로 다시 돈다.
    ("c21-cases", ["tests.test_c21_contract.RenderIsTheCliTest.test_conformance_cases"]),
    # 적합성 사례를 모두 사람용과 JSON 두 꼴로 다시 돈다(setUpClass).
    ("no-bypass", ["tests.test_diagnostics.NoBypassRunTest"]),
    # 나머지에서 긴 두 모듈. rest 가 제한 시간에 가까워 떼었다(2027-01-01, C-104. 잰 시간은 README 의 같은 절).
    ("evidence", ["tests.test_c20_evidence", "tests.test_c18_adapter"]),
    ("rest", []),
]
REST = SHARDS[-1][0]


def _iter_tests(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            for test in _iter_tests(item):
                yield test
        else:
            yield item


def discover():
    # python3 -m unittest 처럼 지금 폴더를 sys.path 의 맨 앞에 둔다.
    here = os.getcwd()
    if here not in sys.path:
        sys.path.insert(0, here)
    loader = unittest.TestLoader()
    suite = loader.discover("tests", top_level_dir=".")
    return list(_iter_tests(suite))


def _matches(test_id, prefix):
    return test_id == prefix or test_id.startswith(prefix + ".")


def assign(tests):
    """시험마다 조각 이름을 정한다. 규칙이 낡았으면 문제 목록을 함께 돌려준다."""
    names = [name for name, _ in SHARDS]
    problems = []
    if len(set(names)) != len(names):
        problems.append("조각 이름이 겹칩니다: %s" % names)
    if SHARDS[-1][1]:
        problems.append("마지막 조각 %s 는 접두사 없이 나머지를 맡아야 합니다" % REST)
    used = set()
    plan = []
    for test in tests:
        test_id = test.id()
        hits = []
        for name, prefixes in SHARDS[:-1]:
            for prefix in prefixes:
                if _matches(test_id, prefix):
                    hits.append(name)
                    used.add(prefix)
        if len(set(hits)) > 1:
            problems.append("%s 가 두 조각에 맞습니다: %s" % (test_id, ", ".join(sorted(set(hits)))))
        plan.append((test, hits[0] if hits else REST))
    for name, prefixes in SHARDS[:-1]:
        for prefix in prefixes:
            if prefix not in used:
                problems.append("조각 %s 의 접두사 %s 에 맞는 시험이 없습니다" % (name, prefix))
    return plan, problems


def _fail(problems):
    for line in problems:
        print("오류: " + line, file=sys.stderr)
    return 1


class _Recorder(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.ran = []
        self.times = []
        # 시험 하나의 시간은 앞 시험이 끝난 때부터 잰다. 그래야 setUpClass 처럼 시험 밖에서 드는 시간이
        # 그 클래스의 첫 시험에 붙고, 시험마다의 시간을 더하면 조각 전체의 시간이 된다.
        self._last = time.monotonic()

    def startTest(self, test):
        self.ran.append(test.id())
        super().startTest(test)

    def stopTest(self, test):
        now = time.monotonic()
        self.times.append((now - self._last, test.id()))
        self._last = now
        super().stopTest(test)


def _not_started_by_setup(result, chosen):
    """setUpClass 나 setUpModule 이 실패하거나 건너뛰어 unittest 가 startTest 없이 넘긴 시험의 id.

    unittest 는 이때 시험마다가 아니라 클래스나 모듈 하나에 _ErrorHolder 하나로 오류나 건너뜀을 알린다.
    그 설명은 "setUpClass (<모듈>.<클래스>)"나 "setUpModule (<모듈>)"이다(3.9 에서 3.14 까지 같다).
    """
    parents = set()
    for test, _ in list(result.errors) + list(result.skipped):
        if type(test).__name__ != "_ErrorHolder":
            continue
        desc = getattr(test, "description", "")
        for kind in ("setUpClass", "setUpModule"):
            head = kind + " ("
            if desc.startswith(head) and desc.endswith(")"):
                parents.add(desc[len(head):-1])
    if not parents:
        return []
    started = collections.Counter(result.ran)
    wanted = collections.Counter()
    for test in chosen:
        cls = type(test)
        if {"%s.%s" % (cls.__module__, cls.__qualname__), cls.__module__} & parents:
            wanted[test.id()] += 1
    out = []
    for test_id in sorted(wanted):
        out += [test_id] * max(0, wanted[test_id] - started[test_id])
    return out


def cmd_plan(_args):
    plan, problems = assign(discover())
    if problems:
        return _fail(problems)
    counts = {}
    for test, shard in plan:
        print("%s\t%s" % (shard, test.id()))
        counts[shard] = counts.get(shard, 0) + 1
    for name, _ in SHARDS:
        print("# %s: 시험 %d개" % (name, counts.get(name, 0)))
    return 0


def cmd_run(args):
    names = [name for name, _ in SHARDS]
    if args.shard not in names:
        return _fail(["모르는 조각 %s 입니다. 아는 조각: %s" % (args.shard, ", ".join(names))])
    plan, problems = assign(discover())
    if problems:
        return _fail(problems)
    chosen = [test for test, shard in plan if shard == args.shard]
    if not chosen:
        return _fail(["조각 %s 에 든 시험이 없습니다" % args.shard])
    suite = unittest.TestSuite(chosen)
    runner = unittest.TextTestRunner(resultclass=_Recorder)
    started = time.monotonic()
    result = runner.run(suite)
    total = time.monotonic() - started
    blocked = _not_started_by_setup(result, chosen)
    with open(args.ids_out, "w", encoding="utf-8") as out:
        for test_id in result.ran + blocked:
            out.write(test_id + "\n")
    if args.expected_out:
        with open(args.expected_out, "w", encoding="utf-8") as out:
            for test, _ in plan:
                out.write(test.id() + "\n")
    if blocked:
        print("\n클래스나 모듈의 준비(setUpClass, setUpModule)가 실패하거나 건너뛰어 시작되지 않은 시험 %d개도"
              " 돌린 것으로 적었습니다. 그 성패는 위의 결과에 있습니다." % len(blocked))
    by_class = {}
    for sec, test_id in result.times:
        key = test_id.rsplit(".", 1)[0]
        by_class[key] = by_class.get(key, 0.0) + sec
    lines = ["%8.1f  %s" % (sec, key) for key, sec in sorted(by_class.items(), key=lambda kv: -kv[1])]
    lines.append("")
    lines += ["%8.1f  %s" % (sec, test_id) for sec, test_id in sorted(result.times, reverse=True)]
    lines.append("%8.1f  (조각 %s 전체, 시험 %d개)" % (total, args.shard, len(result.ran)))
    if args.times_out:
        with open(args.times_out, "w", encoding="utf-8") as out:
            out.write("\n".join(lines) + "\n")
    print("\n클래스마다, 그리고 시험마다 걸린 시간(초, 긴 것부터):")
    print("\n".join(lines))
    return 0 if result.wasSuccessful() else 1


def _read_ids(path):
    with open(path, encoding="utf-8") as src:
        return [line.strip() for line in src if line.strip()]


def cmd_check(args):
    # 규칙이 낡지 않았는지는 이 판에서도 본다. 판마다의 발견은 조각 작업이 적은 <조각>.expected 를 쓴다.
    _, problems = assign(discover())
    if problems:
        return _fail(problems)
    names = [name for name, _ in SHARDS]
    versions = args.versions.split()
    present = sorted(d for d in os.listdir(args.dir) if os.path.isdir(os.path.join(args.dir, d)))
    if sorted(versions) != present:
        problems.append("돈 판 %s 가 적은 판 %s 와 다릅니다" % (present, sorted(versions)))
    for version in versions:
        folder = os.path.join(args.dir, version)
        if not os.path.isdir(folder):
            continue
        found = sorted(f[:-4] for f in os.listdir(folder) if f.endswith(".ids"))
        if found != sorted(names):
            problems.append("Python %s: 돈 조각 %s 가 규칙의 조각 %s 와 다릅니다" % (version, found, sorted(names)))
        expected = None
        for shard in found:
            path = os.path.join(folder, shard + ".expected")
            if not os.path.isfile(path):
                problems.append("Python %s: 조각 %s 의 발견 목록(%s.expected)이 없습니다" % (version, shard, shard))
                continue
            listed = collections.Counter(_read_ids(path))
            if expected is None:
                expected = listed
            elif listed != expected:
                problems.append("Python %s: 조각 %s 가 발견한 시험이 다른 조각과 다릅니다" % (version, shard))
        if expected is None:
            continue
        seen = collections.Counter()
        where = {}
        for shard in found:
            for test_id in _read_ids(os.path.join(folder, shard + ".ids")):
                seen[test_id] += 1
                where.setdefault(test_id, []).append(shard)
        twice = sorted(i for i in seen if i in expected and seen[i] > expected[i])
        missing = sorted(i for i in expected if seen[i] < expected[i])
        extra = sorted(i for i in seen if i not in expected)
        for test_id in twice:
            problems.append("Python %s: %s 가 두 번 돌았습니다(%s)" % (version, test_id, ", ".join(where[test_id])))
        for test_id in missing:
            problems.append("Python %s: %s 가 어느 조각에서도 돌지 않았습니다" % (version, test_id))
        for test_id in extra:
            problems.append("Python %s: %s 는 발견한 시험에 없습니다" % (version, test_id))
        if not (twice or missing or extra):
            print("Python %s: 조각 %d개가 시험 %d개를 빠짐없이 한 번씩 돌렸습니다"
                  % (version, len(found), sum(expected.values())))
    if problems:
        return _fail(problems)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command")
    sub.required = True
    sub.add_parser("plan")
    run = sub.add_parser("run")
    run.add_argument("shard")
    run.add_argument("--ids-out", required=True)
    run.add_argument("--expected-out")
    run.add_argument("--times-out")
    check = sub.add_parser("check")
    check.add_argument("dir")
    check.add_argument("--versions", required=True, help="공백으로 나눈 판 목록. 돌린 판과 같게 둔다")
    args = parser.parse_args(argv)
    return {"plan": cmd_plan, "run": cmd_run, "check": cmd_check}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
