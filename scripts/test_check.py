# -*- coding: utf-8 -*-
"""scripts/check.py 와 scripts/unit_shards.py 의 시험. 무거운 검사는 돌리지 않고 계획과 판정만 본다.

  python3 -m unittest discover -s scripts -t .
"""
import contextlib
import io
import os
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

    def test_missing_version_is_listed_as_skip(self):
        orig = check.find_interp
        check.find_interp = lambda v: None
        try:
            _, out = listing("--full")
        finally:
            check.find_interp = orig
        self.assertIn("Python 3.9 을 찾지 못했습니다", out)

    def test_cli_version_matrix_matches_ci(self):
        # 옛 ci.yml 의 행렬. 판을 바꾸면 이 시험과 CONVENTIONS.md 를 함께 고친다.
        self.assertEqual(check.VERSIONS["lang"], ("3.9", "3.13", "3.14"))
        self.assertEqual(check.VERSIONS["press"], ("3.9", "3.14"))
        self.assertEqual(check.VERSIONS["tools"], ("3.9",))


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
                env = check.shim_env(check.Interp(sys.executable, "3.x"), d)
                self.assertNotIn("GIT_DIR", env)
                self.assertNotIn("GIT_INDEX_FILE", env)
                self.assertTrue(env["PATH"].startswith(os.path.join(d, "bin")))
                self.assertEqual(os.readlink(os.path.join(d, "bin", "python3")), sys.executable)
        finally:
            os.environ.clear()
            os.environ.update(old)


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
