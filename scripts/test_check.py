# -*- coding: utf-8 -*-
"""scripts/check.py 와 scripts/unit_shards.py 의 시험. 무거운 검사는 돌리지 않고 계획과 판정만 본다.

  python3 -m unittest discover -s scripts -t .
"""
import argparse
import contextlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check  # noqa: E402
import unit_shards  # noqa: E402

ROOT = os.path.dirname(HERE)


def listing(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = check.main(["--list"] + list(argv))
    return code, out.getvalue()


class ModulesForTest(unittest.TestCase):
    def test_goethe_lang_also_checks_playground(self):
        # playground 의 빌드가 prototype 과 guide-ai.md 를 싣는다.
        self.assertEqual(check.modules_for("goethe-lang/prototype/goethe.py"),
                         {"goethe-lang", "goethe-playground", "repo"})

    def test_playground_alone(self):
        self.assertEqual(check.modules_for("goethe-playground/press/build.py"),
                         {"goethe-playground", "repo"})

    def test_checker_itself_checks_everything(self):
        self.assertEqual(check.modules_for("scripts/check.py"), set(check.MODULES))
        self.assertEqual(check.modules_for(".githooks/pre-push"), set(check.MODULES))

    def test_playground_research_feeds_lang_tests(self):
        # c21 의 97종 대조가 goethe-playground/research/bad-inputs-97/ 을 읽는다.
        self.assertIn("goethe-lang", check.modules_for("goethe-playground/research/bad-inputs-97/robust.py"))

    def test_other_files_are_repo(self):
        for path in ("CONVENTIONS.md", "changes/x.md", "tools/changes.py", ".github/workflows/ci.yml"):
            self.assertEqual(check.modules_for(path), {"repo"}, path)


class PlanTest(unittest.TestCase):
    def test_fast_has_every_fast_check_once(self):
        code, out = listing("--python", sys.executable)
        self.assertEqual(code, 0)
        ids = [line.split()[0] for line in out.splitlines()]
        want = [c.cid for c in check.checks() if c.tier == "fast"]
        self.assertEqual(sorted(ids), sorted(want))

    def test_full_adds_units_press_selftest(self):
        code, out = listing("--full", "--python", sys.executable)
        self.assertEqual(code, 0)
        ids = set(line.split()[0] for line in out.splitlines())
        self.assertTrue({"lang-unit", "pg-press", "pg-selftest"} <= ids)
        # 조각마다 하나와 빠짐없음의 검사 하나
        units = [l for l in out.splitlines() if l.startswith("lang-unit")]
        self.assertEqual(len(units), len(unit_shards.SHARDS) + 1)

    def test_changed_alone_leaves_out_the_full_tier(self):
        """--changed 만 주면 무엇을 고쳤든 단위 시험, playground 빌드의 시험, 브라우저 selftest 가 돌지 않는다. CONVENTIONS.md 와
        PR 양식이 이 셋을 따로 돌리라고 적는다(goethe-lang 의 결정 390). scripts/ 와 tools/ 의 시험은 언제나 돈다."""
        full = {c.cid for c in check.checks() if c.tier == "full"}
        self.assertEqual(full, {"lang-unit", "pg-press", "pg-selftest"})
        for path in ("goethe-lang/prototype/goethe_lang/check.py", "goethe-lang/tests/test_c21_contract.py",
                     "goethe-playground/press/build.py", "goethe-playground/static/workshop.js",
                     "scripts/check.py", "tools/changes.py", "CONVENTIONS.md"):
            with mock.patch.object(check, "changed_files", lambda base: [path]):
                ids = {line.split()[0] for line in listing("--changed", "--python", sys.executable)[1].splitlines()}
                both = {line.split()[0] for line in listing("--full", "--changed", "--python", sys.executable)[1].splitlines()}
            self.assertEqual(ids & full, set(), path)
            self.assertTrue({"repo-tools", "repo-scripts", "repo-pr"} <= ids, path)
            self.assertEqual(both & full, {c.cid for c in check.checks() if c.tier == "full"
                                           and c.module in check.modules_for(path)}, path)

    def test_long_checks_wait_longer(self):
        """기본 설정으로 --full 이 통과하게(199-0 의 답 (가), C-57) playground 빌드의 테스트는 90분, 단위 시험의 조각은 40분이
        시간 제한의 아래 끝이다(예전에는 빌드의 테스트만 40분, PG-07e). --timeout 이 더 길면 그것을 쓴다. site/ 의 일치는
        60분이다(C-62, 결정 324. 그 전에는 40분).
        브라우저 selftest 는 60분이다(C-58, 결정 298. 쪽의 기다림을 30분으로 늘려 검사 하나의 기본 20분으로는 모자란다)."""
        class A(object):
            timeout = 20
        by = {c.cid: c for c in check.checks()}
        self.assertEqual((by["pg-press"].timeout(A), by["pg-site"].timeout(A), by["lang-unit"].timeout(A),
                          by["pg-selftest"].timeout(A)), (90, 60, 40, 60))
        A.timeout = 100
        self.assertEqual(by["pg-press"].timeout(A), 100)
        A.timeout = 20
        self.assertEqual(sorted(c.cid for c in check.checks() if c.timeout(A) != 20),
                         ["lang-unit", "pg-press", "pg-selftest", "pg-site"])

    def test_module_filter(self):
        _, out = listing("--module", "repo", "--python", sys.executable)
        self.assertTrue(all(line.startswith("repo-") for line in out.splitlines()), out)

    def test_only_and_unknown(self):
        _, out = listing("--only", "lang-demo", "--python", sys.executable)
        self.assertEqual([l.split()[0] for l in out.splitlines()], ["lang-demo"])
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                check.main(["--list", "--only", "no-such-check"])

    def test_full_tier_only_needs_full(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                check.main(["--list", "--only", "lang-unit"])
        self.assertEqual(cm.exception.code, 2)

    def test_same_version_twice_is_refused(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                check.main(["--list", "--python", sys.executable, "--python", sys.executable])
        self.assertEqual(cm.exception.code, 2)

    def test_every_check_runs_on_the_one_version(self):
        """--python 없이 돌리면 검사마다 한 번씩, 지금의 3.14 로만 돈다(goethe-lang 의 결정 373). 판마다 되풀이하지 않고,
        판을 찾지 못해 건너뛰는 검사도 없다. 요약과 --list 의 이름에 돌린 판이 보인다."""
        with mock.patch.object(check, "running_version", lambda: check.PYTHON):
            for argv in ((), ("--full",), ("--full", "--changed", "HEAD")):
                code, out = listing(*argv)
                self.assertEqual(code, 0)
                lines = [l for l in out.splitlines() if not l.startswith("pg-selftest")]
                self.assertEqual(len(lines), len(set(lines)), argv)
                ids = [l.split()[0] for l in lines if not l.startswith("lang-unit")]
                self.assertEqual(len(ids), len(set(ids)), argv)
                self.assertEqual({v for l in lines for v in re.findall(r"Python ([0-9.]+)\)", l)}, {check.PYTHON}, argv)
                self.assertNotIn("건너뜀", "\n".join(lines), argv)

    def test_selftest_driver_may_be_another_version(self):
        """selftest 의 브라우저를 띄우는 Python 만은 다른 판이어도 된다. 3.14 에 Playwright 가 없으면 PATH 의 python3 를 보고,
        어디에도 없을 때만 건너뛴다."""
        with mock.patch.object(check, "running_version", lambda: check.PYTHON), \
                mock.patch.object(check.shutil, "which", lambda p: {"python3": "/x/python3"}.get(p)), \
                mock.patch.object(check, "probe", lambda p: "3.9"):
            with mock.patch.object(check, "has_playwright", lambda p: p == "/x/python3"):
                out = listing("--full", "--only", "pg-selftest")[1]
                self.assertIn("(chromium, Python 3.9)", out)
                self.assertNotIn("건너뜀", out)
            with mock.patch.object(check, "has_playwright", lambda p: False):
                self.assertIn("건너뜀", listing("--full", "--only", "pg-selftest")[1])

    def test_a_missing_interpreter_is_an_error_line(self):
        """없는 경로나 Python 이 아닌 파일을 --selftest-python 이나 --python 으로 주면 Traceback 이 아니라 오류 한 줄과 2 로 끝난다
        (goethe-lang 의 C-67). 도는 Python 에 Playwright 만 없으면 전처럼 그 검사를 건너뛴다."""
        with tempfile.TemporaryDirectory() as d:
            gone, junk = os.path.join(d, "없는", "python"), os.path.join(d, "junk")
            with open(junk, "w", encoding="utf-8") as fh:
                fh.write("x\n")
            for option, path, why in (("--selftest-python", gone, "그 경로에 파일이 없습니다"),
                                      ("--selftest-python", junk, "Python 으로 돌지 않는 파일입니다"),
                                      ("--selftest-python", d, "Python 으로 돌지 않는 파일입니다"),
                                      ("--python", gone, ""), ("--python", junk, "")):
                for argv in (["--list"], ["--list", "--full", "--only", "pg-selftest"]):
                    with self.subTest(option=option, path=path, argv=argv):
                        err = io.StringIO()
                        with mock.patch.object(check, "running_version", lambda: check.PYTHON), \
                                contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as cm:
                            check.main(argv + [option, path])
                        self.assertEqual(cm.exception.code, 2)
                        self.assertTrue(err.getvalue().startswith("오류: %s %s 를 실행하지 못했습니다" % (option, path)), err.getvalue())
                        self.assertIn(why, err.getvalue())
                        self.assertIn("Playwright" if option == "--selftest-python" else "", err.getvalue())
        with mock.patch.object(check, "running_version", lambda: check.PYTHON), \
                mock.patch.object(check, "has_playwright", lambda p: False):
            code, out = listing("--full", "--only", "pg-selftest", "--selftest-python", sys.executable)
        self.assertEqual(code, 0)
        self.assertIn("건너뜀", out)

    def test_another_version_stops_before_any_check(self):
        """check.py 를 다른 판으로 바로 부르면 그 판으로 돌지 않고 2 로 멈춘다. --python 으로 일부러 준 판은 돌리고, 요약에
        "일부만"으로 적는다."""
        err = io.StringIO()
        with mock.patch.object(check, "running_version", lambda: "3.9"):
            with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as cm:
                check.main(["--list"])
            self.assertEqual(cm.exception.code, 2)
            self.assertIn("sh scripts/check.sh", err.getvalue())
            self.assertEqual(listing("--python", sys.executable)[0], 0)
        args = mock.Mock(only=[], skip=[], module=None, changed=None, python=[sys.executable])
        self.assertTrue(check.filtered(args))

    def test_the_version_is_the_same_everywhere(self):
        """검사가 도는 판과 글이 약속하는 판이 같다. 판을 바꾸면 아래의 파일을 함께 고친다."""
        def text(rel):
            with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
                return f.read()
        self.assertIn("\nwant=%s\n" % check.PYTHON, text("scripts/check.sh"))
        for name in ("bundle", "changes", "ci"):
            found = re.findall(r"^ *python-version: *(.+)$", text(".github/workflows/%s.yml" % name), re.M)
            self.assertTrue(found, name)
            self.assertEqual(set(found), {'"%s"' % check.PYTHON}, name)
        for rel in ("README.md", "goethe-lang/README.md", "goethe-lang/docs/language/00-preface.md",
                    "goethe-lang/docs/language/01-getting-started.md", "goethe-lang/prototype/run_demo.sh",
                    "goethe-playground/README.md"):
            self.assertEqual(set(re.findall(r"Python (3\.\d+)", text(rel))), {check.PYTHON}, rel)
        for rel in ("CONVENTIONS.md", "goethe-lang/docs/work/claude-code.md"):     # 지난 판을 적은 기록도 든 글
            self.assertTrue("Python " + check.PYTHON in text(rel), rel)
            self.assertEqual(re.findall(r"Python 3\.\d+ 이상", text(rel)), [], rel)

    def test_only_the_pr_rules_run_by_themselves(self):
        """Actions 에서 저절로 도는 것은 PR 규칙(changes.yml) 하나이고, 브라우저 selftest 는 Actions 에서 돌지 않는다(goethe-lang
        의 결정 374). 저절로 도는 것을 더하면 CONVENTIONS.md 의 "검사"와 이 시험을 함께 고친다."""
        folder = os.path.join(ROOT, ".github", "workflows")
        triggers = {}
        for name in os.listdir(folder):
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                src = f.read()
            block = re.search(r"^on:\n((?:(?: .*)?\n)+)", src, re.M).group(1)
            triggers[name] = set(re.findall(r"^  (\w+):", block, re.M))
            self.assertNotIn("selftest_browser.py", src, name)
        self.assertEqual(triggers, {"bundle.yml": {"workflow_dispatch"}, "ci.yml": {"workflow_dispatch"},
                                    "changes.yml": {"pull_request", "workflow_dispatch"}})


class LauncherTest(unittest.TestCase):
    """scripts/check.sh 가 고르는 인터프리터. 진짜 Python 대신 판을 묻는 말에만 답하고 나머지는 받은 인자를 찍는 대역을
    두어, 이 시험을 돌리는 기기에 어떤 판이 있든 같은 것을 본다."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.bin, self.home = os.path.join(tmp.name, "bin"), os.path.join(tmp.name, "home")
        os.makedirs(self.bin)
        os.makedirs(os.path.join(self.home, ".local", "bin"))
        for tool in ("sh", "dirname", "cat", "git"):
            os.symlink(shutil.which(tool), os.path.join(self.bin, tool))

    def fake(self, path, version):
        with open(path, "w", encoding="utf-8") as f:
            f.write('#!/bin/sh\nif [ "$1" = -c ]; then echo %s; exit; fi\nprintf "%%s\\n" "%s:" "$@"\n' % (version, path))
        os.chmod(path, 0o755)
        return path

    def run_sh(self, *argv, script="scripts/check.sh", **env):
        env = dict({"PATH": self.bin, "HOME": self.home}, **env)
        r = subprocess.run([os.path.join(self.bin, "sh"), os.path.join(ROOT, script)] + list(argv), cwd=ROOT, env=env,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return r.returncode, r.stdout.decode("utf-8"), r.stderr.decode("utf-8")

    def assertRan(self, got, path, *argv):
        self.assertEqual(got, (0, "\n".join((path + ":", os.path.join(ROOT, "scripts", "check.py")) + argv) + "\n", ""))

    def test_an_older_python3_does_not_matter(self):
        self.fake(os.path.join(self.bin, "python3"), "3.9")
        with self.subTest("PATH 에 없고 uv 가 두는 자리에 있음"):
            py = self.fake(os.path.join(self.home, ".local", "bin", "python3.14"), "3.14")
            self.assertRan(self.run_sh("--full", "--pr-body", "빈칸 든 이름.md"), py, "--full", "--pr-body", "빈칸 든 이름.md")
        with self.subTest("PATH 에 있음"):
            py = self.fake(os.path.join(self.bin, "python3.14"), "3.14")
            self.assertRan(self.run_sh(), py)

    def test_python3_itself_may_be_the_one(self):
        py = self.fake(os.path.join(self.bin, "python3"), "3.14")
        self.assertRan(self.run_sh(), py)

    def test_uv_knows_another_place(self):
        self.fake(os.path.join(self.bin, "python3"), "3.9")
        py = self.fake(os.path.join(self.home, "elsewhere"), "3.14")
        with open(os.path.join(self.bin, "uv"), "w", encoding="utf-8") as f:
            f.write('#!/bin/sh\n[ "$*" = "python find 3.14" ] && echo "%s"\n' % py)
        os.chmod(os.path.join(self.bin, "uv"), 0o755)
        self.assertRan(self.run_sh(), py)

    def test_not_found_stops_with_2(self):
        """3.14 가 없으면 아무 검사도 돌리지 않고 2 로 멈추며, 들이는 명령을 알린다. 낮은 판이나 더 높은 판으로 대신하지
        않고, 이름만 python3.14 이고 돌지 않는 것(pyenv 의 껍데기 따위)에도 속지 않는다."""
        for version in (None, "3.9", "3.15"):
            with self.subTest(version):
                if version:
                    self.fake(os.path.join(self.bin, "python3"), version)
                    self.fake(os.path.join(self.bin, "python3.14"), "")
                for argv in ((), ("--full",), ("--changed",), ("--list",)):
                    code, out, err = self.run_sh(*argv)
                    self.assertEqual((code, out), (2, ""), argv)
                    self.assertIn("Python 3.14 를 찾지 못했습니다(지금의 python3 는 %s)" % (version or "없음"), err)
                    self.assertIn("검사를 하나도 돌리지 않았습니다", err)
                    self.assertIn("\n  uv python install 3.14\n", err)

    def test_given_path_must_be_the_one(self):
        self.fake(os.path.join(self.bin, "python3.14"), "3.14")
        given = os.path.join(self.home, "given")
        self.assertRan(self.run_sh(GOETHE_CHECK_PYTHON=self.fake(given, "3.14")), given)
        code, out, err = self.run_sh(GOETHE_CHECK_PYTHON=self.fake(given, "3.13"))
        self.assertEqual((code, out), (2, ""))
        self.assertIn("Python 3.14 가 아닙니다(3.13)", err)
        self.assertIn("\n  uv python install 3.14\n", err)

    def test_pre_push_hook_runs_the_same_way(self):
        hook = os.path.join(".githooks", "pre-push")
        py = self.fake(os.path.join(self.bin, "python3.14"), "3.14")
        code, out, _ = self.run_sh(script=hook)
        self.assertEqual((code, out), (0, "%s:\n%s\n--skip\nrepo-pr\n" % (py, os.path.join(ROOT, "scripts", "check.py"))))
        os.remove(py)
        self.assertEqual(self.run_sh(script=hook)[:2], (2, ""))


class ShardTasksTest(unittest.TestCase):
    def test_check_waits_for_every_shard(self):
        py = check.Interp(sys.executable, "3.x")
        c = [c for c in check.checks() if c.cid == "lang-unit"][0]
        tasks = check.shard_tasks(c, py)
        last = tasks[-1]
        self.assertEqual(set(map(id, last.after)), set(map(id, tasks[:-1])))
        self.assertIn("check", last.argv)
        # 조각의 id 파일은 check 가 읽는 폴더의 <판>/ 아래에 쓴다.
        root = last.argv[last.argv.index("check") + 1]
        for t in tasks[:-1]:
            out = t.argv[t.argv.index("--ids-out") + 1]
            self.assertEqual(os.path.dirname(os.path.dirname(out)), root)
            self.assertEqual(os.path.basename(os.path.dirname(out)), "3.x")

    def test_shard_rules_still_match_tests(self):
        # 규칙의 접두사가 낡으면(시험 이름이 바뀌면) 여기서 먼저 걸린다.
        r = subprocess.run([sys.executable, os.path.join(HERE, "unit_shards.py"), "plan"],
                           cwd=os.path.join(ROOT, "goethe-lang"), stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE)
        self.assertEqual(r.returncode, 0, r.stderr.decode())

    def test_coverage_check_catches_missing_and_twice(self):
        os.chdir(os.path.join(ROOT, "goethe-lang"))
        try:
            plan, problems = unit_shards.assign(unit_shards.discover())
            self.assertEqual(problems, [])
            with tempfile.TemporaryDirectory() as d:
                v = os.path.join(d, "3.x")
                os.makedirs(v)
                by = {}
                for test, shard in plan:
                    by.setdefault(shard, []).append(test.id())
                every = "\n".join(test.id() for test, _ in plan) + "\n"
                for name, _ in unit_shards.SHARDS:
                    with open(os.path.join(v, name + ".ids"), "w") as f:
                        f.write("\n".join(by.get(name, [])) + "\n")
                    with open(os.path.join(v, name + ".expected"), "w") as f:
                        f.write(every)
                quiet = contextlib.redirect_stdout(io.StringIO())
                with quiet, contextlib.redirect_stderr(io.StringIO()):
                    ok = unit_shards.main(["check", d, "--versions", "3.x"])
                self.assertEqual(ok, 0)
                # 한 시험을 다른 조각에도 적으면 두 번 돈 것이다.
                with open(os.path.join(v, "rest.ids"), "a") as f:
                    f.write(by["c21-cases"][0] + "\n")
                err = io.StringIO()
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                    bad = unit_shards.main(["check", d, "--versions", "3.x"])
                self.assertEqual(bad, 1)
                self.assertIn("두 번 돌았습니다", err.getvalue())
                # 조각 하나의 결과가 없으면 빠진 것이다.
                os.remove(os.path.join(v, "no-bypass.ids"))
                err = io.StringIO()
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                    bad = unit_shards.main(["check", d, "--versions", "3.x"])
                self.assertEqual(bad, 1)
                self.assertIn("돌지 않았습니다", err.getvalue())
        finally:
            os.chdir(ROOT)


class EnvTest(unittest.TestCase):
    def test_git_repo_variables_do_not_reach_checks(self):
        # git 훅 안에서는 GIT_DIR 따위가 넘어온다. 시험이 임시 폴더에서 부르는 git 이 이 저장소를 고치면 안 된다.
        old = dict(os.environ)
        try:
            os.environ["GIT_DIR"] = "/somewhere/.git"
            os.environ["GIT_INDEX_FILE"] = "/somewhere/index"
            check.GIT_LOCAL = check.git_local_env_vars()
            with tempfile.TemporaryDirectory() as d:
                env = check.shim_env(check.Interp(sys.executable, "3.x"), d, 2)
                self.assertNotIn("GIT_DIR", env)
                self.assertNotIn("GIT_INDEX_FILE", env)
                self.assertTrue(env["PATH"].startswith(os.path.join(d, "bin")))
                self.assertEqual(os.readlink(os.path.join(d, "bin", "python3")), sys.executable)
        finally:
            os.environ.clear()
            os.environ.update(old)

    def test_jobs_limit_what_a_check_starts_inside(self):
        """-j 의 수가 검사에 넘어가고, 명령을 여럿 띄우는 시험은 모두 그 수를 위 한도로 읽는다. 손으로 돌리면 전과 같다."""
        ask = ("import os; os.cpu_count = lambda: 8\n"
               "from tests import conformance, test_c21_contract\n"
               "print('seen', conformance.workers(), test_c21_contract.WORKERS)")
        for jobs, seen in ((1, "seen 1 1"), (2, "seen 2 2"), (64, "seen 8 8")):
            with self.subTest(jobs=jobs), tempfile.TemporaryDirectory() as d:
                c = check.Check("x", "x", "repo", [sys.executable, "-c", ask], cwd="goethe-lang", in_repo=True)
                t = check.Task(c, None, "x")
                with contextlib.redirect_stdout(io.StringIO()):
                    check.Runner(argparse.Namespace(jobs=jobs, timeout=1), [t], None, d).run()
                with open(t.log, encoding="utf-8") as f:
                    self.assertEqual((t.status, f.read().splitlines()[-1]), ("통과", seen))
        env = {k: v for k, v in os.environ.items() if k != check.JOBS_ENV}
        out = subprocess.check_output([sys.executable, "-c", ask], text=True, env=env, cwd=os.path.join(ROOT, "goethe-lang"))
        self.assertEqual(out.strip(), "seen 8 8")
        for name in ("conformance/__init__.py", "test_diagnostics.py", "test_c21_contract.py", "language_guide.py"):
            with open(os.path.join(ROOT, "goethe-lang", "tests", name), encoding="utf-8") as f:
                self.assertEqual(f.read().count("os.cpu_count()"), int(name.startswith("conformance")), name)


class VersionMatchTest(unittest.TestCase):
    def test_match_and_mismatch(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "m"))
            with open(os.path.join(d, "m", "VERSION"), "w") as f:
                f.write("0.3.1\n")
            with open(os.path.join(d, "m", "CHANGELOG.md"), "w") as f:
                f.write("# 변경 기록\n\n## 0.3.1 (2026-11-23)\n")
            log = io.StringIO()
            self.assertEqual(check.version_match("m")(d, log), 0)
            with open(os.path.join(d, "m", "VERSION"), "w") as f:
                f.write("0.3.2\n")
            self.assertEqual(check.version_match("m")(d, log), 1)


class SnapshotTest(unittest.TestCase):
    def test_snapshot_has_tracked_files_and_no_git(self):
        files = check.snapshot_files()
        self.assertIn("scripts/check.py", files)
        self.assertFalse(any(f.startswith(".git/") for f in files))
        with tempfile.TemporaryDirectory() as d:
            check.make_snapshot([f for f in files if f.startswith("goethe-lang/prototype/")], d)
            self.assertTrue(os.path.exists(os.path.join(d, "goethe-lang", "prototype", "goethe.py")))

    def test_linked_worktree_inside_is_left_out(self):
        """저장소 안에 연결된 작업 트리(.claude/worktrees/ 따위)가 있어도 사본을 끝까지 뜨고, 그 폴더는 넣지 않는다.
        예전에는 git ls-files 가 폴더 하나로 내는 그것을 파일로 복사하다가 IsADirectoryError 로 멈춰, 검사를 하나도
        돌리지 못했다. 새 파일을 넣고, 지운 파일을 건너뛰고, 심볼릭 링크를 링크로 두는 것도 같은 사본에서 본다."""
        with tempfile.TemporaryDirectory() as d:
            repo, dest = os.path.join(d, "repo"), os.path.join(d, "dest")

            def git(*args):
                subprocess.run(["git", "-C", repo] + list(args), check=True)

            def put(rel):
                path = os.path.join(repo, rel)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "w") as f:
                    f.write(rel + "\n")

            # 이 저장소와 사용자의 git 설정에 기대지 않는다. GIT_DIR 이 남아 있으면 아래의 git 이 이 저장소를 고친다.
            env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
            env.update(HOME=d, XDG_CONFIG_HOME=d, GIT_CONFIG_NOSYSTEM="1",
                       GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com",
                       GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.com")
            with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(check, "ROOT", repo):
                for rel in ("kept.txt", "gone.txt", "sub/deep.txt"):
                    put(rel)
                os.symlink("sub", os.path.join(repo, "link"))
                git("init", "-q")
                git("add", "-A")
                git("commit", "-q", "-m", "처음")
                git("worktree", "add", "-q", "-b", "inner", ".claude/worktrees/inner")
                put("new.txt")
                os.remove(os.path.join(repo, "gone.txt"))
                # git 이 정말 폴더 하나로 내는지 먼저 본다. 그렇지 않으면 이 시험은 아무것도 지키지 않는다.
                self.assertIn(".claude/worktrees/inner/", check.git("ls-files", "--others").splitlines())
                check.make_snapshot(check.snapshot_files(), dest)
            got = sorted(os.path.relpath(os.path.join(top, name), dest)
                         for top, dirs, files in os.walk(dest) for name in dirs + files)
            self.assertEqual(got, ["kept.txt", "link", "new.txt", "sub", "sub/deep.txt"])
            self.assertEqual(os.readlink(os.path.join(dest, "link")), "sub")


if __name__ == "__main__":
    unittest.main()
