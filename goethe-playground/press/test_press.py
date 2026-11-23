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
        (잘못된 입력 97종의 E05). PG-03 뒤로는 goethe.run() 의 internal-error 다. 종료 코드는 3이고 교정지의 글은
        비어 있다(render 가 CLI 의 표준 출력과 같은 글을 내고, CLI 는 Traceback 전에 아무것도 찍지 않는다)."""
        text = DEMO_FILES["place_order.goethe"].replace("stock in stocks: stock.reserved at most",
                                                        "stock in stocks: stock.sku at most")
        self.assertNotEqual(text, DEMO_FILES["place_order.goethe"])
        files = dict(DEMO_FILES, **{"place_order.goethe": text})
        runs, count = runner.run_job(files, [["check", "place_order.goethe"]], feature_for_count="place_order.goethe")
        r = runs[0]
        self.assertEqual(r["exit"], 3)
        self.assertEqual(r["crash"]["exception"], "TypeError")
        self.assertEqual(r["crash"]["function"], "ev")
        self.assertEqual(r["stdout"], "")
        self.assertNotIn("Traceback", r["stdout"] + r["stderr"])
        self.assertEqual([d["code"] for d in r["result"]["errors"]], ["internal-error"])
        self.assertIsNone(count)
        cli = build.cli_run(build.engine_tree(), files, [["check", "place_order.goethe"]])[0]
        self.assertEqual((cli["exit"], cli["stdout"]), (1, ""))
        self.assertIn("Traceback", cli["stderr"])

    def test_runs_through_goethe_run_and_render(self):
        """격리 실행 층은 goethe.run() 의 결과를 함께 돌려주고, 교정지의 글은 goethe.render() 의 글이다(2단계 조건 8)."""
        import goethe
        runs, _ = runner.run_job(DEMO_FILES, [["check", "place_order.goethe"], ["check", "place_order_missing_row.goethe"]])
        for r in runs:
            res = r["result"]
            self.assertEqual(res["command"], "check")
            self.assertEqual(res["exit"], r["exit"])
            self.assertEqual(goethe.render(res), r["stdout"])
            self.assertIsNone(r["crash"])
        # 틀린 줄은 구조화된 결과의 자리로 온다(2단계 조건 4, 6). 작업실이 원문 입력에서 이 줄을 고른다.
        first = [d for d in runs[1]["result"]["diagnostics"] if d["severity"] == "error"][0]
        self.assertEqual((first["code"], first["location"]["role"], first["location"]["line"]), ("empty-cell", "feature", 18))

    def test_world_error_carries_file_and_line(self):
        """범위 파일의 틀린 줄이 error 의 file 과 line 으로 온다(2단계 조건 6). 작업실은 file 로 원문 칸을 고른다."""
        files = dict(DEMO_FILES, **{"small.world": DEMO_FILES["small.world"].replace(
            "order o1: A x 2, B x 1", "order o1: A x 2, B x 1 total 30000")})
        runs, _ = runner.run_job(files, [["check", "place_order.goethe", "--world", "small.world"]])
        r = runs[0]
        self.assertEqual(r["exit"], 2)
        e = r["result"]["errors"][0]
        self.assertEqual((e["code"], e["kind"], e["location"]["file"], e["location"]["line"]),
                         ("world-syntax", "syntax", "small.world", 5))
        self.assertEqual(files["small.world"].split("\n")[4].strip(), "order o1: A x 2, B x 1 total 30000")

    def test_progress_reports_each_mutant(self):
        """questions 는 변이 하나를 끝낼 때마다 진행을 알린다(변이 N개에 N번. 2단계 조건 7). 글은 JSON 이다.
        N 은 결과의 변이 수를 읽는다. 검사기의 변이 연산자가 바뀌어도 이 시험은 그대로다(C-20 비교, 소유자가 PR #27 에서 정함)."""
        seen = []
        root = tempfile.mkdtemp()
        try:
            d = runner.open_job(json.dumps(DEMO_FILES, ensure_ascii=False), root)
            r = json.loads(runner.run(d, json.dumps(["questions", "place_order.goethe"]), seen.append))
            c = json.loads(runner.run(d, json.dumps(["check", "place_order.goethe"]), seen.append))
            runner.close_job(d)
        finally:
            shutil.rmtree(root, ignore_errors=True)
        self.assertEqual(r["exit"], 0)
        self.assertEqual(c["exit"], 0)
        got = [json.loads(s) for s in seen]
        n = r["result"]["mutants"]
        self.assertGreater(n, 0)
        self.assertEqual(len(got), n)
        self.assertEqual([g["done"] for g in got], list(range(1, n + 1)))
        self.assertTrue(all(g["total"] == n and g["command"] == "questions" for g in got))

    def test_bad_arguments_go_to_stderr_like_cli(self):
        """인자 오류는 CLI 처럼 표준 출력이 비고 표준 오류에 usage 가 온다. 종료 코드 2."""
        argv = ["check"]
        cli = build.cli_run(build.engine_tree(), DEMO_FILES, [argv])[0]
        mine, _ = runner.run_job(DEMO_FILES, [argv])
        r = mine[0]
        self.assertEqual((r["exit"], r["stdout"], r["stderr"]), (cli["exit"], cli["stdout"], cli["stderr"]))
        self.assertEqual([d["code"] for d in r["result"]["errors"]], ["bad-arguments"])
        self.assertIsNone(r["crash"])

    def test_does_not_swap_sys_argv(self):
        """goethe.main() 을 부르려고 sys.argv 를 바꿔 끼우던 1단계 방식을 쓰지 않는다."""
        before = list(sys.argv)
        seen = []
        orig = sys.argv

        class Watch(list):
            pass
        sys.argv = Watch(before)
        try:
            runner.run_job(DEMO_FILES, [["check", "place_order.goethe"]])
            seen.append(sys.argv)
        finally:
            sys.argv = orig
        self.assertIsInstance(seen[0], Watch)
        with open(build.RUNNER, encoding="utf-8") as fh:
            src = fh.read()
        self.assertNotIn("goethe.main(", src)
        self.assertIn("goethe.run(", src)
        self.assertIn("goethe.render(", src)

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

    def test_four_frames_in_order(self):
        """틀은 넷이다. 넷째 틀 '속성으로 가르는 예약'이 끝에 온다(설계 7.1절의 2단계 뒤, PG-04)."""
        self.assertEqual([f["id"] for f in self.frames["frames"]], ["order", "machine", "seats", "booking"])

    def test_generalized_samples_come_from_goethe_lang_fixtures(self):
        """제 이름으로 쓴 견본은 goethe-lang C-06 의 시험 자료에서 읽는다(PG-04). 상태 수는 설계 10절 2b의 조건 9와 같다."""
        want = {("machine", "approval"): ("goethe-lang/tests/fixtures/approval", 64),
                ("booking", "rooms"): ("goethe-lang/tests/fixtures/booking", 4352)}
        got = {}
        for f in self.frames["frames"]:
            for s in f["samples"]:
                if (f["id"], s["id"]) in want:
                    got[(f["id"], s["id"])] = (s["source"], s["expected"]["check"]["stdout"])
        self.assertEqual(sorted(got), sorted(want))
        for key, (source, states) in want.items():
            self.assertEqual(got[key][0], source, key)
            self.assertIn(f"도달 가능한 상태 {states}개", got[key][1], key)

    def test_no_disguised_samples(self):
        """주문 접수 틀 밖의 견본은 Order 와 Stock 으로 위장하지 않는다. 고정 낱말과 틀별의 위장 문단도 없다(PG-04)."""
        for f in self.frames["frames"]:
            if f["id"] == "order":
                continue
            self.assertEqual(f["brief"], "", f["id"])
            for s in f["samples"]:
                vocab = s["files"][s["names"]["vocab"]]
                for word in ("entity Order", "entity Stock", "entity OrderLine"):
                    self.assertNotIn(word, vocab, (f["id"], s["id"]))
        self.assertEqual(self.frames["fixedWords"], [])

    def test_ids_the_selftest_reads(self):
        """자체 검사(static/selftest.js)가 이름으로 집는 틀, 견본, 카드 항목이 남아 있다."""
        by_id = {f["id"]: f for f in self.frames["frames"]}
        order = by_id["order"]
        self.assertEqual(order["samples"][0]["id"], "place-order")
        self.assertIn("order-total", [c["id"] for c in order["cannot"]])
        self.assertGreaterEqual(len(order["cannot"]), 2)
        self.assertIn("approval", [s["id"] for s in by_id["machine"]["samples"]])
        seats = [s for s in by_id["seats"]["samples"] if s["id"] == "seats"]
        self.assertEqual([s["names"]["feature"] for s in seats], ["book_seats.goethe"])
        # 자체 검사는 틀의 이름 글자와, 주문 접수 틀의 사례가 있는 공통 함정도 집는다.
        self.assertIn("주문 접수", order["title"])
        self.assertIn("상태 기계", by_id["machine"]["title"])
        self.assertTrue(any((p.get("case") or {}).get("frame") == "order" for p in self.frames["pitfalls"]))

    def test_card_messages_are_real_output(self):
        """카드의 '쓸 수 없는 것'과 함정의 글은 그 고침을 견본에 넣어 지금의 검사기로 돌린 출력과 같다."""
        samples = {(f["id"], s["id"]): (s["names"], s["files"]) for f in self.frames["frames"] for s in f["samples"]}
        items = []
        for f in self.frames["frames"]:
            items += [(f["id"], c["sample"], c["edits"], c["outcome"]) for c in f["cannot"]]
            items += [(f["id"], p["case"]["sample"], p["case"]["edits"], p["outcome"]) for p in f["pitfalls"] if "case" in p]
        items += [(p["case"]["frame"], p["case"]["sample"], p["case"]["edits"], p["outcome"])
                  for p in self.frames["pitfalls"] if "case" in p]
        for fid, sid, edits, outcome in items:
            names, files = samples[(fid, sid)]
            got = build.run_case(files, names, edits, self.frames["maxStates"], "시험")
            self.assertEqual(got, outcome, (fid, sid))

    def test_edits_must_match_exactly_once(self):
        files = {"a.goethe": "x x"}
        names = {"vocab": "a.goethe", "world": "w", "feature": "f"}
        with self.assertRaises(build.BuildError):
            build.apply_edits(files, names, [{"file": "vocab", "old": "x", "new": "y"}], "시험")
        with self.assertRaises(build.BuildError):
            build.apply_edits(files, names, [{"file": "vocab", "old": "z", "new": "y"}], "시험")


class QuestionWatchTest(unittest.TestCase):
    """자체 검사의 "질문 뽑기의 감시: 변이마다 진전이 있으면 정한 시간보다 오래 돌아도 끊지 않는다"가 기대는 여유.

    그 항목은 진행 알림 사이의 가장 긴 간격 G 가 정한 시간보다 짧고, 질문 뽑기 전체 T 는 그보다 길어야 가를 수 있다.
    같은 입력을 격리 실행 층(runner.py)으로 네이티브에서 돌려 G, T, 그리고 같은 입력의 check 시간 C 를 잰다.
    브라우저의 Pyodide 는 네이티브보다 느리고(CI 의 브라우저에서 check 가 네이티브의 3배 가까이), 느린 판에서는
    G, T, C 가 함께 늘어난다. 그래서
    이 기계보다 s 배 느린 판(s = 1, 2, 4)을 셈하여 양쪽에 FLOOR 배의 여유가 남는지 본다.
    """
    FLOOR = 1.5
    SLOWER = (1, 2, 4)

    def test_idle_limit_leaves_room_on_both_sides(self):
        import time
        w = build.QUESTION_WATCH
        with open(os.path.join(build.ENGINE_DIR, "frames.json"), encoding="utf-8") as fh:
            frames = json.load(fh)
        frame = next(f for f in frames["frames"] if f["id"] == w["frame"])
        sample = next(s for s in frame["samples"] if s["id"] == w["sample"])
        names = sample["names"]
        files = build.apply_edits(sample["files"], names, w["edits"], "질문 뽑기의 감시")
        stamps = []
        root = tempfile.mkdtemp()
        try:
            d = runner.open_job(json.dumps(files, ensure_ascii=False), root)
            c = json.loads(runner.run(d, json.dumps(build.argv_for("check", names, frames["maxStates"]))))
            t0 = time.perf_counter()
            q = json.loads(runner.run(d, json.dumps(build.argv_for("questions", names, frames["maxStates"])),
                                      lambda _: stamps.append(time.perf_counter())))
            t1 = time.perf_counter()
            runner.close_job(d)
        finally:
            shutil.rmtree(root, ignore_errors=True)
        # 상태 상한 안에서 끝난다(변이 하나가 상한을 넘으면 질문 뽑기 전체가 오류로 끝난다).
        self.assertEqual(c["exit"], 0, c["stdout"][-300:])
        self.assertEqual(q["exit"], 0, q["stdout"][-300:])
        self.assertEqual(len(stamps), q["result"]["mutants"])
        marks = [t0] + stamps + [t1]
        gaps = [(b - a) * 1000 for a, b in zip(marks, marks[1:])]
        g, total, check = max(gaps), (t1 - t0) * 1000, c["ms"]
        longest = gaps.index(max(gaps))
        for s in self.SLOWER:
            idle = build.question_watch_idle_ms(check * s)
            said = (f"{s}배 느린 판: 정한 시간 {idle:.0f}ms, 가장 긴 간격 {g * s:.0f}ms (변이 {longest + 1}), "
                    f"질문 뽑기 {total * s:.0f}ms, check {check * s:.0f}ms")
            self.assertGreaterEqual(idle, self.FLOOR * g * s, said)
            self.assertLessEqual(idle * self.FLOOR, total * s, said)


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
