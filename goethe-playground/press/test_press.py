"""press/ 의 테스트. 표준 라이브러리 unittest 만 쓴다.

돌리는 법 (형제 모듈을 찾으려면 이 폴더에서 돌린다. 설계 8.4):
    cd goethe-playground/press && python3 -m unittest test_press
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402
import runner  # noqa: E402

runner.prepare(build.PROTOTYPE)


def example(name):
    return build.read_text(os.path.join(build.PROTOTYPE, name))


DEMO_FILES = {n: example(n) for n in ["commerce.goethe", "small.world", "place_order.goethe",
                                      "place_order_missing_row.goethe", "place_order_v2.goethe",
                                      "order_service.py", "order_service_buggy.py", "log_ok.jsonl", "log_late.jsonl"]}


class RunnerTest(unittest.TestCase):
    def test_same_as_cli_for_demo_steps(self):
        """격리 실행 층의 출력과 종료 코드가 별도 프로세스의 CLI 와 같다(데모 아홉 명령)."""
        steps = build.demo_steps()
        argvs = [s["argv"] for s in steps]
        cli = build.cli_run(build.engine_tree(), DEMO_FILES, argvs)
        mine, _ = runner.run_job(DEMO_FILES, argvs)
        self.assertEqual(len(cli), len(mine))
        for a, b in zip(cli, mine):
            self.assertEqual((a["exit"], a["stdout"], a["stderr"]), (b["exit"], b["stdout"], b["stderr"]), a["argv"])
            self.assertIsNone(b["crash"])

    def test_crash_is_caught_without_traceback(self):
        """불변식이 이름(sku)을 수와 비교하는 원고는 CLI 라면 Traceback 이다. 격리 실행 층은 예외의 이름과 함수만 남긴다.

        예전 견본(빈 기능 파일)은 goethe-lang C-21 뒤로 '오류:' 한 줄이 되어, 아직 Traceback 인 입력으로 바꿨다
        (잘못된 입력 97종의 E05)."""
        text = DEMO_FILES["place_order.goethe"].replace("stock in stocks: stock.reserved at most",
                                                        "stock in stocks: stock.sku at most")
        self.assertNotEqual(text, DEMO_FILES["place_order.goethe"])
        files = dict(DEMO_FILES, **{"place_order.goethe": text})
        runs, count = runner.run_job(files, [["check", "place_order.goethe"]], feature_for_count="place_order.goethe")
        r = runs[0]
        self.assertEqual(r["exit"], 1)
        self.assertEqual(r["crash"]["exception"], "TypeError")
        self.assertEqual(r["crash"]["function"], "ev")
        self.assertNotIn("Traceback", r["stdout"] + r["stderr"])
        self.assertIsNone(count)

    def test_jobs_do_not_share_folders_or_modules(self):
        """작업마다 새 폴더다. 앞 작업의 파일과 장부, 구현 모듈이 다음 작업에 남지 않는다."""
        before = set(sys.modules)
        runner.run_job(DEMO_FILES, [["check", "place_order.goethe"],
                                    ["test", "place_order.goethe", "--impl", "order_service.py"]])
        self.assertNotIn("order_service", sys.modules)
        self.assertEqual(set(sys.modules) - before, set())
        root = tempfile.mkdtemp()
        try:
            d1 = runner.open_job(json.dumps({"a.goethe": "x"}), root)
            names1 = json.loads(runner.close_job(d1))
            d2 = runner.open_job(json.dumps({"b.goethe": "y"}), root)
            self.assertNotEqual(d1, d2)
            self.assertEqual(sorted(os.listdir(d2)), ["b.goethe"])
            runner.close_job(d2)
            self.assertEqual(names1, ["a.goethe"])
        finally:
            shutil.rmtree(root)

    def test_audit_sees_only_its_own_job(self):
        """장부는 작업 하나 안에서만 산다. check 만 한 작업 뒤의 audit 은 tested 를 보지 못한다."""
        runner.run_job(DEMO_FILES, [["check", "place_order.goethe"],
                                    ["test", "place_order.goethe", "--impl", "order_service.py"]])
        runs, _ = runner.run_job(DEMO_FILES, [["check", "place_order.goethe"], ["audit", "place_order.goethe"]])
        self.assertEqual(runs[1]["exit"], 1)
        self.assertIn("미달", runs[1]["stdout"])

    def test_rejects_bad_file_names(self):
        for bad in ["", "../x.goethe", "a/b.goethe", ".hidden"]:
            with self.assertRaises(ValueError):
                runner.open_job(json.dumps({bad: "x"}), tempfile.gettempdir())

    def test_mutant_count_matches_questions(self):
        """변이 수는 questions 가 첫 줄에 적는 수와 같다."""
        runs, count = runner.run_job(DEMO_FILES, [["check", "place_order.goethe"]],
                                     feature_for_count="place_order.goethe")
        q, _ = runner.run_job(DEMO_FILES, [["questions", "place_order.goethe"]])
        self.assertEqual(runs[0]["exit"], 0)
        self.assertIn(f"변이 {count}개를 만들었습니다", q[0]["stdout"])


class FramesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(build.ENGINE_DIR, "frames.json"), encoding="utf-8") as fh:
            cls.frames = json.load(fh)

    def test_every_sample_passes_within_the_limit(self):
        for f in self.frames["frames"]:
            for s in f["samples"]:
                self.assertEqual(s["expected"]["check"]["exit"], 0, (f["id"], s["id"]))
                self.assertIn(f"--max-states {self.frames['maxStates']}", " ".join(s["expected"]["check"]["argv"]))
                self.assertGreater(s["mutants"], 0)

    def test_cannot_items_fail_and_carry_real_messages(self):
        for f in self.frames["frames"]:
            for c in f["cannot"]:
                o = c["outcome"]
                self.assertNotEqual(o["exit"], 0, (f["id"], c["id"]))
                self.assertTrue(o["lines"] or o["crash"], (f["id"], c["id"]))

    def test_sample_files_are_the_originals(self):
        """견본의 글은 원본 파일과 바이트까지 같다(설계 8.3: 예시와 틀의 견본도 원본에서 읽는다)."""
        for f in self.frames["frames"]:
            for s in f["samples"]:
                for role, name in s["names"].items():
                    path = os.path.join(build.REPO, s["source"], name)
                    self.assertEqual(s["files"][name], build.read_text(path), path)

    def test_edits_must_match_exactly_once(self):
        files = {"a.goethe": "x x"}
        names = {"vocab": "a.goethe", "world": "w", "feature": "f"}
        with self.assertRaises(build.BuildError):
            build.apply_edits(files, names, [{"file": "vocab", "old": "x", "new": "y"}], "시험")
        with self.assertRaises(build.BuildError):
            build.apply_edits(files, names, [{"file": "vocab", "old": "z", "new": "y"}], "시험")


class BuildTest(unittest.TestCase):
    def test_check_passes_on_committed_site(self):
        """커밋된 site/ 가 지금의 원본에서 찍은 것과 같다. 빌드는 결정적이다."""
        p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "build.py"), "--check"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 0, p.stdout.decode("utf-8") + p.stderr.decode("utf-8"))

    def test_check_flags_files_the_build_did_not_write(self):
        """빌드가 맡는 폴더에 남은 파일(옛 스크립트 따위)은 --check 가 잡는다."""
        orphan = os.path.join(build.SITE, "static", "orphan-test.js")
        with open(orphan, "w", encoding="utf-8") as fh:
            fh.write("// 시험\n")
        try:
            p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "build.py"), "--check"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertEqual(p.returncode, 1)
            self.assertIn("orphan-test.js", p.stdout.decode("utf-8"))
        finally:
            os.remove(orphan)

    def test_site_engine_is_byte_copy(self):
        manifest = build.read_json(os.path.join(build.ENGINE_DIR, "manifest.json"))
        copy = build.read_bytes(os.path.join(build.ENGINE_DIR, manifest["engine"]["file"]))
        self.assertEqual(copy, build.read_bytes(os.path.join(build.PROTOTYPE, "goethe.py")))
        self.assertEqual(build.read_bytes(os.path.join(build.ENGINE_DIR, manifest["runner"]["file"])),
                         build.read_bytes(build.RUNNER))

    def test_site_engine_package_is_byte_copy(self):
        """검사기 패키지 goethe_lang/ 의 .py 파일마다 해시 이름의 사본이 있고, manifest 가 모두 적는다(설계 8.3)."""
        manifest = build.read_json(os.path.join(build.ENGINE_DIR, "manifest.json"))
        pkg = manifest["engine"]["package"]
        src = os.path.join(build.PROTOTYPE, pkg["dir"])
        want = sorted(f for f in os.listdir(src) if f.endswith(".py"))
        self.assertIn("cli.py", want)
        self.assertEqual([f["name"] for f in pkg["files"]], want)
        for f in pkg["files"]:
            data = build.read_bytes(os.path.join(src, f["name"]))
            self.assertEqual(build.read_bytes(os.path.join(build.ENGINE_DIR, f["file"])), data, f["name"])
            self.assertEqual(f["sha256"], build.sha256(data))
            self.assertIn(f["sha256"][:12], f["file"])


if __name__ == "__main__":
    unittest.main()
