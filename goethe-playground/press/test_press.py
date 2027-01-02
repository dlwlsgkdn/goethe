"""press/ 의 테스트. 표준 라이브러리 unittest 만 쓴다.

돌리는 법 (형제 모듈을 찾으려면 이 폴더에서 돌린다. 설계 8.4):
    cd goethe-playground/press && python3 -m unittest test_press
"""
import contextlib
import html
import html.parser
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import xml.dom.minidom

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build  # noqa: E402
import grade  # noqa: E402
import lexicon  # noqa: E402
import markdown  # noqa: E402
import runner  # noqa: E402
import slots  # noqa: E402
import typeset  # noqa: E402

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
        """정의 본문에 더하기를 1000번 이은 원고는 CLI 라면 Traceback 이다(RecursionError). 격리 실행 층은 예외의 이름과
        함수만 남긴다. 본보기는 static/selftest.js 의 "멈춤"과 같다(goethe-lang 결정 231, PR #180 의 남은 질문 55). 그 앞의
        본보기(정의 본문의 괄호 200겹)는 goethe-lang C-70 뒤로 오류 한 줄(expr-syntax)이라 바꿨다(결정 384).
        멈추는 함수는 Python 판과 부르는 쪽의 스택 깊이마다 달라(혼자 돌리면 3.9 는 take, 3.13·3.14 는 <genexpr>, 이 시험
        안에서는 quant 따위) 함수 이름은 비어 있지 않은 것만 본다(남은 질문 74).

        더 앞의 견본(매개변수가 없고 본문에 뺄셈이 있는 옛 꼴의 정의, 탐색의 IndexError)은 1단계의 사(결정 140)로 옛 꼴이
        파일째로 오류가 되어 검사기를 멈추지 않게 되었다.

        예전 견본(빈 기능 파일)은 goethe-lang C-21 뒤로 '오류:' 한 줄이 되어, 아직 Traceback 인 입력으로 바꿨다
        (잘못된 입력 97종의 E05). 그 견본(불변식이 이름 sku 를 수와 비교함)도 goethe-lang C-42(평가 반복 2바퀴의
        오류 2) 뒤로 '오류:' 한 줄(value-kind)이 되어 다시 바꿨다. PG-03 뒤로는 goethe.run() 의 internal-error 다.
        종료 코드는 3이고 교정지의 글은 비어 있다(render 가 CLI 의 표준 출력과 같은 글을 내고, CLI 는 Traceback 전에
        아무것도 찍지 않는다)."""
        body = "stock.on_hand - stock.reserved"
        text = DEMO_FILES["commerce.goethe"].replace("is (" + body + ")", "is (" + body + " + 0" * 1000 + ")")
        self.assertNotEqual(text, DEMO_FILES["commerce.goethe"])
        files = dict(DEMO_FILES, **{"commerce.goethe": text})
        runs, count = runner.run_job(files, [["check", "place_order.goethe"]], feature_for_count="place_order.goethe")
        r = runs[0]
        self.assertEqual(r["exit"], 3)
        self.assertEqual(r["crash"]["exception"], "RecursionError")
        self.assertIsInstance(r["crash"]["function"], str)
        self.assertTrue(r["crash"]["function"])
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
        # 틀린 줄은 구조화된 결과의 자리로 온다(2단계 조건 4, 6). 작업실이 원문 입력에서 이 줄을 가리킨다.
        first = [d for d in runs[1]["result"]["diagnostics"] if d["severity"] == "error"][0]
        self.assertEqual((first["code"], first["location"]["role"], first["location"]["line"]), ("empty-cell", "feature", 18))

    def test_world_error_carries_file_and_line(self):
        """범위 파일의 틀린 줄이 error 의 file 과 line 으로 온다(2단계 조건 6). 작업실은 file 로 원문 칸을 고른다."""
        files = dict(DEMO_FILES, **{"small.world": DEMO_FILES["small.world"].replace(
            "order o1: checkout k1, A x 2, B x 1", "order o1: checkout k1, A x 2, B x 1 total 30000")})
        runs, _ = runner.run_job(files, [["check", "place_order.goethe", "--world", "small.world"]])
        r = runs[0]
        self.assertEqual(r["exit"], 2)
        e = r["result"]["errors"][0]
        self.assertEqual((e["code"], e["kind"], e["location"]["file"], e["location"]["line"]),
                         ("world-syntax", "syntax", "small.world", 10))
        self.assertEqual(files["small.world"].split("\n")[9].strip(), "order o1: checkout k1, A x 2, B x 1 total 30000")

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
        for bad in ["", "../x.goethe", "a/b/c.goethe", ".hidden", "/x.goethe", "a/", "/a", "a//b", "./a",
                    "a/.hidden", ".d/a.goethe", "a\\b.goethe", "a/b\\c.goethe", "../a/b.goethe"]:
            with self.assertRaises(ValueError, msg=repr(bad)):
                runner.open_job(json.dumps({bad: "x"}), tempfile.gettempdir())
        with self.assertRaises(ValueError):   # 하위 폴더의 이름이 같은 작업의 파일 이름과 겹친다
            runner.open_job(json.dumps({"a": "x", "a/b.goethe": "y"}), tempfile.gettempdir())

    def test_one_subfolder_holds_the_previous_impression(self):
        """한 작업 안에 하위 폴더 하나를 받는다(PG-08a). 작업실이 직전 쇄의 세 파일을 싣는 자리다.
        close_job 은 하위 폴더 안의 파일을 '<폴더>/<이름>' 으로 적는다."""
        root = tempfile.mkdtemp()
        try:
            d = runner.open_job(json.dumps({"a.goethe": "x", "직전판/a.goethe": "y", "직전판/small.world": "z"},
                                           ensure_ascii=False), root)
            with open(os.path.join(d, "직전판", "a.goethe"), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "y")
            self.assertEqual(json.loads(runner.close_job(d)), ["a.goethe", "직전판/a.goethe", "직전판/small.world"])
            self.assertFalse(os.path.exists(d))
        finally:
            shutil.rmtree(root)

    def test_diff_reads_each_folder_with_its_own_vocabulary_and_world(self):
        """직전 판을 하위 폴더에 두고 --world 없이 돌리면 diff 가 두 판을 제 어휘와 범위로 견준다(PG-08a, 결정 87의 3의 2).
        작업실의 [직전 판과 견주기]와 교정 내역이 쓰는 꼴이다. 검사기를 고치지 않는다. 별도 프로세스의 CLI 와 같다."""
        world2 = DEMO_FILES["small.world"].replace("order o3: checkout k3, A x 2\n", "")
        self.assertNotEqual(world2, DEMO_FILES["small.world"])
        files = {"commerce.goethe": DEMO_FILES["commerce.goethe"], "small.world": world2,
                 "place_order.goethe": DEMO_FILES["place_order.goethe"],
                 "직전판/commerce.goethe": DEMO_FILES["commerce.goethe"], "직전판/small.world": DEMO_FILES["small.world"],
                 "직전판/place_order.goethe": DEMO_FILES["place_order.goethe"]}
        argv = ["diff", "직전판/place_order.goethe", "place_order.goethe", "--max-states", "20000"]
        mine, _ = runner.run_job(files, [argv])
        r = mine[0]
        codes = [d["code"] for d in r["result"]["diagnostics"]]
        self.assertIn("world-changed", codes)
        self.assertNotIn("vocabulary-changed", codes)
        self.assertNotEqual(r["exit"], 2, r["stdout"])
        root = tempfile.mkdtemp()
        try:
            os.makedirs(os.path.join(root, "직전판"))
            for name, text in files.items():
                with open(os.path.join(root, *name.split("/")), "w", encoding="utf-8", newline="") as fh:
                    fh.write(text)
            p = subprocess.run([sys.executable, "-B", os.path.join(build.PROTOTYPE, "goethe.py")] + argv, cwd=root,
                               capture_output=True, text=True, encoding="utf-8")
        finally:
            shutil.rmtree(root)
        self.assertEqual((p.returncode, p.stdout), (r["exit"], r["stdout"]))

    def test_mutant_count_matches_questions(self):
        """변이 수는 questions 가 첫 줄에 적는 수와 같다."""
        runs, count = runner.run_job(DEMO_FILES, [["check", "place_order.goethe"]],
                                     feature_for_count="place_order.goethe")
        q, _ = runner.run_job(DEMO_FILES, [["questions", "place_order.goethe"]])
        self.assertEqual(runs[0]["exit"], 0)
        self.assertIn(f"변이 {count}개를 만들었습니다", q[0]["stdout"])


WORKSHOP_JS = os.path.join(build.STATIC, "workshop.js")


def js_list(src, name):
    """workshop.js 의 `const NAME = ["a", "b"];` 한 줄에서 글자열 목록을 읽는다."""
    m = re.search(r"^const " + name + r" = \[([^\]]*)\];$", src, re.M)
    return re.findall(r'"([^"]+)"', m.group(1)) if m else None


class WorkshopRevisionTest(unittest.TestCase):
    """작업실의 쇄와 교정 내역, 조판자 주(6단계 조건 2, 3. PG-08a). 화면은 selftest 가 보고, 여기서는 작업실이 기대는
    검사기의 결과(진단의 종류 코드, params, 자리)를 네이티브로 본다. 작업실은 출력의 글자가 아니라 종류 코드로 조판자 주를
    고르므로(설계 4절, 결정 87의 3의 3), 그 코드가 검사기의 레지스트리에서 사라지거나 뜻이 바뀌면 여기서 걸린다."""

    @classmethod
    def setUpClass(cls):
        from goethe_lang import registry
        cls.entries = registry.ENTRIES
        cls.src = build.read_text(WORKSHOP_JS)

    def test_codes_the_workshop_keys_on_are_in_the_registry(self):
        weakened = js_list(self.src, "WEAKENED")
        examples = js_list(self.src, "EXAMPLE_TEXT")
        self.assertTrue(weakened and examples)
        for code in weakened:
            self.assertEqual(self.entries[code].label, "약화", code)
        for code in examples + ["clause-changed", "count-over-cap"]:
            self.assertIn(code, self.entries)
        self.assertEqual(self.entries["count-over-cap"].severity, "warning")
        # 약화로 보이는 diff 의 진단은 모두 별색의 조판자 주가 받는다
        diff_weak = sorted(c for c, e in self.entries.items() if e.label == "약화" and e.zone == "diff")
        self.assertEqual(sorted(weakened), diff_weak)

    def test_revision_of_condition_3(self):
        """I5 를 지우고 resting 을 넓히고 예시를 바꾼 원고를 직전 쇄(하위 폴더)와 견준다. 작업실이 읽는 셋이 온다:
        약화 줄 `약화  I5 이(가) 삭제되었습니다`, resting 의 clause-changed(params 의 before, after), 자리가 examples 인 진단."""
        cur = DEMO_FILES["place_order.goethe"]
        for a, b in [("  I5  for every order in orders in Cancelled:\n      (count of RefundRequested(order)) equals (count of PaymentApproved(order))\n      requires checked, tested\n", ""),
                     ("resting: Draft, Paid, Cancelled", "resting: Draft, AwaitingPayment, Paid, Cancelled"),
                     ("expect: o1.state equals AwaitingPayment", "expect: o1.state equals Paid")]:
            self.assertEqual(cur.count(a), 1, a)
            cur = cur.replace(a, b)
        files = {"commerce.goethe": DEMO_FILES["commerce.goethe"], "small.world": DEMO_FILES["small.world"], "place_order.goethe": cur,
                 "1쇄/commerce.goethe": DEMO_FILES["commerce.goethe"], "1쇄/small.world": DEMO_FILES["small.world"],
                 "1쇄/place_order.goethe": DEMO_FILES["place_order.goethe"]}
        runs, _ = runner.run_job(files, [["diff", "1쇄/place_order.goethe", "place_order.goethe", "--max-states", "20000"]])
        r = runs[0]
        self.assertEqual(r["exit"], 1)
        self.assertIn("\n  약화  I5 이(가) 삭제되었습니다: ", r["stdout"])
        ds = r["result"]["diagnostics"]
        resting = [d for d in ds if d["code"] == "clause-changed" and d["params"]["clause"] == "resting"]
        self.assertEqual([(d["params"]["before"], d["params"]["after"]) for d in resting],
                         [("Cancelled, Draft, Paid", "AwaitingPayment, Cancelled, Draft, Paid")])
        examples = js_list(self.src, "EXAMPLE_TEXT")
        changed = [d["params"]["id"] for d in ds if d["code"] in examples and d["location"]["section"] == "examples"]
        self.assertEqual(changed, ["E1"])

    def test_a_dropped_state_field_is_a_weakening(self):
        """observes 의 state 줄에서 필드를 뺀 원고를 직전 쇄와 견주면 약화 줄이 나오고(goethe-lang 의 결정 433), 그 코드를 작업실의
        목록이 안다. 목록에 없으면 줄은 별색인데 보증이 약해졌다는 조판자 주가 빠진다(C-89. 화면은 selftest 가 본다). 기능이 바꾸는
        필드는 뺄 수 없으므로(읽을 때의 오류) 바꾸지 않는 Stock.on_hand 를 적었다가 뺀다."""
        cur = DEMO_FILES["place_order.goethe"]
        line = "  state    : Order.state, Stock.reserved\n"
        self.assertEqual(cur.count(line), 1)
        files = {"commerce.goethe": DEMO_FILES["commerce.goethe"], "small.world": DEMO_FILES["small.world"], "place_order.goethe": cur,
                 "1쇄/commerce.goethe": DEMO_FILES["commerce.goethe"], "1쇄/small.world": DEMO_FILES["small.world"],
                 "1쇄/place_order.goethe": cur.replace(line, "  state    : Order.state, Stock.reserved, Stock.on_hand\n")}
        runs, _ = runner.run_job(files, [["diff", "1쇄/place_order.goethe", "place_order.goethe", "--max-states", "20000"]])
        r = runs[0]
        self.assertEqual(r["exit"], 1)
        self.assertEqual([line for line in r["stdout"].split("\n") if line.startswith("  약화  ")],
                         ["  약화  observes: state 에서 Stock.on_hand 이(가) 빠졌습니다. test 가 더는 꼭 견주지 않습니다"])
        weak = [d["code"] for d in r["result"]["diagnostics"] if self.entries[d["code"]].label == "약화"]
        self.assertEqual(weak, ["state-field-removed"])
        self.assertIn("state-field-removed", js_list(self.src, "WEAKENED"))

    def test_count_comparison_warning_of_condition_2(self):
        """(count of Submit(order)) at most 3 에 검사기가 count-over-cap 주의를 내고, 그 params 에 조판자 주가 쓰는 셋이 있다."""
        text = DEMO_FILES["place_order.goethe"].replace(
            "  I4  for every order", "  I19 for every order in orders: (count of Submit(order)) at most 3\n      requires checked\n  I4  for every order")
        files = dict(DEMO_FILES, **{"place_order.goethe": text})
        runs, _ = runner.run_job(files, [["check", "place_order.goethe", "--max-states", "2000"]])
        d = [x for x in runs[0]["result"]["diagnostics"] if x["code"] == "count-over-cap"]
        self.assertEqual(len(d), 1)
        self.assertEqual({k: d[0]["params"][k] for k in ("where", "cap", "op", "n")}, {"where": "I19", "cap": 3, "op": "at most", "n": 3})
        self.assertIn("주의: place_order.goethe:", runs[0]["stdout"])

    def test_count_note_reads_only_what_every_form_carries(self):
        """count-over-cap 은 꼴(form)마다 params 가 다르다. 횟수끼리의 비교에는 수(n)가 없고, does 와 emits 칸에는 비교(op)도 없다.
        조판자 주는 어느 꼴에나 있는 where 와 form 만 읽어 화면에 undefined 가 찍히지 않는다."""
        text = DEMO_FILES["place_order.goethe"].replace(
            "  I4  for every order", "  I19 for every order in orders: (count of PaymentRequested(order)) at most (count of Submit(order))\n"
            "      requires checked\n  I4  for every order")
        runs, _ = runner.run_job(dict(DEMO_FILES, **{"place_order.goethe": text}), [["check", "place_order.goethe", "--max-states", "2000"]])
        d = [x["params"] for x in runs[0]["result"]["diagnostics"] if x["code"] == "count-over-cap"]
        self.assertEqual([(p["where"], p["form"], "n" in p) for p in d], [("I19", "terms", False)])
        self.assertIn("cell", self.entries["count-over-cap"].forms)
        body = re.search(r'^  for \(const d of diagnosticsOf\(run, "count-over-cap"\)\) \{\n(.*?)^  \}', self.src, re.M | re.S).group(1)
        self.assertEqual(sorted(set(re.findall(r"\bp\.(\w+)", body))), ["form", "where"])

    def test_diff_job_puts_both_worlds_under_small_world(self):
        """작업실의 diffJob 은 두 폴더의 범위 파일을 small.world 로 놓고 --world 를 주지 않는다(결정 87의 3의 2)."""
        self.assertIn('const DIFF_WORLD = "small.world";', self.src)
        body = re.search(r"^function diffJob\(base, f, folder\) \{\n(.*?)^\}", self.src, re.M | re.S).group(1)
        self.assertNotIn("--world", body)
        self.assertIn("[DIFF_WORLD]: f.world.text", body)
        self.assertIn("files[`${folder}/${DIFF_WORLD}`] = base.world.text;", body)


class FramesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(build.ENGINE_DIR, "frames.json"), encoding="utf-8") as fh:
            cls.frames = json.load(fh)

    def test_every_sample_passes_within_the_limit(self):
        for f in self.frames["frames"]:
            if f.get("kind") == "vocabulary":   # 견본이 없는 틀. NewVocabularyFrameTest 가 본다
                continue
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
            if f.get("kind") == "vocabulary":
                continue
            for s in f["samples"]:
                for role, name in s["names"].items():
                    path = os.path.join(build.REPO, s["source"], name)
                    self.assertEqual(s["files"][name], build.read_text(path), path)

    def test_five_frames_in_order(self):
        """틀은 다섯이다. 넷째 틀 '속성으로 가르는 예약'(설계 7.1절의 2단계 뒤, PG-04) 다음에 견본이 없는
        다섯째 틀 '새 어휘'(설계 10절 "새 어휘 틀", PG-11)가 온다. 견본이 없는 틀은 그것 하나다."""
        self.assertEqual([f["id"] for f in self.frames["frames"]], ["order", "machine", "seats", "booking", "newvocab"])
        self.assertEqual([f["id"] for f in self.frames["frames"] if f.get("kind") == "vocabulary"], ["newvocab"])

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
        # 새 어휘 틀에서는 빈 자리의 이름, 해석 오류 다섯(설계 10절 "새 어휘 틀"의 조건 2), 잡지 못하는 것 하나,
        # 알려진 한계 하나를 집는다.
        new = by_id["newvocab"]
        self.assertEqual(new["samples"][0]["id"], "blank")
        self.assertIn("새 어휘", new["title"])
        catches = [c["id"] for c in new["catches"]]
        for cid in ("owner-robot", "effect-twice", "effect-target", "define-result", "world-unknown-field"):
            self.assertIn(cid, catches)
        # selftest.js 가 집던 misses 의 undeclared-type, unknown-block 은 C-37 사에서 catches 로 옮겨, 자체 검사는 남은 misses
        # 하나를 집는다(goethe-lang 결정 229, PR #180 의 남은 질문 40, 47). unused-define-field 도 C-70 이 catches 로 옮겼다(결정 386)
        self.assertIn("unused-define-field", catches)
        self.assertIn("unused-type", [c["id"] for c in new["misses"]])
        self.assertIn("subtraction-since", [c["id"] for c in new["limits"]])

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


class NewVocabularyFrameTest(unittest.TestCase):
    """견본이 없는 "새 어휘" 틀(설계 10절 "새 어휘 틀", PG-11). 작업실이 대는 뼈대가 기대는 검사기의 동작과
    카드의 결과를 지금의 검사기로 다시 돌려 본다. 검사기가 바뀌어 뼈대가 달리 돌면 여기서 먼저 실패한다."""

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(build.ENGINE_DIR, "frames.json"), encoding="utf-8") as fh:
            cls.frames = json.load(fh)
        cls.frame = [f for f in cls.frames["frames"] if f["id"] == "newvocab"][0]
        cls.sk = cls.frame["skeleton"]
        cls.names = cls.frame["samples"][0]["names"]
        cls.max_states = cls.frames["maxStates"]

    def run_with_skeleton(self, vocab, world):
        """어휘와 범위를 뼈대와 함께 돌린다. (결과 전체, 줄인 결과) 를 돌려준다."""
        files = {self.names["vocab"]: vocab, self.names["world"]: world,
                 self.names["feature"]: build.skeleton_text(self.sk, vocab)}
        runs, _ = runner.run_job(files, [build.argv_for("check", self.names, self.max_states)])
        return runs[0], build.vocabulary_outcome(runs[0], self.sk["codes"])

    def errors(self, run):
        return [d for d in run["result"]["diagnostics"] if d["severity"] == "error"]

    def test_skeleton_is_the_committed_file_with_one_placeholder(self):
        path = os.path.join(build.FRAMES, "newvocab", "skeleton.goethe")
        self.assertEqual(self.sk["text"], build.read_text(path))
        self.assertEqual(self.sk["text"].count(self.sk["placeholder"]), 1)
        self.assertEqual(self.sk["text"].split("\n")[0], "feature Sketch uses " + self.sk["placeholder"] + "  grammar: 2")   # 새 꼴의 표지(C-37 사)
        # 대상과 resting 을 적은 lifecycle 머리는 0칸의 표를 닫힌 것으로 보고 통과하므로(공허한 통과) 쓰지 않는다. 새 꼴은 대상
        # 없는 lifecycle 머리를 읽지 않으므로(row-form, 종료 2) 뼈대에는 lifecycle 절이 없다. 생애 주기는 검사기의 기본값(어휘의
        # 첫 one of 필드)이 정하고, 절이 없다는 진단(missing-section)은 뼈대의 진단이다(C-37 사. 소유자가 2026-12-12 에 확정, goethe-lang 결정 216)
        heads = [ln for ln in self.sk["text"].split("\n")[2:] if ln and not ln[0].isspace()]
        self.assertEqual(heads, ["assumes", "observes", "always", "within", "delegated", "outside", "examples"])
        self.assertIn("missing-section", self.sk["codes"])
        self.assertNotIn("resting", self.sk["text"])
        self.assertNotIn("approved:", self.sk["text"])

    def test_blank_start_is_one_header_line_each(self):
        """빈 자리는 어휘와 범위의 머리줄 한 줄씩이다. 검사기는 멈추지 않고 제 말로 끝난다(조건 1)."""
        s = self.frame["samples"][0]
        self.assertEqual(s["files"][self.names["vocab"]].count("\n"), 1)
        self.assertEqual(s["files"][self.names["world"]].count("\n"), 1)
        self.assertEqual(s["files"][self.names["feature"]], build.skeleton_text(self.sk, s["files"][self.names["vocab"]]))
        run, o = self.run_with_skeleton(s["files"][self.names["vocab"]], s["files"][self.names["world"]])
        self.assertEqual((run["exit"], run["stdout"]), (s["expected"]["check"]["exit"], s["expected"]["check"]["stdout"]))
        self.assertIsNone(run["crash"])
        self.assertEqual(run["exit"], 2)
        self.assertNotIn("Traceback", run["stdout"] + run["stderr"])
        self.assertEqual([d["code"] for d in self.errors(run)], ["missing-section"])      # goethe-lang C-81. 예전에는 어휘를 탓했다
        self.assertIn("절 'lifecycle' 이(가) 없습니다", run["stdout"])
        self.assertEqual((o["skeleton"], o["others"], len(o["lines"])), (["missing-section"], [], 1))

    def test_readable_manuscript_leaves_only_the_skeleton_diagnostics(self):
        """읽히는 어휘와 범위에서 남는 것은 뼈대의 진단 셋뿐이고, 자리는 뼈대의 lifecycle 절이다(조건 5). 새 꼴의 뼈대에는
        lifecycle 절이 없으므로(C-37 사) 셋 모두 줄 없이 그 절을 가리킨다."""
        probe = self.sk["probe"]
        self.assertEqual((probe["exit"], probe["others"], probe["skeleton"]), (1, [], ["missing-section", "no-exit", "timer-exit"]))
        item = self.frame["misses"][0]
        run, o = self.run_with_skeleton(item["files"]["vocab"], item["files"]["world"])
        errs = self.errors(run)
        self.assertEqual(sorted(d["code"] for d in errs), ["missing-section", "no-exit", "timer-exit"])
        self.assertNotIn("lifecycle", [ln.split()[0] for ln in self.sk["text"].split("\n") if ln.strip()])
        for d in errs:
            self.assertEqual((d["location"]["role"], d["location"]["file"], d["location"]["line"], d["location"]["section"]),
                             ("feature", self.names["feature"], None, "lifecycle"))
        self.assertEqual(run["exit"], 1)
        # 공허한 통과가 아니다: 판정도 증거도 남기지 않는다.
        self.assertNotIn("결과: 통과", run["stdout"])
        self.assertNotIn("checked up to", run["stdout"])

    def test_lifecycle_without_subject_takes_the_first_one_of_field(self):
        """lifecycle 절이 없으면 어휘의 첫 one of 필드를 생애 주기로 삼는다(조건 5). 뼈대가 기대는 숨은
        기본값이다(어휘 문법 제안 §1.2). 이 동작이 바뀌면 뼈대를 다시 짜야 한다."""
        vocab = ("vocabulary Two  owner: human  grammar: 2\n\nentity Door\n  state : one of Open, Shut\n\n"
                 "entity Lamp\n  mode : one of On, Off, Dim\n")
        # 생애 주기가 아닌 one of 필드는 범위 파일에 값을 적는 보통의 필드다.
        run, o = self.run_with_skeleton(vocab, "world small\n  door d1:\n  lamp l1: mode On\n")
        self.assertEqual((run["exit"], o["others"]), (1, []))
        no_exit = [d for d in self.errors(run) if d["code"] == "no-exit"][0]
        self.assertEqual(no_exit["params"]["states"], "Open, Shut")
        swapped = ("vocabulary Two  owner: human  grammar: 2\n\nentity Lamp\n  mode : one of On, Off, Dim\n\n"
                   "entity Door\n  state : one of Open, Shut\n")
        run, o = self.run_with_skeleton(swapped, "world small\n  door d1: state Open\n  lamp l1:\n")
        self.assertEqual((run["exit"], o["others"]), (1, []))
        no_exit = [d for d in self.errors(run) if d["code"] == "no-exit"][0]
        self.assertEqual(no_exit["params"]["states"], "On, Off, Dim")

    def test_uses_follows_the_first_line_of_the_vocabulary(self):
        """뼈대의 uses 는 어휘 첫 줄의 이름이다. 읽는 규칙은 검사기가 어휘를 찾는 규칙 하나뿐이다."""
        self.assertEqual(build.vocab_name("vocabulary Lockers  owner: human\n"), "Lockers")
        self.assertEqual(build.vocab_name("vocabulary\tLockers\r\nentity X\n"), "Lockers")
        self.assertEqual(build.vocab_name("  vocabulary Lockers"), "Lockers")
        for text in ("", "vocabulary", "vocabulary\nLockers", "-- 주석\nvocabulary Lockers", "\ufeffvocabulary Lockers",
                     "Vocabulary Lockers", "feature X uses Lockers"):
            self.assertIsNone(build.vocab_name(text), text)
        self.assertIn("uses Lockers  grammar: 2\n", build.skeleton_text(self.sk, "vocabulary Lockers\n"))   # 새 꼴의 표지는 이름 뒤(C-37 사)
        self.assertIn(f"uses {self.sk['fallback']}  grammar: 2\n", build.skeleton_text(self.sk, "-- 이름 없음\n"))
        # 검사기도 같은 이름으로 어휘를 찾는다: 이름을 읽지 못한 어휘는 뼈대의 기본 이름으로 찾다가 못 찾는다.
        run, o = self.run_with_skeleton("-- 주석이 첫 줄\nvocabulary Lockers  owner: human\n", "world small\n")
        self.assertEqual([(d["code"], d["location"]["role"]) for d in self.errors(run)], [("vocabulary-not-found", "feature")])

    def test_card_items_are_real_output_and_sit_in_the_right_table(self):
        """카드의 세 표는 그 입력을 뼈대와 함께 지금의 검사기로 돌린 결과와 같다(조건 4).
        "잡는 것"은 종료 2 이고, "잡지 못하는 것"은 종료 1 에 뼈대의 진단만 남는다."""
        for kind in build.VOCABULARY_KINDS:
            self.assertTrue(self.frame[kind], kind)
            for item in self.frame[kind]:
                where = (kind, item["id"])
                self.assertNotIn("edits", item, where)
                self.assertEqual(item["files"]["feature"], build.skeleton_text(self.sk, item["files"]["vocab"]), where)
                run, o = self.run_with_skeleton(item["files"]["vocab"], item["files"]["world"])
                self.assertEqual(o, item["outcome"], where)
                build.check_vocabulary_item(kind, item, item["files"], o, "시험")
                if kind == "catches":
                    self.assertEqual(o["exit"], 2, where)
                    self.assertTrue(o["lines"], where)
                elif kind == "misses":
                    self.assertEqual((o["exit"], o["others"], o["lines"]), (1, [], []), where)
                else:
                    self.assertEqual(o["exit"], 1, where)
                    self.assertTrue(o["others"] and o["lines"], where)
                for line in o["lines"]:
                    self.assertIn(line, run["stdout"].splitlines(), where)

    def test_the_limit_is_that_the_basis_cannot_be_checked(self):
        """알려진 한계의 오류는 다른 기능의 문장을 근거로 적으면 없어진다. 그래서 카드는 없앨 수 없다고 하지 않고 이 틀에서는
        확인할 수 없다고 한다(goethe-lang C-90). 이 틀의 기능(뼈대)의 문장을 적으면 그 문장이 없어 오류가 남는다."""
        item = next(c for c in self.frame["limits"] if c["id"] == "subtraction-since")
        body = "  is locker.slots - locker.used"
        self.assertEqual(item["files"]["vocab"].count(body + "\n"), 1)
        left = {}
        for basis in ("Store.I1", "Sketch.I1"):
            _, o = self.run_with_skeleton(item["files"]["vocab"].replace(body, f"{body} since {basis}"), item["files"]["world"])
            left[basis] = (o["exit"], len(o["others"]))
        self.assertEqual(left, {"Store.I1": (1, 0), "Sketch.I1": (1, 1)})
        self.assertIn("확인할 수 없습니다", item["why"])

    def test_card_says_no_verdict(self):
        """카드의 글에 "통과", "checked up to", "증거"가 판정으로 실리지 않는다(조건 3)."""
        for kind in build.VOCABULARY_KINDS:
            for item in self.frame[kind]:
                for line in item["outcome"]["lines"]:
                    for word in ("통과", "checked up to", "증거"):
                        self.assertNotIn(word, line, (kind, item["id"]))

    def test_five_parse_errors_point_at_their_line(self):
        """해석 오류의 시험 입력 다섯은 그 파일과 줄을 가리킨다(조건 2). 줄은 결과에서 읽지 않고 입력에서 센다."""
        by_id = {c["id"]: c for c in self.frame["catches"]}
        for cid in ("owner-robot", "effect-twice", "effect-target", "define-result", "world-unknown-field"):
            item = by_id[cid]
            mark = item["mark"]
            want = item["files"][mark["file"]].split("\n").index(mark["text"]) + 1
            first = item["outcome"]["others"][0]
            self.assertEqual((first["role"], first["line"]), (build.ROLE_IN_RESULT[mark["file"]], want), cid)

    def test_build_stops_when_the_card_is_wrong(self):
        """검사기가 바뀌어 카드의 항목이 제 표에 맞지 않게 되면 빌드가 멈춘다(조건 4)."""
        caught = self.frame["catches"][0]
        missed = self.frame["misses"][0]
        limit = self.frame["limits"][0]
        for kind, item in (("misses", caught), ("limits", caught), ("catches", missed), ("limits", missed),
                           ("catches", limit), ("misses", limit)):
            with self.assertRaises(build.BuildError, msg=(kind, item["id"])):
                build.check_vocabulary_item(kind, dict(item, mark=None), item["files"], item["outcome"], "시험")
        self.assertEqual([c["id"] for c in self.frame["catches"] if c.get("stops")], ["no-state-field"])
        with self.assertRaises(build.BuildError):       # 뼈대에서 멈춘 것을 어휘의 오류라고 적은 카드
            build.check_vocabulary_item("catches", dict(caught, stops=None), caught["files"], caught["outcome"], "시험")
        marked = [c for c in self.frame["catches"] if c.get("mark")][0]
        with self.assertRaises(build.BuildError):       # 그 반대
            build.check_vocabulary_item("catches", dict(marked, stops="skeleton"), marked["files"], marked["outcome"], "시험")
        wrong = dict(marked, mark=dict(marked["mark"], text=marked["files"][marked["mark"]["file"]].split("\n")[2]))
        with self.assertRaises(build.BuildError):
            build.check_vocabulary_item("catches", wrong, marked["files"], marked["outcome"], "시험")


class QuestionWatchTest(unittest.TestCase):
    """자체 검사의 "질문 뽑기의 감시: 변이마다 진전이 있으면 정한 시간보다 오래 돌아도 끊지 않는다"가 기대는 여유.

    그 항목은 진행 알림 사이의 가장 긴 간격 G 가 정한 시간보다 짧고, 질문 뽑기 전체 T 는 그보다 길어야 가를 수 있다.
    정한 시간은 같은 판에서 같은 입력으로 돌린 check 의 시간 C 에 배수(build.QUESTION_WATCH 의 idlePerCheck)를 곱한
    것이다. 판이 느려지면 G, T, C 가 함께 늘어나므로 여유는 두 비 G/C, T/C 와 배수로 정해진다. 그래서 정한 시간의
    양쪽에 FLOOR 배의 여유가 남는다는 것은 G/C × FLOOR ≤ 배수, 배수 × FLOOR ≤ T/C 와 같다.

    시험은 둘이다(PG-17). 셈하는 쪽은 시간을 재지 않고, 잰 비의 표(build.QUESTION_WATCH_MEASURED)와 배수만으로
    여유를 셈한다. 재는 쪽은 같은 입력을 격리 실행 층(runner.py)으로 네이티브에서 돌려 자기를 돌린 판의 두 비를 다시
    잰다. 변이 연산자나 견본이 바뀌어 비가 달라지면(P-06 에서 G/C 가 1.3~1.8 에서 5.5~5.7 로 옮겼다) 재는 쪽이 먼저
    실패한다.

    재는 쪽은 벽시계가 아니라 이 스레드의 CPU 시간(time.thread_time)으로 잰다. 다른 시험이 함께 돌아 CPU 를 기다리는
    동안은 CPU 시간에 들지 않는다. 벽시계로 재던 때는 scripts/check.sh --full 의 부하 아래에서 G 하나가 부풀어
    G/C 가 5.94~7.40 으로 문턱(배수 / FLOOR = 5.83)을 넘겼고 이 시험 하나만 실패했다(PR #118, #120, #121 의 다섯 번). C 는 짧은 측정이어서 질문 뽑기 앞에서 셋, 뒤에서
    둘을 재어 그 중앙값을 쓴다. G 와 T 는 한 번의 질문 뽑기에서 잰 그대로 쓴다.
    """
    FLOOR = 1.5           # 네이티브 판에 남길 여유
    BROWSER_FLOOR = 1.0   # 브라우저에는 가를 수 있는 것만 본다(2026-11-25 의 표에서 모두에 1.5배를 남기는 배수가 없어 정했다. build.py 의 주석)
    CHECKS_BEFORE, CHECKS_AFTER = 3, 2

    def room(self, longest_per_check, total_per_check, per_check=None):
        """정한 시간의 (아래쪽 여유, 위쪽 여유). 아래쪽은 정한 시간 / G, 위쪽은 T / 정한 시간이다."""
        k = build.QUESTION_WATCH["idlePerCheck"] if per_check is None else per_check
        return k / longest_per_check, total_per_check / k

    def test_idle_limit_is_proportional_to_check(self):
        """정한 시간은 check 의 시간에 배수를 곱해 반올림한 것이다(static/selftest.js 와 같은 셈)."""
        k = build.QUESTION_WATCH["idlePerCheck"]
        for check_ms in (1000, 1455.5, 2201, 4402):
            self.assertEqual(build.question_watch_idle_ms(check_ms), round(k * check_ms), check_ms)
        with open(os.path.join(build.ENGINE_DIR, "frames.json"), encoding="utf-8") as fh:
            frames = json.load(fh)["frames"]
        self.assertEqual(build.question_watch(frames), build.QUESTION_WATCH)   # selftest.json 에 실리는 것. 표는 싣지 않는다

    def test_recorded_ratios_leave_room_on_both_sides(self):
        """잰 비의 표에서, 배수가 네이티브 판마다 양쪽에 FLOOR 배, 브라우저에 BROWSER_FLOOR 배 넘는 여유를 남긴다.
        시간을 재지 않는다. 배수를 바꾸면 이 시험이 먼저 본다."""
        rows = build.QUESTION_WATCH_MEASURED
        self.assertTrue(any(p.startswith("native ") for p in rows) and any(p.startswith("browser ") for p in rows))
        for platform, r in rows.items():
            (g_lo, g_hi), (t_lo, t_hi) = r["longestPerCheck"], r["totalPerCheck"]
            self.assertLessEqual(g_lo, g_hi, platform)
            self.assertLessEqual(t_lo, t_hi, platform)
            floor = self.FLOOR if platform.startswith("native ") else self.BROWSER_FLOOR
            below, above = self.room(g_hi, t_lo)
            said = (f"{platform}: 배수 {build.QUESTION_WATCH['idlePerCheck']}, 가장 긴 간격 / check 가 {g_hi} 까지, "
                    f"질문 뽑기 / check 가 {t_lo} 부터. 아래쪽 여유 {below:.2f}배, 위쪽 여유 {above:.2f}배 (문턱 {floor}배)")
            self.assertGreaterEqual(below, floor, said)
            self.assertGreaterEqual(above, floor, said)

    def test_room_check_rejects_a_misplaced_limit(self):
        """위 셈이 헛돌지 않는다: 표의 양 끝을 내는 판(지금은 둘 다 3.14)에서 배수를 어긋나게 두면 여유가 문턱 아래다."""
        rows = build.QUESTION_WATCH_MEASURED
        native = [r for p, r in rows.items() if p.startswith("native ")]
        g_hi = max(r["longestPerCheck"][1] for r in native)
        t_lo = min(r["totalPerCheck"][0] for r in native)
        self.assertEqual((g_hi, t_lo), (rows["native 3.14"]["longestPerCheck"][1], rows["native 3.14"]["totalPerCheck"][0]))
        self.assertLess(self.room(g_hi, t_lo, per_check=self.FLOOR * g_hi * 0.99)[0], self.FLOOR)
        self.assertLess(self.room(g_hi, t_lo, per_check=t_lo / self.FLOOR * 1.01)[1], self.FLOOR)

    def test_idle_limit_leaves_room_on_both_sides(self):
        """자기를 돌린 네이티브 판에서 두 비를 CPU 시간으로 다시 재어, 양쪽에 FLOOR 배의 여유가 남는지 본다."""
        import statistics
        import time
        clock = time.thread_time
        w = build.QUESTION_WATCH
        with open(os.path.join(build.ENGINE_DIR, "frames.json"), encoding="utf-8") as fh:
            frames = json.load(fh)
        frame = next(f for f in frames["frames"] if f["id"] == w["frame"])
        sample = next(s for s in frame["samples"] if s["id"] == w["sample"])
        names = sample["names"]
        files = build.apply_edits(sample["files"], names, w["edits"], "질문 뽑기의 감시")
        stamps = []
        checks = []
        check_argv = json.dumps(build.argv_for("check", names, frames["maxStates"]))
        root = tempfile.mkdtemp()
        try:
            d = runner.open_job(json.dumps(files, ensure_ascii=False), root)

            def check_once():
                t = clock()
                c = json.loads(runner.run(d, check_argv))
                checks.append((clock() - t) * 1000)
                # 상태 상한 안에서 끝난다.
                self.assertEqual(c["exit"], 0, c["stdout"][-300:])

            for _ in range(self.CHECKS_BEFORE):
                check_once()
            t0 = clock()
            q = json.loads(runner.run(d, json.dumps(build.argv_for("questions", names, frames["maxStates"])),
                                      lambda _: stamps.append(clock())))
            t1 = clock()
            for _ in range(self.CHECKS_AFTER):
                check_once()
            runner.close_job(d)
        finally:
            shutil.rmtree(root, ignore_errors=True)
        # 상태 상한 안에서 끝난다(변이 하나가 상한을 넘으면 질문 뽑기 전체가 오류로 끝난다).
        self.assertEqual(q["exit"], 0, q["stdout"][-300:])
        self.assertEqual(len(stamps), q["result"]["mutants"])
        marks = [t0] + stamps + [t1]
        gaps = [(b - a) * 1000 for a, b in zip(marks, marks[1:])]
        g, total, check = max(gaps), (t1 - t0) * 1000, statistics.median(checks)
        idle = build.question_watch_idle_ms(check)
        below, above = self.room(g / check, total / check)
        said = (f"Python {sys.version.split()[0]} 의 CPU 시간: 정한 시간 {idle}ms, "
                f"가장 긴 간격 {g:.0f}ms (변이 {gaps.index(g) + 1}), 질문 뽑기 {total:.0f}ms, check {check:.0f}ms "
                f"(잰 check {', '.join(f'{x:.0f}' for x in checks)}ms 의 중앙값). "
                f"가장 긴 간격 / check {g / check:.2f}, 질문 뽑기 / check {total / check:.2f}, "
                f"아래쪽 여유 {below:.2f}배, 위쪽 여유 {above:.2f}배 (문턱 {self.FLOOR}배)")
        self.assertGreaterEqual(idle, self.FLOOR * g, said)
        self.assertLessEqual(idle * self.FLOOR, total, said)


GUIDE_HUMAN = os.path.join(build.REPO, "goethe-lang", "docs", "guide-human.md")
VOID = {"meta", "link", "br", "img", "input", "hr", "wbr", "source", "col"}


class _Page(html.parser.HTMLParser):
    """지면을 읽어 태그의 짝과 글을 모은다. texts[id] 는 그 id 를 가진 요소의 textContent 다."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.order, self.attrs = [], [], [], []
        self.texts, self._open = {}, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.order.append((tag, a))
        self.attrs.append(a)
        if tag in VOID:
            return
        self.stack.append(tag)
        self._open.append(a.get("id"))
        if a.get("id"):
            self.texts.setdefault(a["id"], "")

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"</{tag}> 가 {self.stack[-1:] or '없음'} 을 닫습니다")
            return
        self.stack.pop()
        self._open.pop()

    def handle_data(self, data):
        for i in self._open:
            if i:
                self.texts[i] += data


def page(data):
    p = _Page()
    p.feed(data.decode("utf-8") if isinstance(data, bytes) else data)
    p.close()
    return p


def text_of(fragment):
    """HTML 조각의 textContent."""
    p = page(f'<div id="x">{fragment}</div>')
    return p.texts["x"]


def chapter_entry(imp, number=5):
    """조판 지시서에서 그 장의 항목(PG-06a 부터 chapters 는 원고의 장 열둘을 차례로 적는다)."""
    return next(c for c in imp["chapters"] if c["chapter"] == number)


def one_chapter(body):
    """5장 머리 한 줄 뒤에 body 를 둔 원고. body 의 첫 줄이 원고의 3행이다."""
    return "## 5. 제목\n\n" + body + "\n"


class MarkdownTest(unittest.TestCase):
    """변환기는 5장에 필요한 구문만 읽고 모르는 구문에서 실패한다(3단계 산출물, 설계 8.2절)."""

    @classmethod
    def setUpClass(cls):
        cls.text = build.read_text(GUIDE_HUMAN)
        cls.title, cls.first, cls.lines = markdown.chapter(cls.text, 5)
        cls.blocks = markdown.parse(cls.lines, cls.first)

    def test_chapter_five_is_lines_74_to_123(self):
        self.assertEqual(self.title, "생애 주기 표 읽기")
        self.assertEqual((self.first, self.first + len(self.lines) - 1), (74, 123))
        self.assertEqual(self.text.split("\n")[self.first - 1], "## 5. 생애 주기 표 읽기")

    def test_chapter_five_reads_as_these_blocks(self):
        self.assertEqual([b["kind"] for b in self.blocks],
                         ["chapter", "paragraph", "fence", "paragraph", "paragraph", "table", "paragraph",
                          "paragraph", "fence", "paragraph", "paragraph", "fence", "fence", "paragraph"])
        self.assertEqual([b["line"] for b in self.blocks], [74, 76, 78, 82, 84, 86, 93, 95, 97, 104, 106, 108, 114, 123])
        table = self.blocks[5]
        self.assertEqual((len(table["head"]), len(table["rows"])), (3, 4))

    def test_words_are_not_changed(self):
        """낱말, 쉼표, 따옴표를 바꾸지 않는다(설계 3.2절 조판 원칙 1). 바뀌는 것은 HTML 의 꼴뿐이다."""
        src = self.text.split("\n")
        for b in self.blocks:
            if b["kind"] == "paragraph":
                self.assertEqual(text_of(markdown.render(b)), b["text"].replace("`", ""), b["line"])
            if b["kind"] == "fence":
                self.assertEqual(text_of(markdown.render(b)), "\n".join(src[b["line"]:b["end"] - 1]) + "\n")
            if b["kind"] == "table":
                rows = [src[b["line"] - 1]] + src[b["line"] + 1:b["end"]]
                cells = [c.strip().replace("`", "") for r in rows for c in r[1:-1].split("|")]
                got = page(markdown.render(b))
                self.assertEqual(sum(1 for t, _ in got.order if t in ("th", "td")), len(cells))
                self.assertEqual(text_of(markdown.render(b)), "".join(cells))

    def test_inline_code_is_escaped_and_marked(self):
        self.assertEqual(markdown.inline("가 `a<b & c` 나", 1),
                         '가 <code lang="en" translate="no">a&lt;b &amp; c</code> 나')
        self.assertEqual(markdown.inline("`가나`", 1), '<code translate="no">가나</code>')
        b = markdown.parse(["## 5. 제목", "", "```", "a < b & `c`", "```"], 1)[1]
        self.assertIn("a &lt; b &amp; `c`\n", markdown.render(b))

    def test_unknown_syntax_fails_with_its_line(self):
        cases = [
            ("- 목록", 3, "목록"), ("* 목록", 3, "목록"), ("1. 번호", 3, "번호 목록"), ("> 인용", 3, "인용"),
            ("### 소제목", 3, "제목"), ("# 큰 제목", 3, "제목"), ("---", 3, "가로줄"), ("    들여쓴 글", 3, "들여쓴 코드"),
            ("가 **굵게** 나", 3, "강조(*)"), ("가 _기울임_ 나", 3, "강조(_)"), ("가 ~~취소~~ 나", 3, "취소선"),
            ("[링크](x)", 3, "링크"), ("![그림](x)", 3, "그림"), ("<b>굵게</b>", 3, "HTML"), ("가 \\* 나", 3, "역슬래시"),
            ("가 &amp; 나", 3, "문자 참조"), ("가 ``두 백틱`` 나", 3, "백틱 둘"), ("가 `짝없음 나", 3, "짝이 없는 백틱"),
            ("끝에 공백 ", 3, "줄 끝의 공백"), ("첫 줄\n둘째 줄", 4, "여러 줄 문단"),
            ("```goethe\nx\n```", 3, "언어 표시"), ("```\nx", 3, "닫지 않은 코드 블록"),
            ("| a | b |\n| :-- | --- |\n| 1 | 2 |", 4, "구분 줄"), ("| a | b |\n| --- | --- |\n| 1 |", 5, "칸이 1개"),
            ("| a | b |\n| --- | --- |\n| 1 | 2 |\n바로 붙은 글", 6, "빈 줄"), ("  두 칸 들인 글", 3, "줄 머리의 공백"),
        ]
        for body, line, what in cases:
            with self.subTest(body=body):
                _t, first, lines = markdown.chapter(one_chapter(body), 5)
                with self.assertRaises(markdown.MarkdownError) as cm:
                    markdown.parse(lines, first)
                self.assertEqual(cm.exception.line, line)
                self.assertIn(what, cm.exception.what)

    def test_brackets_that_cannot_be_a_link_are_literal(self):
        """링크가 될 수 없는 대괄호 한 쌍은 글자 그대로다(PG-07e. 연습 8 의 본문과 힌트 8-2 가 검사기의 단추 이름을 옮긴다).
        CommonMark 와 GitHub 도 링크의 정의가 없으면 글자 그대로 찍는다. 링크와 그림, 정의, 할 일 목록, 각주의 꼴은 여전히 멈춘다.
        책의 원고(book)와 brackets 를 준 inline(연습의 글)에서만 읽고, 다른 문서(언어 안내서 따위)는 전처럼 멈춘다."""
        lit = lambda t, strong=False: markdown.inline(t, 1, strong, brackets=True)  # noqa: E731
        self.assertEqual(lit("답이 [변이]였다면"), "답이 [변이]였다면")
        self.assertEqual(lit("[현재 진술]   [변이]   [둘 다 아님] **굵게**", True), "[현재 진술]   [변이]   [둘 다 아님] <strong>굵게</strong>")
        self.assertEqual(lit("[1/4] 닫힘"), "[1/4] 닫힘")
        for bad in ("[링크](x)", "[a][b]", "[a]: x", "[]", "[ ]", "[x]", "[X] 할 일", "가 ] 나", "가 [ 나", "[`코드`]", "[[a]]", "![a]",
                    "[^주석]", "[^현재 **진술**]"):
            with self.subTest(bad=bad), self.assertRaises(markdown.MarkdownError):
                lit(bad, True)
        with self.assertRaises(markdown.MarkdownError):   # 바깥의 다른 모르는 글자는 그대로 멈춘다
            lit("[변이] <b>")
        # 대괄호 안의 글도 밖의 글과 같이 본다(GitHub 은 안의 강조, 취소선, 문자 참조, HTML, 이스케이프를 구문으로 읽는다)
        for bad in ("[_강조_]", "[~~취소~~]", "[&copy;]", "[<b>x</b>]", "[a\\_b]", "[*a*]"):
            with self.subTest(bad=bad), self.assertRaises(markdown.MarkdownError):
                lit(bad)
        self.assertEqual(lit("[**굵게**] 나", True), "[<strong>굵게</strong>] 나")
        # brackets 를 주지 않으면 전처럼 멈춘다(언어 안내서, AI용 작성법, 치트북의 문서 한 벌)
        with self.assertRaises(markdown.MarkdownError):
            markdown.inline("답이 [변이]였다면", 1)
        with self.assertRaises(markdown.MarkdownError):
            markdown.document("# 제목\n\n답이 [변이]였다면\n", extended=True)
        b = markdown.book("# 책\n\n## 1. 하나\n\n- 답이 [변이]였다면\n\n  딸린 [글]\n")["chapters"][0]["blocks"][1]
        self.assertIn("답이 [변이]였다면", markdown.render(b))
        self.assertIn("딸린 [글]", markdown.render(b))

    def test_known_syntax_in_a_small_chapter(self):
        _t, first, lines = markdown.chapter(one_chapter("문단 `코드`.\n\n| 가 | 나 |\n| --- | --- |\n| `x` | y |"), 5)
        self.assertEqual([b["kind"] for b in markdown.parse(lines, first)], ["chapter", "paragraph", "table"])

    def test_chapter_must_be_found_once(self):
        with self.assertRaises(markdown.MarkdownError):
            markdown.chapter("## 4. 앞\n\n글\n", 5)
        with self.assertRaises(markdown.MarkdownError):
            markdown.chapter("## 5. 하나\n\n## 5. 둘\n", 5)
        title, first, lines = markdown.chapter("# 책\n\n## 5. 다섯\n\n글\n\n\n## 연습 1의 답\n\n답\n", 5)
        self.assertEqual((title, first, lines), ("다섯", 3, ["## 5. 다섯", "", "글"]))


class ChapterTest(unittest.TestCase):
    """5장을 site/ch05.html 로 찍는다(3단계, PG-05a). 조판 지시서가 도판 5-1 을 붙인다."""

    @classmethod
    def setUpClass(cls):
        cls.out = build.build_chapters()
        cls.html = cls.out["ch05.html"].decode("utf-8")
        cls.page = page(cls.html)
        cls.imposition = build.read_json(build.IMPOSITION)

    def imposition_with(self, **figure):
        imp = json.loads(json.dumps(self.imposition))
        chapter_entry(imp)["figures"][0].update(figure)
        return imp

    def test_builds_the_book_and_matches_the_committed_site(self):
        """PG-06a 부터 장 열둘과 차례, 답, 부록 둘, 판권을 함께 찍는다(쪽의 차례는 BookTest 가 본다)."""
        self.assertIn("ch05.html", self.out)
        for name, data in self.out.items():
            self.assertEqual(build.read_bytes(os.path.join(build.SITE, name)), data, name)
        self.assertEqual(build.build_chapters(), self.out)   # 두 번 찍어 같은 바이트

    def test_page_is_well_formed(self):
        self.assertEqual(self.page.errors, [])
        self.assertEqual(self.page.stack, [])
        self.assertTrue(self.html.startswith("<!doctype html>\n<html lang=\"ko\">"))

    def test_running_head_names_the_book_and_the_chapter(self):
        """면주는 sticky 한 줄이다: 책 이름 · 장 제목 / 차례 · 작업실 · 판 (설계 3.2절)."""
        self.assertIn('<header class="runhead">', self.html)
        self.assertIn('<span class="book">Goethe 읽는 법 · </span><a class="ch" href="#ch05">5장 생애 주기 표 읽기</a>', self.html)
        self.assertIn('<a href="#colophon">판</a>', self.html)
        self.assertIn("colophon", self.page.texts)

    def test_every_paragraph_of_the_manuscript_is_on_the_page(self):
        text = self.page.texts["ch05"]
        for b in markdown.parse(*reversed(markdown.chapter(build.read_text(GUIDE_HUMAN), 5)[1:])):
            if b["kind"] == "paragraph":
                self.assertIn(b["text"].replace("`", ""), text, b["line"])

    def test_figure_follows_its_anchor_and_shows_the_source_lines(self):
        fig = self.page.texts["fig-5-1"]
        anchor = chapter_entry(self.imposition)["figures"][0]["after"]["paragraph_starts_with"]
        self.assertLess(self.html.index(anchor), self.html.index('id="fig-5-1"'))
        src = build.read_text(os.path.join(build.PROTOTYPE, "place_order.goethe")).split("\n")
        self.assertTrue(src[17].startswith("lifecycle Order.state"))
        self.assertEqual(src[31].strip(), "requires checked, tested")
        want = "\n".join(src[17:32]) + "\n"
        self.assertEqual(self.page.texts["fig-5-1-src"], want)   # 원문 보기(PG-05b 부터 조판된 표 아래의 <details>)
        self.assertIn("도판 5-1 · place_order.goethe 18–32행", fig)
        lines = [a["data-line"] for t, a in self.page.order if t == "span" and "data-line" in a]
        self.assertEqual(lines, [str(n) for n in range(18, 33)])

    def test_fence_anchor_puts_the_figure_after_the_code_block(self):
        """설계 8.2절의 예(fence_starts_with)도 읽는다."""
        imp = self.imposition_with(after={"fence_starts_with": "| 6  | AwaitingPayment"})
        h = build.build_chapters(imposition=imp)["ch05.html"].decode("utf-8")
        self.assertLess(h.index("StockReleased(line: line) |\n</code></pre>"), h.index('id="fig-5-1"'))
        self.assertLess(h.index('id="fig-5-1"'), h.index("결제 대기 중에"))

    def test_anchor_must_match_exactly_one_block(self):
        for after in ({"paragraph_starts_with": "원고에 없는 문장"}, {"paragraph_starts_with": "표"},
                      {"fence_starts_with": "| 7 "}, {"paragraph_starts_with": "| 6  | AwaitingPayment"}):
            with self.subTest(after=after), self.assertRaises(build.BuildError):
                build.build_chapters(imposition=self.imposition_with(after=after))

    def test_build_stops_when_the_manuscript_changes_under_the_anchor(self):
        text = build.read_text(GUIDE_HUMAN).replace("표는 행 번호 순으로 읽지 말고", "표는 행 번호의 차례로 읽지 말고")
        with self.assertRaises(build.BuildError) as cm:
            build.build_chapters(guide_text=text)
        self.assertIn("조판 지시서", str(cm.exception))

    def test_build_stops_on_unknown_syntax_in_the_chapter(self):
        text = build.read_text(GUIDE_HUMAN).replace("모든 상태와 모든 사건의 조합이", "> 모든 상태와 모든 사건의 조합이")
        with self.assertRaises(build.BuildError) as cm:
            build.build_chapters(guide_text=text)
        self.assertIn("guide-human.md:84: 모르는 구문입니다 (인용)", str(cm.exception))

    def test_build_stops_on_unknown_keys_and_bad_figures(self):
        bad = [
            self.imposition_with(place="before"),
            self.imposition_with(after={"paragraph_starts_with": "표는 행", "line": 91}),
            self.imposition_with(show={"dir": "goethe-lang/prototype", "file": "place_order.goethe", "part": "lifecycle", "rows": 3}),
            self.imposition_with(show={"dir": "goethe-lang/prototype", "file": "place_order.goethe", "part": "policies"}),
            self.imposition_with(show={"dir": "goethe-lang/prototype", "file": "no_such.goethe", "part": "lifecycle"}),
            self.imposition_with(id="6-1"),
        ]
        imp = json.loads(json.dumps(self.imposition))
        chapter_entry(imp)["file"] = "five.html"
        bad.append(imp)
        imp = json.loads(json.dumps(self.imposition))
        imp["manuscript"] = "goethe-lang/docs/guide-ai.md"
        bad.append(imp)
        for imp in bad:
            with self.subTest(imp=json.dumps(imp, ensure_ascii=False)[-160:]), self.assertRaises(build.BuildError):
                build.build_chapters(imposition=imp)

    def test_page_asks_only_its_own_origin(self):
        """글꼴과 양식을 같은 출처에서만 받는다(3단계 조건 6. 본문 글꼴의 조각은 PG-05d, Galmuri11 은 PG-20, IBM Plex Sans KR 의
        굵기 셋은 결정 270)."""
        refs = [v for a in self.page.attrs for k, v in a.items() if k in ("href", "src")]
        ids = {a["id"] for a in self.page.attrs if "id" in a}
        inner = {r for r in refs if r.startswith("#fig-")}   # 도판 안의 고리(판정 줄, 행 아래의 라벨 → 교정지의 줄)
        self.assertTrue(inner and all(r[1:] in ids for r in inner), inner)
        self.assertEqual(sorted(set(refs) - inner),
                         ["#ch05", "#colophon", "./", "brief.html", "ch06.html", "fonts/GoetheMono-Regular.woff2", "reading.html#legend",
                          "static/book.css", "static/book.js", "static/icon.svg", "workshop.html"])
        css = build.read_text(os.path.join(build.STATIC, "book.css"))
        self.assertNotIn("@import", css)
        record, pixel = build.read_json(build.SANS_RECORD), build.read_json(build.PIXEL_RECORD)
        self.assertEqual(re.findall(r'url\("([^"]+)"\)', css),
                         ["../fonts/GoetheMono-Regular.woff2", "../fonts/GoetheMono-Bold.woff2"]
                         + ["../fonts/" + s["file"] for f in record["faces"] for s in f["slices"]] + ["../fonts/" + pixel["file"]])
        shipped = {name for name, _ in build.font_files()}
        for url in re.findall(r'url\("([^"]+)"\)', css):
            self.assertIn(url[len("../fonts/"):], shipped)
        self.assertNotIn("local(", css)   # 기기에 깔린 같은 이름의 글꼴을 쓰지 않는다(판마다 같은 글자)

    def test_book_css_is_copied_to_the_site(self):
        self.assertIn("book.css", build.ASSETS)
        self.assertEqual(build.read_bytes(os.path.join(build.SITE, "static", "book.css")),
                         build.read_bytes(os.path.join(build.STATIC, "book.css")))


# 이 책을 읽는 법(앞붙이)은 차례 다음, 의뢰서는 5장 앞의 쪽이다(PG-06e)
# 서장(한 바퀴)은 읽는 법 다음, 1장 앞이다(PG-07f)
BOOK_PAGES = (["index.html", "reading.html", "round.html"] + [f"ch{n:02d}.html" for n in range(1, 5)] + ["brief.html"]
              + [f"ch{n:02d}.html" for n in range(5, 13)] + ["answers.html", "appendix-a.html", "appendix-b.html", "colophon.html"])


def manuscript_fences(text):
    """원고의 코드 블록을 변환기 없이 줄의 꼴로만 센다. [(여는 줄 번호, 첫 줄의 글)] (변환기와 따로 선 잣대)."""
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        if lines[i].startswith("```"):
            j = i + 1
            while lines[j] != "```":
                j += 1
            out.append((i + 1, lines[i + 1]))
            i = j + 1
        else:
            i += 1
    return out


def demo_blocks():
    """demo_output.txt 를 단계마다 [(제목, 명령, 출력, 종료 코드)] 로 나눈다(빌드와 따로 선 잣대). 출력은 머리의 괘선 뒤부터
    '(종료 코드 N)' 줄 앞까지다."""
    lines = build.read_text(os.path.join(build.PROTOTYPE, "demo_output.txt")).split("\n")
    rule = "═" * 68
    out, i = [], 0
    while i < len(lines):
        if lines[i] == rule and i + 3 < len(lines) and lines[i + 3] == rule:
            title, cmd, j = lines[i + 1], lines[i + 2], i + 4
            while not re.fullmatch(r"\(종료 코드 \d+\)", lines[j]):
                j += 1
            out.append((title, cmd[2:], "\n".join(lines[i + 4:j]) + "\n", int(lines[j][7:-1])))
            i = j + 1
        else:
            i += 1
    return out


class BookMarkdownTest(unittest.TestCase):
    """책의 원고 전체를 읽는 변환기(markdown.book, PG-06a). 넓힌 구문(PG-14) 위에 장, 앞붙이, 뒷붙이와 바로 이어 들인 목록을 더한다."""

    @classmethod
    def setUpClass(cls):
        cls.text = build.read_text(GUIDE_HUMAN)
        cls.book = markdown.book(cls.text)

    def test_the_manuscript_reads_as_title_front_twelve_chapters_and_answers(self):
        b = self.book
        self.assertEqual(b["title"]["title"], "Goethe 읽는 법: 사람을 위한 안내서")
        self.assertEqual([x["kind"] for x in b["front"]], ["paragraph", "paragraph"])
        self.assertEqual([c["number"] for c in b["chapters"]], list(range(1, 13)))
        heads = [i + 1 for i, ln in enumerate(self.text.split("\n")) if ln.startswith("## ")]
        self.assertEqual([c["first"] for c in b["chapters"]] + [x["first"] for x in b["back"]], heads)
        self.assertEqual([(x["title"], x["first"]) for x in b["back"]], [("연습 1의 답", heads[-1])])
        self.assertEqual(sum(1 for c in b["chapters"] for x in c["blocks"] if x["kind"] == "fence"),
                         len(manuscript_fences(self.text)))

    def test_chapter_five_reads_as_the_strict_chapter_reader(self):
        """3단계의 장 읽기(parse)와 넓힌 읽기가 5장에서 같은 블록을 낸다(5장의 지면이 그대로인 까닭)."""
        title, first, lines = markdown.chapter(self.text, 5)
        strict = markdown.parse(lines, first)
        wide = self.book["chapters"][4]["blocks"]
        self.assertEqual([markdown.render(x) for x in wide], [markdown.render(x) for x in strict])

    def test_tight_sublist_in_chapter_eight(self):
        """8장의 번호 목록 2는 빈 줄 없이 들인 목록을 딸린다. CommonMark 에서 바깥 목록은 느슨하지 않다."""
        ol = next(x for x in self.book["chapters"][7]["blocks"] if x["kind"] == "list" and x["ordered"])
        self.assertFalse(ol["loose"])
        sub = ol["items"][1]["blocks"]
        self.assertEqual([(x["kind"], x["ordered"], len(x["items"])) for x in sub], [("list", False, 3)])
        h = markdown.render(ol)
        self.assertIn("<li><strong>보증의 변화</strong>: 줄마다", h)
        self.assertNotIn("<p>", h)

    def test_book_structure_errors_stop_with_their_line(self):
        cases = [
            ("## 1. 하나\n\n글\n", 1, "첫 줄"),
            ("# 책\n\n## 2. 둘\n\n글\n", 3, "1 이어야"),
            ("# 책\n\n## 1. 하나\n\n글\n\n## 답\n\n글\n\n## 2. 둘\n\n글\n", 11, "뒷붙이"),
            ("# 책\n\n## 1. 하나\n글\n", 4, "빈 줄"),
            ("# 책\n\n## 1. 하나 #\n\n글\n", 3, "'#'"),
            ("# 책\n\n## 1.하나\n\n글\n", 3, "장 머리는"),
            ("# 책\n\n글\n", 1, "장"),
            ("# 책\n\n## 1. 하나\n\n### 작은 머리\n", 5, "제목"),
            ("# 책\n\n## 1. 하나\n\n1. a\n   - b\n   글\n", 7, "한 줄"),
            ("# 책\n\n## 1. 하나\n\n1. a\n   - b\n\n   글\n", 8, "다시 들인"),
            ("# 책\n\n## 1. 하나\n\n글\t탭\n", 5, "탭"),
        ]
        for text, line, what in cases:
            with self.subTest(text=text), self.assertRaises(markdown.MarkdownError) as cm:
                markdown.book(text)
            self.assertEqual(cm.exception.line, line)
            self.assertIn(what, cm.exception.what)

    def test_small_book_reads(self):
        b = markdown.book("# 책\n\n앞 글.\n\n## 1. 하나\n\n1. a\n   - b\n   - c\n2. d\n\n## 답\n\n- e\n")
        self.assertEqual([x["kind"] for x in b["front"]], ["paragraph"])
        self.assertEqual([x["kind"] for x in b["chapters"][0]["blocks"]], ["chapter", "list"])
        self.assertEqual([x["kind"] for x in b["back"][0]["blocks"]], ["back", "list"])
        self.assertEqual(markdown.render(b["back"][0]["blocks"][0]), "<h1>답</h1>")


class BookTest(unittest.TestCase):
    """원고 전체를 책의 쪽으로 찍는다(4단계, PG-06a): 장 열둘, 답, 부록 가와 나, 차례, 판권."""

    @classmethod
    def setUpClass(cls):
        cls.out = build.build_chapters()
        cls.pages = {n: page(d) for n, d in cls.out.items()}
        cls.html = {n: d.decode("utf-8") for n, d in cls.out.items()}
        cls.text = build.read_text(GUIDE_HUMAN)
        cls.imposition = build.read_json(build.IMPOSITION)

    def test_pages_in_book_order_and_well_formed(self):
        self.assertEqual(list(self.out), BOOK_PAGES)
        for name, p in self.pages.items():
            with self.subTest(page=name):
                self.assertEqual(p.errors, [])
                self.assertEqual(p.stack, [])
                self.assertEqual(build.read_bytes(os.path.join(build.SITE, name)), self.out[name])

    def test_every_line_of_the_manuscript_is_on_the_pages_in_order(self):
        """원고의 머리, 문단, 목록 항목, 표의 칸, 코드 블록의 글이 모두 책의 쪽에 원고의 차례로 있다(변환기와 따로 선 잣대)."""
        ids = {"index.html": "contents", "answers.html": "answers"}
        flow = "".join(self.pages[n].texts[ids.get(n, n[:-5])] for n in BOOK_PAGES
                       if n == "index.html" or n.startswith("ch") or n == "answers.html")
        pos = 0
        for kind, no, s in guide_pieces(self.text):
            if kind == "marker":
                continue
            want = s if kind == "fence" else plain(s)
            at = flow.find(want, pos)
            self.assertGreaterEqual(at, 0, f"guide-human.md:{no}: {want[:60]!r}")
            pos = at + len(want) if kind != "cell" else at
        for b in markdown.book(self.text)["chapters"]:
            self.assertNotIn("goethe-output", self.html[f"ch{b['number']:02d}.html"].split("<main>")[1])

    def test_every_code_block_of_the_manuscript_is_in_the_imposition(self):
        """4단계 조건 1: 원고의 코드 블록(지금 17개. 설계 문서가 적은 9개는 그 전의 수이고, 11개였던 것에 PG-07e 가 연습 7~9 의
        본문과 함께 셋을, PG-21 이 5장의 reactions 표와 함수, 결정표의 토막 셋을 더했다)이 모두 조판 지시서에 있다."""
        fences = manuscript_fences(self.text)
        self.assertEqual(len(fences), 17)
        entries = [(c["chapter"], f) for c in self.imposition["chapters"] for f in c.get("fences", [])]
        entries += [(b["title"], f) for b in self.imposition["back"] for f in b.get("fences", [])]
        self.assertEqual(len(entries), len(fences))
        for _no, first in fences:
            self.assertEqual(sum(1 for _c, f in entries if first.startswith(f["fence_starts_with"].split("\n")[0])), 1, first)

    def test_build_stops_when_a_code_block_is_not_in_the_imposition(self):
        imp = json.loads(json.dumps(self.imposition))
        chapter_entry(imp, 10)["fences"].pop()
        with self.assertRaises(build.BuildError) as cm:
            build.build_chapters(imposition=imp)
        self.assertIn("315행", str(cm.exception))
        text = self.text.replace("## 9. 의심해야 할 곳\n", "## 9. 의심해야 할 곳\n\n```\nx\n```\n")
        with self.assertRaises(build.BuildError) as cm:
            build.build_chapters(guide_text=text)
        self.assertIn("조판 지시서에 없습니다(289행)", str(cm.exception))
        bad = []
        for change in ({"cites": "quote"}, {"cites": "excerpt"}, {"of": "goethe-lang/prototype/small.world"},
                       {"fence_starts_with": "없는 상자"}, {"fence_starts_with": "$ "},
                       {"cites": "excerpt", "of": "goethe-lang/prototype/no_such.goethe"}, {"place": 1}):
            imp = json.loads(json.dumps(self.imposition))
            chapter_entry(imp, 8)["fences"][0].update(change)
            bad.append(imp)
        imp = json.loads(json.dumps(self.imposition))
        imp["chapters"].pop(3)   # 4장을 빠뜨림
        bad.append(imp)
        imp = json.loads(json.dumps(self.imposition))
        imp["back"] = []
        bad.append(imp)
        imp = json.loads(json.dumps(self.imposition))
        imp["appendices"][0]["sources"].append("goethe-lang/prototype/order_service.py")
        bad.append(imp)
        imp = json.loads(json.dumps(self.imposition))
        imp["appendices"][1]["demo"] = "goethe-lang/prototype/other.sh"
        bad.append(imp)
        imp = json.loads(json.dumps(self.imposition))
        imp["colophon"]["file"] = "ch05.html"
        bad.append(imp)
        imp = json.loads(json.dumps(self.imposition))
        imp["contents"]["file"] = "toc.html"
        bad.append(imp)
        imp = json.loads(json.dumps(self.imposition))
        imp["chapters"][0]["chapter"] = True   # True == 1 이지만 장 번호가 아니다
        bad.append(imp)
        imp = json.loads(json.dumps(self.imposition))
        imp["appendices"][0]["sources"].append(3)
        bad.append(imp)
        for imp in bad:
            with self.subTest(imp=json.dumps(imp, ensure_ascii=False)[-200:]), self.assertRaises(build.BuildError):
                build.build_chapters(imposition=imp)

    def test_code_block_inside_a_list_item_stops_the_build(self):
        """목록 항목에 딸린 코드 블록은 조판 지시서가 찾지 못하므로(조건 1을 빠져나감) 빌드가 멈춘다."""
        text = self.text.replace("## 9. 의심해야 할 곳\n", "## 9. 의심해야 할 곳\n\n- 항목\n\n  ```\n  x\n  ```\n")
        with self.assertRaises(build.BuildError) as cm:
            build.build_chapters(guide_text=text)
        self.assertIn("목록 항목에 딸린 코드 블록(291행)", str(cm.exception))

    def test_demo_proofs_are_the_blocks_of_demo_output(self):
        """4단계 조건 2: 부록 나의 교정지 아홉의 textContent 가 demo_output.txt 의 그 단계의 토막과 같다."""
        blocks = demo_blocks()
        self.assertEqual(len(blocks), 9)
        p = self.pages["appendix-b.html"]
        for k, (title, cmd, out, code) in enumerate(blocks, 1):
            with self.subTest(step=k):
                self.assertEqual(p.texts[f"b-{k}-proof"], out)
                self.assertEqual(p.texts[f"b-{k}-h"], title)
                self.assertIn(f"교정지 · {cmd} · 종료 코드 {code}", p.texts[f"b-{k}"])

    def test_appendix_a_keeps_a_missing_final_newline(self):
        with tempfile.TemporaryDirectory(dir=build.PROTOTYPE) as d:
            path = os.path.join(d, "x.world")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("world x\n  stock A: on_hand 1")
            body, _src = build.appendix_sources([build.rel(path)], "시험")
            p = page(body)
            self.assertEqual(p.texts["a-x-world-src"], "world x\n  stock A: on_hand 1")

    def test_appendix_a_prints_the_examples_letter_for_letter(self):
        p = self.pages["appendix-a.html"]
        for src in self.imposition["appendices"][0]["sources"]:
            name = os.path.basename(src)
            aid = "a-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
            with self.subTest(src=src):
                self.assertEqual(p.texts[f"{aid}-src"], build.read_text(os.path.join(build.REPO, *src.split("/"))))
                self.assertIn(f'href="#{aid}"', self.html["appendix-a.html"])

    def test_contents_lists_the_book_and_the_other_pages(self):
        h = self.html["index.html"]
        hrefs = [a["href"] for t, a in self.pages["index.html"].order if t == "a" and "href" in a]
        book = [x for x in hrefs if x in BOOK_PAGES]
        self.assertEqual(book[:len(BOOK_PAGES) - 1], BOOK_PAGES[1:])
        for o in self.imposition["contents"]["others"]:
            self.assertIn(f'<a href="{o["href"]}">{o["title"]}</a>', h)
        self.assertIn("Goethe 진술을 읽고, 승인하고, 변경을 검토하는 분을 위한 문서입니다.", self.pages["index.html"].texts["contents"])
        self.assertNotIn("아직 책은 없습니다", h)
        # 지은 차례의 이름(작업실 0)과 이미 끝난 고르기를 지금의 일처럼 적지 않는다(PG-23, 결정 355)
        self.assertNotIn("작업실 0", h)
        self.assertIn("5장의 한 쪽을 손으로 짠 조판 견본입니다. 2026년 11월에 활자와 맞춤을 고를 때 썼습니다. 활자도 문법도 그때의 것이라 지금의 책과 다릅니다.", h)

    def test_contents_opens_with_where_to_start(self):
        """처음 온 사람이 무엇을 보는 곳인지와 어디로 갈지를 첫 화면에서 안다(PG-22): 한 문장과 문 셋이 책의 차례보다 앞에 있다. 다른
        쪽들은 읽고 써 보는 쪽과 사이트를 지으며 쓰는 쪽으로 나뉘고, 조판 지시서의 쪽이 하나씩 빠짐없이 든다."""
        h, ct = self.html["index.html"], self.imposition["contents"]
        start = re.search(r'<aside class="start" aria-labelledby="start-h">(.*?)</aside>', h, re.S)
        self.assertLess(start.start(), h.index('<nav class="toc book-toc"'))
        doors = re.findall(r'<li><a href="([^"]+)">([^<]+)</a><span>([^<]+)</span></li>', start.group(1))
        self.assertEqual(doors, [(o["href"], o["title"], o["about"]) for o in ct["start"]["items"]])
        self.assertIn(" Goethe로 쓴 글을 진술이라고 부릅니다.</p>", start.group(1))   # 문의 글이 쓰는 말의 뜻(PG-23, 결정 355)
        known = {o["href"]: o["title"] for o in ct["others"]}
        for href, title, _about in doors:   # 문의 이름은 아래 목록의 이름이거나 그 끝이다("코어 문법 치트북"의 "치트북")
            self.assertTrue(known[href].endswith(title), (href, title))
        rest = h[h.index(f'<h2>{ct["others_title"]}</h2>'):]
        got = [(g, re.findall(r'<li><a href="([^"]+)">', body)) for g, body in re.findall(r'<h3>([^<]+)</h3>\s*<ol class="others">(.*?)</ol>', rest, re.S)]
        self.assertEqual(got, [(g["title"], g["hrefs"]) for g in ct["others_groups"]])
        self.assertEqual(sorted(x for _g, hrefs in got for x in hrefs), sorted(known))
        imp = json.loads(json.dumps(self.imposition))
        imp["contents"]["others_groups"][0]["hrefs"].pop()   # 어느 묶음에도 들지 않은 쪽이 있으면 멈춘다
        with self.assertRaises(build.BuildError) as cm:
            build.build_chapters(imposition=imp)
        self.assertIn("others_groups", str(cm.exception))

    def test_exercises_have_heads_and_a_list_at_the_top_of_chapter_11(self):
        """연습마다 지시문의 첫 문단에 id 와 머리의 구실이 있고, 11장의 머리 뒤에 그 차례가 있다. 글은 책의 차례와 원고 그대로다(PG-22).
        그 전에는 책의 차례가 지시문이 아니라 그 아래의 도판을 가리켰다."""
        h = self.html["ch11.html"]
        nav = re.search(r'<nav class="toc ex-toc" id="toc" aria-label="이 쪽의 차례"><ol>(.*?)</ol></nav>', h).group(1)
        mine = re.findall(r'<li data-exercise="(\d+)"><a href="#(ex-11-\d+)">([^<]+)</a></li>', nav)
        book = re.findall(r'<li data-exercise="(\d+)"><a href="ch11\.html#(ex-11-\d+)">([^<]+)</a></li>', self.html["index.html"])
        self.assertEqual(len(mine), 9)
        self.assertEqual(mine, book)
        heads = re.findall(r'<p class="ex" id="(ex-11-\d+)"><strong role="heading" aria-level="2">([^<]+)</strong>', h)
        self.assertEqual([i for i, _t in heads], [i for _n, i, _t in mine])
        self.assertEqual([t.rstrip(".") for _i, t in heads], [t for _n, _i, t in mine])
        self.assertLess(h.index("<h1"), h.index('id="toc"'))
        self.assertLess(h.index('id="toc"'), h.index('id="ex-11-1"'))
        for n in range(1, 10):   # 지시문이 그 도판보다 앞이다
            self.assertLess(h.index(f'id="ex-11-{n}"'), h.index(f'id="fig-11-{n}"'))
        for name, page_html in self.html.items():
            if name != "ch11.html":
                self.assertNotIn("ex-toc", page_html, name)

    def test_pager_links_follow_the_book_order(self):
        for k, name in enumerate(BOOK_PAGES):
            rels = {a.get("rel"): a["href"] for t, a in self.pages[name].order if t == "a" and a.get("rel")}
            want = {}
            if k:
                want["prev"] = BOOK_PAGES[k - 1]
            if k + 1 < len(BOOK_PAGES):
                want["next"] = BOOK_PAGES[k + 1]
            self.assertEqual(rels, want, name)

    def test_every_page_loads_the_script_once_and_prints_no_controls(self):
        """쪽마다 book.js 를 하나 싣는다(면주의 읽기 설정. PG-06d). 단추와 입력은 그 스크립트가 붙이므로 찍힌 쪽에는 없다:
        스크립트가 꺼진 화면에 죽은 단추가 남지 않는다(설계 3.2절 "살아 있는 자리", 4단계 조건 6)."""
        for name, p in self.pages.items():
            with self.subTest(page=name):
                # 머리의 짧은 스크립트(읽기 설정의 값을 첫 그림 전에 담)와 book.js 하나
                self.assertEqual([a for t, a in p.order if t == "script"], [{}, {"type": "module", "src": "static/book.js"}])
                self.assertIn(build.READING_BOOT, self.html[name])
                self.assertEqual([t for t, _ in p.order if t in ("button", "input", "select", "textarea")], [])
                self.assertNotIn("details", [t for t, a in p.order if "reading" in a.get("class", "")])
                self.assertNotRegex(self.html[name], r"\son[a-z]+=")
                # 스크립트 없이 읽히는 쪽: 감춘 글이 없고, 면주에 차례와 판의 고리가 있다
                self.assertEqual([a for t, a in p.order if "hidden" in a], [])
                self.assertRegex(self.html[name], r'<div class="r"><a href="\./">차례</a> · <span class="ws"><a href="workshop\.html">작업실</a> · </span>'
                                                  r'<a href="#colophon">판</a></div>')

    def test_tables_have_captions_and_scoped_heads(self):
        """표는 실제 <table> 에 <caption> 과 <th scope> 를 단다(설계 3.8절. PG-06d). 원고의 표는 장마다 "표 <장>-<번호>" 다."""
        for name, p in self.pages.items():
            with self.subTest(page=name):
                h = self.html[name]
                self.assertEqual(h.count("<table"), len(re.findall(r"<table[^>]*>(?:<colgroup>.*?</colgroup>)?<caption", h, re.S)), name)
                self.assertEqual([a for t, a in p.order if t == "th" and "scope" not in a], [])
        want = {}
        for b in markdown.book(self.text)["chapters"]:
            n = sum(1 for x in b["blocks"] if x["kind"] == "table")
            if n:
                want[f"ch{b['number']:02d}.html"] = [f"표 {b['number']}-{k}" for k in range(1, n + 1)]
        self.assertTrue(want)
        for name, caps in want.items():
            self.assertEqual(re.findall(r'<table class="tb"><caption>(표 [^<]*)</caption>', self.html[name]), caps, name)

    def test_contents_is_doc_toc_and_colophon_is_doc_colophon(self):
        """차례는 doc-toc, 판권면은 doc-colophon 이다(설계 3.8절. PG-06d)."""
        toc = [a for t, a in self.pages["index.html"].order if a.get("role") == "doc-toc"]
        self.assertEqual(len(toc), 1)
        self.assertEqual(toc[0].get("aria-label"), "차례")
        self.assertIn('<nav class="toc book-toc" role="doc-toc" aria-label="차례"><ol><li><a href="reading.html">',
                      self.html["index.html"])
        cp = self.pages["colophon.html"]
        col = [(t, a) for t, a in cp.order if a.get("role") == "doc-colophon"]
        self.assertEqual(col, [("section", {"role": "doc-colophon", "aria-labelledby": "colophon-h"})])
        self.assertEqual(cp.texts["colophon-h"], "판권")
        for name in BOOK_PAGES:
            if name not in ("index.html", "colophon.html"):
                self.assertNotIn("doc-toc", self.html[name], name)
                self.assertNotIn("doc-colophon", self.html[name], name)

    def test_appendix_a_feature_files_sit_in_the_sheet(self):
        """부록 가의 기능 파일은 별지(.listing.feature > .ftype)이고 원문 보기의 블록도 별지 폭이다(설계 3.1절 (나), 3.7절.
        PG-06d). static/book.css 의 별지 양식이 이 구조를 가리킨다."""
        h = self.html["appendix-a.html"]
        feats = re.findall(r'<section class="listing feature" id="([^"]+)"', h)
        self.assertEqual(len(feats), 2)
        for fid in feats:
            sec = h[h.index(f'id="{fid}"'):]
            sec = sec[:sec.index("</section>")]
            self.assertRegex(sec, r'</p><div class="ftype" id="' + re.escape(fid) + '-t">')
            self.assertRegex(sec, r'<details class="srcview"><summary>[^<]*</summary><div class="scroll"><pre class="src"')

    def test_running_heads(self):
        """면주의 쪽 이름은 그 쪽의 글(article)로 가는 고리다: 긴 쪽의 아래에서 머리로 돌아간다(PG-22)."""
        for name, title in (("ch08.html", "8장 변경 검토하기: 의미 diff"), ("answers.html", "연습 1의 답"),
                            ("appendix-b.html", "부록 나 데모 9단계"), ("colophon.html", "판권")):
            with self.subTest(page=name):
                m = re.search(r'<a class="ch" href="#([^"]+)">([^<]*)</a>', self.html[name])
                self.assertEqual(m.group(2), title)
                self.assertIn(f' id="{m.group(1)}"', re.search(r"<article [^>]*>", self.html[name]).group(0))

    def test_colophon_prints_hashes_versions_and_font_notices(self):
        """판권: goethe.py 와 원고의 해시, versions.json 의 판 번호, 글꼴의 OFL 고지(설계 8.2절). 빌드 시각은 없다."""
        t = self.pages["colophon.html"].texts["colophon"]
        self.assertIn(build.sha256(build.read_bytes(os.path.join(build.PROTOTYPE, "goethe.py")))[:12], t)
        self.assertIn(build.sha256(self.text.encode("utf-8"))[:12], t)
        py = build.read_json(build.VERSIONS)["pyodide"]
        self.assertIn(f"{py['version']} (Python {py['python']})", t)
        self.assertIn("with Reserved Font Name D2Coding.", t)
        self.assertIn('href="fonts/OFL.txt"', self.html["colophon.html"])
        # 본문 글꼴(IBM Plex Sans KR. 결정 270)과 픽셀 글꼴(Galmuri11. 결정 258)의 고지
        sans, pixel = build.read_json(build.SANS_RECORD), build.read_json(build.PIXEL_RECORD)
        for rec in (sans, pixel):
            self.assertIn(rec["ofl"]["notice"].splitlines()[0], t)
            self.assertIn(f'href="fonts/{rec["ofl"]["file"]}"', self.html["colophon.html"])
        each = len(sans["faces"][0]["slices"])
        self.assertIn(f"IBM Plex Sans KR · IBM Corp. · @ibm/plex-sans-kr {sans['source']['version']}에서 굵기 300·400·500의 조각 "
                      f"{3 * each}개(굵기마다 {each}개), 모두 {sans['bytes']:,}바이트를 받은 그대로 · SIL Open Font License 1.1 · "
                      '예약 글꼴 이름 "Plex"', t)
        self.assertIn('Copyright © 2017 IBM Corp. with Reserved Font Name "Plex"', t)
        self.assertNotIn("\r", self.html["colophon.html"])   # CRLF 인 Plex 의 고지(OFL-Plex.txt)를 LF 로 찍는다
        self.assertNotIn("Pretendard", t)
        self.assertIn(f"Galmuri11 · galmuri {pixel['source']['version']}의 Galmuri11.woff2를 받은 그대로", t)
        self.assertNotIn("Noto Serif", t)
        self.assertNotIn('id="colophon">\n<p>원고', self.html["colophon.html"])   # 판권 쪽에는 끝의 판 줄이 없다
        self.assertIsNone(re.search(r"20\d\d-\d\d-\d\d", self.html["colophon.html"]))

    def test_book_glyphs_are_all_in_the_committed_fonts(self):
        pages = {n: d.decode("utf-8") for n, d in self.out.items()}
        counts = build.check_glyphs(pages, {}, {})
        self.assertGreater(counts["본문"], 500)


def css_tokens(css, block_start):
    """양식에서 block_start 로 시작하는 규칙 안의 색 토큰(--ink 따위)."""
    at = css.index(block_start)
    body = css[at:css.index("}", at)]
    return dict(re.findall(r"--([a-z-]+):\s*(#[0-9a-f]{6})", body))


def contrast(a, b):
    def lum(h):
        c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    x, y = sorted([lum(a), lum(b)], reverse=True)
    return (x + 0.05) / (y + 0.05)


READING_MD = os.path.join(build.PLAYGROUND, "manuscript", "reading.md")
BRIEF_MD = os.path.join(build.PLAYGROUND, "manuscript", "brief.md")
# 새 글 둘은 프로젝트 세션이 초안을 쓰고 소유자가 2026-11-28 에 문장을 승인한 확정본이다(10절 4단계 조건 7). 글을 바꾸면 이 값이
# 어긋나 시험이 실패한다. 바꾸려면 문장의 승인을 다시 받고 이 값을 고친다
APPROVED_SHA = {"reading.md": "01cc1142dbfe", "brief.md": "fda97b854ca7"}


class NewWritingTest(unittest.TestCase):
    """새 글과 도판 3-1 (4단계, PG-06e. 설계 6.5절): 이 책을 읽는 법(앞붙이), 의뢰서(5장 앞의 쪽), 3장의 기능 전문의 별지와
    절마다의 "읽으면서 물을 것", 교정지 머리의 범례 링크."""

    @classmethod
    def setUpClass(cls):
        cls.out = build.build_chapters()
        cls.pages = {n: page(d) for n, d in cls.out.items()}
        cls.html = {n: d.decode("utf-8") for n, d in cls.out.items()}
        cls.text = build.read_text(GUIDE_HUMAN)
        cls.imposition = build.read_json(build.IMPOSITION)

    def test_the_approved_text_is_unchanged(self):
        for path in (READING_MD, BRIEF_MD):
            name = os.path.basename(path)
            self.assertEqual(build.sha256(build.read_bytes(path))[:12], APPROVED_SHA[name], name)

    def test_new_writings_are_printed_word_for_word_in_order(self):
        """글의 줄(머리, 문단, 목록 항목)이 그 쪽의 글에 차례대로 있다(변환기와 따로 선 잣대. 인라인의 표지만 뺀다)."""
        for name, path, aid in (("reading.html", READING_MD, "reading"), ("brief.html", BRIEF_MD, "brief")):
            flow, pos = self.pages[name].texts[aid], 0
            pieces = guide_pieces(build.read_text(path))
            self.assertTrue(pieces)
            for kind, no, s in pieces:
                self.assertEqual(kind, "line")
                at = flow.find(plain(s), pos)
                self.assertGreaterEqual(at, 0, f"{name} {no}: {s[:40]!r}")
                pos = at + len(plain(s))
            self.assertIn(f'(파일의 sha256 <code lang="en" translate="no">{build.sha256(build.read_bytes(path))[:12]}</code>)',
                          self.html[name])

    def test_reading_is_front_matter_and_brief_comes_before_chapter_five(self):
        order = list(self.out)
        self.assertEqual(order[:2], ["index.html", "reading.html"])
        self.assertEqual(order[order.index("brief.html") - 1:order.index("brief.html") + 2], ["ch04.html", "brief.html", "ch05.html"])
        toc = re.search(r'<nav class="toc book-toc".*?</nav>', self.html["index.html"]).group(0)
        self.assertIn('<li><a href="reading.html">이 책을 읽는 법</a></li>', toc)
        self.assertIn('<li><a href="ch04.html">4장 단어의 정확한 뜻</a></li><li><a href="brief.html">의뢰서: 주문 접수</a></li>', toc)
        self.assertIn("<title>의뢰서: 주문 접수 · Goethe 읽는 법 · Goethe 가제본</title>", self.html["brief.html"])

    def test_brief_numbers_and_legend_have_ids(self):
        """의뢰서의 문장 번호는 항목의 id(brief-1~15)로 잡는다(5단계의 문답 도판과 연습이 가리킨다). 범례는 id legend 의 목록이다."""
        b = self.html["brief.html"]
        self.assertIn('<ol id="requests">', b)
        self.assertEqual(re.findall(r'<li id="(brief-\d+)">', b), [f"brief-{n}" for n in range(1, 16)])
        r = self.html["reading.html"]
        self.assertIn('<ul id="legend">', r)
        self.assertIn('<ul id="steps">', r)
        legend = self.pages["reading.html"].texts["legend"]
        for word in ("도판.", "판정 줄.", "교정지.", "방주의 라벨.", "점선 밑줄.", "점선 빈 행."):
            self.assertIn(word, legend)
        steps = self.pages["reading.html"].texts["steps"]
        for n, word in enumerate(("닫힘 검사", "유한 범위 탐색", "행별 시나리오", "예시"), 1):
            self.assertIn(f"[{n}/4] {word}.", steps)

    def test_the_check_steps_in_the_legend_are_the_checker_headings(self):
        """읽는 법이 풀이하는 네 단계의 머리가 검사기가 교정지에 찍는 머리와 같다(demo_output.txt 의 check)."""
        out = build.read_text(os.path.join(build.PROTOTYPE, "demo_output.txt"))
        steps = self.pages["reading.html"].texts["steps"]
        for head in re.findall(r"^(\[\d/4\] [^(\n]+?)(?: \(|$)", out, re.M):
            self.assertIn(head + ".", steps)
        self.assertIn("'checked up to small' 증거를 장부에 기록했습니다", out)

    def test_every_proof_head_links_to_the_legend(self):
        """교정지 머리마다 읽는 법의 범례로 가는 링크 하나(설계 3.4절 4)."""
        n = 0
        for name, h in self.html.items():
            heads = re.findall(r'<p class="ph">교정지 · .*?</p>', h)
            for ph in heads:
                self.assertEqual(ph.count('<a class="legend" href="reading.html#legend">범례</a>'), 1, (name, ph[:80]))
            n += len(heads)
        # 도판 5-1, 6-1, 6-2, 8-1 과 부록 나의 아홉 단계, 연습의 도판 여섯(4-1, 11-2~11-6. PG-07b), 감사 열 6-3(PG-07c), 문답 도판 7-1 의
        # 넷(문항마다 하나와, 첫 문항의 [현재 진술]과 [변이] 뒤에 다시 돌린 결과의 것. template 안. PG-07d), 서장 도판의 발췌 다섯
        # (0-3, 0-4, 0-5 와 0-7 의 둘. PG-07f), 원문 입력의 연습 셋(11-7~11-9. PG-07e. 그 아래의 문항 도판에는 교정지가 없다)과
        # 그 셋의 앞서 돈 check 의 교정지 셋(PG-18)
        self.assertEqual(n, 35)

    def test_sheet_3_1_is_the_whole_feature_with_the_questions_of_each_section(self):
        """도판 3-1: 3장의 "열어 놓고 따라 읽습니다" 문단 바로 뒤의 별지. 기능 전문의 조판(결과 없이)과 원문 보기이고, 절마다 원고의
        표의 "읽으면서 물을 것"을 그 절 표제 바로 아래에 싣는다(lifecycle 은 표의 머리줄 아래)."""
        h = self.html["ch03.html"]
        at = h.index("가 있습니다(5절 끝).</p>\n")
        fig = re.search(r'<figure class="plate sheet" id="fig-3-1".*?</figure>', h, re.S)
        self.assertEqual(fig.start(), h.index("\n", at) + 1)
        f = fig.group(0)
        self.assertIn('<figcaption>도판 3-1 · <code lang="en" translate="no">place_order.goethe</code> 1–77행</figcaption>', f)
        self.assertNotIn('class="verdict"', f)   # 검사기를 돌리지 않는다
        src = build.read_text(os.path.join(build.PROTOTYPE, "place_order.goethe"))
        self.assertEqual(self.pages["ch03.html"].texts["fig-3-1-src"], src)
        # 원고의 표(절 | 읽으면서 물을 것)의 행마다 하나, 진술의 절의 차례로
        rows = [b for b in markdown.book(self.text)["chapters"][2]["blocks"] if b["kind"] == "table"][0]["rows"]
        want = {markdown._text(r[1]): markdown._text(r[2]) for r in rows}
        got = re.findall(r'<p class="ask"><span class="lab">읽으면서 물을 것</span> (.*?)</p>', f)
        self.assertEqual([markdown._text(g) for g in got],
                         [want[s] for s in ("assumes", "observes", "lifecycle", "always", "within", "delegated",
                                            "outside", "examples")])
        for sec in ("assumes", "observes", "always", "within", "delegated", "outside", "examples"):
            self.assertRegex(f, rf'<p class="sh" id="fig-3-1-t-h-{sec}"[^>]*>.*?</p><p class="ask">')
        self.assertRegex(f, r'</thead><tbody class="ask"><tr><td></td><td colspan="5" lang="ko"><p class="ask">')
        # 조판은 부록 가의 그것과 같다(id 의 머리만 다르다)
        a = self.html["appendix-a.html"]
        ta = re.search(r'<div class="ftype" id="a-place-order-goethe-t">.*?</details></section>', a, re.S).group(0)
        tf = re.sub(r'<tbody class="ask">.*?</tbody>|<p class="ask">.*?</p>', "", f)
        self.assertIn(ta.split('<details class="srcview">')[0].replace("a-place-order-goethe-t", "fig-3-1-t"), tf)
        self.assertIn("도판 3-1의 진술 · <code", h)

    def test_build_stops_on_a_bad_new_writing_or_sheet(self):
        bad = []

        def imp_with(fn):
            imp = json.loads(json.dumps(self.imposition))
            fn(imp)
            bad.append(imp)
        imp_with(lambda imp: imp["front"][0].update(source="goethe-lang/docs/guide-human.md"))
        imp_with(lambda imp: imp["front"][0].update(source="goethe-playground/manuscript/none.md"))
        imp_with(lambda imp: imp["front"][0].update(lists=[{"id": "legend"}]))   # 목록은 둘이다
        imp_with(lambda imp: imp["front"][0].update(lists=[{"id": "Legend"}, {"id": "steps"}]))
        imp_with(lambda imp: imp["front"][0].update(place=1))
        imp_with(lambda imp: chapter_entry(imp)["before"][0].update(lists=[{"id": "requests", "items": "B"}]))
        imp_with(lambda imp: chapter_entry(imp)["before"][0].update(lists=[{"id": "legend", "items": "brief-"}]))   # 범례가 둘
        imp_with(lambda imp: chapter_entry(imp, 3)["sheets"][0].update(asks={"section": "절", "ask": "물을 것"}))
        imp_with(lambda imp: chapter_entry(imp, 3)["sheets"][0].update(id="4-1"))
        imp_with(lambda imp: chapter_entry(imp, 3)["sheets"][0].update(after={"paragraph_starts_with": "없는 문단"}))
        imp_with(lambda imp: chapter_entry(imp, 3)["sheets"][0]["show"].update(file="commerce.goethe"))
        imp_with(lambda imp: chapter_entry(imp, 3)["sheets"][0].update(run=["check place_order.goethe"]))
        for imp in bad:
            with self.subTest(imp=json.dumps(imp, ensure_ascii=False)[-200:]), self.assertRaises(build.BuildError):
                build.build_chapters(imposition=imp)
        # 원고의 표에 진술에 없는 절이 있으면 멈춘다(빠뜨린 절이 조용히 사라지지 않는다)
        text = self.text.replace("| 8 | `examples` |", "| 9 | `ledger` | 장부는? |\n| 8 | `examples` |")
        self.assertNotEqual(text, self.text)
        with self.assertRaises(build.BuildError) as cm:
            build.build_chapters(guide_text=text)
        self.assertIn("표에만 있음: ledger", str(cm.exception))

    def test_new_writing_takes_only_paragraphs_and_lists(self):
        """새 글은 manuscript/ 바로 아래의 .md 하나이고, '# ' 머리 뒤에 문단과 한 줄짜리 항목의 목록만 쓴다."""
        folder = os.path.join(build.PLAYGROUND, "manuscript")
        good = "# 제목\n\n글입니다.\n\n- **가.** 하나\n"
        for body in (good, "# 제목\n\n## 1. 절\n\n글\n", "# 제목\n\n| a | b |\n| --- | --- |\n| 1 | 2 |\n", "글만\n",
                     "# 제목\n\n```\nx\n```\n", "# 제목\n\n[링크](x)\n", "# 제목\n\n- 가\n\n  딸린 문단\n"):
            fd, path = tempfile.mkstemp(suffix=".md", prefix="test-", dir=folder)
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    fh.write(body)
                entry = {"file": "x.html", "source": build.rel(path), "lists": [{"id": "x"}] if "- " in body else []}
                with self.subTest(body=body):
                    if body == good:
                        title, html_, _src, _sha, ids = build.writing_page(entry, "시험")
                        self.assertEqual((title, ids), ("제목", ["x"]))
                        self.assertIn('<ul id="x">\n<li><strong>가.</strong> 하나</li>\n</ul>', html_)
                    else:
                        with self.assertRaises(build.BuildError):
                            build.writing_page(entry, "시험")
            finally:
                os.remove(path)
        for src in ("goethe-playground/manuscript/reading.txt", "goethe-playground/manuscript/x/reading.md",
                    "goethe-lang/docs/guide-human.md", "goethe-playground/manuscript/none.md"):
            with self.subTest(src=src), self.assertRaises(build.BuildError):
                build.writing_page({"file": "x.html", "source": src}, "시험")


class PageStyleTest(unittest.TestCase):
    """판면의 양식과 읽기 설정(10절 4단계 PG-06d): 어두운 지면과 읽기 설정의 지면, 대비, 인쇄용, 별지, 휴대 전화 폭의 표.
    폭마다의 실제 배치(320px 의 가로 넘침, 1024px 의 별지, 스크립트 없이 읽기)는 브라우저 selftest 가 잰다
    (tools/selftest_browser.py 의 run_book_reflow, run_book_noscript)."""

    @classmethod
    def setUpClass(cls):
        cls.css = build.read_text(os.path.join(build.STATIC, "book.css"))
        cls.js = build.read_text(os.path.join(build.STATIC, "book.js"))
        cls.reading = build.read_text(os.path.join(build.STATIC, "reading.js"))

    def test_text_colours_reach_four_and_a_half_to_one_on_every_paper(self):
        """본문 대비가 4.5:1 이상이다(4단계 조건 5). 글자에 쓰는 색(먹, 보조, 문제의 글)마다 밝은 지면, 어두운 지면, 인쇄에서,
        글이 놓이는 면(바탕, 패널, 받침, 키, 키의 아래, 영수증) 모두 위에서 본다. 먹은 7:1 이상이다(결정 258, 270 의 접근성:
        본문 7:1, 보조 4.5:1, 경계 3:1). 경계(edge)는 글자에 쓰지 않으므로 3:1(비글자 대비) 이상만 본다. 주황(orange)은 어느
        지면에서도 같고, 그 위의 글(on-orange)이 4.5:1 이상이며, 주황의 점(표시등)의 경계(--edge 의 테)가 면에서 3:1 이상이다.
        주황의 키(주 동작)는 결정 271 부터 테가 없어 그 경계를 보증하지 않는다(이름이 적힌 단추라 글이 단추를 알린다. 조각의
        약화). 표시창(lcd)의 글은 7:1(lcd-ink)과 4.5:1(lcd-dim) 이상이고 표시창의 경계가 바탕에서 3:1 이상이다(결정 270)."""
        light = css_tokens(self.css, ":root {")
        dark = css_tokens(self.css, ':root[data-theme="dark"] {')
        auto_dark = css_tokens(self.css, ':root:not([data-theme="light"]) {')
        prn = css_tokens(self.css, ':root:not([data-print]) {')
        self.assertEqual(dark, auto_dark)   # 기기의 어두운 설정과 읽기 설정의 어두운 지면은 같은 색이다
        # 인쇄는 밝은 지면의 색 그대로이고 바탕만 흰 종이다
        self.assertEqual({k: v for k, v in prn.items() if k != "chassis"}, {k: v for k, v in light.items() if k != "chassis"})
        self.assertEqual(prn["chassis"], "#ffffff")
        grounds = ("chassis", "panel", "recess", "key", "key-low", "paper")
        for name, pal in (("밝은 지면", light), ("어두운 지면", dark), ("인쇄", prn)):
            for ground in grounds:
                for k, least in (("ink", 7.0), ("ink-soft", 4.5), ("signal", 4.5), ("edge", 3.0)):
                    with self.subTest(paper=name, ground=ground, colour=k):
                        self.assertGreaterEqual(contrast(pal[k], pal[ground]), least)
                with self.subTest(paper=name, ground=ground, colour="orange"):
                    self.assertGreaterEqual(max(contrast(pal["orange"], pal[ground]), contrast(pal["edge"], pal[ground])), 3.0)
            with self.subTest(paper=name, colour="on-orange"):
                self.assertGreaterEqual(contrast(pal["on-orange"], pal["orange"]), 4.5)
            with self.subTest(paper=name, colour="lcd"):
                self.assertGreaterEqual(contrast(pal["lcd-ink"], pal["lcd"]), 7.0)
                self.assertGreaterEqual(contrast(pal["lcd-dim"], pal["lcd"]), 4.5)
                self.assertGreaterEqual(max(contrast(pal["lcd"], pal["chassis"]), contrast(pal["edge"], pal["chassis"])), 3.0)
        for k in ("orange", "on-orange", "lcd-ink", "lcd-dim"):
            self.assertEqual(dark[k], light[k], k)   # 주황과 표시창의 글은 두 지면에서 같다
        # 결정 270 의 값: 먹/바탕은 밝은 지면 13.27:1, 어두운 지면 14.01:1. 주황 위의 글 5.52:1. 문제의 글/바탕은 밝은 지면
        # 4.96:1, 어두운 지면 6.97:1(결정 258, 269 에서는 먹/바탕 12.7:1 과 13.7:1, 채운 주황 위의 글 5.42:1 이었다)
        self.assertEqual(round(contrast(light["ink"], light["chassis"]), 2), 13.27)
        self.assertEqual(round(contrast(dark["ink"], dark["chassis"]), 2), 14.01)
        self.assertEqual(round(contrast(light["on-orange"], light["orange"]), 2), 5.52)
        self.assertEqual(round(contrast(light["signal"], light["chassis"]), 2), 4.96)
        self.assertEqual(round(contrast(dark["signal"], dark["chassis"]), 2), 6.97)
        # 어드민의 토큰 값(결정 270): 밝은 지면은 그 값 그대로다
        self.assertEqual({k: light[k] for k in ("chassis", "panel", "key", "paper", "lcd", "ink", "ink-soft", "signal", "orange")},
                         {"chassis": "#e2e2df", "panel": "#ececea", "key": "#f3f3f1", "paper": "#fbfbf8", "lcd": "#141414",
                          "ink": "#1b1b1b", "ink-soft": "#5a5a57", "signal": "#b5261c", "orange": "#ff5a1f"})

    def test_stylesheets_carry_no_text_outside_comments(self):
        """두 양식의 글은 주석과 따옴표 안에만 있다. 주석의 끝(*/)을 잘못 두면 그 뒤의 글이 다음 규칙의 머리가 되어 그 규칙이
        통째로 버려진다(결정 270 의 검토가 찾은 것: 책의 Goethe Mono Regular 의 @font-face 가 버려져 고정폭이 모두 Bold 로
        찍혔다). 주석과 문자열을 걷어 낸 글에 한글이 없고, 첫 규칙이 @font-face 이고, @font-face 마다 바로 {가 온다."""
        for name in ("book.css", "workshop.css"):
            css = build.read_text(os.path.join(build.STATIC, name))
            bare = re.sub(r'"(?:[^"\\\n]|\\.)*"', '""', re.sub(r"/\*.*?\*/", "", css, flags=re.S))
            with self.subTest(sheet=name):
                self.assertEqual(re.findall(r"[\uac00-\ud7a3]+", bare), [])
                self.assertRegex(bare, r"\A\s*@font-face\s*\{")
                self.assertEqual(len(re.findall(r"@font-face", bare)), len(re.findall(r"@font-face\s*\{", bare)))
                self.assertEqual(bare.count("{"), bare.count("}"))

    def test_titles_have_no_ground_and_inputs_have_no_border_lines(self):
        """결정 271: 제목(책의 h1 과 그 앞의 장 번호, 작업실의 틀 카드)은 바탕(--chassis) 위의 글이고 바탕과 다른 면(배경, 테,
        그림자, 둥근 모서리)을 두지 않는다. 회색 패널은 솟은 면 그대로다. 입력 부품(단추, 탭의 키, 고르는 칸,
        입력 칸, 읽기 설정의 표지와 보기)에는 테의 선이 없다. 테의 자리 1px 은 투명하게 남아 크기가 그대로이고 강제 색 모드에서
        기기가 칠한다. 화면의 규칙에서 --edge 나 먹의 테와 점선 테는 입력 부품이 아닌 것(본문 위에 뜨는 읽기 설정의 판, 표시창,
        출력구, 원문 상자, 저장 알림)에만 남는다. 종이(@media print)에는 면과 그림자가 없으므로 찍히는 고르는 칸과 답 단추에 테를 찍는다.
        영수증이 나오는 움직임(clip-path)은 동작 줄이기와 인쇄에서 clip-path: none 이 덮는다. 영수증이 된 해석 오류의 원문 목록은
        종이 안에서 민다. 작업실의 짧은 알림은 글이 있을 때 창이므로 인쇄의 먹 규칙도 같은 선택자로 이긴다. 창 안의 꺼진 등은
        검은 창에서 꺼져 보이는 어두운 점이고, 아직 받지 않은 검사기의 안내에는 등을 켜지 않는다."""
        ws = build.read_text(os.path.join(build.STATIC, "workshop.css"))
        control = re.compile(r"\b(?:button|select|textarea|input|label|summary)\b|\.step\b")
        line = re.compile(r"\bborder(?:-color)?:[^;}]*var\(--(?:edge|ink)\)|\bborder-style:\s*dashed")
        for name, css in (("book.css", self.css), ("workshop.css", ws)):
            bare = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
            screen = bare[:bare.index("@media print")]
            with self.subTest(sheet=name):
                lined = [sel.strip() for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", screen) if line.search(body)]
                self.assertEqual([sel for sel in lined if control.search(sel)], [])
                self.assertIn("border: 1px solid transparent", screen)
                motion = bare[bare.index("@media (prefers-reduced-motion: reduce)"):]
                self.assertIn("clip-path: none !important", motion[:motion.index("}\n}")])
                printed = bare[bare.index("@media print"):]
                self.assertIn("clip-path: none !important", printed)
        book = re.sub(r"/\*.*?\*/", "", self.css, flags=re.S)
        wsb = re.sub(r"/\*.*?\*/", "", ws, flags=re.S)
        # 연습의 고르는 칸은 고르지 않은 때 안에 꺼진 등을 둔다(결정 347): 칸 둘레에는 선이 없고, 등의 테(--edge)가 모든 면에서
        # 3:1 이상이다(위의 대비 시험). 종이와 강제 색 모드에서는 칸이 두 겹이 되지 않게 같은 선택자로 끈다(:not(:checked) 를 빼면 우선순위에서 진다)
        lamp = ".quiz label.opt input:not(:checked)::before"
        at = [m.start() for m in re.finditer(re.escape(lamp) + r" \{", book)]
        self.assertEqual(len(at), 3)
        self.assertRegex(book[at[0]:], re.escape(lamp) + r" \{ content: \"\"; position: absolute; inset: 3px; [^}]*background: var\(--key-low\); box-shadow: 0 0 0 1px var\(--edge\); \}")
        for k, media in ((1, "@media (forced-colors: active)"), (2, "@media print")):
            self.assertTrue(book[at[k]:].startswith(lamp + " { content: none; }"), media)
            head = book[book.rindex("\n@media", 0, at[k]):at[k]]
            self.assertEqual(head.count("{") - head.count("}"), 1, media)   # 그 덩이 안이다
            self.assertTrue(head[1:].startswith(media), head[:60])
        self.assertIn('.quiz label.opt input[type="checkbox"]:not(:checked)::before { border-radius: 2px; }', book)   # 등의 꼴이 고른 때와 같다: 단추는 동그라미, 칸은 네모
        # 옆으로 이어진다는 그늘(결정 349): 오른쪽 그늘을 덮개와 같은 자리에 두면, 상자의 끝이 화소의 가운데에 걸리는 창에서 덮이지 않은
        # 마지막 화소가 세로줄로 남는다. 덮개는 끝에, 그늘은 1px 안쪽에 둔다
        for name, css in (("book.css", book), ("workshop.css", wsb)):
            with self.subTest(sheet=name):
                self.assertIn("linear-gradient(to left, var(--face) 18px, transparent) 100% 0 / 34px 100% no-repeat local", css)
                shades = re.findall(r"linear-gradient\(to left, var\(--cut\), transparent\) (.+?) / 18px 100% no-repeat scroll", css)
                self.assertTrue(shades)
                self.assertEqual(set(shades), {"calc(100% - 1px) 0"})
        # 쪽의 제목(h1 과 그 안, 장 번호, 작업실의 틀 카드와 그 머리)을 고르는 규칙은 면(배경, 테, 그림자, 윤곽)을 두지 않는다.
        # 영역과 문단의 머리(h2~h6, 표의 머리 칸, 캡션, 범례, 영수증의 머리 줄, 자리 줄의 머리)는 제 바탕을 칠하지 않는다(그
        # 영역의 면 위에 있다. 테는 괘선이라 둔다). 선택자는 괄호 밖의 쉼표로 나누고, 그 안에 h1 이 있고 뒤에 형제 결합자(+ ~)가
        # 없으면 h1 이나 그 안의 것을 고르는 것으로 본다(:is(h1, h2), h1 .no, .contents > h1). 틀 카드는 그 안에 입력 부품(탭)이
        # 있으므로 카드 자신을 고르는 것만 본다
        ground = re.compile(r"(?:^|;)\s*(?:(?:background(?:-color|-image)?|(?:-webkit-)?box-shadow|border(?:-[a-z]+)*|outline(?:-[a-z]+)*)"
                            r"\s*:|filter\s*:[^;]*drop-shadow)")
        fill = re.compile(r"(?:^|;)\s*(?:background(?:-color|-image)?\s*:(?!\s*(?:none|transparent)\s*(?:;|$))|(?:-webkit-)?box-shadow\s*:(?!\s*none\s*(?:;|$)))")

        def selectors(sels):
            out, depth, cur = [], 0, ""
            for ch in sels:
                depth += (ch in "([") - (ch in ")]")
                if ch == "," and not depth:
                    out.append(cur.strip())
                    cur = ""
                else:
                    cur += ch
            return out + [cur.strip()]

        inside_h1 = re.compile(r"(?<![\w-])h1(?![\w-])[^+~]*$")
        subject = lambda sel: re.split(r"[\s>+~]+", sel.strip())[-1]
        area = re.compile(r"(?<![\w-])(?:h[2-6]|th|caption|figcaption|legend)(?![\w-])|\.(?:ph|sh)(?![\w-])")
        for name, bare, title in (("book.css", book, lambda s: inside_h1.search(s) or re.search(r"\.chap(?![\w-])", s)),
                                  ("workshop.css", wsb, lambda s: inside_h1.search(s) or re.search(r"#card-h(?![\w-])", s)
                                   or re.search(r"\.card-top(?![\w-])[^+~]*$", s) or re.search(r"\.card(?![\w-])", subject(s)))):
            rules = [(sel, body) for sels, body in re.findall(r"([^{}]+)\{([^{}]*)\}", bare) for sel in selectors(sels)]
            titled = [(sel, body) for sel, body in rules if title(sel)]
            heads = [(sel, body) for sel, body in rules if area.search(subject(sel))]
            with self.subTest(sheet=name):
                self.assertTrue(titled)
                self.assertEqual([sel for sel, body in titled if ground.search(body)], [])
                self.assertEqual([sel for sel, body in heads if fill.search(body)], [])
        self.assertTrue(any(sel == "h1 .no" for sels, _ in re.findall(r"([^{}]+)\{([^{}]*)\}", book) for sel in selectors(sels)))
        self.assertIn("\nh1 .no.chap { margin-bottom: 8px; font-size: 24px;", book)
        self.assertIn("\n.card { margin: 0 0 22px; padding: 18px var(--pad) 0; }", wsb)
        self.assertIn("\n.panel { margin: 0 0 22px; padding: 18px var(--pad); background: var(--panel); "
                      "border-radius: var(--r-panel); box-shadow: var(--raise); }", wsb)
        self.assertIn(".quiz label.opt input, figure.plate.qa button.answer { border-color: var(--edge); }", book)
        self.assertIn("\nfigure.plate div.perror .scroll { margin-left: -3px; margin-right: 0; padding-left: 3px; }", book)
        self.assertIn(".perror pre.src .l.bad { border-left: 3px solid var(--signal); margin-left: -3px; }", book)
        self.assertIn("\n.busy > span, .stale, .toast:not(:empty), .trial-bar {", wsb)
        self.assertIn(".busy > span, .stale, .toast:not(:empty), .trial-bar { color: #1b1b1b; background: none;", wsb[wsb.index("@media print"):])
        self.assertIn("\n.stale::before, .busy.idle > span::before { background: #3a3a37; box-shadow: 0 0 0 1px var(--edge); }", wsb)
        self.assertIn('b.classList.toggle("idle", idle);', build.read_text(os.path.join(build.STATIC, "workshop.js")))
        for js in (self.js, build.read_text(os.path.join(build.STATIC, "workshop.js"))):
            self.assertIn('const STILL = matchMedia("(prefers-reduced-motion: reduce)");', js)
            self.assertIn('if (STILL.matches', js)
            self.assertIn('fill: "backwards"', js)

    def test_workshop_palette_is_the_book_palette(self):
        """작업실의 색은 책의 색과 같다(결정 258, 270). 작업실도 기기의 설정과 읽기 설정에서 고른 지면을 함께 듣는다(PG-22. 그
        전에는 기기의 설정만 들어, 책에서 고른 지면이 작업실에서 풀렸다). 인쇄의 양식은 면주의 LCD 를 먹으로 찍는 것 하나뿐이다."""
        ws = build.read_text(os.path.join(build.STATIC, "workshop.css"))
        light, dark = css_tokens(self.css, ":root {"), css_tokens(self.css, ':root[data-theme="dark"] {')
        self.assertEqual(css_tokens(ws, ":root {"), light)
        self.assertEqual(css_tokens(ws, ':root[data-theme="dark"] {'), dark)
        auto = ws[ws.index("@media (prefers-color-scheme: dark)"):]
        self.assertEqual(css_tokens(auto, ':root:not([data-theme="light"]) {'), dark)
        self.assertIn(':root[data-theme="light"] { color-scheme: light; }', ws)

    def test_pinned_parts_let_go_in_low_windows_and_on_paper(self):
        """창에 붙는 것은 면주와, 지금의 조작에 딸린 것(고친 도판의 판정 줄과 알림, 살아 있는 별지의 전환, 작업실의 단추 줄)뿐이다(설계 3.1절).
        480px 에 못 미치는 창(크게 확대한 화면, 가로로 든 전화기)과 종이에서는 조작에 딸린 것이 붙지 않는다(PG-22). 다만 낮은 창에서도 도판의
        알림(진행, 그만둠, 실패)은 붙는다: 짧고, 누른 자리에서 상태를 말하는 것은 그것뿐이다. 종이에는 시작하는 곳과
        문서의 '검사:' 줄의 면도 찍지 않고, 표의 머리와 상태의 이름을 쪽 끝에 홀로 남기지 않으며, 행과 그 아래의 결과를 쪽 사이에서
        가르지 않는다(종이에서는 그 결과의 라벨이 결과의 줄에만 있다)."""
        ws = build.read_text(os.path.join(build.STATIC, "workshop.css"))
        def pinned(css):
            bare = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
            return [" ".join(sel.split("{")[-1].split()) for sel in re.findall(r"([^;}]+)\{[^{}]*position:\s*(?:sticky|fixed)", bare)]
        self.assertEqual(pinned(self.css), [".runhead", "figure.plate.touched > p.verdict", "figure.plate > .engnote", "figure.plate.sheet > .leaf > .verview"])
        self.assertEqual(pinned(ws), [".runhead", ".bar"])
        # 붙는 판정 줄은 창 높이의 40%까지다. 읽지 못한 원고의 판정은 오류의 글 전체라, 그대로 붙이면 전화기에서는 고칠 칸을 다 덮는다
        self.assertIn("figure.plate.touched { --vs: min(var(--vb, 60px), 40vh); }", self.css)
        self.assertIn("figure.plate.touched > p.verdict { position: sticky; bottom: calc(var(--vs) - var(--vb, 60px));", self.css)
        self.assertIn("figure.plate > .engnote { position: sticky; bottom: calc(var(--vs, 0px) + 8px);", self.css)
        # 고리로 온 도판은 면주 아래에 뜨는 적재 표시보다 아래에 선다: 표시가 방주 안내의 첫 줄(무엇을 해 볼 수 있는지)을 덮지 않는다
        self.assertIn("figure.plate:is([data-slots], [data-column]) { scroll-margin-top: 88px; }", self.css)
        for rule in ("figure.plate.touched > p.verdict { position: relative; bottom: 0; }", "figure.plate > .engnote { bottom: 8px; }",
                     "figure.plate.sheet > .leaf > .verview { position: static; }"):
            low = self.css.index("@media (max-height: 479px) { " + rule + " }")
            self.assertGreater(low, self.css.index("\n" + rule.split("{")[0] + "{ position: sticky;"), rule)   # 무게가 같으므로 뒤에 있어야 듣는다
        self.assertIn("@media (max-height: 479px) { .bar { position: static; } }", ws)
        paper, wpaper = self.css[self.css.index("@media print {"):], ws[ws.index("@media print {"):]
        self.assertIn("figure.plate.touched > p.verdict { position: static; }", paper)
        self.assertIn(".proof .band, .engnote,", paper)   # 알림은 감춘다
        self.assertIn(".runhead, .bar, .runhead .toast { position: static; }", wpaper)
        self.assertIn("p.verdict, .sheet > p.verdict, .contents > .start, p.away, div.perror, .proof { background: none;", paper)
        self.assertIn("table.lc thead, table.lc tr.grp { break-after: avoid; }", paper)
        self.assertIn("table.lc tr.res { break-before: avoid; }", paper)

    def test_workshop_starts_its_text_where_the_book_does_on_narrow_screens(self):
        """좁은 폭(767px 이하)에서 책과 작업실의 글은 창의 끝에서 16px, 패널과 영수증은 6px 에서 시작한다(PG-22. 그 전에는 작업실의 글만 32px
        이었다). 작업실의 면주, 제목, 패널, 단추 줄, 영수증은 같은 두 변수(--out, --pad)를 쓰므로 글의 왼쪽 끝이 한 줄이다."""
        ws = build.read_text(os.path.join(build.STATIC, "workshop.css"))
        book = re.search(r"@media \(max-width: 767px\) \{ :root \{ --rx: (\d+)px; --slot: (\d+)px; \} \}", self.css)
        shop = re.search(r"@media \(max-width: 767px\) \{ body \{ --out: (\d+)px; --pad: (\d+)px; --slot: (\d+)px; \} \}", ws)
        self.assertEqual((shop[2], shop[3]), (book[1], book[2]))
        self.assertIn("--padl: 16px;", self.css)
        self.assertEqual(int(shop[1]) + int(shop[2]), 16)
        for rule in (".wrap", ".card", ".panel", ".bar", ".verdict", ".verdict + .spot-line", ".proof"):
            body = re.search(r"(?m)^" + re.escape(rule) + r" \{(.*?)\}", ws, re.S)[1]
            self.assertIn("var(--out)" if rule == ".wrap" else "var(--pad)", re.search(r"padding: ([^;]*);", body)[1], rule)
        self.assertIn("--side: max(calc(var(--out) + var(--pad)),", ws)   # 면주. 글이 끝나는 자리에 읽기 설정의 판과 알림의 끝도 맞춘다
        self.assertIn("padding: 7px var(--side);", ws)
        self.assertEqual(ws.count("right: var(--side);"), 2)

    def test_changed_lines_stay_told_apart_in_forced_colours(self):
        """기기가 색을 정하는 화면(강제 색)에서는 투명한 테도 칠해진다. 달라지지 않은 줄의 테를 바탕색으로 두어 달라진 줄만 막대가 보이게
        한다(PG-22). 별지의 달라진 줄은 그림자로 그은 세로줄이라 사라지므로 테로 긋는다."""
        forced = self.css[self.css.index("@media (forced-colors: active) {"):]
        forced = forced[:forced.index("\n}\n")]
        self.assertIn("pre.out .pl:not(.chg) { border-left-color: Canvas; }", forced)
        self.assertIn("figure[data-answered] .leaf :is(pre.src .l.chg, pre.stx .l.chg, .ev.chg, table.lc tr.chg > :first-child) "
                      "{ border-left: 3px solid CanvasText; }", forced)
        # 쌓은 표(720px 미만)에서는 첫 칸이 행의 머리줄뿐이라, 보통 색에서와 같이 행 전체에 긋는다
        narrow = self.css[self.css.index("@media (forced-colors: active) and (max-width: 719px) {"):]
        narrow = narrow[:narrow.index("\n}\n")]
        self.assertIn("figure[data-answered] .leaf table.lc tr.chg { border-left: 3px solid CanvasText; }", narrow)
        self.assertIn("figure[data-answered] .leaf table.lc tr.chg > :first-child { border-left: 0; }", narrow)

    def test_reading_settings_in_script_match_the_style(self):
        """읽기 설정(설계 3.2절): 지면, 맞춤, 문단. reading.js 가 html 에 다는 값마다 양식에 규칙이 있고, 기본값(첫 값)은 속성을
        지운다. 양끝맞춤은 40em(720px) 아래에서 걸지 않는다. 면주의 "차례 · 작업실 · 판" 사이에 붙는다. 책과 문서 한 벌의 쪽과
        작업실이 이 모듈 하나를 쓴다(PG-22. 그 전에는 책의 쪽에만 있어 고른 지면이 다른 쪽에서 풀렸다)."""
        got = re.findall(r'\{ key: "(\w+)", legend: "([^"]+)", options: \[(.*?)\] \}', self.reading)
        self.assertEqual([(k, lg) for k, lg, _ in got], [("theme", "지면"), ("justify", "맞춤"), ("spacing", "문단")])
        opts = {k: re.findall(r'\["(\w+)", "([^"]+)"\]', o) for k, _, o in got}
        self.assertEqual(opts["theme"], [("auto", "기기를 따름"), ("light", "밝은 지면"), ("dark", "어두운 지면")])
        self.assertEqual([v for v, _ in opts["justify"]], ["off", "on"])
        self.assertEqual([v for v, _ in opts["spacing"]], ["off", "on"])
        for k, values in opts.items():
            for v, _ in values[1:]:
                self.assertIn(f':root[data-{k}="{v}"]', self.css, (k, v))
        # 연습의 첫 문단(p.ex)도 원고의 산문이라 맞춤과 문단의 설정이 같이 걸린다(PG-22)
        for rule in ('[data-justify="on"] .prose > p:is(:not([class]), .ex) { text-align: justify;',
                     '[data-spacing="on"] .prose > p:is(:not([class]), .ex) { text-indent: 0;'):
            self.assertIn(":root" + rule, self.css)
        just = self.css.index(':root[data-justify="on"]')
        self.assertIn("@media (min-width: 720px)", self.css[just - 60:just])
        self.assertIn('sum.textContent = "읽기 설정"', self.reading)
        self.assertIn('r.querySelector(\'a[href="#colophon"]\')', self.reading)
        self.assertIn('const READING_KEY = "goethe-book:reading";', self.reading)
        # 쪽 머리의 짧은 스크립트(press/build.py 의 READING_BOOT)는 같은 열쇠에서 기본값이 아닌 값만 그대로 단다
        boot = build.READING_BOOT
        self.assertIn('localStorage.getItem("goethe-book:reading")', boot)
        for k, values in opts.items():
            for v, _ in values[1:]:
                self.assertIn(f'"{v}"', boot, (k, v))
                self.assertRegex(boot, rf"r\.dataset\.{k}=(v\.{k}|\"{v}\")")
            self.assertNotIn(f'"{values[0][0]}"', boot.split("dataset." + k)[0][-60:], k)
        self.assertTrue(boot.startswith("<script>try{") and boot.endswith("}catch(e){}</script>"))
        # 저장이 막혀도 돈다
        self.assertRegex(self.reading, r"try \{ v = JSON\.parse\(localStorage\.getItem")
        # 한 벌이다: 책의 스크립트가 이 모듈을 들이고, 작업실의 쪽이 이 모듈을 싣는다. 두 스크립트에는 제 것이 없다
        self.assertIn('\nimport "./reading.js";', self.js)
        for js in (self.js, build.read_text(os.path.join(build.STATIC, "workshop.js"))):
            self.assertNotIn('"goethe-book:reading"', js)
        self.assertIn("reading.js", build.ASSETS)
        # 작업실은 지면만 고른다. 첫 그림 전에 값을 다는 짧은 스크립트도 책과 글자까지 같다
        page = build.read_text(os.path.join(build.STATIC, "workshop.html"))
        self.assertIn('<script type="module" src="static/reading.js"></script>', page)
        self.assertIn('data-reading="theme"', page)
        self.assertIn(boot, page)
        # 문서의 쪽은 문단을 들여 쓰지 않는다(빈 줄로 띄운다). 지면과 맞춤만 고른다
        doc = build.read_text(os.path.join(build.SITE, "cheatsheet.html"))
        self.assertIn('<div class="r" data-reading="theme justify">', doc)
        self.assertNotIn("data-reading", build.read_text(os.path.join(build.SITE, "ch01.html")))
        self.assertIn(':root[data-theme="dark"]', build.read_text(os.path.join(build.STATIC, "workshop.css")))

    def test_print_style_hides_screen_things_and_keeps_two_colours(self):
        at = self.css.index("@media print {")
        prn = self.css[at:]
        for sel in (".runhead", "details.reading", ".pager", "figure.plate .side", ".proof .view"):
            self.assertIn(sel, prn[:prn.index("display: none !important")])
        self.assertIn("white-space: pre-wrap", prn)
        self.assertIn("break-inside: avoid", prn)
        self.assertIn("@page", self.css)
        # 좁은 종이에서 쌓은 행에는 지우기 단추의 낱말(화면의 ::after)을 찍지 않는다. 종이에서는 누를 수 없다(PG-22)
        self.assertIn('table.lc tr[data-row] button.slot::after, table.lc tr[data-row] button.slot[aria-pressed="true"]::after { content: none; }', prn)

    def test_sheet_and_narrow_table_rules(self):
        """별지(설계 3.1절 (나), 3.7절): 최대 1400px, 640px 부터 번호 64px + 사이 24px, 1248px 부터 방주 288px. 휴대 전화 폭에서
        lifecycle 표는 행마다 쌓은 블록이고 지우기는 머리줄의 낱말 단추다."""
        self.assertIn("--sheet: min(100cqw, 1400px)", self.css)
        self.assertIn("main { container: page / inline-size; }", self.css)
        css = re.sub(r"/\*.*?\*/", "", self.css, flags=re.S)
        css = re.sub(r"\s+", " ", css)
        # 별지는 부록 가의 기능 파일과 3장의 도판 3-1(PG-06e), 살아 있는 별지의 판들(.leaf. PG-07c)이다. 규칙마다 세 선택자를 같이 건다

        def sheet(tail=""):
            return (f".appendix .listing.feature > .ftype{tail}, figure.plate.sheet > .ftype{tail}, "
                    f"figure.plate.sheet > .leaf .ftype{tail}")
        self.assertIn("@container page (min-width: 768px) { " + sheet() + " { --num: 88px; }", css)   # 설계 3.7절의 768px 행부터
        self.assertIn(sheet(" .st:not(.nh)") + " { margin-left: calc(-1 * var(--num)); grid-template-columns: var(--num) minmax(0, 1fr); column-gap: 0; }", css)
        self.assertIn(sheet(" .scroll.lcwrap") + " { margin-left: calc(-1 * var(--num)); margin-right: 0; padding-left: calc(var(--num) - 40px); }", css)
        self.assertIn("@container page (min-width: 1248px) { " + sheet() + " { padding-right: calc(24px + 24px + 288px); }", css)
        self.assertIn(sheet(" .scroll.lcwrap") + " { margin-right: calc(-1 * (24px + 288px)); }", css)   # 행의 라벨이 표의 블록 안에 든다
        # 별지인 도판은 크기 컨테이너가 아니다(별지의 폭 --sheet 의 100cqw 를 main 의 폭으로 셈한다)
        self.assertIn("@media (min-width: 1000px) { figure.plate.sheet { container-type: normal; } }", css)
        # 별지의 규칙은 모두 별지의 선택자로 건다. 판면 안의 .ftype(6단계의 조판 화면, 도판 3-1)은 PG-06c 의 규칙 그대로다
        self.assertNotRegex(css, r"(^|[}] )\.ftype \.(st|scroll|stmts)[^{]*\{[^}]*--num")
        self.assertIn("@media (min-width: 720px) { .ftype .scroll.lcwrap { margin-left: calc(-1 * var(--hang)); padding-left: calc(var(--hang) - 40px); }", css)
        narrow = self.css[self.css.index("/* 휴대 전화 폭의 lifecycle 표"):]
        narrow = narrow[:narrow.index("/* 원문 보기")]
        self.assertIn("@media (max-width: 719px)", narrow)   # 결정 270: 720px 미만에서 쌓는다
        for word in ('"on"', '"when"', '"next"', '"does"', '"emits"', '" · 지우기"', '" · 되살리기"'):
            self.assertIn(word, narrow)
        # 쌓은 행의 라벨은 머리줄의 차례(#, on, when, next, does, emits)를 따른다
        self.assertIn('td:nth-child(5)::before { content: "does"; }', narrow)
        self.assertIn('td:nth-child(6)::before { content: "emits"; }', narrow)
        # 쌓은 표에서도 이름 풀이는 과녁일 때만 보인다(table.lc tr 의 display: block 이 .gloss 를 덮지 않게)
        self.assertIn("table.lc tr.gloss:not(:target) { display: none; }", narrow)
        # 캡션은 위 굵은 선 위에, 빈칸의 점선 빈 행은 행 하나에 점선 한 쌍
        self.assertIn("table.lc > tbody:first-of-type { border-top: 2px solid var(--ink); }", narrow)
        self.assertIn("table.lc tr.empty { padding: 4px 0; border-top: 1px dashed var(--edge); border-bottom: 1px dashed var(--edge); }", narrow)
        # 낱말 단추의 글자는 book.js 의 자리 이름과 같은 낱말이다(글꼴의 글자 범위가 같다)
        self.assertIn('`${m.row}행 ${deleted ? "되살리기" : "지우기"}`', self.js)


class CitationReportTest(unittest.TestCase):
    """원고 인용 대조 보고(설계 8.4절 press, 10절 4단계 조건 4). 빌드를 멈추지 않고 다른 곳을 블록마다 보고한다."""

    def test_the_manuscript_cites_the_checker_as_it_is(self):
        """교정한 뒤의 원고: 코드 블록 17개가 모두 같다(교정 전의 기록은 docs/measurements/2026-11-27-stage4-manuscript.md).
        연습 7~9 의 본문(PG-07e)이 셋을, 5장의 reactions 표와 함수, 결정표(PG-21)가 셋을 더했다. 연습 8 의 질문 블록은 명령 없이 발췌한 출력이다(output)."""
        rep = build.citation_report()
        fences = manuscript_fences(build.read_text(GUIDE_HUMAN))
        self.assertEqual(len(rep), len(fences))
        self.assertEqual([(r["line"], r["cites"]) for r in rep],
                         [(b[0], c) for b, c in zip(fences,
                                                     ["excerpt", "excerpt", "excerpt", "excerpt", "session", "session",
                                                      "excerpt", "session", "session", "session", "excerpt", "excerpt",
                                                      "commands", "commands", "commands", "output", "commands"])])
        self.assertEqual([r for r in rep if not r["ok"]], [])
        self.assertEqual(rep[15]["of"], "python3 goethe.py questions place_order.goethe")
        self.assertIn("코드 블록 17개(명령과 출력 5, 파일의 토막 7, 따라 칠 명령 4, 발췌한 출력 1)를 견주었습니다. 다른 곳 0곳.",
                      build.report_summary(rep, "guide-human.md"))

    def test_report_catches_quotes_that_differ(self):
        """교정 전의 원고와 같은 꼴의 어긋남 셋(변이 줄의 뒤를 자름, 출력 줄을 '...' 로 줄임, 파일의 토막을 바꿈)과 돌지 않는 명령."""
        text = build.read_text(GUIDE_HUMAN)
        for old, new in (("emits nothing  (lifecycle #2)      (OrderRejected 을(를) 내보내지 않음)", "emits nothing  (lifecycle #2)"),
                         ("  충돌  E2  Submit(o1) → PaymentTimeout(o1) → PaymentApproved(o1)  ⇒  (count of RefundRequested(o1)) equals 1",
                          "  충돌  E2  ..."),
                         ("  stock B: on_hand 1, max_per_line 1\n  cart c1", "  stock B: on_hand 9, max_per_line 1\n  cart c1"),
                         ("python3 goethe.py check ex2.goethe", "python3 goethe.py check no_such.goethe"),
                         # 발췌한 출력(연습 8 의 질문 블록. PG-07e): 변이 줄의 뒤를 자른다
                         ("    변이     : 무시  (lifecycle #6)      (무시(ignored)로 바꿈)", "    변이     : 무시  (lifecycle #6)")):
            self.assertEqual(text.count(old), 1, old)
            text = text.replace(old, new)
        rep = build.citation_report(guide_text=text)
        bad = {r["line"]: r for r in rep if not r["ok"]}
        self.assertEqual(sorted(bad), [158, 194, 315, 347, 381])
        self.assertEqual([p[0] for p in bad[381]["problems"]], [385])
        self.assertIn("questions place_order.goethe' 의 실제 출력에", bad[381]["problems"][0][2])
        self.assertEqual([p[0] for p in bad[158]["problems"]], [165])
        self.assertEqual([p[0] for p in bad[194]["problems"]], [211])
        self.assertIn("small.world", bad[315]["problems"][0][2])
        self.assertIn("종료 코드 2", bad[347]["problems"][0][2])
        lines = build.report_lines(rep, "g.md")
        self.assertIn("다른 곳 5곳: 158행(7장), 194행(8장), 315행(10장), 347행(11장), 381행(11장).", lines[-1])
        self.assertIn("다름  g.md:158  7장  명령과 출력", lines)

    def test_excerpt_rules(self):
        src = ["  | 6  | A   | b |", "  E1  trace: x", "      expect: y", "", "define f", "  is g"]
        squeezed = [build._squeeze(s) for s in src]
        self.assertTrue(build._excerpt_found("| 6 | A | b |", squeezed))   # 들여쓰기와 줄 안의 빈칸
        self.assertTrue(build._excerpt_found("E1  trace: x\n    expect: y", squeezed))
        self.assertFalse(build._excerpt_found("E1  trace: x\n  expect: y", squeezed))   # 들여쓰기의 차이는 본다
        self.assertFalse(build._excerpt_found("E1 trace: x\nexpect: z", squeezed))
        self.assertTrue(build._excerpt_found("define f\n  is g", squeezed))
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "v.goethe")
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("-- 머리 주석\ndefine f   -- 주석\n  is g\n")
            self.assertEqual(build._source_lines(p), ["define f", "  is g", ""])

    def test_commands_that_hang_or_cannot_start_are_reported_not_raised(self):
        with tempfile.TemporaryDirectory() as d:
            saved = build.CITE_TIMEOUT
            build.CITE_TIMEOUT = 1
            try:
                code, out = build._cite_shell(d, "sleep 5", d)
            finally:
                build.CITE_TIMEOUT = saved
            self.assertIsNone(code)
            self.assertIn("1초 안에 끝나지 않았습니다", out[0])
            env_path = os.environ.get("PATH", "")
            os.environ["PATH"] = d   # sh 를 찾지 못한다
            try:
                code, out = build._cite_shell(d, "true", d)
            finally:
                os.environ["PATH"] = env_path
            self.assertIsNone(code)
            self.assertIn("돌리지 못했습니다", out[0])

    def test_interpreter_path_with_shell_characters(self):
        """보고가 명령에 대는 python3 는 sys.executable 이다. 그 경로에 셸의 글자($, 따옴표, 백틱)가 있어도 같은 보고다."""
        with tempfile.TemporaryDirectory() as d:
            odd = os.path.join(d, 'a$HOME "b" `c`')
            os.makedirs(odd)
            link = os.path.join(odd, "python3")
            os.symlink(sys.executable, link)
            saved = sys.executable
            sys.executable = link
            try:
                rep = build.citation_report()
            finally:
                sys.executable = saved
        self.assertEqual([r["line"] for r in rep if not r["ok"]], [])

    def test_check_and_report_are_not_given_together(self):
        p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "build.py"), "--check", "--report"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 2)
        self.assertIn("not allowed with", p.stderr.decode("utf-8"))

    def test_build_prints_the_report(self):
        p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "build.py"), "--report"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out = p.stdout.decode("utf-8")
        self.assertEqual(p.returncode, 0, out + p.stderr.decode("utf-8"))
        self.assertEqual(out.count("\n같음  goethe-lang/docs/guide-human.md:") + out.startswith("같음"), 17)
        self.assertIn("다른 곳 0곳.", out)


CHEATSHEET = os.path.join(build.REPO, "goethe-lang", "docs", "cheatsheet.md")


class SheetTest(unittest.TestCase):
    """코어 문법 치트북(PG-13): 원고 goethe-lang/docs/cheatsheet.md 를 site/cheatsheet.html 한 쪽으로 찍는다.

    원고의 상자마다 '검사:' 줄이 있고, 빌드가 상자를 주문 접수 예시(reactions 표와 함수, 결정표의 상자는 항목이 적은 다른
    예시)에 넣어 check 를 돌려 그 줄과 견준다.
    어긋나면 빌드가 멈춘다."""

    @classmethod
    def setUpClass(cls):
        cls.text = build.read_text(CHEATSHEET)
        cls.recipe = build.read_json(build.SHEET)
        cls.record = []
        cls.out = build.build_sheets(record=cls.record)
        cls.html = cls.out["cheatsheet.html"].decode("utf-8")
        cls.page = page(cls.html)
        cls.blocks = markdown.document(cls.text)

    def build_with(self, text=None, **recipe):
        rec = json.loads(json.dumps(self.recipe))
        rec.update(recipe)
        return build.build_sheets(sheet_text=text, recipe=rec)

    def replaced(self, old, new):
        self.assertEqual(self.text.count(old), 1, old)
        return self.text.replace(old, new)

    def test_builds_one_page_and_matches_the_committed_site(self):
        self.assertEqual(list(self.out), ["cheatsheet.html"])
        self.assertEqual(build.read_bytes(os.path.join(build.SITE, "cheatsheet.html")), self.out["cheatsheet.html"])
        self.assertEqual(build.build_sheets(), self.out)   # 두 번 찍어 같은 바이트

    def test_page_is_well_formed_and_asks_only_its_own_origin(self):
        """책과 같은 판면(book.css)이고, 살아 있는 도판이 없으므로 book.js 를 싣지 않는다. 스크립트는 읽기 설정 하나다(PG-22)."""
        self.assertEqual(self.page.errors, [])
        self.assertEqual(self.page.stack, [])
        refs = [v for a in self.page.attrs for k, v in a.items() if k in ("href", "src")]
        sections = [b["number"] for b in self.blocks if b["kind"] == "section"]
        self.assertEqual(sorted(set(refs)), sorted(["#colophon", "./", "fonts/GoetheMono-Regular.woff2", "static/book.css"]
                                                   + ["#sheet", "static/icon.svg", "static/reading.js", "workshop.html"]
                                                   + [f"#s{n}" for n in sections]))
        self.assertNotIn("book.js", self.html)
        self.assertNotIn("<figure", self.html)
        ids = {a["id"] for a in self.page.attrs if "id" in a}
        self.assertTrue({f"s{n}" for n in sections} <= ids)

    def test_manuscript_reads_as_a_titled_document_with_numbered_sections(self):
        kinds = [b["kind"] for b in self.blocks]
        self.assertEqual(kinds[0], "title")
        self.assertEqual(self.blocks[0]["title"], "Goethe 코어 문법 치트북")
        self.assertEqual([b["number"] for b in self.blocks if b["kind"] == "section"],
                         [str(n) for n in range(1, kinds.count("section") + 1)])
        self.assertGreaterEqual(kinds.count("section"), 10)
        self.assertIn("<title>Goethe 코어 문법 치트북 · Goethe 가제본</title>", self.html)

    def test_every_box_was_run_and_matched_its_claim(self):
        """원고의 상자마다 빌드가 check 를 돌렸고, 상자와 조판 지시서의 항목이 하나씩 짝이다."""
        fences = [b for b in self.blocks if b["kind"] == "fence"]
        self.assertEqual([r["line"] for r in self.record], [b["line"] for b in fences])
        self.assertEqual(len(self.record), len(self.recipe["examples"]))
        self.assertEqual({r["exit"] for r in self.record}, {0, 1, 2})   # 통과, 실패, 읽지 못함이 모두 있다
        self.assertEqual({r["into"] for r in self.record}, set(build.ROLES))
        verdicts = [a for t, a in self.page.order if t == "p" and a.get("class") == "verdict"]
        self.assertEqual(len(verdicts), len(fences))
        self.assertIn("검사: 읽지 못합니다(종료 코드 2).", self.html)

    def test_words_are_not_changed(self):
        text = self.page.texts["sheet"]
        src = self.text.split("\n")
        for b in self.blocks:
            if b["kind"] in ("paragraph", "title", "section"):
                self.assertIn(b.get("text", b.get("title")).replace("`", ""), text, b["line"])
            if b["kind"] == "fence":
                self.assertEqual(text_of(markdown.render(b)), "\n".join(src[b["line"]:b["end"] - 1]) + "\n")

    def test_table_cells_carry_their_column_for_narrow_screens(self):
        """휴대 전화 폭에서는 행을 칸마다 쌓고 칸 앞에 머리줄의 글을 붙인다(static/book.css 의 .sheet)."""
        tables = [b for b in self.blocks if b["kind"] == "table"]
        cells = [a for t, a in self.page.order if t in ("td", "th") and a.get("scope") != "col"]
        self.assertEqual(len(cells), sum(len(r) for b in tables for r in b["rows"]))
        self.assertTrue(all("data-label" in a for a in cells))
        self.assertIn(' data-label="꼴"', self.html)
        css = build.read_text(os.path.join(build.STATIC, "book.css"))
        narrow = css[css.index("/* 문서 한 벌: 코어 문법 치트북"):css.index("/* 문서 한 벌: AI용 작성법")]
        # 결정 270: 720px 미만에서 쌓고, 머리줄은 화면에서만 숨긴다(display: none 이 아니어서 읽는 기계에는 그대로다)
        self.assertIn("@media (max-width: 719px) {\n  .sheet .tb thead { position: absolute;", narrow)
        self.assertNotIn("display: none", re.search(r"\.sheet \.tb thead \{[^}]*\}", narrow).group(0))
        self.assertIn(".sheet .tb td::before { content: attr(data-label)", narrow)
        self.assertNotIn("data-label", build.read_text(os.path.join(build.SITE, "ch05.html")))   # 장은 그대로다

    def test_wrong_claims_stop_the_build(self):
        bad = [
            # 통과하는 상자를 실패라고 함
            ("검사: 통과합니다(종료 코드 0).\n\n```\ndefine has_stock",
             "검사: 실패합니다(종료 코드 1). `무엇`\n\n```\ndefine has_stock", "종료 코드"),
            # 인용한 오류가 출력에 없음
            ("`알 수 없는 절: outsides`", "`알 수 없는 절: outside`", "인용한 오류"),
            # 종료 코드가 다름
            ("검사: 실패합니다(종료 코드 1). `빈칸:", "검사: 읽지 못합니다(종료 코드 2). `빈칸:", "종료 코드"),
            # 상자를 바꿔 결과가 달라짐
            ("      expect: o2.state equals Cancelled", "      expect: o2.state equals Paid", "종료 코드"),
            # '검사:' 줄의 꼴이 틀림
            ("검사: 통과합니다(종료 코드 0).\n\n## 8.", "검사: 통과.\n\n## 8.", "꼴"),
            # 통과에 오류를 인용함
            ("검사: 통과합니다(종료 코드 0).\n\n## 8.", "검사: 통과합니다(종료 코드 0). `x`\n\n## 8.", "인용하지"),
        ]
        for old, new, why in bad:
            with self.subTest(new=new[:40]), self.assertRaises(build.BuildError) as cm:
                self.build_with(self.replaced(old, new))
            self.assertIn(why, str(cm.exception))

    def test_every_box_needs_a_claim_and_a_recipe(self):
        cases = [
            # 상자 뒤에 '검사:' 줄이 없음
            (self.replaced("\n\n검사: 통과합니다(종료 코드 0).\n\n```\ndefine has_stock", "\n\n```\ndefine has_stock"),
             "'검사:' 줄이 없습니다"),
            # 상자 없는 '검사:' 줄
            (self.replaced("## 3. 범위 파일\n\n", "## 3. 범위 파일\n\n검사: 통과합니다(종료 코드 0).\n\n"), "상자 바로 뒤에만"),
            # 조판 지시서에 없는 상자
            (self.replaced("## 3. 범위 파일\n\n", "## 3. 범위 파일\n\n```\nworld tiny\n```\n\n검사: 통과합니다(종료 코드 0).\n\n"),
             "맞는 항목이 0개"),
            # 조판 지시서의 항목에 맞는 상자가 없음
            (self.replaced("```\noutsides\n  none\n```\n\n검사: 읽지 못합니다(종료 코드 2). `알 수 없는 절: outsides`\n\n", ""),
             "맞는 상자가 0개"),
        ]
        for text, why in cases:
            with self.subTest(why=why), self.assertRaises(build.BuildError) as cm:
                self.build_with(text)
            self.assertIn(why, str(cm.exception))

    def test_recipe_is_strict(self):
        ex = json.loads(json.dumps(self.recipe["examples"]))
        bad = []
        e = json.loads(json.dumps(ex)); e[3]["replace"] = "outside\n  nothing"; bad.append(("examples", e, "0번"))
        e = json.loads(json.dumps(ex)); e[0]["before"] = "x"; bad.append(("examples", e, "하나만"))
        e = json.loads(json.dumps(ex)); e[0]["into"] = "log"; bad.append(("examples", e, "into"))
        e = json.loads(json.dumps(ex)); e[0]["line"] = 45; bad.append(("examples", e, "line"))
        own = next(k for k, x in enumerate(ex) if "whole" in x)
        e = json.loads(json.dumps(ex)); e[own]["whole"] = "x"; bad.append(("examples", e, "whole 의 값은 true"))
        e = json.loads(json.dumps(ex)); del e[own]["base"]["world"]; bad.append(("examples", e, "world"))
        bad.append(("file", "grammar.html", "cheatsheet.html"))
        for key, value, why in bad:
            with self.subTest(key=key, why=why), self.assertRaises(build.BuildError) as cm:
                self.build_with(**{key: value})
            self.assertIn(why, str(cm.exception))

    def test_boxes_of_other_examples_name_their_base_on_the_colophon(self):
        """주문 접수에 없는 꼴(reactions 표, 함수, 결정표)의 상자는 항목이 적은 예시에 넣고, 판에 그 진술을 적는다."""
        own = [ex["base"]["dir"] + "/" + ex["base"]["feature"] for ex in self.recipe["examples"] if "base" in ex]
        self.assertEqual([p.rsplit("/", 1)[1] for p in own], ["issue_ticket.goethe", "delivery.goethe", "discount.goethe"])
        colophon = self.html.split('id="colophon"', 1)[1]
        self.assertEqual(re.findall(r'상자를 넣은 진술 · <code[^>]*>([^<]+)</code>', colophon),
                         ["goethe-lang/prototype/place_order.goethe"] + own)

    def test_arithmetic_idioms_are_checked(self):
        """자주 쓰는 셈의 표(짝수, 배수로 내림, 백분율)의 식과 값은 상자의 불변식으로 적혀 있고, 값을 바꾸면 빌드가 멈춘다."""
        rows = next(b for b in self.blocks if b["kind"] == "table" and "price</code>가 12345" in b["head"][-1])["rows"]
        box = next(b["text"] for b in self.blocks if b["kind"] == "fence" and "remainder of 12345" in b["text"])
        for row in rows[1:]:
            self.assertIn(f"({text_of(row[1]).replace('price', '12345')}) equals {row[2]}", box)
        self.assertIn("(remainder of 12345 by 2) equals 1", box)
        for old, new in (("equals 12300", "equals 12400"), ("equals 1235", "equals 1234"), ("equals 1200", "equals 1300")):
            with self.subTest(new=new), self.assertRaises(build.BuildError) as cm:
                self.build_with(self.replaced(old + "\n", new + "\n"))
            self.assertIn("종료 코드", str(cm.exception))

    def test_document_syntax(self):
        ok = markdown.document("# 제목\n\n글.\n\n## 1. 하나\n\n글.\n\n## 2. 둘\n\n```\nx\n```\n")
        self.assertEqual([b["kind"] for b in ok], ["title", "paragraph", "section", "paragraph", "section", "fence"])
        self.assertEqual(markdown.render(ok[2]), '<h2 id="s1"><span class="no">1.</span> 하나</h2>')
        for text, line, what in [("## 1. 하나\n", 1, "'# <제목>'"), ("# 제목\n\n## 2. 둘\n", 3, "차례로"),
                                 ("# 제목\n\n## 하나\n", 3, "절 머리"), ("# 제목\n\n## 1. 하나\n글\n", 4, "빈 줄"),
                                 ("# 제목\n\n### 소제목\n", 3, "제목"), ("# 제목\n\n# 또 제목\n", 3, "제목")]:
            with self.subTest(text=text), self.assertRaises(markdown.MarkdownError) as cm:
                markdown.document(text)
            self.assertEqual(cm.exception.line, line)
            self.assertIn(what, cm.exception.what)

    def test_glyphs_are_all_in_the_committed_fonts(self):
        counts = build.check_glyphs({"cheatsheet.html": self.html}, {}, {})
        self.assertGreater(counts["본문"], 300)

    def test_cover_links_the_page(self):
        cover = build.read_text(os.path.join(build.SITE, "index.html"))
        self.assertIn('<a href="cheatsheet.html">코어 문법 치트북</a>', cover)


GUIDE_AI = build.GUIDE_AI


def guide_pieces(text):
    """원고를 변환기 없이 줄의 꼴로만 읽어, 지면에 차례로 있어야 할 글 조각을 돌려준다(변환기와 따로 선 시험의 잣대).

    [(종류, 줄 번호, 글)]. 종류는 line(쪽 머리, 절 머리, 문단, 목록 항목), cell(표의 칸), fence(코드 블록의 안),
    marker(표지 주석)다. 머리와 목록의 표지('# ', '- ', '<n>. ')는 글에서 뺀다. 절 머리의 번호는 지면에 찍히므로 둔다."""
    out, lines, i = [], text.split("\n"), 0
    while i < len(lines):
        raw, s, no = lines[i], lines[i].strip(), i + 1
        i += 1
        if s.startswith("```"):
            j, ind = i, len(raw) - len(raw.lstrip())
            while lines[j].strip() != "```":
                j += 1
            out.append(("fence", no, "\n".join(ln[ind:] for ln in lines[i:j]) + "\n"))
            i = j + 1
        elif not s:
            continue
        elif s.startswith("<!--"):
            out.append(("marker", no, s))
        elif s.startswith("|"):
            if not set(s) <= set("|- "):
                out += [("cell", no, c.strip()) for c in s[1:-1].split("|")]
        else:
            out.append(("line", no, re.match(r"^(?:# |## |- |\d+\. )?(.*)$", s).group(1)))
    return out


def plain(text):
    """원고의 글에서 인라인의 표지(백틱과 강조의 '**')만 뺀 것. 지면의 textContent 와 견준다."""
    return text.replace("`", "").replace("**", "")


def one_doc(body):
    """넓힌 구문으로 읽을 작은 문서. body 의 첫 줄이 3행이다."""
    return "# 제목\n\n" + body + "\n"


class ExtendedMarkdownTest(unittest.TestCase):
    """넓힌 구문(PG-14): guide-ai.md 가 쓰는 목록, 번호 목록, 딸린 블록, 강조, 언어 표시, 표지 주석. 모르는 구문에서는 멈춘다."""

    def test_extended_syntax_in_a_small_document(self):
        text = one_doc("글 **굵게** 와 **`코드`는** 끝.\n\n- 하나\n- 둘\n\n  | 가 | 나 |\n  | --- | --- |\n  | 1 | 2 |\n\n"
                       "  - 안\n- 셋\n\n1. 첫\n2. 둘째\n\n<!-- generated: x-y -->\n| a | b |\n| --- | --- |\n| 1 | 2 |\n"
                       "<!-- /generated -->\n\n```python\nx = '가'\n```\n\n<!-- goethe-output -->\n```\nok\n```")
        b = markdown.document(text, extended=True)
        self.assertEqual([x["kind"] for x in b],
                         ["title", "paragraph", "list", "list", "marker", "table", "marker", "fence", "marker", "fence"])
        self.assertEqual(markdown.render(b[1]),
                         '<p>글 <strong>굵게</strong> 와 <strong><code translate="no">코드</code>는</strong> 끝.</p>')
        items = b[2]["items"]
        self.assertEqual([it["text"] for it in items], ["하나", "둘", "셋"])
        self.assertEqual([x["kind"] for x in items[1]["blocks"]], ["table", "list"])
        self.assertEqual([it["line"] for it in items], [5, 6, 13])
        self.assertEqual([x["line"] for x in items[1]["blocks"]], [8, 12])     # 딸린 블록도 원고의 줄 번호를 지킨다
        self.assertFalse(b[2]["ordered"])
        self.assertTrue(b[3]["ordered"])
        # 딸린 블록이 있는 목록은 CommonMark 의 느슨한 목록이다. 항목마다 글을 문단으로 찍는다. 딸린 목록은 빽빽한 목록이다
        self.assertEqual((b[2]["loose"], b[3]["loose"], items[1]["blocks"][1]["loose"]), (True, False, False))
        r = markdown.render(b[2])
        self.assertTrue(r.startswith("<ul>\n<li><p>하나</p></li>\n<li><p>둘</p><div class=\"scroll\"><table"))
        self.assertIn("</table></div><ul>\n<li>안</li>\n</ul></li>\n<li><p>셋</p></li>\n</ul>", r)
        self.assertEqual(markdown.render(b[3]), "<ol>\n<li>첫</li>\n<li>둘째</li>\n</ol>")
        self.assertEqual(markdown.render(b[4]), "")   # 표지 주석은 찍지 않는다
        self.assertEqual(b[7]["lang"], "python")
        self.assertEqual(markdown.render(b[7]),     # 언어 표시는 찍지 않고, 한글이 든 상자에는 lang="en" 을 달지 않는다
                         '<div class="scroll"><pre class="code" translate="no"><code>x = \'가\'\n</code></pre></div>')
        self.assertIn('<pre class="code" lang="en" translate="no">', markdown.render(b[9]))

    def test_strong_follows_the_flanking_rule(self):
        ok = {"**가**": "<strong>가</strong>", "**가.** 나": "<strong>가.</strong> 나",
              "가**나**다": "가<strong>나</strong>다", "**`a`와 `b`.**": None}
        for text, want in ok.items():
            with self.subTest(text=text):
                got = markdown.inline(text, 1, strong=True)
                if want:
                    self.assertEqual(got, want)
                self.assertEqual(text_of(got), plain(text))
        bad = [("가 *나* 다", "강조(*)"), ("***가***", "강조(*)"), ("**가", "닫지 않은 강조"), ("가 ** 나**", "붙지 않았습니다"),
               ("**가 **", "붙지 않았습니다"), ("****", "강조(*)")]
        for text, what in bad:
            with self.subTest(text=text), self.assertRaises(markdown.MarkdownError) as cm:
                markdown.inline(text, 7, strong=True)
            self.assertEqual(cm.exception.line, 7)
            self.assertIn(what, cm.exception.what)
        with self.assertRaises(markdown.MarkdownError):
            markdown.inline("**가**", 1)   # 넓히지 않은 변환기는 강조를 모른다
        # 기호(→)를 구두점으로 치는지가 CommonMark 0.31 과 GFM 0.29 에서 다르다. 두 판의 읽기가 갈리면 멈춘다
        for text in ("→**(a)**", "**(a)**→"):
            with self.subTest(text=text), self.assertRaises(markdown.MarkdownError) as cm:
                markdown.inline(text, 1, strong=True)
            self.assertIn("판마다", cm.exception.what)
        self.assertEqual(markdown.inline("→ **(a)**", 1, strong=True), "→ <strong>(a)</strong>")
        self.assertEqual(markdown.inline("`https://x.com` 에서", 1, strong=True),   # 인라인 코드 안의 주소는 링크가 아니다
                         '<code lang="en" translate="no">https://x.com</code> 에서')
        with self.assertRaises(markdown.MarkdownError):
            markdown.document("# T #\n", extended=True)

    def test_unknown_extended_syntax_fails_with_its_line(self):
        cases = [
            ("* 별표 목록", 3, "목록"), ("+ 더하기 목록", 3, "목록"), ("### 소제목", 3, "제목"), ("> 인용", 3, "인용"),
            ("- 하나\n이어진 글", 4, "항목은 한 줄"), ("- 하나\n\n- 둘", 5, "빈 줄"), ("- 하나\n1. 번호", 4, "항목은 한 줄"),
            ("1. 하나\n3. 셋", 4, "1부터"), ("2. 둘", 3, "1부터"), ("- 하나\n  들인 글", 4, "빈 줄 하나 뒤에"),
            ("- 하나\n\n    네 칸 들인 글", 5, "줄 머리의 공백"), ("- 하나\n\n  ## 1. 절", 5, "제목"),
            ("- 하나\n\n  <!-- /generated -->", 5, "목록 안에"),
            ("<!-- generated: a -->\n<!-- generated: b -->\n<!-- /generated -->", 4, "다시 엽니다"),
            ("<!-- /generated -->", 3, "열지 않은"), ("<!-- generated: a -->\n글", 3, "닫지 않았습니다"),
            ("<!-- generated: a -->\n\n## 1. 절\n\n<!-- /generated -->", 5, "절이 바뀝니다"),
            ("<!-- goethe-output -->\n글", 4, "코드 블록"), ("<!-- 아무 주석 -->", 3, "모르는 표지"),
            ("<b>굵게</b>", 3, "HTML"), ("[링크](x)", 3, "링크"), ("```Python\nx\n```", 3, "언어 표시"),
            ("```python goethe\nx\n```", 3, "언어 표시"), ("| a |\n| --- |\n| 1 |\n- 붙은 목록", 6, "빈 줄"),
            ("- 하나\n\n  - 안\n\n  - 안의 둘", 7, "빈 줄"),
            # 항목의 글이 다른 블록의 꼴이면 CommonMark 는 항목 안의 블록으로 읽는다
            ("- # 제목", 3, "제목"), ("- - 하위", 3, "목록"), ("- + 하위", 3, "목록"), ("- 1. 하위", 3, "번호 목록"),
            ("- 1) 하위", 3, "번호 목록"), ("1. - 하위", 3, "목록"), ("- ---", 3, "가로줄"), ("- - -", 3, "가로줄"),
            ("- ```", 3, "코드 블록"), ("- 하나\n\n  - ---", 5, "가로줄"),
            # 번호 목록의 딸린 블록은 표지 너비(세 칸)만큼 들인다. 두 칸이면 CommonMark 에서 목록 밖의 글이다
            ("1. 하나\n\n  딸린 글", 5, "줄 머리의 공백"), ("1. 하나\n   이어진 글", 4, "3칸"),
            # 차분 시험(cmark-gfm 과 견줌)이 찾은 것: 빈 줄이 둘 이상이어도 같은 꼴의 항목이면 한 목록이고,
            # 세 칸까지 들인 ``` 와 더 긴 백틱은 코드 블록을 닫는다
            ("- 하나\n\n\n- 둘", 6, "빈 줄"), ("```\nx\n  ```\ny\n```", 5, "닫는 줄"), ("```\nx\n````\n```", 5, "닫는 줄"),
            ("```\nx\n``` \n```", 5, "닫는 줄"),
            # 두 번째 검토가 찾은 것: 글자 관문(탭, 제어 문자, 띄어쓰기 밖의 공백, 공백만 있는 줄), 자동 링크, 제목 끝의 '#'
            ("-\tx", 3, "탭"), ("```\n\tx\n```", 4, "탭"), ("- a\r- b", 3, "U+000D"), ("x\x00y", 3, "U+0000"),
            ("가\x85**a**", 3, "U+0085"), ("가\u2028나", 3, "U+2028"), ("| \xa0**a** |\n| --- |", 3, "U+00A0"),
            ("- a\n- b\n\n  \u3000", 6, "U+3000"), ("- a\n\n  \n- b", 5, "공백만"),
            ("**https://x.com**에서 받는다.", 3, "자동 링크"), ("www.x.com 에서", 3, "자동 링크"), ("a@b.co 로", 3, "자동 링크"),
            ("me@.example 로", 3, "자동 링크"), ("```\n```", 3, "빈 코드 블록"),
            ("## 1. 절 ##", 3, "제목 끝"), ("⹃**「b」**", 3, "판마다"),
        ]
        for body, line, what in cases:
            with self.subTest(body=body), self.assertRaises(markdown.MarkdownError) as cm:
                markdown.document(one_doc(body), extended=True)
            self.assertEqual(cm.exception.line, line)
            self.assertIn(what, cm.exception.what)

    def test_item_blocks_are_indented_by_the_marker_width(self):
        b = markdown.document(one_doc("1. 하나\n\n   딸린 글\n2. 둘"), extended=True)[1]
        self.assertEqual([(it["text"], [x["kind"] for x in it["blocks"]]) for it in b["items"]],
                         [("하나", ["paragraph"]), ("둘", [])])
        self.assertEqual(markdown.render(b), "<ol>\n<li><p>하나</p><p>딸린 글</p></li>\n<li><p>둘</p></li>\n</ol>")
        with self.assertRaises(markdown.MarkdownError) as cm:   # 들이지 않은 줄은 항목의 밖이라 상자가 닫히지 않는다
            markdown.document(one_doc("- 하나\n\n  ```\nx\n  ```"), extended=True)
        self.assertEqual((cm.exception.line, cm.exception.what), (5, "닫지 않은 코드 블록"))

    def test_table_labels_keep_the_words_of_the_header(self):
        """좁은 화면의 칸 머리(data-label)는 머리줄이 찍힌 글 그대로다. 인라인 코드 안의 '**' 도 지우지 않는다."""
        b = markdown.document(one_doc("| `a**b` | **굵게** | `x<y` |\n| --- | --- | --- |\n| 1 | 2 | 3 |"), extended=True)[1]
        self.assertEqual(b["labels"], ["a**b", "굵게", "x<y"])
        self.assertIn('data-label="x&lt;y"', markdown.render(b, labels=True))

    def test_wide_fences_are_marked_and_tokens_stay_whole(self):
        """판면(34em, 612px)에는 고정폭 87칸이 든다. 그보다 긴 줄이 있는 코드 상자만 넓은 창에서 방주 자리까지 넓히려고 표시한다.
        표 칸의 코드에서는 자리(<변수>)와 옵션(--json)이 줄 끝에서 갈라지지 않게 싼다. 글은 그대로다(PG-22)."""
        def fence(line):
            return markdown.render(markdown.document(one_doc("```\n짧은 줄\n" + line + "\n```"))[1])
        for line, wide in (("x" * 87, False), ("x" * 88, True), ("가" * 43 + "x", False), ("가" * 44, True)):   # 전각은 두 칸
            with self.subTest(line=line[:3], columns=len(line)):
                self.assertTrue(fence(line).startswith('<div class="scroll wide"><pre' if wide else '<div class="scroll"><pre'), fence(line)[:60])
                self.assertEqual(text_of(fence(line)), "짧은 줄\n" + line + "\n")
        h = markdown.render(markdown.document(one_doc("| 명령 | 뜻 |\n| --- | --- |\n| `diff <옛 것> <새 것> --json` | --글 |"))[1], labels=True)
        self.assertEqual(re.findall(r'<span class="nb">(.*?)</span>', h), ["&lt;옛 것&gt;", "&lt;새 것&gt;", "--json"])   # 코드 안에서만
        self.assertIn("diff <옛 것> <새 것> --json", text_of(h))
        css = build.read_text(os.path.join(build.STATIC, "book.css"))
        self.assertIn(".sheet .tb code .nb { white-space: nowrap; }", css)   # 접은 표의 .nb(PG-21)와 다른 규칙이다
        # 장의 표(labels 없음)는 휴대 전화 폭에서 쌓지 않고 좁힌다(PG-23, 결정 348): 자리와 옵션에 더해 첫 칸의 열한 칸 안쪽 코드도 싼다
        b = markdown.document(one_doc("| 단어 | 뜻 |\n| --- | --- |\n| `more than 3` | `more than 3` |\n| `at most 1 now` | `--walks 0` |\n| `x < y` | `for every <이름>.<칸> <수>` |"))[1]
        h = markdown.render(b)
        self.assertEqual(re.findall(r'<th scope="row">(.*?)</th>', h),
                         ['<code lang="en" translate="no"><span class="nb">more than 3</span></code>', '<code lang="en" translate="no">at most 1 now</code>',
                          '<code lang="en" translate="no"><span class="nb">x &lt; y</span></code>'])
        self.assertEqual(re.findall(r'<td>(.*?)</td>', h)[:2],
                         ['<code lang="en" translate="no">more than 3</code>', '<code lang="en" translate="no"><span class="nb">--walks</span> 0</code>'])
        self.assertEqual(re.findall(r'<span class="nb">(.*?)</span>', re.findall(r'<td>(.*?)</td>', h)[2]), ["&lt;이름&gt;.&lt;칸&gt;", "&lt;수&gt;"])   # 점으로 이은 자리는 한 이름이다
        self.assertEqual(text_of(h), "단어뜻more than 3more than 3at most 1 now--walks 0x < yfor every <이름>.<칸> <수>")   # 글은 그대로다
        for part in ("more than 3</span>", "&lt;이름&gt;.&lt;칸&gt;"):
            self.assertNotIn(part, markdown.render(b, labels=True))   # 문서 한 벌은 그대로다: 좁은 화면에서 행을 쌓는다
        chapter = build.read_text(os.path.join(build.SITE, "ch04.html"))
        names = re.findall(r'<th scope="row"><code[^>]*><span class="nb">([^<]*)</span></code></th>', chapter)
        self.assertEqual(names, ["at least 3", "more than 3", "at most 3", "since guard"])
        narrow = css[css.index("@media (max-width: 639px) {\n  .prose:not(.sheet) > .scroll > .tb"):]
        narrow = narrow[:narrow.index("\n}")]
        for rule in (":is(th, td):not(:last-child) { padding-right: 10px; }", "code { white-space: normal; overflow-wrap: break-word; }", "code .nb { white-space: nowrap; }"):
            self.assertIn(".prose:not(.sheet) > .scroll > .tb:not(.imprint) " + rule, narrow)
        # 생애 주기 표의 칸은 코드가 접히게 두지만, 표 안의 한국어 글(결과, 이름 풀이, 읽으면서 물을 것)은 본문처럼 어절에서 접는다
        rule = 'table.lc td[lang="ko"] { word-break: keep-all; }'
        self.assertIn(rule, css)
        self.assertGreater(css.index(rule), css.index("table.lc th, table.lc td {"))
        # 표의 첫 칸이 이름이 아니라 문장이면(60칸 넘음) 표시한다. 언어 안내서의 양식은 짧은 이름만 한 줄로 둔다
        for head, long in (("가" * 30, False), ("가" * 31, True), ("`" + "x" * 60 + "`", False)):
            with self.subTest(head=head[:6], columns=len(head)):
                h = markdown.render(markdown.document(one_doc(f"| 이름 | 뜻 |\n| --- | --- |\n| {head} | 나 |"))[1], labels=True)
                self.assertEqual('<th scope="row" class="long"' in h, long, h)
        self.assertIn('@media (min-width: 720px) { .language .tb th[scope="row"]:not(.long) { white-space: nowrap; } }', css)

    def test_without_extended_the_document_and_the_chapter_are_unchanged(self):
        """치트북(document)과 장(parse)은 넓힌 구문을 읽지 않는다. 전처럼 모르는 구문에서 멈춘다."""
        for body, what in [("- 목록", "목록"), ("1. 번호", "번호 목록"), ("가 **굵게** 나", "강조(*)"),
                           ("```python\nx\n```", "언어 표시"), ("<!-- /generated -->", "모르는 구문")]:
            with self.subTest(body=body), self.assertRaises(markdown.MarkdownError) as cm:
                markdown.document(one_doc(body))
            self.assertIn(what, cm.exception.what)
            with self.subTest(chapter=body), self.assertRaises(markdown.MarkdownError) as cm:
                _t, first, lines = markdown.chapter(one_chapter(body), 5)
                markdown.parse(lines, first)
            self.assertIn(what, cm.exception.what)
        with self.assertRaises(markdown.MarkdownError):
            markdown.document(build.read_text(GUIDE_AI))   # guide-ai.md 는 넓힌 구문이 있어야 읽힌다


class GuideTest(unittest.TestCase):
    """AI용 작성법(PG-14): goethe-lang/docs/guide-ai.md 를 고치지 않고 그대로 site/guide-ai.html 한 쪽으로 찍는다."""

    @classmethod
    def setUpClass(cls):
        cls.text = build.read_text(GUIDE_AI)
        cls.out = build.build_guides()
        cls.html = cls.out["guide-ai.html"].decode("utf-8")
        cls.page = page(cls.html)
        cls.blocks = markdown.document(cls.text, extended=True)
        cls.pieces = guide_pieces(cls.text)

    def replaced(self, old, new):
        self.assertEqual(self.text.count(old), 1, old)
        return self.text.replace(old, new)

    def test_builds_one_page_and_matches_the_committed_site(self):
        self.assertEqual(list(self.out), ["guide-ai.html"])
        self.assertEqual(build.read_bytes(os.path.join(build.SITE, "guide-ai.html")), self.out["guide-ai.html"])
        self.assertEqual(build.build_guides(), self.out)   # 두 번 찍어 같은 바이트

    def test_page_is_well_formed_and_asks_only_its_own_origin(self):
        self.assertEqual(self.page.errors, [])
        self.assertEqual(self.page.stack, [])
        refs = [v for a in self.page.attrs for k, v in a.items() if k in ("href", "src")]
        sections = [b["number"] for b in self.blocks if b["kind"] == "section"]
        self.assertEqual(sections, [str(n) for n in range(1, 12)])
        self.assertEqual(sorted(set(refs)), sorted(["#colophon", "./", "fonts/GoetheMono-Regular.woff2", "static/book.css"]
                                                   + ["#guide", "static/icon.svg", "static/reading.js", "workshop.html"]
                                                   + [f"#s{n}" for n in sections]))
        self.assertNotIn("book.js", self.html)
        self.assertIn("<title>Goethe 작성 지침: AI를 위한 문서 · Goethe 가제본</title>", self.html)
        self.assertIn('<a class="ch" href="#guide">Goethe 작성 지침: AI를 위한 문서</a>', self.html)   # 면주
        self.assertIn('<article class="wrap prose sheet guide" id="guide"', self.html)

    def test_reads_the_whole_manuscript_as_it_is(self):
        """원고 전부(1행부터 끝까지)를 읽고, 판의 해시가 원고 파일의 것이다. 원고는 청탁서가 싣는 것과 같은 파일이다."""
        last = len(self.text.rstrip("\n").split("\n"))
        self.assertIn(f'data-src="goethe-lang/docs/guide-ai.md:1-{last}"', self.html)
        self.assertIn(f"guide-ai.md</code> 1–{last}행 (파일의 sha256 <code lang=\"en\" translate=\"no\">"
                      f"{build.sha256(build.read_bytes(GUIDE_AI))[:12]}</code>)", self.html)
        brief = json.loads(build.read_bytes(os.path.join(build.ENGINE_DIR, "brief.json")))
        self.assertEqual(brief["guide"]["text"], self.text)

    def test_every_block_is_on_the_page_word_for_word_and_in_order(self):
        """원문의 문단, 목록의 항목, 표의 칸, 코드 블록이 모두 그 쪽에 낱말까지 같게, 원고의 차례로 있다(완료 조건 2).

        잣대는 변환기가 아니라 원고의 줄이다(guide_pieces). 바뀌는 것은 HTML 의 꼴(백틱과 '**' 가 태그가 됨)뿐이다."""
        text, pos = self.page.texts["guide"], 0
        for kind, no, piece in self.pieces:
            if kind == "marker":
                continue
            want = piece if kind == "fence" else plain(piece)
            at = text.find(want, pos)
            self.assertGreaterEqual(at, 0, f"{no}행: {want[:60]!r}")
            pos = at + len(want)
        # 더한 글, 두 번 찍힌 글도 없다: 차례와 판을 뺀 본문의 글이 원고의 조각을 이은 것과 같다(띄어쓰기와 줄바꿈만 빼고 견줌)
        body = self.html[self.html.index("</nav>") + len("</nav>"):self.html.index('<footer class="colophon"')]
        want = "".join(p if k == "fence" else plain(p) for k, _n, p in self.pieces if k != "marker")
        title = plain(self.pieces[0][2])   # 쪽 머리는 차례 앞에 있다
        self.assertEqual("".join(text_of(body).split()), "".join(want[len(title):].split()))
        kinds = [k for k, _n, _p in self.pieces]
        lis = sum(1 for t, _a in self.page.order if t == "li")
        toc = sum(1 for b in self.blocks if b["kind"] == "section")
        list_lines = sum(1 for k, no, p in self.pieces if k == "line" and re.match(r"^\s*(- |\d+\. )", self.text.split("\n")[no - 1]))
        self.assertEqual(lis - toc, list_lines)
        cells = sum(1 for t, a in self.page.order if t in ("th", "td"))
        self.assertEqual(cells, kinds.count("cell"))
        self.assertEqual(sum(1 for t, _a in self.page.order if t == "pre"), kinds.count("fence"))
        self.assertEqual(self.html.count("<strong>"), self.text.count("**") // 2)
        self.assertEqual((kinds.count("fence"), kinds.count("cell") > 200, list_lines > 50), (5, True, True))

    def test_bold_spans_are_the_manuscript_s(self):
        """굵게 찍힌 글이 원고의 '**' 사이의 글과 하나씩 같다(자리가 어긋나면 실패한다)."""
        want = [plain(m) for k, _n, p in self.pieces if k in ("line", "cell") for m in re.findall(r"\*\*(.+?)\*\*", p)]
        got = [text_of(m) for m in re.findall(r"<strong>(.*?)</strong>", self.html)]
        self.assertEqual(got, want)
        self.assertEqual(len(got), 21)

    def test_words_of_each_block_are_not_changed(self):
        """블록마다 찍은 글이 원고의 글과 같다(MarkdownTest 와 같은 꼴). 항목의 글은 딸린 블록까지 함께 본다."""
        src = self.text.split("\n")

        def check(b):
            if b["kind"] == "paragraph":
                self.assertEqual(text_of(markdown.render(b)), plain(b["text"]), b["line"])
            if b["kind"] == "fence":
                self.assertEqual(text_of(markdown.render(b)), "\n".join(src[b["line"]:b["end"] - 1]) + "\n")
            if b["kind"] == "list":
                for it in b["items"]:
                    self.assertTrue(src[it["line"] - 1].lstrip().endswith(it["text"]), it["line"])
                    self.assertEqual(text_of(it["html"]), plain(it["text"]), it["line"])
                    for c in it["blocks"]:
                        check(c)
        for b in self.blocks:
            check(b)

    def test_item_blocks_stay_inside_their_item(self):
        """5절의 항목 '함의와 구간은' 에 딸린 표와 목록이 그 항목의 li 안에 있다."""
        start = self.html.index("<li><p>함의와 구간은")
        end = self.html.index("<li><p><code lang=\"en\" translate=\"no\">or</code>, ", start)
        inner = self.html[start:end]
        self.assertIn('<table class="tb" aria-labelledby="s5">', inner)
        self.assertIn("<ul>\n<li><code lang=\"en\" translate=\"no\">whenever</code>의 조건과 결과", inner)
        self.assertTrue(inner.rstrip().endswith("</ul></li>"))
        # 그 목록(guide-ai.md 208–255행)은 CommonMark 의 느슨한 목록이라 항목마다 글이 문단이다. 다른 목록은 빽빽하다
        lists = [b for b in self.blocks if b["kind"] == "list"]
        self.assertEqual([b["line"] for b in lists if b["loose"]], [208])
        self.assertEqual(sum(1 for b in lists if not b["loose"]), 7)

    def test_markers_are_not_printed(self):
        """표지 주석은 낱말이 아니라 문서를 검사하는 도구의 표지다. 지면에 찍지 않고 판에 그 줄 수를 적는다."""
        markers = [p for k, _n, p in self.pieces if k == "marker"]
        self.assertEqual(len(markers), 4)
        for m in markers:
            self.assertNotIn(m, self.html)
        self.assertNotIn("generated", self.page.texts["guide"])
        self.assertIn("원고의 표지 주석 4줄은", self.html)
        self.assertNotIn(">python<", self.html)   # 코드 블록의 언어 표시도 찍지 않는다

    def test_bold_inline_code_uses_the_bold_monospace(self):
        """강조 안의 인라인 코드는 GitHub 처럼 굵게 찍힌다. code 의 굵기(400)를 이 쪽의 양식이 덮는다."""
        css = build.read_text(os.path.join(build.STATIC, "book.css"))
        self.assertIn(".guide strong code { font-weight: 700; }", css)
        self.assertIn('src: url("../fonts/GoetheMono-Bold.woff2") format("woff2");\n  font-weight: 700;', css)
        self.assertIn("<strong><code", self.html)

    def test_unknown_syntax_stops_the_build_with_its_line(self):
        """모르는 구문을 넣은 원고에서 빌드가 그 줄을 알리고 멈춘다(완료 조건 3)."""
        cases = [
            ("## 2. 누가 무엇을 쓰는가\n", "## 2. 누가 무엇을 쓰는가\n\n### 소제목\n", 19, "제목"),
            ("- **숨기지 않는다.**", "* **숨기지 않는다.**", 14, "목록"),
            ("여기서 세 가지 원칙이 나온다.", "여기서 [세 가지](x) 원칙이 나온다.", 11, "링크"),
            ("여기서 세 가지 원칙이 나온다.", "여기서 *세 가지* 원칙이 나온다.", 11, "강조"),
            ("<!-- /generated -->\n\n검사를", "\n검사를", 378, "다시 엽니다"),
            ("<!-- /generated -->\n\n이 가운데", "\n이 가운데", 393, "절이 바뀝니다"),
            ("```python", "```py thon", 284, "언어 표시"),
        ]
        for old, new, line, what in cases:
            with self.subTest(new=new[:30]), self.assertRaises(build.BuildError) as cm:
                build.build_guides(guide_text=self.replaced(old, new))
            self.assertIn(f"goethe-lang/docs/guide-ai.md:{line}: ", str(cm.exception))
            self.assertIn(what, str(cm.exception))

    def test_the_page_follows_the_manuscript(self):
        """guide-ai.md 가 바뀌면 다음 빌드의 쪽도 따라 바뀐다. 커밋된 쪽은 낡은 것이 되어 build.py --check 가 잡는다."""
        text = self.replaced("여기서 세 가지 원칙이 나온다.", "여기서 세 가지 원칙이 나온다. 넷째는 없다.")
        got = build.build_guides(guide_text=text)["guide-ai.html"].decode("utf-8")
        self.assertIn("<p>여기서 세 가지 원칙이 나온다. 넷째는 없다.</p>", got)
        self.assertNotEqual(got.encode("utf-8"), build.read_bytes(os.path.join(build.SITE, "guide-ai.html")))
        self.assertNotIn(build.sha256(self.text.encode("utf-8"))[:12], got)

    def test_glyphs_are_all_in_the_committed_fonts(self):
        counts = build.check_glyphs({"guide-ai.html": self.html}, {}, {})
        self.assertGreater(counts["본문"], 400)
        self.assertGreater(counts["고정폭"], 100)

    def test_cover_links_the_page(self):
        cover = build.read_text(os.path.join(build.SITE, "index.html"))
        self.assertIn('<a href="guide-ai.html">AI용 작성법</a>', cover)
        self.assertLess(cover.index('href="cheatsheet.html"'), cover.index('href="guide-ai.html"'))


LANGUAGE_MD = sorted(fn for fn in os.listdir(build.LANGUAGE) if fn.endswith(".md"))


def language_texts():
    return {fn: build.read_text(os.path.join(build.LANGUAGE, fn)) for fn in LANGUAGE_MD}


class LanguageTest(unittest.TestCase):
    """언어 안내서(PG-16b): goethe-lang/docs/language/ 의 원고를 고치지 않고 파일마다 한 쪽으로 site/language/ 에 찍는다."""

    @classmethod
    def setUpClass(cls):
        cls.texts = language_texts()
        cls.out = build.build_language()
        cls.html = {k: v.decode("utf-8") for k, v in cls.out.items()}
        cls.pages = {k: page(v) for k, v in cls.html.items()}
        cls.order = [fn for fn, _l in build.language_contents(
            "README.md", markdown.document(cls.texts["README.md"], extended=True),
            {fn: markdown.document(t, extended=True)[0]["title"] for fn, t in cls.texts.items() if fn != "README.md"})[0]]

    @staticmethod
    def site_name(fn):
        return "language/" + ("index.html" if fn == "README.md" else fn[:-3] + ".html")

    def with_texts(self, **changes):
        t = dict(self.texts)
        for fn, (old, new) in changes.items():
            fn = fn.replace("_", "-") + ".md" if fn != "README" else "README.md"
            self.assertEqual(t[fn].count(old), 1, old)
            t[fn] = t[fn].replace(old, new)
        return t

    def test_builds_a_page_per_manuscript_file_and_matches_the_committed_site(self):
        """원고 파일마다 쪽이 하나다(완료 조건 6). 커밋된 site/ 와 같고, 두 번 찍어 같은 바이트다(완료 조건 7)."""
        self.assertEqual(sorted(self.out), sorted(self.site_name(fn) for fn in LANGUAGE_MD))
        self.assertEqual(len(self.out), 23)
        for name, data in self.out.items():
            self.assertEqual(build.read_bytes(os.path.join(build.SITE, *name.split("/"))), data, name)
        self.assertEqual(build.build_language(), self.out)
        on_disk = sorted("language/" + fn for fn in os.listdir(os.path.join(build.SITE, "language")))
        self.assertEqual(on_disk, sorted(self.out))   # 빌드가 찍지 않은 쪽이 남아 있지 않다

    def test_pages_are_well_formed_and_ask_only_their_own_origin(self):
        names = {self.site_name(fn)[len("language/"):] for fn in LANGUAGE_MD}
        for fn in LANGUAGE_MD:
            name = self.site_name(fn)
            p, h = self.pages[name], self.html[name]
            with self.subTest(fn=fn):
                self.assertEqual(p.errors, [])
                self.assertEqual(p.stack, [])
                refs = {v for a in p.attrs for k, v in a.items() if k in ("href", "src")}
                own = {"../static/book.css", "../fonts/GoetheMono-Regular.woff2", "#colophon", "./", "../",
                       "#language", "../static/icon.svg", "../static/reading.js", "../workshop.html"}
                odd = {r for r in refs if r not in own and r not in names and not re.fullmatch(r"#s\d+", r)}
                self.assertEqual(odd, set())
                self.assertNotIn("book.js", h)
                self.assertIn('<article class="wrap prose sheet guide language" id="language"', h)
                title = markdown.document(self.texts[fn], extended=True)[0]["title"]
                if fn == "README.md":
                    self.assertIn("<title>Goethe 언어 안내서 · Goethe 가제본</title>", h)
                    self.assertIn('<a href="../">차례</a>', h)   # 첫 쪽의 차례는 가제본의 차례(표지)
                else:
                    self.assertIn(f"<title>{html.escape(title, quote=False)} · Goethe 언어 안내서 · Goethe 가제본</title>", h)
                    self.assertIn(f'<span class="book">Goethe 언어 안내서 · </span><a class="ch" href="#language">{html.escape(title, quote=False)}</a>', h)
                    self.assertIn('<a href="./">안내서 차례</a>', h)    # 장에서는 안내서의 첫 쪽이다. 책의 차례와 이름이 다르다(PG-23)
                self.assertEqual(h.count(">차례</a>"), 1 if fn == "README.md" else 0)

    def test_every_block_is_on_its_page_word_for_word_and_in_order(self):
        """원문의 문단, 목록의 항목, 표의 칸, 코드 블록이 모두 그 쪽에 낱말까지 같게, 원고의 차례로 있다(완료 조건 6).

        잣대는 변환기가 아니라 원고의 줄이다(guide_pieces). 더한 글이나 두 번 찍힌 글도 없다(차례, 쪽 고리, 판을 뺀 본문)."""
        total = {"fence": 0, "cell": 0, "item": 0}
        for fn in LANGUAGE_MD:
            name, text = self.site_name(fn), self.texts[fn]
            h, p = self.html[name], self.pages[name]
            pieces = guide_pieces(text)
            with self.subTest(fn=fn):
                got, pos = p.texts["language"], 0
                for kind, no, piece in pieces:
                    want = piece if kind == "fence" else plain(piece)
                    at = got.find(want, pos)
                    self.assertGreaterEqual(at, 0, f"{fn}:{no}: {want[:60]!r}")
                    pos = at + len(want)
                body = h[h.index("</nav>") + len("</nav>"):h.index('<nav class="pager"')]
                want = "".join(pc if k == "fence" else plain(pc) for k, _n, pc in pieces)
                self.assertEqual("".join(text_of(body).split()), "".join(want[len(plain(pieces[0][2])):].split()))
                kinds = [k for k, _n, _p in pieces]
                blocks = markdown.document(text, extended=True)
                items = sum(1 for k, no, _p in pieces if k == "line" and re.match(r"^(- |\d+\. )", text.split("\n")[no - 1]))
                lis = sum(1 for t, _a in p.order if t == "li")
                self.assertEqual(lis - sum(1 for b in blocks if b["kind"] == "section"), items)
                self.assertEqual(sum(1 for t, _a in p.order if t in ("th", "td")), kinds.count("cell"))
                self.assertEqual(sum(1 for t, _a in p.order if t == "pre"), kinds.count("fence"))
                self.assertEqual(h.count("<strong>"), text.count("**") // 2)
                total["fence"] += kinds.count("fence")
                total["cell"] += kinds.count("cell")
                total["item"] += items
        self.assertEqual(total["fence"], 249)
        self.assertEqual(total["cell"], 1338)
        self.assertGreater(total["item"], 40)

    def test_contents_table_links_each_page_in_the_manuscript_s_order(self):
        """README.md 의 차례 표의 장 이름이 그 쪽으로 가는 고리다. 글은 원고 그대로이고, 표의 차례가 쪽 고리의 차례다."""
        h = self.html["language/index.html"]
        links = re.findall(r'<th scope="row" data-label="장"><a href="([^"]+)">([^<]+)</a></th>', h)
        self.assertEqual([f for f, _l in links], [self.site_name(fn)[len("language/"):] for fn in self.order])
        self.assertEqual(links[0], ("00-preface.html", "머리말"))
        self.assertEqual(links[-1], ("appendix-f-laws.html", "부록 바"))
        self.assertEqual(sorted(self.order), sorted(fn for fn in LANGUAGE_MD if fn != "README.md"))
        chain = ["README.md"] + self.order
        for k, fn in enumerate(chain):
            nav = re.search(r'<nav class="pager" aria-label="앞뒤 쪽">(.*?)</nav>', self.html[self.site_name(fn)]).group(1)
            prev = re.findall(r'rel="prev" href="([^"]+)"', nav)
            nxt = re.findall(r'rel="next" href="([^"]+)"', nav)
            self.assertEqual(prev, [self.site_name(chain[k - 1])[len("language/"):]] if k else [], fn)
            self.assertEqual(nxt, [self.site_name(chain[k + 1])[len("language/"):]] if k + 1 < len(chain) else [], fn)
        self.assertIn('<span class="dir">앞 쪽</span> 안내서 차례</a>', self.html["language/00-preface.html"])

    def test_check_lines_after_boxes_are_set_as_verdicts(self):
        """상자 바로 뒤의 '검사:' 문단만 판정 줄의 꼴(p.verdict)이다. 낱말은 원고 그대로다."""
        n = 0
        for fn in LANGUAGE_MD:
            blocks = markdown.document(self.texts[fn], extended=True)
            want = [plain(b["text"]) for k, b in enumerate(blocks) if b["kind"] == "paragraph" and b["text"].startswith("검사:")
                    and blocks[k - 1]["kind"] == "fence"]
            got = [text_of(m) for m in re.findall(r'<p class="verdict">(.*?)</p>', self.html[self.site_name(fn)])]
            self.assertEqual(got, want, fn)
            n += len(got)
        self.assertEqual(n, 192)
        self.assertNotIn('class="verdict">검사의', self.html["language/12-evidence.html"])

    def test_unknown_syntax_stops_the_build_with_its_file_and_line(self):
        cases = [
            ({"01_getting_started": ("## 1. 준비\n", "## 1. 준비\n\n### 소제목\n")}, "01-getting-started.md:7: ", "제목"),
            ({"02_vocabulary": ("# 2장. 어휘", "# 2장. [어휘](x)")}, "02-vocabulary.md:1: ", "링크"),
            ({"README": ("## 3. 함께 읽을 문서", "## 4. 함께 읽을 문서")}, "README.md:", "절 번호"),
        ]
        for changes, where, what in cases:
            with self.subTest(where=where), self.assertRaises(build.BuildError) as cm:
                build.build_language(self.with_texts(**changes))
            self.assertIn("goethe-lang/docs/language/" + where, str(cm.exception))
            self.assertIn(what, str(cm.exception))

    def test_contents_that_do_not_match_the_folder_stop_the_build(self):
        """차례 표와 폴더의 원고가 하나씩 맞지 않거나, 쪽 머리가 장 이름으로 시작하지 않으면 멈춘다."""
        row = "| 7장 | `07-invariants.md` | `always`와 `given` |\n"
        cases = [
            (self.with_texts(README=(row, "")), "차례 표에 없는 원고가 있습니다: 07-invariants.md"),
            (self.with_texts(README=(row, row + row)), "같은 파일이 두 번"),
            (self.with_texts(README=("`07-invariants.md`", "`07-invariant.md`")), "07-invariant.md 이 goethe-lang/docs/language 에 없습니다"),
            (self.with_texts(README=("`07-invariants.md`", "07-invariants.md")), "인라인 코드로"),
            (self.with_texts(**{"07_invariants": ("# 7장. 불변식", "# 칠장. 불변식")}), "장 이름 '7장' 로 시작하지 않습니다"),
            (self.with_texts(README=("| 장 | 파일 | 다루는 것 |", "| 장 | 원고 | 다루는 것 |")), "차례 표가 0개"),
            (dict(self.texts, **{"Extra.md": "# 덧"}), "원고 파일의 이름은"),
            ({k: v for k, v in self.texts.items() if k != "README.md"}, "README.md 가 없습니다"),
        ]
        for texts, what in cases:
            with self.subTest(what=what), self.assertRaises(build.BuildError) as cm:
                build.build_language(texts)
            self.assertIn(what, str(cm.exception))

    def test_the_pages_follow_the_manuscript(self):
        """원고가 바뀌면 다음 빌드의 쪽도 따라 바뀐다. 커밋된 쪽은 낡은 것이 되어 build.py --check 가 잡는다(할 일 7)."""
        old = "검사기는 저장소의 `goethe-lang/prototype/goethe.py` 하나입니다."
        got = build.build_language(self.with_texts(**{"01_getting_started": (old, old + " 덧붙인 문장입니다.")}))
        name = "language/01-getting-started.html"
        self.assertIn("</code> 하나입니다. 덧붙인 문장입니다. Python", got[name].decode("utf-8"))
        self.assertNotEqual(got[name], build.read_bytes(os.path.join(build.SITE, "language", "01-getting-started.html")))
        self.assertEqual({k for k in got if got[k] != self.out[k]}, {name})
        self.assertNotIn(build.sha256(self.texts["01-getting-started.md"].encode("utf-8"))[:12], got[name].decode("utf-8"))

    def test_a_page_the_build_no_longer_prints_is_left_over(self):
        """site/language/ 는 빌드가 통째로 맡는 폴더다. 원고가 없어진 쪽이 남으면 --check 가 '남음' 으로 잡는다."""
        keep = set()
        for d in build.OWNED_DIRS:
            for dirpath, _d, files in os.walk(d):
                keep |= {os.path.join(dirpath, f) for f in files}
        gone = os.path.join(build.SITE, "language", "07-invariants.html")
        stale, case = build.stale_files(keep - {gone})
        self.assertEqual((stale, case), ([gone], []))

    def test_glyphs_are_all_in_the_committed_fonts(self):
        """판의 글자가 모두 커밋된 글꼴에 있다. 알고 둔 예외는 부록 가의 줄바꿈 표시(⏎) 하나다."""
        counts = build.check_glyphs(self.html, {}, {})
        self.assertGreater(counts["본문"], 600)
        self.assertGreater(counts["고정폭"], 300)
        printed = build.book_chars(self.html, {}, {})
        self.assertEqual(sorted(set(printed[("고정폭", "⏎")])), ["language/appendix-a-grammar.html"])
        self.assertIn(("고정폭", "⏎"), build.KNOWN_FALLBACK)
        self.assertNotIn(("본문", "⏎"), printed)

    def test_cover_links_the_guide_first(self):
        cover = build.read_text(os.path.join(build.SITE, "index.html"))
        self.assertIn('<a href="language/">Goethe 언어 안내서</a>', cover)
        self.assertLess(cover.index('href="language/"'), cover.index('href="cheatsheet.html"'))
        css = build.read_text(os.path.join(build.STATIC, "book.css"))
        self.assertIn('.language .tb th[scope="row"]:not(.long) { white-space: nowrap; }', css)


VOCABULARIES = ["goethe-lang/prototype/commerce.goethe", "goethe-lang/prototype/library.goethe",
                "goethe-lang/tests/fixtures/approval/approval.goethe", "goethe-playground/frames/machine/todo/todo.goethe",
                "goethe-playground/frames/seats/seats/seats.goethe", "goethe-lang/tests/fixtures/booking/booking.goethe"]


def declared(text):
    """어휘 파일의 선언을 원문의 줄에서 모은 잣대. 빌드와 검사기의 파서를 거치지 않는다.

    줄의 맨 앞에서 시작하는 줄이 선언의 머리이고 들여쓴 줄이 그 내용이다(cheatsheet.md 1절의 들여쓰기). 주석은 첫 '--' 부터다.
    {"entities": [(이름, [(필드, 타입)])], "events": [(이름, [인자], 효과 또는 None)], "defines": [(줄, [줄의 글])]}
    """
    ents, events, defines, cur = [], [], [], None
    for no, raw in enumerate(text.split("\n"), 1):
        ln = raw.split("--", 1)[0].rstrip()
        if not ln.strip():
            continue
        if not ln[0].isspace():
            word = ln.split()[0]
            if word == "entity":
                cur = ("entity", (ln.split()[1], []))
                ents.append(cur[1])
            elif word == "event":
                m = re.match(r"event\s+(\w+)\s*(?:\(([^)]*)\))?", ln)
                cur = ("event", [m.group(1), [x.strip() for x in (m.group(2) or "").split(",") if x.strip()], None])
                events.append(cur[1])
            elif word == "define":
                cur = ("define", (no, [ln]))
                defines.append(cur[1])
            else:
                cur = None
        elif cur and cur[0] == "entity":
            nm, _, ty = ln.strip().partition(":")
            cur[1][1].append((nm.strip(), ty.strip()))
        elif cur and cur[0] == "event" and ln.strip().startswith("effect:"):
            cur[1][2] = ln.strip()[len("effect:"):].strip()
        elif cur and cur[0] == "define":
            cur[1][1].append(ln)
    return {"entities": [(n, f) for n, f in ents], "events": [tuple(e) for e in events], "defines": defines}


def vocab_sections(html_text):
    """쪽의 어휘 절마다 (머리의 이름, 어휘 파일의 자리, 엔티티, 사건, 정의). 꼴은 declared 와 같다."""
    body = html_text[html_text.index("</nav>"):html_text.index('<footer class="colophon"')]
    out = []
    body = re.sub(r'<h3 id="s\d+-\w+">', "<h3>", body)   # 표의 이름이 가리키는 자리(PG-22)
    for sec in re.split(r'<h2 id="s\d+">', body)[1:]:
        name = text_of(sec[:sec.index("</h2>")]).split(None, 1)[1]
        src = text_of(re.search(r'<p class="src">(.*?)</p>', sec).group(1))
        ents = []
        for tb in re.findall(r"<tbody>(.*?)</tbody>", sec.split("<h3>사건</h3>")[0].split("<h3>낱말의 정의</h3>")[0]):
            ent = text_of(re.search(r"<th[^>]*>(.*?)</th>", tb).group(1))
            fields = [(text_of(f), text_of(t)) for f, t in
                      re.findall(r'<td data-label="필드">(.*?)</td><td(?: class="empty")? data-label="타입">(.*?)</td>', tb)]
            # 행의 꼴: 엔티티의 칸이 필드의 행을 모두 덮고(rowspan), 뒤의 행은 필드의 칸으로 시작한다. 필드가 없으면 한 행이다
            rows = re.findall(r"<tr>(.*?)</tr>", tb)
            if fields:
                assert len(rows) == len(fields) and rows[0].startswith(f'<th scope="rowgroup" rowspan="{len(rows)}">'), tb
                assert all(r.startswith('<td data-label="필드">') for r in rows[1:]), tb
            else:
                assert len(rows) == 1 and rows[0].startswith('<th scope="row">'), tb
            ents.append((ent, fields))
        events = []
        if "<h3>사건</h3>" in sec:
            table = sec.split("<h3>사건</h3>")[1].split("</table>")[0]
            for th, params, eff in re.findall(r'<tr><th scope="row">(.*?)</th><td[^>]*>(.*?)</td><td[^>]*>(.*?)</td></tr>', table):
                events.append((text_of(th), [text_of(p) for p in re.findall(r"<code[^>]*>.*?</code>", params)], text_of(eff) or None))
        defines = [(int(no), text_of(code).rstrip("\n").split("\n"))
                   for no, code in re.findall(r'<pre class="code"[^>]*data-line="(\d+)"><code>(.*?)</code></pre>', sec, re.S)]
        out.append((name, src, {"entities": ents, "events": events, "defines": defines}))
    return out


class _Texts(html.parser.HTMLParser):
    """글 조각마다 (그 조각을 싼 태그들, 글)."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.pieces = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag not in VOID:
            self.stack.pop()

    def handle_data(self, data):
        if data.strip():
            self.pieces.append((tuple(self.stack), data))


class VocabularyPageTest(unittest.TestCase):
    """도메인별 어휘 정리(PG-15): 예시 어휘 전부의 엔티티, 필드, 사건, 정의를 어휘 파일에서 뽑아 site/vocabulary.html 로 찍는다."""

    @classmethod
    def setUpClass(cls):
        cls.out = build.build_vocabularies()
        cls.html = cls.out["vocabulary.html"].decode("utf-8")
        cls.page = page(cls.html)
        cls.sections = vocab_sections(cls.html)

    def copy_of(self, rel_path, old=None, new=None):
        """어휘 파일 하나를 임시 폴더에 옮겨 적는다(old 를 new 로 바꿔). 그 경로를 돌려준다."""
        text = build.read_text(os.path.join(build.REPO, *rel_path.split("/")))
        if old is not None:
            self.assertEqual(text.count(old), 1, old)
            text = text.replace(old, new)
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        path = os.path.join(d, os.path.basename(rel_path))
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def stops_at(self, path, line, what):
        """build_vocabularies 가 그 파일과 줄을 알리고 멈추는지 본다. line 이 None 이면 줄 없이 파일만 알린다."""
        with self.assertRaises(build.BuildError) as cm:
            build.build_vocabularies([path])
        where = f"{build.rel(path)}:{line}: " if line is not None else f"{build.rel(path)}: "
        self.assertIn(where + what, str(cm.exception))

    # 새 꼴(grammar: 2. C-37 사)의 파서는 같은 이름의 둘째 선언, 머리 낱말이 아닌 머리, 정의에서 버리던 줄을 스스로 거부한다.
    # 그래서 아래 시험의 새 꼴 입력에서는 빌드가 검사기의 메시지로 그 파일과 줄을 알리고 멈춘다. press/lexicon.py 의 지킴은 남아
    # 있고, 파서가 vocabulary 줄 앞의 블록을 옛 꼴로 읽으므로(syntax.head_kind: 표지는 vocabulary 줄 뒤의 블록부터) 그 블록에서는
    # 지금도 파서가 앞의 선언을 덮거나 줄을 버린다. 그 입력으로 lexicon 의 지킴이 멈추는 것을 함께 본다
    PRE = "\n\nvocabulary "   # vocabulary 줄 앞에 넣은 블록 뒤에 붙인다

    def test_builds_one_page_and_matches_the_committed_site(self):
        self.assertEqual(list(self.out), ["vocabulary.html"])
        self.assertEqual(build.read_bytes(os.path.join(build.SITE, "vocabulary.html")), self.out["vocabulary.html"])
        self.assertEqual(build.build_vocabularies(), self.out)   # 두 번 찍어 같은 바이트

    def test_page_is_well_formed_and_asks_only_its_own_origin(self):
        self.assertEqual(self.page.errors, [])
        self.assertEqual(self.page.stack, [])
        refs = [v for a in self.page.attrs for k, v in a.items() if k in ("href", "src")]
        self.assertEqual(sorted(set(refs)), sorted(["#colophon", "./", "fonts/GoetheMono-Regular.woff2", "static/book.css"]
                                                   + ["#vocab", "static/icon.svg", "static/reading.js", "workshop.html"]
                                                   + [f"#s{n}" for n in range(1, 7)]))
        self.assertNotIn("book.js", self.html)
        self.assertIn("<title>도메인별 어휘 정리 · Goethe 가제본</title>", self.html)
        self.assertIn('<a class="ch" href="#vocab">도메인별 어휘 정리</a>', self.html)   # 면주
        self.assertIn(f'<article class="wrap prose sheet vocab" id="vocab" data-src="{" ".join(VOCABULARIES)}">', self.html)
        # 절의 자리(id)는 s1~s6 의 차례이고, 쪽의 id 는 겹치지 않는다
        self.assertEqual([a.get("id") for t, a in self.page.order if t == "h2"], [f"s{n}" for n in range(1, 7)])
        ids = [a["id"] for a in self.page.attrs if a.get("id")]
        self.assertEqual(len(ids), len(set(ids)))
        # 표의 머리는 칸의 data-label 과 같은 차례다(엔티티 표와 사건 표)
        for thead, first in re.findall(r"<thead>(.*?)</thead><tbody>(.*?)</tr>", self.html):
            heads = re.findall(r'<th scope="col">(.*?)</th>', thead)
            self.assertIn(heads, (["엔티티", "필드", "타입"], ["사건", "인자", "효과"]))
            self.assertEqual(re.findall(r'data-label="(.*?)"', first), heads[1:])

    def test_contents_list_the_sections_in_order(self):
        """쪽 머리 뒤의 차례가 절과 하나씩, 같은 번호와 이름과 차례로 맞는다."""
        nav = self.html[self.html.index('<nav class="toc"'):self.html.index("</nav>")]
        items = re.findall(r'<li><a href="#s(\d+)">(\d+)\. <span lang="en">(.*?)</span></a></li>', nav)
        self.assertEqual(items, [(str(k), str(k), n) for k, (n, _s, _d) in enumerate(self.sections, 1)])
        self.assertEqual(nav.count("<li"), len(self.sections))

    def test_scope_is_every_example_vocabulary(self):
        """범위는 예시 어휘 전부다: prototype 의 어휘 둘과 틀의 견본이 쓰는 어휘 넷. 새 어휘 틀의 base 는 넣지 않는다."""
        self.assertEqual([build.rel(p) for p in build.example_vocabularies()], VOCABULARIES)
        self.assertEqual([(n, s) for n, s, _d in self.sections],
                         list(zip(["Commerce", "Library", "Approval", "Todo", "Seats", "Booking"], VOCABULARIES)))
        base = build.read_json(os.path.join(build.FRAMES, "newvocab", "card.json"))["base"]["vocab"]
        self.assertEqual(build.vocab_name(base), "Lockers")
        self.assertNotIn("Lockers", self.html)
        self.assertNotIn("Parcel", self.html)

    def test_every_declaration_is_on_the_page_one_for_one(self):
        """어휘 파일의 선언(엔티티와 그 필드, 사건, 정의)과 쪽의 항목이 하나씩, 같은 차례로 맞는다(완료 조건 1).

        잣대는 빌드도 파서도 아닌 원문의 줄이다(declared). 정의는 원문의 줄 그대로다(주석과 줄 끝 공백만 뺌)."""
        counts = []
        raw = re.split(r'<h2 id="s\d+">', self.html[self.html.index("</nav>"):self.html.index('<footer class="colophon"')])[1:]
        for (name, src, got), sec in zip(self.sections, raw):
            with self.subTest(vocab=name):
                want = declared(build.read_text(os.path.join(build.REPO, *src.split("/"))))
                self.assertEqual(got, want)
                # 절 전체를 다시 센다. 같은 항목이 두 번 찍히거나 표가 둘이면 위의 견줌이 놓쳐도 여기서 걸린다
                self.assertEqual(len(re.findall(r'<th scope="row(?:group)?"', sec)), len(want["entities"]) + len(want["events"]))
                self.assertEqual(sec.count('<td data-label="필드">'), sum(len(f) for _e, f in want["entities"]))
                self.assertEqual(sec.count("<pre"), len(want["defines"]))
                for h3, n in (("엔티티와 필드", want["entities"]), ("사건", want["events"]), ("낱말의 정의", want["defines"])):
                    self.assertEqual(len(re.findall(rf'<h3(?: id="s\d+-\w+")?>{h3}</h3>', sec)), 1 if n else 0)
                self.assertEqual(sec.count("<table"), bool(want["entities"]) + bool(want["events"]))
                counts.append((len(want["entities"]), sum(len(f) for _e, f in want["entities"]),
                               len(want["events"]), len(want["defines"])))
        # 새 꼴(C-37 사)의 어휘는 기능이 받는 사건도 모두 선언하고(결정 190), 정의가 늘거나 행으로 펼쳐졌다
        self.assertEqual(counts, [(6, 16, 20, 8), (3, 6, 12, 2), (1, 1, 4, 0), (1, 1, 3, 0), (3, 6, 6, 4), (2, 5, 4, 2)])
        has_room = [d for _n, _s, g in self.sections for d in g["defines"] if d[1][0].startswith("define has_room")]
        self.assertEqual(len(has_room[0][1]), 3)   # 여러 줄의 정의도 줄을 그대로 둔다

    def test_words_are_from_the_vocabulary_files(self):
        """쪽의 글은 머리말과 표의 머리 말고는 모두 그 절의 어휘 파일에서 온다(완료 조건 2)."""
        heads = {"엔티티와 필드", "사건", "낱말의 정의", "엔티티", "필드", "타입", "인자", "효과"}
        body = self.html[self.html.index("</nav>") + len("</nav>"):self.html.index('<footer class="colophon"')]
        checked = 0
        for k, sec in enumerate(re.split(r'(?=<h2 id="s\d+">)', body)[1:]):
            src = VOCABULARIES[k]
            # 견주는 글은 주석(첫 '--' 부터)을 지운 원문이다. 주석의 글이 쪽에 실리면 실패한다
            text = "\n".join(ln.split("--", 1)[0] for ln in build.read_text(os.path.join(build.REPO, *src.split("/"))).split("\n"))
            p = _Texts()
            p.feed(sec)
            for tags, piece in p.pieces:
                if piece.strip() in heads or piece == ", " or re.fullmatch(rf"{k + 1}\.", piece.strip()) or piece == src:
                    continue
                with self.subTest(vocab=src, piece=piece[:40]):
                    self.assertTrue("code" in tags or tags[-2:] == ("h2", "span"), tags)   # 어휘의 이름은 절의 머리다
                    self.assertNotIn("--", piece)   # 주석은 싣지 않는다
                    for line in piece.rstrip("\n").split("\n"):
                        self.assertIn(line.strip(), text)
                checked += 1
        self.assertGreater(checked, 150)

    def test_the_parser_decides_what_is_read(self):
        """검사기의 파서가 읽지 못하는 어휘에서 빌드가 그 파일과 줄을 알리고 멈춘다."""
        path = self.copy_of(VOCABULARIES[0], "owner: human", "owner: robot")
        with self.assertRaises(build.BuildError) as cm:
            build.build_vocabularies([path])
        self.assertIn(f"{build.rel(path)}:1: 검사기가 어휘를 읽지 못합니다", str(cm.exception))
        self.assertIn("robot", str(cm.exception))

    def test_text_that_disagrees_with_the_parser_stops_the_build(self):
        """원문에서 찾은 글이 파서가 읽은 것과 맞지 않으면 쪽에 싣지 않고 멈춘다(같은 이름의 엔티티 선언이 둘)."""
        path = self.copy_of(VOCABULARIES[1], "entity Copy\n  title : Title\n",
                            "entity Copy\n  title : Title\n\nentity Copy\n  shelf : Shelf\n")
        self.stops_at(path, 15, "검사기가 어휘를 읽지 못합니다: 어휘의 머리를 해석하지 못했습니다: "
                                "entity Copy 은(는) 이미 앞에 선언되었습니다: entity Copy")
        path = self.copy_of(VOCABULARIES[1], "vocabulary Library", "entity Copy\n  shelf : Shelf" + self.PRE + "Library")
        self.stops_at(path, None, "어휘 파일의 entity 선언 4개를 검사기가 엔티티 3개로 읽었습니다")

    def test_definitions_show_only_lines_the_parser_read(self):
        """정의는 원문 그대로 보이되, 파서가 버린 줄이 묶음에 있으면 쪽이 검사기와 다른 식을 보이게 되므로 멈춘다.

        새 꼴의 근거(since)는 본문의 꼬리이고 is 뒤의 줄은 모두 본문이다. 'is' 앞의 줄, since 뒤에 이어 쓴 식, since 둘, 머리줄의
        ')' 뒤에서 ': ' 로 시작하지 않는 글은 파서가 거부한다. 옛 꼴로 읽히는 블록에서는 파서가 그런 글을 버리므로 lexicon 이 멈춘다."""
        cases = [
            # since 뒤에 이어 쓴 식
            ("  is (show.capacity - show.held) since BookSeats.I1\n", "  is show.capacity since BookSeats.I1\n  - show.held\n", 17,
             "검사기가 어휘를 읽지 못합니다: 식을 해석하지 못했습니다 (해석되지 않은 부분이 남음): "
             "'show.capacity since BookSeats.I1 - show.held', 토큰 7"),
            # 'is' 앞의 줄
            ("define free(show) : Count\n", "define free(show) : Count\n  show.held at most show.capacity\n", 18,
             "검사기가 어휘를 읽지 못합니다: 어휘의 줄을 해석하지 못했습니다: 정의의 본문은 is 로 시작하고, 그 앞에는 줄을 쓰지 않습니다: "
             "show.held at most show.capacity"),
            # since 둘
            ("  is (show.capacity - show.held) since BookSeats.I1\n",
             "  is (show.capacity - show.held) since BookSeats.I1\n  since BookSeats.I2\n", 17,
             "검사기가 어휘를 읽지 못합니다: 식을 해석하지 못했습니다 (해석되지 않은 부분이 남음): "
             "'(show.capacity - show.held) since BookSeats.I1 since BookSeats.I2', 토큰 13"),
            # since 를 is 앞에 쓴 줄(옛 꼴은 둘 다 읽었다)
            ("  is (show.capacity - show.held) since BookSeats.I1\n", "  since BookSeats.I1\n  is (show.capacity - show.held)\n", 18,
             "검사기가 어휘를 읽지 못합니다: 어휘의 줄을 해석하지 못했습니다: 정의의 본문은 is 로 시작하고, 그 앞에는 줄을 쓰지 않습니다: "
             "since BookSeats.I1"),
        ]
        # 머리줄의 ')' 뒤에서 ': ' 로 시작하지 않는 글
        cases += [("define free(show) : Count\n", f"define free(show){tail}\n", 17,
                   f"검사기가 어휘를 읽지 못합니다: define 줄을 해석하지 못했습니다: define free(show){tail}")
                  for tail in (" -> Count", " since BookSeats.I1")]
        for old, new, line, what in cases:
            with self.subTest(new=new[:30]):
                self.stops_at(self.copy_of(VOCABULARIES[4], old, new), line, what)
        # 옛 꼴로 읽히는 블록(vocabulary 줄 앞)에서 파서가 버리는 글은 lexicon 이 잡는다(spare 의 본문이 show.capacity 로 읽힌다)
        for spare, what in (("  is show.capacity\n  since BookSeats.I1\n  - show.held", "정의 spare 에 검사기가 읽지 않은 줄이 있습니다"),
                            ("  show.held at most show.capacity\n  is show.capacity", "정의 spare 에 검사기가 읽지 않은 줄이 있습니다"),
                            ("  is show.capacity\n  since BookSeats.I1\n  since BookSeats.I2", "정의 spare 에 검사기가 읽지 않은 줄이 있습니다")):
            with self.subTest(spare=spare[:30]):
                path = self.copy_of(VOCABULARIES[4], "vocabulary Seats", "define spare(show) : Count\n" + spare + self.PRE + "Seats")
                self.stops_at(path, 1, what)
        for tail in (" -> Count", " since BookSeats.I1"):
            with self.subTest(tail=tail):
                path = self.copy_of(VOCABULARIES[4], "vocabulary Seats", f"define spare(show){tail}\n  is show.capacity" + self.PRE + "Seats")
                self.stops_at(path, 1, "정의 spare 의 머리줄에 검사기가 읽지 않은 글이 있습니다")
        # 줄을 나눠 쓴 본문과 근거는 그대로 싣는다
        for new, lines in (("  is (show.capacity\n     - show.held) since BookSeats.I1\n", ["  is (show.capacity", "     - show.held) since BookSeats.I1"]),
                           ("  is (show.capacity - show.held)\n  since BookSeats.I1\n", ["  is (show.capacity - show.held)", "  since BookSeats.I1"])):
            with self.subTest(new=new[:30]):
                path = self.copy_of(VOCABULARIES[4], "  is (show.capacity - show.held) since BookSeats.I1\n", new)
                (_n, _s, sec), = vocab_sections(build.build_vocabularies([path])["vocabulary.html"].decode("utf-8"))
                self.assertEqual(sec["defines"][0][1], ["define free(show) : Count"] + lines)

    def test_typed_parameters_are_shown_as_written(self):
        """새 꼴(grammar: 2. C-37 사)의 정의는 매개변수에 타입을 적을 수 있다(p: T). 파서가 읽은 조각(이름, 매개변수와 그 타입,
        결과 타입)으로 지은 머리줄이 원문과 같으므로 원문 그대로 싣는다. 타입을 적지 않은 매개변수에는 타입을 붙이지 않는다."""
        path = os.path.join(build.REPO, *VOCABULARIES[5].split("/"))
        (_n, _s, booking), = vocab_sections(build.build_vocabularies([path])["vocabulary.html"].decode("utf-8"))
        self.assertEqual(booking, declared(build.read_text(path)))
        self.assertEqual(booking["defines"],
                         [(14, ["define clash(a: Reservation, b: Reservation) : yes or no",
                                "  is (a.room equals b.room) and (a.slot equals b.slot)"]),
                          (17, ["define fits(room, reservation) : yes or no", "  is room.capacity at least reservation.party"])])
        # 타입을 적은 것과 적지 않은 것을 섞은 머리줄, 띄어쓰기를 달리 한 머리줄도 원문 그대로다
        heads = ["define held_for(show, line: SeatLine) : yes or no", "define held_by( line :SeatLine , show ) : yes or no"]
        path = self.copy_of(VOCABULARIES[4], "event SeatsHeld(",
                            "".join(f"{h}\n  is show.held at least line.count\n\n" for h in heads) + "event SeatsHeld(")
        (_n, _s, sec), = vocab_sections(build.build_vocabularies([path])["vocabulary.html"].decode("utf-8"))
        self.assertEqual(sec, declared(build.read_text(path)))
        self.assertEqual(sec["defines"][-2:], [(31, [heads[0], "  is show.held at least line.count"]),
                                               (34, [heads[1], "  is show.held at least line.count"])])

    def test_definitions_without_parentheses_are_shown_as_written(self):
        """새 꼴에서 매개변수가 없는 정의는 괄호를 빼도 된다(결정 158). 파서처럼 이름 바로 뒤에 '(' 가 있을 때만 괄호를 적어
        머리줄을 지으므로, 괄호 없는 머리줄과 빈 괄호의 머리줄을 모두 원문 그대로 싣는다."""
        path = self.copy_of(VOCABULARIES[4], "event SeatsHeld(", "define three : Count\n  is 3\n\ndefine four() : Count\n  is 4\n\n"
                                                                 "define  two ( ) :  Count\n  is 2\n\nevent SeatsHeld(")
        (_n, _s, sec), = vocab_sections(build.build_vocabularies([path])["vocabulary.html"].decode("utf-8"))
        self.assertEqual(sec, declared(build.read_text(path)))
        self.assertEqual(sec["defines"][-3:], [(31, ["define three : Count", "  is 3"]), (34, ["define four() : Count", "  is 4"]),
                                               (37, ["define  two ( ) :  Count", "  is 2"])])

    def test_new_form_heads_still_stop_on_what_the_parser_did_not_read(self):
        """타입을 적거나 괄호를 뺀 머리줄도 파서가 읽은 조각으로 지은 글이 원문과 다르면, 쪽이 검사기와 다른 것을 보이게 되므로
        멈춘다(지킴은 그대로다). 새 꼴의 파서는 머리줄을 끝까지 읽고 덜 읽은 머리줄은 스스로 거부하므로, 파서가 덜 읽거나 달리
        읽은 경우는 파서가 돌려준 것을 바꿔 세운다. 원문의 타입을 그대로 옮겨 적는 쪽은 이 시험에서 멈추지 않아 실패한다."""
        runner.prepare(build.PROTOTYPE)
        from goethe_lang import syntax
        real = syntax.parse_vocab
        path = self.copy_of(VOCABULARIES[5], "event Request(", "define three : Count\n  is 3\n\nevent Request(")

        def reading(change):
            def parse(p, *args, **kw):
                v = real(p, *args, **kw)
                change(v.defines)
                return v
            return parse
        cases = [
            # 매개변수의 타입을 읽지 않은 파서(이 고침 전의 쪽이 지은 머리줄)
            (lambda ds: ds["clash"]["ptypes"].update(a=None, b=None), 14, "clash", "define clash(a, b) : yes or no"),
            # 원문과 다른 타입으로 읽은 파서
            (lambda ds: ds["clash"]["ptypes"].update(b="Room"), 14, "clash", "define clash(a: Reservation, b: Room) : yes or no"),
            # 매개변수를 하나만 읽은 파서
            (lambda ds: ds["clash"].update(params=["a"]), 14, "clash", "define clash(a: Reservation) : yes or no"),
            # 괄호 없는 머리줄에서 매개변수를 읽은 파서
            (lambda ds: ds["three"].update(params=["room"], ptypes={"room": "Room"}), 21, "three", "define three(room) : Count"),
        ]
        for change, line, name, read in cases:
            with self.subTest(read=read), mock.patch("goethe_lang.syntax.parse_vocab", side_effect=reading(change)):
                self.stops_at(path, line, f"정의 {name} 의 머리줄에 검사기가 읽지 않은 글이 있습니다(검사기가 읽은 것: {read!r})")
        # 바꾸지 않은 파서로는 같은 파일을 원문 그대로 싣는다
        (_n, _s, sec), = vocab_sections(build.build_vocabularies([path])["vocabulary.html"].decode("utf-8"))
        self.assertEqual(sec, declared(build.read_text(path)))

    def test_named_event_values_are_on_the_page(self):
        """사건의 이름 붙은 값(n: Count)도 머리줄에 적은 차례로 싣는다(PR #180 의 남은 질문 61). 머리줄이 파서가 읽은 인자로 지은
        글과 다르면 멈춘다."""
        path = self.copy_of(VOCABULARIES[4], "event Confirm(booking)\n",
                            "event Confirm(booking)\n\nevent Refund( booking , n:Count)\n\nevent Moved(from_row: Count, booking, to_row: Count)\n")
        (_n, _s, sec), = vocab_sections(build.build_vocabularies([path])["vocabulary.html"].decode("utf-8"))
        self.assertIn(("Refund", ["booking", "n: Count"], None), sec["events"])
        self.assertIn(("Moved", ["from_row: Count", "booking", "to_row: Count"], None), sec["events"])
        runner.prepare(build.PROTOTYPE)
        from goethe_lang import syntax
        real = syntax.parse_vocab

        def reading(**change):
            def parse(p, *args, **kw):
                v = real(p, *args, **kw)
                v.events["Refund"].update(change)
                return v
            return parse
        line = next(k for k, ln in enumerate(build.read_text(path).split("\n"), 1) if ln.startswith("event Refund"))
        for change, read in ((dict(values=[]), "booking"),                                                  # 값을 버린 파서
                             (dict(values=[{"name": "n", "type": "Seat"}]), "booking, n"),                  # 다른 타입으로 읽은 파서
                             (dict(params=[]), "n"), (dict(params=["booking", "show"]), "booking, show, n")):   # 엔티티를 빠뜨리거나 더한 파서
            with self.subTest(read=read), mock.patch("goethe_lang.syntax.parse_vocab", side_effect=reading(**change)):
                self.stops_at(path, line, f"사건 Refund 의 머리줄이 검사기가 읽은 인자({read})와 다릅니다")

    def test_duplicate_names_stop_the_build(self):
        """같은 이름의 정의나 사건이 둘이면 쪽에 하나씩 싣지 못하므로 멈춘다. 새 꼴의 파서는 둘째 선언을 거부하고, 옛 꼴로 읽히는
        블록(vocabulary 줄 앞)에서는 파서가 뒤의 것으로 앞의 것을 덮으므로 lexicon 이 선언의 수로 잡는다."""
        cases = [("event Return(loan)\n", "event Return(loan)\nevent Borrow(member)\n", 33,
                  "event Borrow 은(는) 이미 앞에 선언되었습니다: event Borrow(member)"),
                 ("-- 사건. 인자는", "define has_room(member) : yes or no\n  is member.on_loan at most 0\n\n-- 사건. 인자는", 30,
                  "define has_room 은(는) 이미 앞에 선언되었습니다: define has_room(member) : yes or no")]
        for old, new, line, what in cases:
            with self.subTest(what=what):
                self.stops_at(self.copy_of(VOCABULARIES[1], old, new), line,
                              "검사기가 어휘를 읽지 못합니다: 어휘의 머리를 해석하지 못했습니다: " + what)
        for block, what in (("event Borrow(member)", "event 선언 13개를 검사기가 사건 12개로"),
                            ("define has_room(member) : yes or no\n  is member.on_loan at most 0", "define 선언 3개를 검사기가 정의 2개로")):
            with self.subTest(what=what):
                self.stops_at(self.copy_of(VOCABULARIES[1], "vocabulary Library", block + self.PRE + "Library"), None,
                              "어휘 파일의 " + what)

    def test_entity_shadowed_by_a_later_head_stops_the_build(self):
        """'entity: Copy' 는 새 꼴의 머리 낱말이 아니라 파서가 거부한다. 옛 꼴로 읽히는 블록(vocabulary 줄 앞)에서는 파서가
        'entity' 로 시작하는 머리줄을 모두 엔티티로 읽고 이름이 같으면 뒤의 것으로 덮으므로 lexicon 이 선언의 수로 잡는다."""
        path = self.copy_of(VOCABULARIES[1], "entity Copy\n  title : Title\n", "entity Copy\n  title : Title\n\nentity: Copy\n  title : Name\n")
        self.stops_at(path, 15, "검사기가 어휘를 읽지 못합니다: 어휘의 머리를 해석하지 못했습니다: entity: 은(는) 어휘의 머리 낱말이 "
                                "아닙니다. 머리는 vocabulary, type, entity, define, event 로 시작합니다: entity: Copy")
        path = self.copy_of(VOCABULARIES[1], "vocabulary Library", "entity: Copy\n  title : Name" + self.PRE + "Library")
        self.stops_at(path, None, "어휘 파일의 entity 선언 4개를 검사기가 엔티티 3개로")

    def test_vocabulary_without_a_name_stops_the_build(self):
        """첫 줄을 읽지 못해 이름이 없는 어휘(BOM 으로 시작하는 파일 따위)도 그 파일을 알리고 멈춘다."""
        path = self.copy_of(VOCABULARIES[2], "vocabulary Approval", "\ufeffvocabulary Approval")
        with self.assertRaises(build.BuildError) as cm:
            build.build_vocabularies([path])
        self.assertIn(f"{build.rel(path)}:1: 검사기가 어휘의 이름을 읽지 못했습니다", str(cm.exception))

    def test_a_checker_crash_is_a_build_error(self):
        """파서가 메시지를 달지 못하고 멈춘 어휘도 Traceback 이 아니라 그 파일을 알리고 멈춘다.

        예전 본보기(머리만 있는 event 줄)는 goethe-lang C-42(평가 반복 2바퀴의 오류 1) 뒤로 event-form 오류 한 줄이
        되었다. 그 뒤로 파서가 멈추는 어휘를 찾지 못해, 파서가 멈춘 것으로 갈음한다."""
        path = self.copy_of(VOCABULARIES[1])
        with mock.patch("goethe_lang.syntax.parse_vocab", side_effect=IndexError("list index out of range")), \
                self.assertRaises(build.BuildError) as cm:
            build.build_vocabularies([path])
        self.assertIn(f"{build.rel(path)}: 검사기가 어휘를 읽다가 멈췄습니다 (IndexError)", str(cm.exception))
        # 머리만 있는 event 줄은 이제 검사기의 오류 한 줄이다
        path = self.copy_of(VOCABULARIES[1], "event Return(loan)\n", "event\n")
        with self.assertRaises(build.BuildError) as cm:
            build.build_vocabularies([path])
        self.assertIn("검사기가 어휘를 읽지 못합니다: event 줄을 해석하지 못했습니다: event", str(cm.exception))

    def test_the_page_follows_the_vocabulary_file(self):
        """어휘 파일이 바뀌면 다음 빌드의 쪽도 따라 바뀐다. 커밋된 쪽은 낡은 것이 되어 build.py --check 가 잡는다."""
        path = self.copy_of(VOCABULARIES[4], "  held     : Count (changes)\n",
                            "  held     : Count (changes)\n  closed   : one of No, Yes\n\nevent ShowClosed(booking)\n"
                            "\nentity Venue\n\nevent Ping()\n")   # 새 꼴의 사건 머리는 인자가 없어도 괄호를 적는다(C-37 사)
        got = build.build_vocabularies([path])["vocabulary.html"].decode("utf-8")
        (_n, _s, sec), = vocab_sections(got)
        self.assertIn(("closed", "one of No, Yes"), dict(sec["entities"])["Show"])
        self.assertIn(("ShowClosed", ["booking"], None), sec["events"])
        # 필드가 없는 엔티티, 인자가 없는 사건도 파서가 읽은 대로 싣는다
        self.assertEqual(dict(sec["entities"])["Venue"], [])
        self.assertIn(("Ping", [], None), sec["events"])
        self.assertEqual(sec, declared(build.read_text(path)))
        self.assertNotIn(build.sha256(build.read_bytes(os.path.join(build.REPO, VOCABULARIES[4])))[:12], got)
        # 타입이 빈 필드는 goethe-lang C-42(평가 반복 2바퀴의 오류 2) 뒤로 검사기의 오류 한 줄이라 싣지 않고 멈춘다
        path = self.copy_of(VOCABULARIES[4], "  held     : Count (changes)\n", "  held     : Count (changes)\n\nentity Note\n  memo :\n")
        with self.assertRaises(build.BuildError) as cm:
            build.build_vocabularies([path])
        # 새 꼴의 검사기는 필드 줄의 꼴을 알리는 오류 한 줄이다(C-37 사)
        self.assertIn(f"{build.rel(path)}:18: 검사기가 어휘를 읽지 못합니다: 어휘의 줄을 해석하지 못했습니다: 필드 줄은", str(cm.exception))
        self.assertIn(": memo :.", str(cm.exception))

    def test_colophon_names_every_file_and_its_hash(self):
        for src in VOCABULARIES:
            data = build.read_bytes(os.path.join(build.REPO, *src.split("/")))
            lines = data.decode("utf-8").split("\n")
            last = len(lines) - (1 if lines[-1] == "" else 0)
            self.assertIn(f"{src}</code> 1–{last}행 (파일의 sha256 <code lang=\"en\" translate=\"no\">{build.sha256(data)[:12]}</code>)",
                          self.html)
        self.assertIn("parse_vocab", self.page.texts["colophon"])

    def test_glyphs_are_all_in_the_committed_fonts(self):
        counts = build.check_glyphs({"vocabulary.html": self.html}, {}, {})
        self.assertGreater(counts["본문"], 50)
        self.assertGreater(counts["고정폭"], 50)

    def test_cover_links_the_page_and_the_font_tool_reads_it(self):
        cover = build.read_text(os.path.join(build.SITE, "index.html"))
        self.assertIn('<a href="vocabulary.html">도메인별 어휘 정리</a>', cover)
        self.assertLess(cover.index('href="guide-ai.html"'), cover.index('href="vocabulary.html"'))
        tool = build.read_text(os.path.join(build.PLAYGROUND, "tools", "fetch_fonts.py"))
        self.assertIn("chapters.update(build.build_vocabularies())", tool)


def demo_lines(first, last):
    """demo_output.txt 의 first~last 행(1부터, 끝 포함)을 줄바꿈과 함께 이은 글."""
    lines = build.read_text(os.path.join(build.PROTOTYPE, "demo_output.txt")).split("\n")
    return "\n".join(lines[first - 1:last]) + "\n"


def plate_of(name):
    """prototype 의 진술 name 을 도판처럼 check 로 돌린다. (진술, 결과, 교정지의 글) 을 돌려준다."""
    files = {n: example(n) for n in ("commerce.goethe", "small.world", name)}
    runs, _ = runner.run_job(files, [["check", name]])
    feat = build.part_lines({"dir": "goethe-lang/prototype", "file": name, "part": "lifecycle"}, "시험")[3]
    return feat, runs[0]["result"], runs[0]["stdout"]


class TypesetTest(unittest.TestCase):
    """조판기 press/typeset.py: lifecycle 표, 행 아래의 결과, 판정 줄, 교정지의 대조(3단계, PG-05b. 설계 3.3절, 3.4절)."""

    @classmethod
    def setUpClass(cls):
        cls.feat, cls.result, cls.text = plate_of("place_order.goethe")
        cls.mfeat, cls.mresult, cls.mtext = plate_of("place_order_missing_row.goethe")
        cls.table = typeset.lifecycle_table(cls.feat, cls.result, cls.text, "fig-t")
        cls.mtable = typeset.lifecycle_table(cls.mfeat, cls.mresult, cls.mtext, "fig-t")

    def rows_by_group(self, table):
        groups, cur = [], None
        for tag, a in page(table).order:
            if tag == "tbody":
                cur = [a.get("data-in"), []]
                groups.append(cur)
            if tag == "tr" and "data-row" in a:
                cur[1].append(a["data-row"])
        return groups

    def test_rows_are_grouped_by_state_in_source_order(self):
        """in 칸이 묶음 머리가 되고 행의 차례는 원문 그대로다(조판 원칙 2). 묶음 머리는 th scope=rowgroup."""
        self.assertEqual(self.rows_by_group(self.table), [
            ["Draft", ["1", "2", "3", "4"]], ["AwaitingPayment", ["5", "6", "7"]],
            ["Paid", ["8", "9", "10"]], ["Cancelled", ["11", "12"]]])
        p = page(self.table)
        heads = [a for t, a in p.order if t == "th" and a.get("scope") == "rowgroup"]
        self.assertEqual(len(heads), 4)
        self.assertEqual([a.get("scope") for t, a in p.order if t == "th"][:6], ["col"] * 6)   # #, on, when, next, does, emits
        self.assertEqual(p.errors, [])

    def test_groups_split_where_in_changes_without_resorting(self):
        rows = [{"id": "1", "in": ["A"]}, {"id": "2", "in": ["B"]}, {"id": "3", "in": ["A"]}, {"id": "4", "in": ["A", "B"]}]
        self.assertEqual([(h, [r["id"] for r in rs]) for h, rs in typeset.groups(rows)],
                         [("A", ["1"]), ("B", ["2"]), ("A", ["3"]), ("A, B", ["4"])])

    def test_on_and_emits_break_after_commas_and_keep_them(self):
        self.assertIn('<td>PaymentDeclined,<br>PaymentTimeout,<br>Cancel</td>', self.table)
        self.assertIn('<td><span class="f">for every line in order.lines: StockReserved(<wbr><span class="nb">line: line),</span></span><br>PaymentRequested()</td>', self.table)

    def test_does_breaks_after_semicolons_and_keeps_them(self):
        """새 꼴의 7칸 표: does 칸은 next 와 emits 사이에 있고 갱신의 세미콜론 뒤에서 줄을 바꾼다(C-37 사). 갱신이 없으면 nothing."""
        self.assertIn('<th scope="col">next</th><th scope="col">does</th><th scope="col">emits</th>', self.table)
        self.assertIn('<td>AwaitingPayment</td><td>nothing</td><td><span class="f">for every line in order.lines:', self.table)
        row = {"id": "1", "in": ["A"], "on": ["E"], "kind": "transition", "form": 2, "guard_text": "any", "next": "A",
               "does": [{"text": "m.a becomes 0"}, {"text": "m.b increases by 1 since guard"}], "sends": [{"text": "Done()"}]}
        c = typeset.row_cells(row)
        self.assertEqual(c["does"], ["m.a becomes 0;", "m.b increases by 1 since guard"])
        self.assertEqual(typeset.cell_words(c), ["E", "any", "A", "m.a becomes 0; m.b increases by 1 since guard", "Done()"])
        t = typeset.lifecycle_table(type("F", (), {"rows": [row], "grammar": 2})(), {}, "", "fig-x")
        self.assertIn('<td>m.a becomes 0;<br>m.b increases by 1 since guard</td><td>Done()</td>', t)

    def test_four_cell_rows_put_their_ending_in_one_cell(self):
        for rid, end in (("4", "impossible since A1, T1, I4"), ("7", "ignored"), ("8", "handled by RefundOrder")):
            # 끝말 뒤에는 그 행의 방주 라벨(a.mn)이 올 수 있다(8행의 참고)
            self.assertRegex(self.table, rf'id="fig-t-r{rid}"[^>]*><th scope="row" class="no">{rid}</th><td>[^<]*(<br>[^<]*)*</td>'
                                         rf'<td colspan="4" class="end">{re.escape(end)}(<a class="mn"[^>]*>.*?</a>)?</td></tr>')

    def test_cells_keep_the_words_of_the_source(self):
        """조판된 칸의 낱말이 원문의 칸과 같다(조판 원칙 1). 읽히는 진술 모두에서 본다. reactions 표는 조판하지 않으므로 파서가
        읽은 칸만 견주고, 언어 안내서의 견본이면 그 표가 안내서의 쪽에 코드 토막으로 원문 그대로 실렸는지 본다."""
        import glob
        import goethe
        seen, blocks = 0, []
        guide = os.path.join(build.LANGUAGE, "examples") + os.sep
        pres = [text_of(m) for data in build.build_language().values()
                for m in re.findall(r"<pre[^>]*>(.*?)</pre>", data.decode("utf-8"), re.S)]
        for path in sorted(glob.glob(os.path.join(build.REPO, "goethe-lang", "**", "*.goethe"), recursive=True)
                           + glob.glob(os.path.join(build.FRAMES, "**", "*.goethe"), recursive=True)):
            try:
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    _v, feat, _w = goethe.load(path)
            except Exception:  # noqa: BLE001  읽히지 않는 시험 자료는 조판하지 않는다
                continue
            if not getattr(feat, "rows", None):
                continue
            with self.subTest(path=build.rel(path)):
                lines = build.read_text(path).split("\n")
                build.check_words(feat, lines, 1, build.rel(path))
                if feat.table == "reactions":
                    if path.startswith(guide):
                        block = self.table_block(lines)
                        self.assertEqual(sum(t.strip("\n") == block for t in pres), 1, "안내서의 코드 토막")
                        blocks.append(build.rel(path))
                    continue
                build.check_words(feat, lines, 1, build.rel(path), typeset.lifecycle_table(feat, {}, "", "fig-x"))
                seen += 1
        self.assertGreaterEqual(seen, 10)
        self.assertEqual(blocks, ["goethe-lang/docs/language/examples/ch05-ticket/issue_ticket.goethe"])

    @staticmethod
    def table_block(lines):
        """원문에서 reactions 절의 줄들(머리줄부터 다음 빈 줄 앞까지)."""
        start = next(k for k, t in enumerate(lines) if t.startswith("reactions "))
        end = next(k for k in range(start, len(lines)) if not lines[k].strip())
        return "\n".join(lines[start:end])

    def test_reactions_cells_are_checked_without_the_filled_ones(self):
        """reactions 표의 대조: 검사기가 채워 읽는 두 칸(in, next)을 빼고 견준다. 세 칸짜리 행도 본다. 원문의 낱말이 하나라도 다르면
        멈추고, 조판한 표를 주어도 멈춘다. 견본은 제안 문서의 예제와, 세 칸짜리 행이 있는 검사기의 고정 자료 하나다."""
        import glob
        import goethe
        kinds, seen = set(), 0
        lang = os.path.join(build.REPO, "goethe-lang")
        cells = os.path.join(lang, "tests", "fixtures", "c54", "cells")
        worlds = {p: sorted(glob.glob(os.path.join(os.path.dirname(p), "*.world")))[0]
                  for p in glob.glob(os.path.join(lang, "docs", "proposals", "goethe-2-examples", "*", "*.goethe"))}
        worlds[os.path.join(cells, "react_impossible.goethe")] = os.path.join(cells, "stand.world")
        for path, world in sorted(worlds.items()):
            lines = build.read_text(path).split("\n")
            if not any(t.startswith("reactions ") for t in lines):
                continue
            with self.subTest(path=build.rel(path)):
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    _v, feat, _w = goethe.load(path, world)
                self.assertEqual(feat.table, "reactions")
                build.check_words(feat, lines, 1, "견본")
                with self.assertRaisesRegex(build.BuildError, "조판하지 않습니다"):
                    build.check_words(feat, lines, 1, "견본", "<table></table>")
                for r in feat.rows:
                    cells = build.source_cells(lines[r["line"] - 1])
                    self.assertEqual(len(cells), 5 if r["kind"] == "transition" else 3)
                    for k in range(len(cells)):       # 칸마다 원문의 낱말을 바꿔 본다
                        changed = list(lines)
                        changed[r["line"] - 1] = "  | " + " | ".join(cells[:k] + [cells[k] + " x"] + cells[k + 1:]) + " |"
                        with self.assertRaisesRegex(build.BuildError, "원문과 다릅니다"):
                            build.check_words(feat, changed, 1, "견본")
                    kinds.add(r["kind"])
                seen += 1
        self.assertGreaterEqual(seen, 10)
        self.assertEqual(kinds, {"transition", "impossible", "ignored"})

    def test_source_cells_drop_comments(self):
        self.assertEqual(build.source_cells("  | 7  | A | Submit | ignored |   -- 주석 | 둘"), ["7", "A", "Submit", "ignored"])

    def test_column_widths_come_from_counted_characters(self):
        """접지 않으면 on / when / next / does / emits 는 16 + 43 + 15 + 7 + 57 자(반각 7px, 칸 사이 12px 로 1014px)라 판면
        612px 를 넘는다. 그래서 when 과 emits 를 19 자와 23 자에서 접는다(설계 3.3절). 칸의 합은 판면과 같고, 표는 방주 자리로
        넘치지 않으므로 행의 라벨이 방주에 선다. goethe-lang 결정 230 의 임시 단언(937px, 뒤에 1014px)을 대신한다."""
        self.assertEqual(typeset.TEXT_PX, 612)
        px = typeset.column_px(self.feat.rows)
        self.assertEqual(px, {"on": 16 * 7 + 12, "when": 19 * 7 + 12, "next": 15 * 7 + 12, "does": 7 * 7 + 12, "emits": 165})
        self.assertEqual(sum(px.values()), typeset.TEXT_PX)
        self.assertIn('<table class="lc" lang="en" translate="no" style="width:652px;--tw:612px">', self.table)
        self.assertEqual(typeset.width("가a"), 3)

    def test_every_printed_table_fits_the_text_column(self):
        """책의 예시(prototype 의 진술)와 틀의 견본의 표는 모두 판면에 든다. 읽히지 않는 진술은 건너뛰지 않고 실패한다."""
        import glob
        import goethe
        proto = os.path.join(build.REPO, "goethe-lang", "prototype")
        worlds = {"lend_book.goethe": "library.world", "refund_order.goethe": "refund.world"}      # 나머지는 small.world
        printed = {(p, os.path.join(proto, worlds.get(os.path.basename(p), "small.world")))
                   for p in glob.glob(os.path.join(proto, "*.goethe")) if build.read_text(p).startswith("feature ")}
        for card in glob.glob(os.path.join(build.FRAMES, "*", "card.json")):
            for s in json.loads(build.read_text(card)).get("samples") or []:
                printed.add(tuple(os.path.join(build.REPO, s["dir"], s[k]) for k in ("feature", "world")))
        self.assertGreaterEqual(len(printed), 9)
        for path, world in sorted(printed):
            with self.subTest(path=build.rel(path)):
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    _v, feat, _w = goethe.load(path, world)
                self.assertLessEqual(sum(typeset.column_px(feat.rows, typeset.has_does(feat.rows, feat)).values()), typeset.TEXT_PX)
                self.assertNotIn(' wide"', typeset.lifecycle_table(feat, {}, "", "fig-x").split(">", 1)[0])

    def test_a_long_ending_folds_inside_the_text_column(self):
        """네 칸짜리 행의 끝말만 긴 표도 판면까지만 넓히고 끝말을 접는다. 칸은 머리글보다 좁아지지 않는다."""
        rows = [{"id": "1", "in": ["On"], "on": ["Press"], "kind": "impossible", "since": [f"A{n}" for n in range(1, 31)]},
                {"id": "2", "in": ["Off"], "on": ["Press"], "kind": "transition", "form": 2, "guard_text": "any", "next": "On",
                 "does": [], "sends": []}]
        px = typeset.column_px(rows)
        self.assertEqual({k: px[k] for k in ("on", "when", "next", "does")},
                         {"on": 5 * 7 + 12, "when": 4 * 7 + 12, "next": 4 * 7 + 12, "does": 7 * 7 + 12})
        self.assertEqual(sum(px.values()), typeset.TEXT_PX)
        table = typeset.lifecycle_table(type("F", (), {"rows": rows, "grammar": 2})(), {}, "", "fig-x")
        self.assertIn('<table class="lc" ', table)
        self.assertIn('<td colspan="4" class="end"><span class="f">impossible since A1, A2, ', table)
        self.assertEqual(typeset.column_px(rows[:1], True)["when"], 4 * 7 + 12)      # 전이 행이 없는 표

    def test_a_folded_cell_keeps_its_words_and_breaks_only_between_them(self):
        """접은 칸의 글은 원문 그대로이고, 접는 자리는 빈칸과 부름의 괄호 뒤뿐이다. '이름: 값'은 가르지 않는다."""
        text = "for every line in order.lines: StockReserved(line: line)"
        words = typeset.fold_words(text)
        self.assertEqual([w for w, _s in words], ["for", "every", "line", "in", "order.lines:", "StockReserved(", "line: line)"])
        self.assertEqual("".join(w + s for w, s in words), text)
        self.assertEqual([w for w, _s in typeset.fold_words("not ((fits(a: x, b: y) equals no) and Done())")],
                         ["not", "((fits(", "a: x,", "b: y)", "equals", "no)", "and", "Done())"])
        self.assertEqual([typeset.fold_lines(words, n) for n in (56, 31, 23, 16)], [1, 2, 4, 5])
        folded = typeset.fold_html(text, 23)
        self.assertEqual(folded, '<span class="f">for every line in order.lines: StockReserved(<wbr><span class="nb">line: line)</span></span>')
        self.assertEqual(typeset.fold_html(text, 56), text)   # 들면 접는 자리를 달지 않는다
        row1 = self.table.split('id="fig-t-r1"', 1)[1].split("</tr>", 1)[0]
        self.assertEqual(text_of(row1.split(">", 1)[1]),
                         "1Submitall_lines_fit(order: order) equals yesAwaitingPaymentnothing" + text + ",PaymentRequested()")

    def test_a_table_that_cannot_fold_keeps_its_words_whole(self):
        """낱말을 자르지 않고는 판면에 들 수 없는 표는 넓은 표(wide)로 남고, 라벨은 행 아래로 내린다(설계 3.3절)."""
        long = "A" * 50
        rows = [{"id": "1", "in": ["S"], "on": [long], "kind": "transition", "form": 2, "guard_text": "any", "next": "B" * 40,
                 "does": [], "sends": [{"text": "Done()"}]}]
        px = typeset.column_px(rows)
        self.assertEqual(px["on"], 50 * 7 + 12)
        self.assertGreater(sum(px.values()), typeset.TEXT_PX)
        table = typeset.lifecycle_table(type("F", (), {"rows": rows, "grammar": 2})(), {}, "", "fig-x")
        self.assertTrue(table.startswith('<table class="lc wide"'))
        self.assertIn(f"<td>{long}</td>", table)

    def test_a_long_ending_widens_the_last_column(self):
        rows = [{"id": "1", "in": ["A"], "on": ["E"], "kind": "impossible", "since": ["A1", "A2", "A3", "A4", "A5", "A6"]}]
        px = typeset.column_px(rows)
        self.assertGreaterEqual(px["when"] + px["next"] + px["emits"], len("impossible since A1, A2, A3, A4, A5, A6") * 7)

    def test_results_sit_under_their_row(self):
        """행에 걸린 결과는 그 행 바로 아래에 판면 폭으로 편다. 라벨은 교정지의 그 줄로 잇는다(설계 3.4절 2)."""
        after8 = self.table.split('id="fig-t-r8"', 1)[1].split("</tr>", 1)[1]
        # 표가 판면에 드니 방주의 라벨은 그 행의 마지막 칸 끝에 있고 결과의 행은 검사기의 문장으로 시작한다(설계 3.3절)
        self.assertTrue(after8.startswith('<tr class="res"><td></td><td colspan="5" lang="ko"><p class="msg">'), after8[:200])
        self.assertIn('class="end">handled by RefundOrder<a class="mn" href="#fig-t-r8" lang="ko" data-marks="1"><span class="lab">참고</span></a></td>',
                      self.table)
        k = self.text.split("\n").index("  참고  lifecycle #8 은 RefundOrder 기능으로 넘겨서 이 탐색에서 따라가지 않았습니다")
        self.assertIn(f'<a href="#fig-t-p{k + 1}"><span class="lab">참고</span></a> lifecycle #8 은', after8)
        self.assertEqual(self.table.count('class="res"'), 1)

    def test_each_result_links_to_its_own_proof_line(self):
        """같은 문장의 진단이 둘이거나 한 문장이 다른 줄의 앞부분이어도 제 줄로 잇는다(검사기가 찍는 차례)."""
        def d(label, msg, who=None):
            return {"label": label, "message": msg, "who": who}
        twins = [d("오류", "공허함: 이 행에 도달하는 시나리오가 없습니다", "lifecycle #2"),
                 d("오류", "공허함: 이 행에 도달하는 시나리오가 없습니다", "lifecycle #3a")]
        prefix = [d("오류", "빈칸에 도달: 상태 Draft 에서 사건 CancelNow", "lifecycle"),
                  d("오류", "빈칸에 도달: 상태 Draft 에서 사건 Cancel", "lifecycle")]
        text = ("[2/4] 유한 범위 탐색\n"
                "  오류  [lifecycle #2] 공허함: 이 행에 도달하는 시나리오가 없습니다\n"
                "  오류  [lifecycle #3a] 공허함: 이 행에 도달하는 시나리오가 없습니다\n"
                "  오류  [lifecycle] 빈칸에 도달: 상태 Draft 에서 사건 CancelNow\n"
                "  오류  [lifecycle] 빈칸에 도달: 상태 Draft 에서 사건 Cancel\n")
        result = {"diagnostics": twins + prefix}
        where = typeset.proof_map(result, typeset.proof_lines(text))
        self.assertEqual([where.get(id(x)) for x in twins + prefix], [1, 2, 3, 4])
        self.assertEqual(typeset.proof_line_of(prefix[1], {"diagnostics": prefix[::-1]}, text), 4)   # 차례가 어긋나도 글자로 맞춘다
        self.assertEqual(typeset.proof_map({"diagnostics": [d("오류", "없는 문장")]}, ["  오류  있는 문장"]), {})
        self.assertTrue(typeset.printed_as(d("오류", "x 가 틀렸습니다"), "오류: f.goethe:3: x 가 틀렸습니다"))

    def test_an_empty_cell_is_a_dotted_row_in_its_state_group(self):
        """11행을 지우면 빈칸 (Cancelled, PaymentApproved) 이 Cancelled 묶음의 점선 빈 행이 되고, 그 아래에 닫힘과
        탐색의 문장과 시나리오가 놓인다(설계 3.4절 2, 3단계 조건 3의 자리)."""
        self.assertEqual(self.rows_by_group(self.mtable)[-1], ["Cancelled", ["12"]])
        cancelled = self.mtable.split('data-in="Cancelled"', 1)[1]
        # 표가 판면에 드니 빈칸의 방주 라벨은 그 빈 행의 마지막 칸에 있다(설계 3.3절)
        self.assertIn('<tr class="empty" id="fig-t-c-Cancelled-PaymentApproved" data-cell="Cancelled PaymentApproved">'
                      '<th scope="row" class="no"></th><td>PaymentApproved</td><td></td><td></td><td></td><td>'
                      '<a class="mn" href="#fig-t-c-Cancelled-PaymentApproved" lang="ko" data-marks="2"><span class="lab spot">오류</span>'
                      ' <span class="more">+1</span></a></td></tr>'
                      '<tr class="res"><td></td><td colspan="5" lang="ko"><p class="msg">', cancelled)
        under = cancelled.split('<tr class="empty"', 1)[1]
        self.assertEqual(text_of(under.split("</tr>", 2)[1] + "</tr>"),
                         "오류 빈칸: 상태 Cancelled 에서 사건 PaymentApproved 에 대한 행이 없습니다"
                         "오류 빈칸에 도달: 상태 Cancelled 에서 사건 PaymentApproved"
                         "시나리오: Submit(o1) → Cancel(o1) → PaymentApproved(o1)")
        self.assertIn("        시나리오: Submit(o1) → Cancel(o1) → PaymentApproved(o1)\n", self.mtext)
        self.assertEqual(self.mtable.count('class="empty"'), 1)

    def test_empty_cell_of_a_state_without_rows_gets_its_own_group(self):
        """행이 하나도 없는 상태의 빈칸들은 표 끝에 그 상태의 묶음 하나로 모인다."""
        def empty(state, event):
            return {"code": "empty-cell", "label": "오류", "severity": "error", "message": f"빈칸 {state} {event}",
                    "params": {"state": state, "event": event}, "location": {"section": "lifecycle", "row": None}}
        result = {"diagnostics": [empty("Gone", "E"), empty("Gone", "F"), empty("Lost", "E"), empty("Gone", "G")]}
        t = typeset.lifecycle_table(self.feat, result, "", "fig-t")
        self.assertEqual([g[0] for g in self.rows_by_group(t)][-2:], ["Gone", "Lost"])
        self.assertEqual(t.count('<tbody data-in="Gone">'), 1)
        gone = t.split('<tbody data-in="Gone">', 1)[1].split("</tbody>", 1)[0]
        self.assertEqual(re.findall(r'data-cell="([^"]*)"', gone), ["Gone E", "Gone F", "Gone G"])

    def test_verdict_line(self):
        """판정 줄은 결과와 라벨별 개수다. 개수는 교정지의 첫 그 줄로 잇는다(설계 3.4절 1, 3.1절의 와이어프레임)."""
        self.assertEqual(text_of(typeset.verdict_line(self.result, self.text, "fig-t")), "결과: 통과 · 오류 0 · 충돌 0")
        self.assertNotIn("spot", typeset.verdict_line(self.result, self.text, "fig-t"))
        v = typeset.verdict_line(self.mresult, self.mtext, "fig-t")
        self.assertEqual(text_of(v), "결과: 실패 · 오류 3 · 충돌 1")
        self.assertIn('<span class="lab">결과: 실패</span>', v)   # 별색은 고치라는 곳(개수)에만
        lines = self.mtext.split("\n")
        self.assertIn(f'href="#fig-t-p{lines.index("  오류  빈칸: 상태 Cancelled 에서 사건 PaymentApproved 에 대한 행이 없습니다") + 1}"', v)
        self.assertIn(f'href="#fig-t-p{[k for k, ln in enumerate(lines) if ln.startswith("  충돌  E2")][0] + 1}"', v)

    def test_verdict_of_a_stopped_or_crashed_check(self):
        files = {"commerce.goethe": example("commerce.goethe"), "small.world": example("small.world"),
                 "f.goethe": "feature F uses Commerce\nnot a clause\n"}
        run = runner.run_job(files, [["check", "f.goethe"]])[0][0]
        self.assertEqual(run["exit"], 2)
        first = next(ln for ln in run["stdout"].split("\n") if ln.startswith("오류: "))
        self.assertEqual(text_of(typeset.verdict_line(run["result"], run["stdout"], "fig-t")), first)
        self.assertEqual(text_of(typeset.verdict_line({"exit": 3}, "", "fig-t")), "결과: 검사기가 멈췄습니다")

    def test_outside_the_plate(self):
        """도판이 보이지 않는 절의 결과는 "이 도판 밖"에 모은다. 참고는 세지 않는다(설계 3.4절 3)."""
        self.assertEqual(typeset.outside_line(self.result, self.text, "fig-t", "lifecycle"), "")
        self.assertEqual(text_of(typeset.outside_line(self.mresult, self.mtext, "fig-t", "lifecycle")),
                         "이 도판 밖: observes, examples E2")

    def test_proof_sheet_is_the_output_letter_for_letter(self):
        """교정지의 textContent 는 검사기의 출력이다(결정 16). 3단계 조건 2 와 3 의 글이다."""
        self.assertEqual(self.text, demo_lines(6, 41))
        self.assertEqual(self.mtext, demo_lines(48, 83))
        for text in (self.text, self.mtext, "끝에 줄바꿈 없음", "가\n\n나\n"):
            p = page(typeset.proof_sheet(text, "fig-t"))
            self.assertEqual(p.texts["fig-t-proof"], text)
            self.assertEqual(p.errors, [])

    def test_only_label_words_at_the_head_of_a_line_get_the_spot(self):
        sheet = typeset.proof_sheet(self.mtext, "fig-t")
        self.assertEqual(sheet.count('<span class="lab spot">'), 4)   # 오류 셋, 충돌 하나
        self.assertIn('<span class="pl" id="fig-t-p4" style="--h:8ch">  <span class="lab spot">오류</span>  빈칸:', sheet)
        self.assertNotIn("spot", typeset.proof_sheet(self.text, "fig-t"))
        self.assertIn('<span class="lab spot">오류</span>: a.goethe:1: x', typeset.proof_sheet("오류: a.goethe:1: x\n", "fig-t"))

    def test_wrapped_lines_hang_where_their_text_starts(self):
        self.assertEqual([typeset.hang_of(x) for x in ("기능 PlaceOrder", "  통과  상태", "       ⇒ o1:", "        시나리오: S",
                                                        "  #1  Submit(o1)", "", "오류: f:1: x")], [2, 8, 9, 8, 2, 2, 2])
        self.assertNotIn("style=", typeset.proof_sheet("기능 F\n", "fig-t"))

    def test_table_is_english_and_results_under_rows_are_korean(self):
        """Goethe 낱말에는 lang="en" 을 준다(설계 3.8절). 행 아래의 검사기 문장은 한국어다."""
        self.assertTrue(self.table.startswith('<table class="lc" lang="en" translate="no"'))
        # 방주의 라벨(a.mn)도 한국어 낱말이다
        self.assertEqual(self.table.count('lang="ko"'), self.table.count('class="res"') + self.table.count('class="mn"'))
        self.assertEqual(text_of(re.search(r"<caption>.*?</caption>", self.table).group(0)),
                         "lifecycle Order.state resting: Draft, Paid, Cancelled")
        head = build.read_text(os.path.join(build.PROTOTYPE, "place_order.goethe")).split("\n")[17]
        self.assertEqual(" ".join(head.split()), "lifecycle Order.state resting: Draft, Paid, Cancelled")   # 낱말을 더하지 않음

    def test_proof_sheet_marks_lines_changed_from_the_printed_state(self):
        """인쇄 상태와 줄 단위로 견줘 달라진 줄에만 표시를 단다(설계 3.4절 4). 같은 글이면 표시가 없다."""
        self.assertNotIn("chg", typeset.proof_sheet(self.text, "fig-t", base=self.text))
        sheet = page(typeset.proof_sheet(self.mtext, "fig-t", base=self.text))
        lines = self.mtext.split("\n")
        marked = [lines[int(a["id"].rsplit("p", 1)[1]) - 1] for t, a in sheet.order if t == "span" and a.get("class") == "pl chg"]
        self.assertEqual(marked, [
            "  오류  빈칸: 상태 Cancelled 에서 사건 PaymentApproved 에 대한 행이 없습니다",
            "  오류  observes 의 송신 사건 RefundRequested 을(를) 내보내는 행이 없습니다",
            "  도달 가능한 상태 648개, 전이 6012개를 모두 확인했습니다",
            "  오류  [lifecycle] 빈칸에 도달: 상태 Cancelled 에서 사건 PaymentApproved",
            "        시나리오: Submit(o1) → Cancel(o1) → PaymentApproved(o1)",
            "  충돌  E2  Submit(o1) → PaymentTimeout(o1) → PaymentApproved(o1)  ⇒  (count of RefundRequested(o1)) equals 1 (이 예시를 확인하지 못합니다: 표에 3번째 걸음 PaymentApproved(o1) 에 맞는 행이 없습니다)",
            "결과: 실패. 위 오류를 해결해야 합니다.",
        ])

    def test_typeset_reads_no_files_and_imports_only_the_standard_library(self):
        """빌드와 워커가 같은 파일을 쓰므로(설계 8.1절 "공용") 파일을 읽거나 검사기를 부르지 않는다."""
        import ast
        tree = ast.parse(build.read_text(os.path.join(HERE, "typeset.py")))
        imports = sorted({n.name for x in ast.walk(tree) if isinstance(x, ast.Import) for n in x.names}
                         | {x.module for x in ast.walk(tree) if isinstance(x, ast.ImportFrom)})
        # 검사기에서는 시나리오의 글(fmt_trace)만 빌린다
        self.assertEqual(imports, ["difflib", "goethe_lang.fmt", "html", "re", "unicodedata"])
        calls = {x.func.id for x in ast.walk(tree) if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)}
        self.assertNotIn("open", calls)


class PlateTest(unittest.TestCase):
    """도판 5-1 의 인쇄 상태(3단계 조건 2, PG-05b): 스크립트 없이 12행이 상태별 표로 보이고, 교정지의
    textContent 가 demo_output.txt:6-41 과 같다."""

    @classmethod
    def setUpClass(cls):
        cls.html = build.read_bytes(os.path.join(build.SITE, "ch05.html")).decode("utf-8")
        cls.page = page(cls.html)
        cls.imposition = build.read_json(build.IMPOSITION)

    def test_proof_sheet_is_demo_output_lines_6_to_41(self):
        self.assertEqual(self.page.texts["fig-5-1-proof"], demo_lines(6, 41))

    def test_twelve_rows_in_four_state_groups_without_scripts(self):
        rows = [a["data-row"] for t, a in self.page.order if t == "tr" and "data-row" in a]
        self.assertEqual(rows, [str(n) for n in range(1, 13)])
        self.assertEqual([a["data-in"] for t, a in self.page.order if t == "tbody" and "data-in" in a],
                         ["Draft", "AwaitingPayment", "Paid", "Cancelled"])
        # 스크립트는 쪽 머리의 짧은 스크립트(읽기 설정의 값을 첫 그림 전에 담. PG-06d)와 살아 있는 도판의 book.js 하나이고
        # (PG-05c), 쪽에는 단추도 이벤트 속성도 없다. 단추는 그 스크립트가 붙이므로 스크립트가 꺼진 화면에 죽은 단추가
        # 남지 않는다(설계 3.2절 "살아 있는 자리")
        self.assertEqual([a for t, a in self.page.order if t == "script"], [{}, {"type": "module", "src": "static/book.js"}])
        self.assertEqual([t for t, _ in self.page.order if t in ("button", "input", "textarea", "select")], [])
        self.assertNotRegex(self.html, r"\son[a-z]+=")

    def test_plate_reads_in_the_order_of_the_wireframe(self):
        """표 → 원문 보기 → 판정 줄 → (이 도판 밖) → 교정지 (설계 3.1절)."""
        fig = self.html.split('id="fig-5-1"', 1)[1].split("</figure>", 1)[0]
        order = [fig.index(m) for m in ('<table class="lc', '<details class="srcview">', '<p class="verdict"', '<div class="proof">')]
        self.assertEqual(order, sorted(order))
        self.assertIn("결과: 통과 · 오류 0 · 충돌 0", self.page.texts["fig-5-1"])
        self.assertIn("교정지 · python3 goethe.py check place_order.goethe", self.page.texts["fig-5-1"])
        self.assertNotIn('class="away"', fig)
        self.assertNotIn("조판자 주", fig)   # 이 절에는 주석이 없다

    def with_figure(self, **show):
        imp = json.loads(json.dumps(self.imposition))
        chapter_entry(imp)["figures"][0]["show"].update(show)
        return imp

    def test_another_statement_typesets_its_own_results(self):
        h = build.build_chapters(imposition=self.with_figure(file="place_order_missing_row.goethe"))["ch05.html"]
        p = page(h)
        self.assertEqual(p.texts["fig-5-1-proof"], demo_lines(48, 83))
        self.assertIn("결과: 실패 · 오류 3 · 충돌 1", p.texts["fig-5-1"])
        self.assertIn("이 도판 밖: observes, examples E2", p.texts["fig-5-1"])

    def test_printed_cells_are_the_source_cells_in_order(self):
        """찍힌 표의 칸(<th scope=row>, 묶음 머리, <td>)을 차례대로 읽으면 원문의 칸이다(조판 원칙 1)."""
        src = build.read_text(os.path.join(build.PROTOTYPE, "place_order.goethe")).split("\n")
        table = re.search(r'<table class="lc[" ].*?</table>', self.html).group(0)
        rows = build.printed_rows(table)
        self.assertEqual(list(rows), [str(n) for n in range(1, 13)])
        for rid, cells in rows.items():
            self.assertEqual(cells, build.source_cells(src[18 + int(rid)]), rid)

    def test_build_stops_when_the_table_would_change_words(self):
        """칸의 낱말이 바뀌거나, 열의 차례가 바뀌거나, 행이 빠지면 빌드가 멈춘다. 찍힌 HTML 을 견준다."""
        saved_cells, saved_table = typeset.row_cells, typeset.lifecycle_table
        # 2행의 when 칸과 next 칸을 맞바꾼다. when 칸은 접은 조각(span.f)이라 칸째로 옮긴다(PG-21)
        swap = (r'(<tr id="[^"]*-r2".*?<td>Submit</td>)(<td>.*?</td>)(<td>Draft</td>)', r"\1\3\2")
        breakers = [
            ("cells", lambda r: dict(saved_cells(r), when="ALWAYS") if "when" in saved_cells(r) else saved_cells(r)),
            ("table", lambda *a: re.sub(*swap, saved_table(*a))),
            ("table", lambda *a: re.sub(r'<tr id="[^"]*-r7".*?</tr>', "", saved_table(*a))),
        ]
        try:
            for what, fn in breakers:
                with self.subTest(what=what):
                    if what == "cells":
                        typeset.row_cells = fn
                    else:
                        typeset.lifecycle_table = fn
                    with self.assertRaises(build.BuildError) as cm:
                        build.build_chapters()
                    self.assertRegex(str(cm.exception), "원문과 다릅니다|진술의 행과 다릅니다")
                    typeset.row_cells, typeset.lifecycle_table = saved_cells, saved_table
        finally:
            typeset.row_cells, typeset.lifecycle_table = saved_cells, saved_table

    def test_build_stops_when_the_plate_cannot_be_read_or_differs_from_the_cli(self):
        saved_run, saved_cli = runner.run_job, build.cli_run
        try:
            def stopped(files, argvs, *a, **k):
                runs, n = saved_run(files, argvs, *a, **k)
                runs[0]["exit"] = 2
                return runs, n
            runner.run_job = stopped
            with self.assertRaises(build.BuildError) as cm:
                build.build_chapters()
            self.assertIn("종료 코드 2", str(cm.exception))
            runner.run_job = saved_run
            build.cli_run = lambda *a, **k: [dict(saved_cli(*a, **k)[0], stdout="다른 글\n")]
            with self.assertRaises(build.BuildError) as cm:
                build.build_chapters()
            self.assertIn("CLI 의 출력과 다릅니다", str(cm.exception))
        finally:
            runner.run_job, build.cli_run = saved_run, saved_cli

    def test_only_the_lifecycle_part_is_typeset(self):
        with self.assertRaises(build.BuildError):
            build.build_chapters(imposition=self.with_figure(part="always"))

    def test_comments_in_the_part_get_a_typesetters_note(self):
        """파서가 버리는 주석은 조판에 실리지 않으므로 조판 머리에 그 줄 수를 적는다(설계 3.2절 원칙 3)."""
        src = build.read_text(os.path.join(build.PROTOTYPE, "place_order.goethe"))
        with tempfile.TemporaryDirectory(dir=build.PLAYGROUND) as d:
            for n in ("commerce.goethe", "small.world"):
                shutil.copy(os.path.join(build.PROTOTYPE, n), d)
            with open(os.path.join(d, "place_order.goethe"), "w", encoding="utf-8") as fh:
                fh.write(src.replace("| ignored |\n  | 8 ", "| ignored |  -- 주석 한 줄\n  | 8 "))
            h = build.build_chapters(imposition=self.with_figure(dir=build.rel(d)))["ch05.html"].decode("utf-8")
        self.assertIn('<p class="tnote"><span class="lab">조판자 주</span> 주석 1줄은 원문 보기에 있습니다.</p>', h)
        self.assertIn("-- 주석 한 줄", page(h).texts["fig-5-1-src"])


# ───────────────────────── 결과의 자리와 방주 (4단계 PG-06b) ─────────────────────────

ALL_FILES = {n: example(n) for n in build.example_names()}
_RESULT_RUNS = {}


def results_of(*argvs):
    """예시 파일 전부를 한 폴더에 두고 명령들을 차례로 돌린 결과들(장부를 함께 쓴다). [(result, stdout)] 이다."""
    key = tuple(tuple(a) for a in argvs)
    if key not in _RESULT_RUNS:
        runs, _n = runner.run_job(ALL_FILES, [list(a) for a in argvs])
        _RESULT_RUNS[key] = [(r["result"], r["stdout"]) for r in runs]
    return _RESULT_RUNS[key]


def table_places(table):
    """조판된 표에서 행의 차례대로 (자리, 그 행의 방주 라벨 글, 그 행 아래의 결과 문장들). 자리는 행 번호나 'cell 상태 사건'이다."""
    out = []
    for tr in re.findall(r"<tr\b[^>]*>.*?</tr>", table, flags=re.S):
        head = re.match(r"<tr\b([^>]*)>", tr).group(1)
        mn = re.findall(r'<a class="mn"[^>]*>(.*?)</a>', tr)
        mark = text_of(mn[0]) if mn else None
        if 'class="res"' in head:
            msgs = [re.sub(r"^\S+ ", "", text_of(m)) for m in re.findall(r'<p class="msg">(.*?)</p>', tr)]
            if not out:   # 절 머리(표 위)의 결과
                out.append(["head", None, []])
            out[-1][2].extend(msgs)
            if mark is not None:   # 판면보다 넓은 표는 방주의 라벨을 행 아래로 내린다(설계 3.3절)
                out[-1][1] = mark
        elif "data-row=" in head:
            out.append([re.search(r'data-row="([^"]*)"', head).group(1), mark, []])
        elif 'class="empty"' in head:
            out.append(["cell " + html.unescape(re.search(r'data-cell="([^"]*)"', head).group(1)), mark, []])
    return out


class ResultPlacesTest(unittest.TestCase):
    """여덟 종류 결과의 자리(설계 3.4절)와 방주의 라벨(3.2절). 4단계 조건 3: 행 아래의 결과와 방주의 라벨이 놓인 자리가
    구조화된 결과의 ref 와 같다(스냅숏). 방주 상자가 겹치지 않는 것은 브라우저 selftest 가 잰다(tools/selftest_browser.py)."""

    @classmethod
    def setUpClass(cls):
        cls.spec_html, cls.spec, cls.spec_text = build.margin_specimen_parts()
        cls.chapters = build.build_chapters()

    def expected_places(self, result):
        """구조화된 결과에서 셈한 자리: {자리: [문장]} (행은 번호, 빈칸은 'cell 상태 사건'). 표에 놓이는 lifecycle 의 것만이다."""
        want = {}
        for d in result["diagnostics"]:
            sec, row, _st = typeset.ref_of(d)
            if sec != "lifecycle":
                continue
            p = d.get("params") or {}
            if row is not None:
                key = row
            elif d["code"] in ("empty-cell", "empty-cell-reached"):
                key = f"cell {p['state']} {p['event']}"
            else:
                continue
            want.setdefault(key, []).append(d["message"])
        return want

    def test_specimen_crowds_four_results_on_row_two(self):
        # 견본: 2행의 조건을 틀리게 고쳐 2행에 결과 넷이 몰린다(포화 주의 셋과 공허함 하나). 1행에는 결과가 없다.
        # goethe-lang 의 결정 259 로 조건 확인(guard-pair)이 없어졌고, 두 조건이 덮지 못하는 값은 탐색의 머리 결과로 나온다
        by_row = {}
        for d in self.spec["diagnostics"]:
            if typeset.ref_of(d)[1]:
                by_row.setdefault(typeset.ref_of(d)[1], []).append(d["code"])
        self.assertEqual(by_row["2"], ["count-over-cap"] * 3 + ["vacuous"])
        self.assertNotIn("1", by_row)
        self.assertEqual(self.spec["exit"], 1)

    def test_places_snapshot(self):
        """스냅숏: 견본과 도판 6-1 에서 행마다(빈칸은 'cell 상태 사건') 놓인 결과의 수와 첫 문장, 방주의 라벨. 값을 글로 적어 둔다."""
        def snap(table):
            return {k: (len(msgs), msgs[0] if msgs else None, m) for k, m, msgs in table_places(table) if msgs or m}
        self.assertEqual(snap(self.spec_html), {
            # goethe-lang 의 C-59(평가 반복 15바퀴의 오류 2)부터 그 글의 머리에 칸(상태 × 사건)을 적는다
            "head": (1, "Draft × Submit: 조건이 정확히 하나만 성립해야 하는데 0개가 성립합니다", None),
            "2": (4, "lifecycle #2: 사건 횟수는 3 에서 멈추므로(포화) 'at least 4' 비교는 실제 횟수와 다를 수 있습니다", "오류 +3"),
            "8": (1, "lifecycle #8 은 RefundOrder 기능으로 넘겨서 이 탐색에서 따라가지 않았습니다", "참고")})
        t61 = re.search(r'<table class="lc.*?</table>', self.chapters["ch06.html"].decode(), re.S).group(0)
        self.assertEqual(snap(t61), {"11": (1, "불일치 발견  (가장 짧은 반례, 사건 3개)", "불일치")})
        t51 = re.search(r'<table class="lc.*?</table>', self.chapters["ch05.html"].decode(), re.S).group(0)
        self.assertEqual(snap(t51), {"8": (1, "lifecycle #8 은 RefundOrder 기능으로 넘겨서 이 탐색에서 따라가지 않았습니다", "참고")})

    def test_results_under_rows_are_the_refs_of_the_result(self):
        for name, table, result in [
                ("견본", re.search(r'<table class="lc.*?</table>', self.spec_html, re.S).group(0), self.spec),
                ("도판 6-1", re.search(r'<table class="lc.*?</table>', self.chapters["ch06.html"].decode(), re.S).group(0),
                 results_of(["test", "place_order.goethe", "--impl", "order_service_buggy.py"])[0][0])]:
            with self.subTest(name):
                got = {k: msgs for k, _m, msgs in table_places(table) if msgs and k != "head"}
                self.assertEqual(got, self.expected_places(result))

    def test_one_margin_label_per_row_first_mark_and_plus_n(self):
        places = {k: m for k, m, _ in table_places(self.spec_html)}
        # 2행: 주의 셋(포화)과 공허함(오류)이다. 첫 표시는 무게가 가장 큰 것(오류)이고 나머지 셋이 +3 이다.
        # goethe-lang 의 결정 259 로 1행의 조건 확인과 그 짝 번호(오류 #1, 오류 #2)가 없어져 1행에는 라벨이 없다
        self.assertEqual(places["2"], "오류 +3")
        self.assertIsNone(places["1"])
        self.assertEqual(places["8"], "참고")
        self.assertIsNone(places["3"])
        self.assertEqual(self.spec_html.count('class="mn"'),
                         sum(1 for m in places.values() if m) + self.spec_html.count('<p class="sh'))
        # 견본의 표는 틀린 조건이 길지만 칸 안에서 접어 판면에 든다. 그래서 라벨은 그 행의 마지막 칸 끝(방주 단)에 있고,
        # 결과의 행은 검사기의 문장으로 시작한다
        self.assertIn('<table class="lc" lang="en"', self.spec_html)
        row2, res2 = re.search(r'(<tr id="fig-m-1-r2".*?</tr>)(<tr class="res">.*?</tr>)', self.spec_html).groups()
        self.assertIn('OrderRejected()<a class="mn" href="#fig-m-1-r2" lang="ko" data-marks="4">'
                      '<span class="lab spot">오류</span> <span class="more">+3</span></a></td>', row2)
        self.assertIn('<td colspan="5" lang="ko"><p class="msg">', res2)
        self.assertNotIn('class="mn"', res2)
        # 방주의 라벨은 칸의 낱말이 아니다: 빌드가 읽는 칸은 원문과 같다
        self.assertEqual(build.printed_rows(self.spec_html)["2"][2], "Submit")

    def test_a_label_folded_under_its_row_is_not_said_twice(self):
        """1000px 미만의 창과 종이에는 방주가 없어 라벨이 그 행 아래로 접히고, 바로 다음 줄의 결과가 같은 라벨로 시작한다. 그때는
        라벨을 감춘다(PG-22). 양식이 기대는 꼴도 본다: 라벨이 있는 행의 바로 다음 행이 결과이고, 결과의 줄마다 라벨이 있다. 다른
        행의 진단에서 온 표시가 든 라벨(data-pair)은 아래의 결과가 그 말을 하지 않으므로 감추지 않는다."""
        css = build.read_text(os.path.join(build.STATIC, "book.css"))
        self.assertIn("@media (max-width: 999px) { .place > a.mn:not([data-pair]):has(~ .res .lab), "
                      "table.lc tr:has(+ tr.res .msg .lab) a.mn:not([data-pair]) { display: none; } }", css)
        rows = []
        for name, out in self.chapters.items():
            for m in re.finditer(r'<tr id="([^"]+)"(?:(?!</tr>).)*<a class="mn"([^>]*)>(.*?)</a></td></tr>(<tr class="res">.*?</tr>)?',
                                 out.decode("utf-8"), re.S):
                rows.append(m.group(1))
                if " data-pair" in m.group(2):
                    continue
                self.assertIsNotNone(m.group(4), m.group(1))
                said = re.findall(r'<p class="msg">(?:<a [^>]*>)?<span class="lab[^>]*>(.*?)</span>', m.group(4))
                self.assertIn(re.split(r" [#+]", text_of(m.group(3)))[0], said, m.group(1))
        self.assertGreaterEqual(len(rows), 6, rows)      # 4장, 5장, 6장의 도판과 11장의 연습

    def test_margin_first_mark_is_the_heaviest(self):
        marks = [("주의", False, 1, 0), ("오류 나중", True, 0, 5), ("참고", False, 2, 1), ("오류 먼저", True, 0, 3)]
        self.assertEqual(text_of(typeset.margin_html(marks, "x")), "오류 먼저 +3")
        self.assertEqual(typeset.margin_html([], "x"), "")

    def test_paired_rows_carry_each_others_number(self):
        d = {"code": "overlap", "label": "오류", "severity": "error", "message": "겹침", "params": {"rids": ["6", "7"]},
             "location": {"section": "lifecycle", "row": "7"}}
        marks = typeset.row_marks({"7": [d]}, {id(d): 4})
        self.assertEqual(marks, {"7": [("오류 #6", True, 0, 4)], "6": [("오류 #7", True, 0, 4, True)]})
        # 겹침의 글은 7행의 아래에만 있다. 6행의 라벨은 제 결과가 따로 있어도 좁은 폭에서 감추지 않게 표시한다(PG-22)
        note = {"code": "handled", "label": "참고", "severity": "note", "message": "넘김", "location": {"section": "lifecycle", "row": "6"}}
        both = typeset.row_marks({"7": [d], "6": [note]}, {id(d): 4, id(note): 5})
        self.assertEqual(typeset.margin_html(both["6"], "x"),
                         '<a class="mn" href="#x" lang="ko" data-marks="2" data-pair><span class="lab spot">오류 #7</span> <span class="more">+1</span></a>')
        for own in (both["7"], typeset.diag_marks([note])):
            self.assertNotIn("data-pair", typeset.margin_html(own, "x"))
        # 빌드가 읽는 칸의 낱말에 이 라벨은 들지 않는다
        self.assertEqual(build.MARGIN_LABEL.sub("", "Submit" + typeset.margin_html(both["6"], "x")), "Submit")

    def test_test_mismatch_sits_under_the_row_it_expected(self):
        result, text = results_of(["test", "place_order.goethe", "--impl", "order_service_buggy.py"])[0]
        self.assertEqual(typeset.ref_of(result["mismatch"]), ("lifecycle", "11", None))
        fig = page(self.chapters["ch06.html"]).texts["fig-6-1"]
        self.assertIn("불일치 불일치 발견  (가장 짧은 반례, 사건 3개)"
                      "시나리오 Submit(o1) → Cancel(o1) → PaymentApproved(o1)"
                      "진술이 요구하는 것 o1: Cancelled → Cancelled, emits RefundRequested(o1)  (lifecycle #11)"
                      "구현이 한 것 o1: Cancelled → Cancelled, emits nothing", fig)
        # 세 줄의 머리 낱말은 교정지의 머리와 같다
        for k in typeset.MISMATCH:
            self.assertTrue(any(ln.strip().startswith(k) and ":" in ln for ln in text.split("\n")), k)
        self.assertIn("결과: 실패 · 불일치 1", fig)

    def test_statements_carry_evidence_in_the_margin_and_results_below(self):
        result, text = results_of(["check", "place_order.goethe"], ["test", "place_order.goethe", "--impl", "order_service.py"],
                                  ["audit", "place_order.goethe"])[-1]
        body = self.chapters["ch06.html"].decode()
        fig = re.search(r'<figure class="plate" id="fig-6-2".*?</figure>', body, re.S).group(0)
        sts = re.findall(r'<div class="st" id="fig-6-2-s([^"]+)" data-statement="\1" data-section="always">(.*?)</pre>'
                         r'(<a class="mn".*?</a>)', fig, re.S)
        rows = {r["statement"]: r for r in result["rows"]}
        self.assertEqual([s for s, _b, _m in sts], [f"I{k}" for k in range(1, 11)])   # 새 꼴은 I6~I10 을 더했다
        for sid, _b, mn in sts:
            r = rows[sid]
            self.assertEqual(text_of(mn), f"{', '.join(r['requires'])} {typeset.STATUS[r['status']]}")
        # 감사가 미달로 친 문장(A1, L1)은 이 도판 밖이다
        self.assertIn("이 도판 밖: assumes A1, within L1", text_of(fig))
        # 상태 낱말과 표의 머리는 교정지의 낱말과 같다
        lines = text.split("\n")
        head = next(ln for ln in lines if ln.strip().startswith("문장"))
        self.assertEqual(head.split(), " ".join(typeset.AUDIT_HEAD).split())
        for r in result["rows"]:
            self.assertTrue(any(ln.split()[:1] == [r["statement"]] and f" {typeset.STATUS[r['status']]}  [" in ln for ln in lines))
        # 증거의 이름은 길고 끊을 데가 없다. 지문 앞에서 꺾이게 해 휴대 전화 폭에 표가 들어맞는다(PG-22). 글자는 그대로다
        self.assertRegex(fig, r"order_service\.py@<wbr>[0-9a-f]{12}")
        self.assertRegex(text_of(fig), r"order_service\.py@[0-9a-f]{12}")
        self.assertIn("이 단위가 기대는 것", text_of(fig))   # 신뢰 목록의 묶음. C-37 의 검사기가 머리줄을 바꿨다

    def test_monitor_findings_sit_under_their_statements(self):
        result, text = results_of(["monitor", "place_order.goethe", "log_late.jsonl"])[0]
        with contextlib.redirect_stdout(io.StringIO()):
            import goethe
            _v, feat, _w = goethe.load(os.path.join(build.PROTOTYPE, "place_order.goethe"))
        lines = example("place_order.goethe").split("\n")
        h = typeset.statements_html(feat, lines, result, text, "fig-t", ["assumes", "within"], only_marked=True)
        got = re.findall(r'data-statement="([^"]+)".*?<a class="mn"[^>]*>(.*?)</a><div class="res" lang="ko">(.*?)</div></div>', h, re.S)
        # 라벨은 발견이고, 감사가 없는 도판이므로 같은 방주 상자의 다음 줄에 원문의 requires 줄이 증거 표시로 있다(PG-06c)
        self.assertEqual([(s, text_of(re.sub(r'<span class="ev".*?</span>', "", m)), text_of(re.search(r'<span class="ev".*?</span>', m).group(0)))
                          for s, m, _r in got], [("A1", "발견", "requires monitored"), ("L1", "발견", "requires checked, monitored")])
        self.assertIn("가정 A1 이(가) 깨진 것이 관측되었습니다", text_of(got[0][2]))
        self.assertIn("기한 L1 위반", text_of(got[1][2]))
        self.assertNotIn('data-statement="A2"', h)

    def test_appendix_b_places_are_the_refs(self):
        body = self.chapters["appendix-b.html"].decode()
        runs = build.demo_runs()
        res = results_of(*[r["argv"] for r in runs])
        for k, (result, _text) in enumerate(res, 1):
            sec = re.search(rf'<section class="step" id="b-{k}".*?</section>', body, re.S).group(0)
            got = re.findall(r'data-place="([^"]+)"', sec)
            want = []
            if result["command"] in ("check", "test", "monitor"):
                for d in result["diagnostics"]:
                    key = typeset.place_key(d)
                    if key and not (result["command"] == "check" and typeset.ref_of(d)[0] == "examples"):
                        name = " ".join(str(x) for x in key)
                        if name not in want:
                            want.append(name)
            with self.subTest(step=k):
                self.assertEqual([html.unescape(g) for g in got], want)
        self.assertIn('data-place="row 11"', re.search(r'<section class="step" id="b-4".*?</section>', body, re.S).group(0))

    def test_questions_and_diff_words_are_the_proofs(self):
        q, qtext = results_of(["questions", "place_order.goethe"])[0]
        h = typeset.questions_html(q, qtext, "fig-t")
        self.assertEqual(h.count('<section class="q"'), len(q["open"]))
        self.assertNotIn("<button", h)
        for k in typeset.QUESTION:
            self.assertTrue(any(ln.strip().startswith(k) for ln in qtext.split("\n")), k)
        t = text_of(h)
        self.assertIn("사람이 답해야 하는 질문 8개", t)
        self.assertIn("검토되지 않은 문장이 기각한 변이 31개", t)
        self.assertIn("이미 답한 변이 1개", t)
        self.assertIn("결과: 통과 · 주의 5 · 질문 8", text_of(typeset.verdict_line(q, qtext, "fig-t")))   # 주의는 I6~I10 의 "이 범위에서 비활성"
        d, dtext = results_of(["diff", "place_order.goethe", "place_order_v2.goethe"])[0]
        h = typeset.diff_html(d, dtext, "fig-t")
        for _key, title in typeset.DIFF_GROUPS:
            self.assertTrue(any(ln.startswith(title) for ln in dtext.split("\n")), title)
            self.assertIn(title, text_of(h))
        for k in typeset.BEFORE_AFTER:
            self.assertTrue(any(ln.strip().startswith(k + ":") for ln in dtext.split("\n")), k)
        self.assertIn('<span class="lab spot">약화</span>', h)
        self.assertIn("판정: 보증이 약해졌습니다 (I5)", text_of(h))
        self.assertIn("[I5] 불변식이 깨집니다", text_of(h))
        self.assertIn("결과: 실패 · 약화 1 · 오류 2 · 충돌 1", text_of(typeset.verdict_line(d, dtext, "fig-t")))

    def test_a_questions_conflict_has_no_question_count(self):
        """원본 진술에서 어긋나는 예시가 있으면 questions 는 변이를 만들지 않고 충돌로 끝나 결과에 open 이 없다. 판정 줄은
        질문의 수를 적지 않는다(goethe-lang C-44 의 오류 3. 작업장의 판정 줄과 같다)."""
        q, qtext = results_of(["questions", "place_order_v2.goethe"])[0]
        self.assertNotIn("open", q)
        self.assertEqual(text_of(typeset.verdict_line(q, qtext, "fig-t")), "결과: 실패 · 충돌 1")

    def test_usage_list_and_examples(self):
        result, text = results_of(["check", "place_order_missing_row.goethe"])[0]
        u = typeset.usage_html(result, text, "fig-t", linked=True)
        self.assertEqual(re.findall(r'<li id="fig-t-u(\d+)">', u), [r["row"] for r in result["rows"]])
        self.assertIn('<a href="#fig-t-r1">#1</a>', u)
        self.assertIn("⇒ ", text_of(u))
        e = typeset.examples_html(result, text, "fig-t")
        self.assertIn('<span class="lab">통과</span> <code lang="en" translate="no">E1</code>', e)
        self.assertIn('<span class="lab spot">충돌</span>', e)
        self.assertEqual(typeset.usage_html({"command": "test"}, "", "f"), "")

    def test_parse_error_shows_the_source_with_the_line_marked(self):
        files = dict(DEMO_FILES)
        files["place_order.goethe"] = files["place_order.goethe"].replace("observes", "observez", 1)
        runs, _n = runner.run_job(files, [["check", "place_order.goethe"]])
        r = runs[0]
        self.assertEqual(r["exit"], 2)
        h = typeset.parse_error_html(files, r["result"], "fig-t")
        err = r["result"]["errors"][0]
        line = err["location"]["line"]
        self.assertIn(f'<span class="l bad" data-line="{line}">', h)
        self.assertIn(err["message"], text_of(h))
        self.assertEqual(h.count('class="l bad"'), 1)
        no_line = {"exit": 2, "errors": [{"label": "오류", "message": "어휘를 읽지 못합니다",
                                           "location": {"file": "commerce.goethe", "line": None}}]}
        h2 = typeset.parse_error_html(files, no_line, "fig-t")
        self.assertIn('<div class="res" lang="ko"><p class="msg">', h2)
        self.assertNotIn("l bad", h2)
        self.assertIn("검사기가 이 원고를 읽다가 멈췄습니다", typeset.parse_error_html(files, {"exit": 3}, "fig-t"))
        self.assertEqual(typeset.parse_error_html(files, {"exit": 0}, "fig-t"), "")

    def test_figures_of_chapters_six_to_eight_are_print_state(self):
        for f, fid in [("ch06.html", "fig-6-1"), ("ch06.html", "fig-6-2"), ("ch07.html", "fig-7-1"), ("ch08.html", "fig-8-1")]:
            body = self.chapters[f].decode()
            fig = re.search(rf'<figure class="plate[^"]*" id="{fid}"[^>]*>', body).group(0)   # 7-1 은 문답 도판(plate qa. PG-07d)
            self.assertNotIn("data-plate", fig)
            self.assertNotIn("<button", body)
            p = page(body)
            hrefs = [a["href"] for a in p.attrs if a.get("href", "").startswith("#fig-")]
            self.assertTrue(hrefs)
            for href in hrefs:
                self.assertIn(href[1:], p.texts, href)

    def test_outside_names_come_from_the_ref(self):
        result, text = results_of(["test", "place_order.goethe", "--impl", "order_service_buggy.py"])[0]
        self.assertEqual(text_of(typeset.outside_line(result, text, "fig-t", ("always",))), "이 도판 밖: lifecycle #11")
        row_less = {"code": "test-mismatch", "label": "불일치", "severity": "error", "message": "불일치 발견",
                    "location": {"section": None}, "params": {"row": None}}
        self.assertEqual(typeset.ref_of(row_less), ("lifecycle", None, None))

    def test_proof_links_reach_diff_self_check_and_audit_rows(self):
        d, dtext = results_of(["diff", "place_order.goethe", "place_order_v2.goethe"])[0]
        where = typeset.proof_map(d, typeset.proof_lines(dtext))
        for x in d["self_check"]:
            self.assertIn(id(x), where, x["code"])
        a, atext = results_of(*[r["argv"] for r in build.demo_runs()])[-1]
        lines = typeset.proof_lines(atext)
        where = typeset.proof_map(a, lines)
        unmet = [x for x in a["diagnostics"] if x["code"] == "evidence-unmet"]
        self.assertTrue(unmet)
        for x in unmet:
            self.assertEqual(lines[where[id(x)]].split()[0], x["params"]["id"])

    def test_statement_figures_stay_in_source_order(self):
        with contextlib.redirect_stdout(io.StringIO()):
            import goethe
            _v, feat, _w = goethe.load(os.path.join(build.PROTOTYPE, "place_order.goethe"))
        build.check_part_order(feat, ("delegated", "outside"), "시험")
        for bad in (("within", "assumes"), ("assumes", "always")):
            with self.assertRaises(build.BuildError):
                build.check_part_order(feat, bad, "시험")

    def test_figure_keys_and_parts(self):
        where = "시험"
        self.assertEqual(build.figure_parts("lifecycle", where), ("lifecycle",))
        self.assertEqual(build.figure_parts(["assumes", "within"], where), ("assumes", "within"))
        self.assertEqual(build.figure_parts(None, where), ())
        for bad in ("policies", ["lifecycle", "always"], ["always", "always"], 3):
            with self.assertRaises(build.BuildError):
                build.figure_parts(bad, where)
        with self.assertRaises(build.BuildError):
            build.figure_commands({"show": {"file": "x"}, "run": ["format place_order.goethe"]}, where)
        with self.assertRaises(build.BuildError):
            build.figure_commands({"show": {"file": "x"}, "run": []}, where)


# ───────────────────────── 기능 파일 전체의 조판 (4단계 PG-06c) ─────────────────────────


def load_example(name, d=None):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        import goethe
        return goethe.load(os.path.join(d or build.PROTOTYPE, name))


class FeatureTypesetTest(unittest.TestCase):
    """기능 파일 전체의 조판(설계 3.3절, 10절 4단계의 산출물): 문장, 내어 건 번호, 증거 표시, 격자, 이름 풀이. 조판 원칙 1
    (낱말을 바꾸지 않는다)은 빌드의 대조(check_lines, check_feature_words)가 지키고, 그 대조가 실제로 멈추는지도 본다."""

    @classmethod
    def setUpClass(cls):
        cls.chapters = build.build_chapters()
        cls.vocab, cls.feat, _w = load_example("place_order.goethe")
        cls.lines = example("place_order.goethe").split("\n")
        _f, cls.states, cls.glossary = build.feature_context(os.path.join(build.PROTOTYPE, "place_order.goethe"), "시험")
        cls.full = typeset.feature_html(cls.feat, cls.lines, "ft", glossary=cls.glossary, states=cls.states)

    def test_statements_hang_their_number_and_keep_every_word(self):
        sts = typeset.statements_of(self.feat)
        for sec, sid, a, b in typeset.statement_spans(self.feat, self.lines):
            with self.subTest(sid):
                hung, body, req = typeset.statement_lines(self.lines, a, b, sid, sts[sid].get("requires"))
                got = ([sid] if hung else []) + [w for _n, t in body for w in t.split()] + (req[1].split() if req else [])
                want = [w for n in range(a, b + 1) for w in typeset.strip_comment(self.lines[n - 1]).split()]
                self.assertEqual(got, want)
                self.assertEqual(hung, sid != "T1")   # timer T1 : … 은 번호가 줄의 맨 앞이 아니다
                self.assertEqual(req is not None, bool(sts[sid].get("requires")))
        # I2: 이어진 줄은 첫 줄의 글이 시작하는 칸까지 들여쓰기를 걷는다
        a = sts["I2"]["line"]
        _h, body, req = typeset.statement_lines(self.lines, a, a + 3, "I2", sts["I2"]["requires"])
        self.assertEqual([t for _n, t in body], ["for every stock in stocks: stock.reserved equals",
                                                 "(sum of line.quantity for line in lines of orders in AwaitingPayment, Paid",
                                                 "where line.sku equals stock.sku)"])
        self.assertEqual(req, (a + 3, "requires checked, tested"))

    def test_requires_becomes_the_evidence_in_the_margin(self):
        h = typeset.statements_html(self.feat, self.lines, {}, "", "fig-t", ("always",))
        for sid, block in re.findall(r'<div class="st" id="fig-t-s([^"]+)"[^>]*>(.*?)</div>', h):
            st = typeset.statements_of(self.feat)[sid]
            pre = re.search(r"<pre.*?</pre>", block).group(0)
            self.assertNotIn("requires", pre)
            ev = re.search(r'<a class="mn" href="#fig-t-s%s"[^>]*><span class="ev" lang="en" translate="no" data-line="(\d+)">(.*?)</span></a>' % sid, block)
            self.assertIsNotNone(ev, sid)
            self.assertEqual(ev.group(2).replace(",", " ").split()[1:], sorted(st["requires"], key=ev.group(2).index))
            self.assertEqual(self.lines[int(ev.group(1)) - 1].strip(), ev.group(2))
        # 감사가 있는 도판(6-2)은 감사의 표시가 그 자리에 서고 원문의 requires 줄을 따로 두지 않는다
        f62 = re.search(r'<figure class="plate" id="fig-6-2".*?</figure>', self.chapters["ch06.html"].decode(), re.S).group(0)
        self.assertNotIn('class="ev"', f62)
        self.assertIn('<span class="sn" lang="en" translate="no" data-line="35">I1</span>', f62)
        # 결과가 있는 문장은 라벨이 첫 줄이고 증거 표시는 +n 에 세지 않는다
        self.assertEqual(text_of(typeset.margin_html([("오류", True, 0, 0)], "x", (9, "requires checked"))), "오류requires checked")
        self.assertIn('data-marks="1"', typeset.margin_html([("오류", True, 0, 0)], "x", (9, "requires checked")))

    def test_names_open_their_definitions_under_the_row(self):
        body = self.chapters["ch06.html"].decode()
        t61 = re.search(r'<table class="lc.*?</table>', body, re.S).group(0)
        # when 칸은 접은 조각이고(판면에 맞춤. PG-21) 고리는 그 안의 정의 이름에 걸린다
        self.assertIn('<td><span class="f"><a class="nm" href="#fig-6-1-g-r2-all_lines_fit">all_lines_fit</a>(<wbr>'
                      '<span class="nb">order: order)</span> equals no</span></td>', t61)
        gloss = re.search(r'<tr class="gloss" id="fig-6-1-g-r2-all_lines_fit">.*?</tr>', t61).group(0)
        defs = re.findall(r'<pre class="def"[^>]*data-vline="(\d+)">(.*?)</pre>', gloss)
        # 부른 정의와, 그 정의가 부르는 정의(파서가 읽은 식에서)가 차례로 펴진다. 글은 어휘 파일의 원문이다
        self.assertEqual([html.unescape(d).split("(")[0] for _l, d in defs],
                         ["define all_lines_fit", "define line_fits", "define available"])
        lex = {d["name"]: d for d in lexicon.extract(os.path.join(build.PROTOTYPE, "commerce.goethe"))["defines"]}
        for line, d in defs:
            name = html.unescape(d).split("(")[0].split()[1]
            self.assertEqual(html.unescape(d), "\n".join(lex[name]["lines"]))
            self.assertEqual(int(line), lex[name]["line"])
        # 이름의 고리마다 과녁이 쪽에 있다. 풀이 행은 빌드가 읽는 표의 칸을 흐리지 않는다
        p = page(body)
        for href in re.findall(r'class="nm" href="#([^"]+)"', body):
            self.assertIn(href, p.texts)
        self.assertEqual(build.printed_rows(t61)["2"][3], "all_lines_fit(order: order) equals no")
        # 정의를 부르지 않는 식에는 고리가 없다
        self.assertEqual(typeset.link_names("always", [], "f", "r3"), "always")
        self.assertEqual(typeset.glossed(("call", "nope", []), self.glossary), [])

    def test_live_plate_has_no_names_and_no_grid(self):
        f51 = re.search(r'<figure class="plate" id="fig-5-1".*?</figure>', self.chapters["ch05.html"].decode(), re.S).group(0)
        self.assertNotIn('class="nm"', f51)
        self.assertNotIn("details class=\"grid\"", f51)
        self.assertIn('<details class="grid" id="fig-6-1-grid">', self.chapters["ch06.html"].decode())

    def test_grid_lists_rows_per_state_and_event(self):
        g = typeset.grid_html(self.feat, self.states, "fig-t")
        self.assertIn("<summary>격자 · 상태 4 × 사건 5 = 20칸 · 빈칸 0</summary>", g)
        rows = re.findall(r'<tr><th scope="row">([^<]+)</th>(.*?)</tr>', g)
        self.assertEqual([r[0] for r in rows], ["Draft", "AwaitingPayment", "Paid", "Cancelled"])
        self.assertEqual(re.findall(r'<th scope="col">([^<]+)</th>', g), list(self.feat.received))
        cell = {st: [text_of(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", cells)] for st, cells in rows}
        self.assertEqual(cell["Draft"][0], "1 AwaitingPayment2 Draft")
        self.assertEqual(cell["Draft"][2], "4 impossible")
        self.assertEqual(cell["Paid"][1], "8 handled")
        self.assertEqual(cell["Cancelled"][2], "11 Cancelled")
        self.assertIn('<a href="#fig-t-r11">11</a>', g)
        # 행이 빠진 진술: 빈칸은 빈 상자이고, check 의 빈칸 진단이 있으면 표의 점선 빈 행으로 간다
        _v, feat, _w = load_example("place_order_missing_row.goethe")
        result, _text = results_of(["check", "place_order_missing_row.goethe"])[0]
        g = typeset.grid_html(feat, self.states, "fig-t", result)
        self.assertIn("빈칸 1</summary>", g)
        self.assertIn(f'<td class="void"><a href="#{typeset.cell_id("fig-t", "Cancelled", "PaymentApproved")}">'
                      '<span class="box" lang="ko">빈칸</span></a></td>', g)
        self.assertIn('<td class="void"><span class="box" lang="ko">빈칸</span></td>', typeset.grid_html(feat, self.states, "fig-t"))

    def test_feature_typeset_keeps_the_source_order_and_every_line(self):
        build.check_feature_words(self.feat, self.lines, self.full, "시험")
        # 절은 원문의 차례다. lifecycle 은 표와 requires 줄과 격자다
        order = re.findall(r'id="ft-h-([a-z]+)"|<table class="lc', self.full)
        self.assertEqual([o or "lifecycle" for o in order],
                         ["assumes", "observes", "lifecycle", "always", "within", "delegated", "outside", "examples"])
        self.assertIn('<p class="req"><span class="ev" lang="en" translate="no" data-line="32">requires checked, tested</span></p>', self.full)
        self.assertIn('<span class="l" data-line="13">received : Submit, Cancel, PaymentApproved, PaymentDeclined, PaymentTimeout\n</span>', self.full)
        self.assertNotIn("조판자 주", self.full)   # 주석이 없는 파일

    def test_words_check_stops_on_a_changed_or_lost_word(self):
        for bad in (self.full.replace("stock.reserved at most stock.on_hand", "stock.reserved ≤ stock.on_hand"),
                    self.full.replace("requires checked, tested</span></p>", "requires checked</span></p>"),
                    re.sub(r'<span class="l" data-line="9">.*?</span>', "", self.full, flags=re.S),
                    self.full.replace("lifecycle Order.state", "lifecycle Order")):
            with self.assertRaises(build.BuildError):
                build.check_feature_words(self.feat, self.lines, bad, "시험")
        with self.assertRaises(build.BuildError):
            build.check_lines('<span class="l" data-line="5">A1 PaymentApproved</span>', self.lines, "시험")

    def test_comments_are_left_to_the_source_view(self):
        with tempfile.TemporaryDirectory(dir=build.PROTOTYPE) as d:
            for n in ("commerce.goethe", "small.world"):
                shutil.copy(os.path.join(build.PROTOTYPE, n), os.path.join(d, n))
            text = example("place_order.goethe").replace("\nalways\n", "\n-- 불변식\nalways  -- 절 머리\n", 1)
            text = text.replace("given Inventory.I2", "given Inventory.I2   -- 재고 쪽의 불변식")
            path = os.path.join(d, "place_order.goethe")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            feat, states, glossary = build.feature_context(path, "시험")
        lines = text.split("\n")
        h = typeset.feature_html(feat, lines, "ft", glossary=glossary, states=states)
        build.check_feature_words(feat, lines, h, "시험")
        self.assertIn('<p class="tnote"><span class="lab">조판자 주</span> 주석 3줄은 원문 보기에 있습니다.</p>', h)
        for c in ("불변식", "절 머리", "재고 쪽의"):
            self.assertNotIn(c, h)
        self.assertIn('>given Inventory.I2\n</span>', h)

    def typeset_variant(self, edit):
        """place_order.goethe 를 edit(글 → 글)로 고친 사본을 조판하고 빌드의 낱말 대조를 돌린다. (진술, 줄, 조판) 이다."""
        with tempfile.TemporaryDirectory(dir=build.PROTOTYPE) as d:
            for n in ("commerce.goethe", "small.world"):
                shutil.copy(os.path.join(build.PROTOTYPE, n), os.path.join(d, n))
            text = edit(example("place_order.goethe"))
            path = os.path.join(d, "place_order.goethe")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            out = subprocess.run([sys.executable, "goethe.py", "check", path], cwd=build.PROTOTYPE,
                                 capture_output=True, text=True)
            self.assertIn(out.returncode, (0, 1), out.stdout + out.stderr)   # 검사기가 읽는 원문이다
            feat, states, glossary = build.feature_context(path, "시험")
        lines = text.split("\n")
        h = typeset.feature_html(feat, lines, "ft", glossary=glossary, states=states)
        build.check_feature_words(feat, lines, h, "시험")
        return feat, lines, h

    def stmt_lines(self, h, sid):
        block = re.search(rf'<div class="st[^"]*" id="ft-s{sid}".*?</pre>', h, re.S).group(0)
        return [int(n) for n in re.findall(r'<span class="l" data-line="(\d+)">', block)]

    def test_statement_blocks_follow_the_parser(self):
        # 타이머는 한 줄이다: received 따위가 타이머 뒤에 와도 문장이 아닌 줄로 싣는다
        def timer_first(t):
            ls = t.split("\n")
            k = next(i for i, x in enumerate(ls) if x.strip().startswith("timer T1"))
            timer = ls.pop(k)
            ls.insert(ls.index("observes") + 1, timer)
            return "\n".join(ls)
        _f, lines, h = self.typeset_variant(timer_first)
        self.assertEqual(self.stmt_lines(h, "T1"), [13])
        self.assertIn('<pre class="stx plain" lang="en" translate="no"><span class="l" data-line="14">received :', h)
        # requires: 꼴(파서가 받는 쌍점)도 방주의 증거 표시가 된다
        _f, lines, h = self.typeset_variant(lambda t: t.replace("      requires monitored", "      requires: monitored"))
        self.assertIn('<span class="ev" lang="en" translate="no" data-line="7">requires: monitored</span>', h)

    def test_lifecycle_tail_and_caption_spacing_do_not_stop_the_build(self):
        # lifecycle 의 requires 줄은 표 아래에 원문 그대로 싣는다. 줄이 둘이면 파서가 받지 않는다(goethe-lang 결정 361)
        feat, lines, h = self.typeset_variant(lambda t: t.replace("  requires checked, tested\n\nalways",
                                                                  "  requires  checked,tested\n\nalways"))
        self.assertEqual(len(re.findall(r'<p class="req">', h)), 1)
        # 머리줄의 resting 목록을 쉼표 뒤 띄어쓰기 없이 써도 캡션의 대조는 멈추지 않는다
        self.typeset_variant(lambda t: t.replace("resting: Draft, Paid, Cancelled", "resting: Draft,Paid,Cancelled"))

    def test_other_worlds_are_found_for_typesetting(self):
        for name in ("lend_book.goethe", "refund_order.goethe"):
            with self.subTest(name):
                path = os.path.join(build.PROTOTYPE, name)
                feat, states, glossary = build.feature_context(path, "시험")
                lines = example(name).split("\n")
                build.check_feature_words(feat, lines, typeset.feature_html(feat, lines, "ft", glossary=glossary, states=states), "시험")

    def test_feature_typeset_with_a_result(self):
        # 결과를 주면: 탐색의 상태 상한은 머리에 한 번, 빠진 절의 점선 머리는 정해진 차례의 제자리
        bound = {"code": "truncated", "label": "주의", "severity": "warning", "message": "상한", "location": {"section": "lifecycle"}}
        miss = {"code": "missing-section", "label": "오류", "severity": "error", "message": "within 절이 없습니다",
                "location": {"section": "within"}, "params": {"section": "within"}}
        feat, lines, _h = self.typeset_variant(lambda t: t.replace(
            "within\n  L1  within 35 seconds of PaymentRequested(order): order.state is one of Paid, Cancelled\n"
            "      requires checked, monitored\n\n", ""))
        h = typeset.feature_html(feat, lines, "ft", {"diagnostics": [bound, miss]}, "", glossary=None, states=[])
        self.assertEqual(h.count("탐색이 상태 상한에서 멈췄습니다"), 1)
        order = re.findall(r'id="ft-h-([a-z]+)"', h)
        self.assertEqual(order[order.index("always") + 1], "within")
        self.assertIn('<p class="sh missing" id="ft-h-within">', h)

    def test_statement_plate_keeps_its_source_view(self):
        f62 = re.search(r'<figure class="plate" id="fig-6-2".*?</figure>', self.chapters["ch06.html"].decode(), re.S).group(0)
        src = page(f62).texts["fig-6-2-src"]
        self.assertEqual(src, "\n".join(self.lines[33:61]) + "\n")   # always 절 34–61행(새 꼴의 I6~I10 까지)
        self.assertIn("requires checked, tested", src)

    def test_appendix_a_typesets_the_feature_files_and_keeps_the_source(self):
        body = self.chapters["appendix-a.html"].decode()
        for name, aid in [("place_order.goethe", "a-place-order-goethe"), ("place_order_v2.goethe", "a-place-order-v2-goethe")]:
            sec = re.search(rf'<section class="listing feature" id="{aid}".*?</section>', body, re.S).group(0)
            self.assertIn(f'<div class="ftype" id="{aid}-t">', sec)
            self.assertIn(f'<details class="srcview"><summary>원문</summary><div class="scroll"><pre class="src" id="{aid}-src"', sec)
            self.assertIn(f'<details class="grid" id="{aid}-t-grid">', sec)
        for aid in ("a-commerce-goethe", "a-small-world"):
            sec = re.search(rf'<section class="listing" id="{aid}".*?</section>', body, re.S).group(0)
            self.assertNotIn("ftype", sec)
            self.assertIn("원문 그대로", sec)
        # v2 는 11행을 지우고 12행이 PaymentApproved 를 덮는다. requires 는 I5 의 것이 tested 하나다
        self.assertIn('<a href="#a-place-order-v2-goethe-t-r12">12</a> ignored', body)
        self.assertIn(">requires tested</span>", body)
        self.assertFalse(build.is_feature_file("x.goethe", "vocabulary Commerce\n"))
        self.assertTrue(build.is_feature_file("x.goethe", "feature PlaceOrder uses Commerce\n"))


class GradeTest(unittest.TestCase):
    """채점기의 골격 press/grade.py: 조건 언어의 평가(설계 6.3절. 3단계에 골격, PG-05c)."""

    RUNS = [{"exit": 1, "result": {"summary": {"result": "fail", "errors": 4},
                                   "diagnostics": [{"code": "empty-cell", "params": {"state": "Cancelled", "event": "PaymentApproved"}},
                                                   {"code": "unused-emitted", "params": {"event": "RefundRequested"}}]}}]

    def ev(self, cond, **k):
        return grade.evaluate(cond, self.RUNS, **k)

    def test_paths_and_comparisons(self):
        self.assertTrue(self.ev({"run": 0, "path": "exit", "eq": 1}))
        self.assertTrue(self.ev({"run": 0, "path": "result.summary.result", "ne": "pass"}))
        self.assertTrue(self.ev({"run": 0, "path": "exit", "in": [1, 2]}))
        self.assertTrue(self.ev({"run": 0, "path": "result.summary.errors", "gte": 4}))
        self.assertFalse(self.ev({"run": 0, "path": "result.summary.errors", "lte": 3}))
        self.assertTrue(self.ev({"run": 0, "path": "result.diagnostics.0.code", "eq": "empty-cell"}))
        self.assertTrue(self.ev({"run": 0, "path": "result.diagnostics.*.code", "eq": ["empty-cell", "unused-emitted"]}))
        self.assertTrue(self.ev({"run": 0, "path": "result.diagnostics", "count": 2}))

    def test_partial_match_goes_into_nested_dicts(self):
        hit = {"code": "empty-cell", "params": {"state": "Cancelled"}}
        self.assertTrue(self.ev({"run": 0, "path": "result.diagnostics", "some": hit}))
        self.assertFalse(self.ev({"run": 0, "path": "result.diagnostics", "none": hit}))
        self.assertFalse(self.ev({"run": 0, "path": "result.diagnostics", "some": {"code": "empty-cell", "params": {"state": "Paid"}}}))

    def test_missing_values(self):
        """길이 닿지 않으면 eq·in·gte·some·count 는 거짓, ne·none 은 참이다."""
        for op, val, want in (("eq", 1, False), ("ne", 1, True), ("in", [1], False), ("gte", 0, False),
                              ("some", {"a": 1}, False), ("none", {"a": 1}, True), ("count", 0, False)):
            with self.subTest(op=op):
                self.assertIs(self.ev({"run": 0, "path": "result.nothing.here", op: val}), want)

    def test_all_any_not(self):
        t, f = {"run": 0, "path": "exit", "eq": 1}, {"run": 0, "path": "exit", "eq": 0}
        self.assertTrue(self.ev({"all": [t, {"not": f}]}))
        self.assertFalse(self.ev({"all": [t, f]}))
        self.assertTrue(self.ev({"any": [f, t]}))

    def test_source_and_quiz(self):
        self.assertTrue(self.ev({"source": "a.goethe", "path": "lifecycle.resting", "eq": ["Draft"]},
                                sources={"a.goethe": {"lifecycle": {"resting": ["Draft"]}}}))
        self.assertTrue(self.ev({"quiz": "q1", "eq": "b"}, quiz={"q1": "b"}))
        self.assertFalse(self.ev({"quiz": "q2", "eq": "b"}, quiz={"q1": "b"}))

    def test_bad_conditions_are_errors(self):
        bad = [{}, [], {"run": 1, "path": "exit", "eq": 1}, {"run": 0, "path": "exit"},
               {"run": 0, "path": "exit", "eq": 1, "ne": 2}, {"run": 0, "path": "exit", "in": 1},
               {"run": 0, "path": "x", "some": 1}, {"run": 0, "path": "x", "count": -1}, {"all": []},
               {"run": 0, "path": "no.such", "in": 1}, {"run": 0, "path": "no.such", "gte": "3"},
               {"all": [{"run": 0, "path": "exit", "eq": 1}], "extra": 1}, {"what": 1},
               {"source": "a.goethe", "path": "x", "eq": 1}, {"quiz": "q1"}]
        for cond in bad:
            with self.subTest(cond=cond), self.assertRaises(grade.GradeError):
                self.ev(cond)


class SlotsTest(unittest.TestCase):
    """자리 적용 press/slots.py: 도판 5-1 의 11행과 7행 지우기, 도판 다시 짓기(3단계 조건 3, PG-05c)."""

    @classmethod
    def setUpClass(cls):
        cls.plates = build.read_json(os.path.join(build.ENGINE_DIR, "plates.json"))["plates"]
        cls.plate = next(p for p in cls.plates if p["id"] == "5-1")   # 4장의 도판 4-1(PG-07b)이 앞에 온다
        cls.src = cls.plate["files"]["place_order.goethe"]

    def job(self, chosen, expect=None):
        with tempfile.TemporaryDirectory() as root:
            return slots.plate_job(self.plate, chosen, root, expect)

    def test_slot_lines_are_the_rows_the_parser_read(self):
        specs = {s["id"]: s for s in self.plate["slots"]}
        self.assertEqual(sorted(specs), ["row11", "row7"])
        feat = build.part_lines({"dir": "goethe-lang/prototype", "file": "place_order.goethe", "part": "lifecycle"}, "시험")[3]
        lines = self.src.split("\n")
        for r in feat.rows:
            if f"row{r['id']}" in specs:
                s = specs[f"row{r['id']}"]
                self.assertEqual((s["line"], s["text"], s["file"], s["row"]), (r["line"], lines[r["line"] - 1], "place_order.goethe", r["id"]))

    def test_deleting_row_11_is_the_missing_row_example(self):
        """11행을 지운 원문은 place_order_missing_row.goethe 와 바이트까지 같다."""
        got = slots.apply(self.plate["files"], self.plate["slots"], {"row11": {"deleted": True}})
        self.assertEqual(got["place_order.goethe"], example("place_order_missing_row.goethe"))
        self.assertEqual(got["commerce.goethe"], self.plate["files"]["commerce.goethe"])

    def test_deleting_both_rows_removes_exactly_those_lines(self):
        got = slots.apply(self.plate["files"], self.plate["slots"], {"row7": {"deleted": True}, "row11": {"deleted": True}})
        lines = self.src.split("\n")
        self.assertEqual(got["place_order.goethe"], "\n".join(lines[:25] + lines[26:29] + lines[30:]))
        self.assertEqual(slots.struck(self.plate["slots"], {"row11": {"deleted": True}, "row7": {"deleted": True}}), ["7", "11"])
        self.assertEqual(slots.apply(self.plate["files"], self.plate["slots"], {"row11": {"deleted": False}}), self.plate["files"])

    def test_bad_slots_are_refused(self):
        bad = [{"row3": {"deleted": True}}, {"row11": True}, {"row11": {"deleted": "yes"}},
               {"row11": {"deleted": True, "line": 9}}, ["row11"]]
        for chosen in bad:
            with self.subTest(chosen=chosen), self.assertRaises(slots.SlotError):
                slots.apply(self.plate["files"], self.plate["slots"], chosen)

    def test_changed_source_is_refused(self):
        """원문이 바뀌어 적힌 줄이 적힌 글과 다르면 지우지 않고 멈춘다(원문을 읽는 규칙을 갖지 않는다)."""
        files = dict(self.plate["files"], **{"place_order.goethe": "-- 머리 한 줄\n" + self.src})
        with self.assertRaises(slots.SlotError):
            slots.apply(files, self.plate["slots"], {"row11": {"deleted": True}})
        spec = [dict(self.plate["slots"][0], kind="word")]
        with self.assertRaises(slots.SlotError):
            slots.apply(self.plate["files"], spec, {})

    def test_without_slots_the_plate_is_the_printed_state(self):
        """워커가 쓰는 함수로 자리 없이 다시 지은 도판이 쪽에 찍힌 인쇄 상태와 같다(인쇄와 교정이 한 코드)."""
        j = self.job({})
        h = build.read_bytes(os.path.join(build.SITE, "ch05.html")).decode("utf-8")
        self.assertEqual(j["runs"][0]["stdout"], self.plate["printed"])
        self.assertEqual(j["struck"], [])
        for k in ("table", "verdict", "proof"):
            self.assertIn(j["html"][k], h, k)
        self.assertEqual(j["html"]["outside"], "")
        self.assertNotIn("chg", j["html"]["proof"])

    def test_row_11_deleted_is_demo_output_lines_48_to_83(self):
        """3단계 조건 3의 글: 11행을 지우면 교정지의 textContent 가 demo_output.txt:48-83 이고, 점선 빈 행이
        empty-cell 의 칸(Cancelled 묶음)에 놓인다."""
        j = self.job({"row11": {"deleted": True}}, {"run": 0, "path": "exit", "eq": 1})
        self.assertEqual(j["runs"][0]["stdout"], demo_lines(48, 83))
        self.assertEqual(page(j["html"]["proof"]).texts["fig-5-1-proof"], demo_lines(48, 83))
        self.assertIs(j["grade"], True)
        self.assertEqual(j["struck"], ["11"])
        groups = re.findall(r'<tbody data-in="([^"]*)">(.*?)</tbody>', j["html"]["table"])
        cancelled = dict(groups)["Cancelled"]
        self.assertIn('<tr class="empty" id="fig-5-1-c-Cancelled-PaymentApproved" data-cell="Cancelled PaymentApproved">', cancelled)
        self.assertNotIn('data-row="11"', j["html"]["table"])
        self.assertIn("결과: 실패 · 오류 3 · 충돌 1", text_of(j["html"]["verdict"]))
        self.assertIn("이 도판 밖: observes, examples E2", text_of(j["html"]["outside"]))
        self.assertIn('class="pl chg"', j["html"]["proof"])   # 인쇄 상태와 견줘 달라진 줄

    def test_row_7_deleted_empties_awaiting_payment(self):
        j = self.job({"row7": {"deleted": True}})
        groups = dict(re.findall(r'<tbody data-in="([^"]*)">(.*?)</tbody>', j["html"]["table"]))
        self.assertIn('data-cell="AwaitingPayment Submit"', groups["AwaitingPayment"])
        self.assertEqual(j["runs"][0]["exit"], 1)
        self.assertIsNone(j["grade"])

    def test_press_modules_read_no_files_and_import_only_their_siblings(self):
        """빌드와 워커가 같은 파일을 쓰므로(설계 8.1절 "공용") 표준 라이브러리와 press 의 형제만 부르고 파일을 열지 않는다.
        slots 는 검사기를 goethe.load 로만 부른다(조판할 진술을 읽으려고)."""
        import ast
        want = {"grade.py": [], "slots.py": ["contextlib", "goethe", "grade", "io", "json", "os", "re", "runner", "sys", "typeset"]}
        for name, imports in want.items():
            tree = ast.parse(build.read_text(os.path.join(HERE, name)))
            got = sorted({n.name for x in ast.walk(tree) if isinstance(x, ast.Import) for n in x.names}
                         | {x.module for x in ast.walk(tree) if isinstance(x, ast.ImportFrom)})
            self.assertEqual(got, imports, name)
            calls = {x.func.id for x in ast.walk(tree) if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)}
            self.assertNotIn("open", calls, name)


class LivePlateTest(unittest.TestCase):
    """살아 있는 도판의 빌드(PG-05c): 자리의 표지, 워커가 싣는 press 의 모듈, plates.json, 자체 검사의 견본."""

    @classmethod
    def setUpClass(cls):
        cls.html = build.read_bytes(os.path.join(build.SITE, "ch05.html")).decode("utf-8")
        cls.manifest = build.read_json(os.path.join(build.ENGINE_DIR, "manifest.json"))
        cls.plates = build.read_json(os.path.join(build.ENGINE_DIR, "plates.json"))
        cls.selftest = build.read_json(os.path.join(build.ENGINE_DIR, "selftest.json"))

    def test_figure_names_its_slots(self):
        fig = re.search(r'<figure class="plate" id="fig-5-1"[^>]*>', self.html).group(0)
        self.assertIn('data-plate="5-1"', fig)
        marks = json.loads(html.unescape(re.search(r'data-slots="([^"]*)"', fig).group(1)))
        self.assertEqual(marks, [{"id": "row11", "row": "11"}, {"id": "row7", "row": "7"}])

    def test_worker_loads_the_press_modules_byte_for_byte(self):
        press = self.manifest["press"]
        self.assertEqual([f["name"] for f in press["files"]], build.PRESS_MODULES)
        for f in press["files"]:
            data = build.read_bytes(os.path.join(HERE, f["name"]))
            self.assertEqual(build.read_bytes(os.path.join(build.ENGINE_DIR, f["file"])), data, f["name"])
            self.assertEqual(f["sha256"], build.sha256(data))
        self.assertEqual(self.manifest["runner"]["file"], press["files"][0]["file"])   # 작업실이 쓰는 자리는 그대로
        self.assertEqual(self.manifest["plates"]["sha256"],
                         build.sha256(build.read_bytes(os.path.join(build.ENGINE_DIR, "plates.json"))))
        worker = build.read_text(os.path.join(build.STATIC, "worker.js"))
        self.assertIn('cmd === "plate"', worker)
        self.assertIn('py.pyimport("slots")', worker)

    def test_plates_json_carries_what_the_worker_needs(self):
        p = next(x for x in self.plates["plates"] if x["id"] == "5-1")   # 연습의 도판(PG-07b)은 LessonTest 가 본다
        self.assertEqual((p["id"], p["fig"], p["part"], p["feature"]), ("5-1", "fig-5-1", "lifecycle", "place_order.goethe"))
        self.assertEqual(p["argv"], ["check", "place_order.goethe", "--max-states", "20000"])
        self.assertEqual(sorted(p["files"]), ["commerce.goethe", "place_order.goethe", "small.world"])
        for n, t in p["files"].items():
            self.assertEqual(t, example(n))
        self.assertEqual(p["printed"], demo_lines(6, 41))

    def test_selftest_samples_were_proved_natively(self):
        g = next(x for x in self.selftest["plates"] if x["plate"] == "5-1")
        self.assertEqual((g["plate"], g["chapter"]), ("5-1", "ch05.html"))
        self.assertEqual([s["id"] for s in g["samples"]], ["printed", "row11", "row7", "row11-row7"])
        by = {s["id"]: s for s in g["samples"]}
        self.assertEqual(by["row11"]["expected"]["stdout"], demo_lines(48, 83))
        self.assertEqual(by["printed"]["expected"]["stdout"], demo_lines(6, 41))
        for s in g["samples"]:
            self.assertIs(s["expected"]["grade"], True, s["id"])

    def live_build(self):
        live = []
        build.build_chapters(live=live)
        return live

    def test_build_stops_when_a_slot_or_its_proof_fails(self):
        saved_live, saved_job = json.loads(json.dumps(build.LIVE)), slots.plate_job
        cases = [
            ("rows", lambda: build.LIVE["5-1"]["slots"][1].__setitem__("row", "13"), "지울 수 있는 행 13"),
            ("expect", lambda: build.LIVE["5-1"]["samples"][1]["expect"]["all"].__setitem__(0, {"run": 0, "path": "exit", "eq": 0}),
             "채점기의 조건이 참이 아닙니다"),
            ("same_as", lambda: build.LIVE["5-1"]["samples"][2].__setitem__("same_as", "place_order_missing_row.goethe"),
             "CLI 출력과 다릅니다"),
            ("bad grade", lambda: build.LIVE["5-1"]["samples"][0].__setitem__("expect", {"run": 3, "path": "exit", "eq": 0}),
             "run 은 명령의 차례"),
        ]
        def reset():
            build.LIVE.clear()
            build.LIVE.update(json.loads(json.dumps(saved_live)))
        try:
            for name, breaker, msg in cases:
                with self.subTest(name=name):
                    try:
                        breaker()
                        with self.assertRaises(build.BuildError) as cm:
                            self.live_build()
                        self.assertIn(msg, str(cm.exception))
                    finally:
                        reset()
            def differs(plate, chosen, *a, **k):
                j = saved_job(plate, chosen, *a, **k)
                j["html"]["verdict"] = j["html"]["verdict"].replace("통과", "통과함")
                return j
            slots.plate_job = differs
            with self.assertRaises(build.BuildError) as cm:
                self.live_build()
            self.assertIn("인쇄 상태와 다릅니다 (verdict)", str(cm.exception))
        finally:
            slots.plate_job = saved_job
            build.LIVE.clear()
            build.LIVE.update(saved_live)

    def test_another_statement_is_not_live(self):
        """자리는 place_order.goethe 의 행이다. 조판 지시서가 다른 진술을 보이면 자리를 달지 않는다."""
        imp = build.read_json(build.IMPOSITION)
        chapter_entry(imp)["figures"][0]["show"]["file"] = "place_order_missing_row.goethe"
        live = []
        h = build.build_chapters(imposition=imp, live=live)["ch05.html"].decode("utf-8")
        self.assertNotIn("data-slots", h)
        self.assertEqual([g["chapter"] for g in live if g["chapter"] == "ch05.html"], [])   # 다른 장의 연습의 도판(PG-07b)은 그대로다

    def test_book_script_does_not_read_results(self):
        """book.js 는 워커가 지은 조각을 갈아 끼울 뿐 결과를 해석하지 않는다(설계 3.5절, 4절). 결과의 필드
        가운데 읽는 것은 조각(html)과 지운 행(struck)과 시간(ms)뿐이다. 결과의 summary 는 필드로 읽는 꼴(.summary,
        ["summary"], summary:)만 본다. 읽기 설정의 표지 요소 <summary> 는 reading.js 가 만든다(PG-22)."""
        js = build.read_text(os.path.join(build.STATIC, "book.js"))
        self.assertIn('cmd: "plate"', js)
        for field in ("diagnostics", ".exit", ".summary", '["summary"]', "summary:", ".stdout", ".location", ".result.result"):
            self.assertFalse(field in js, field)
        self.assertEqual(re.findall(r"\bsummary\b", re.sub(r"//.*", "", js)), [])
        self.assertIn("아래는 고치기 전의 결과입니다", js)

    def test_plate_html_without_slots_has_an_empty_parse_error_place(self):
        """5-1 의 견본은 3단계의 조각 그대로이고, 해석 오류의 자리(perror)만 빈 글로 더해졌다(PG-07a)."""
        g = next(x for x in self.selftest["plates"] if x["plate"] == "5-1")
        for s in g["samples"]:
            self.assertEqual(sorted(s["expected"]["html"]), ["outside", "perror", "proof", "table", "verdict"])
            self.assertEqual(s["expected"]["html"]["perror"], "", s["id"])


def specimen():
    return build.read_json(os.path.join(build.ENGINE_DIR, "selftest.json"))["specimens"][0]


class SlotKindsTest(unittest.TestCase):
    """자리 네 종류와 원문 입력(press/slots.py. 5단계 PG-07a, 설계 3.5절). 자리의 견본(빌드가 짓는 s-1)의 정의로 본다."""

    @classmethod
    def setUpClass(cls):
        cls.spec = specimen()
        cls.plate = cls.spec["plate"]
        cls.specs = cls.plate["slots"]
        cls.files = cls.plate["files"]
        cls.by = {s["id"]: s for s in cls.specs}

    def apply(self, chosen, specs=None, files=None):
        return slots.apply(files or self.files, specs or self.specs, chosen)

    def changed(self, got):
        """{파일: [(줄 번호, 원문 줄, 고친 줄)]} 의 줄 단위 차이(같은 줄 수일 때)."""
        return {n: [(k, a, b) for k, (a, b) in enumerate(zip(self.files[n].split("\n"), got[n].split("\n")), 1) if a != b]
                for n in got if got[n] != self.files[n]}

    def test_kinds_of_the_specimen(self):
        self.assertEqual([s["kind"] for s in self.specs], ["row", "row", "word", "number", "compose", "text", "text"])
        slots.check_specs(self.specs)

    def test_word_replaces_only_that_word(self):
        """연습 3: commerce.goethe 의 at least line.quantity 를 more than line.quantity 로."""
        got = self.apply({"word-bound": {"choice": "more than"}})
        line = self.files["commerce.goethe"].split("\n")[38]
        self.assertEqual(self.changed(got), {"commerce.goethe": [(39, line, line.replace("at least line.quantity", "more than line.quantity"))]})
        self.assertEqual(self.apply({"word-bound": {"choice": "at least"}}), self.files)

    def test_number_is_the_sed_of_exercise_4(self):
        """연습 4: sed 's/stock B: on_hand 1/stock B: on_hand 2/' small.world 와 바이트까지 같다(설계 6.1절의 셸 명령 대조)."""
        got = self.apply({"number-stock": {"value": 2}})
        self.assertEqual(got["small.world"], self.files["small.world"].replace("stock B: on_hand 1", "stock B: on_hand 2", 1))
        self.assertEqual(self.apply({"number-stock": {"value": 1}}), self.files)
        for bad in ({"value": 4}, {"value": -1}, {"value": True}, {"value": "2"}, {"value": 2.0}, {"value": 2, "x": 1}):
            with self.subTest(bad=bad), self.assertRaises(slots.SlotError):
                self.apply({"number-stock": bad})

    def test_row_is_the_grep_of_exercise_2(self):
        """연습 2: grep -v "^  | 7 " place_order.goethe 와 바이트까지 같다."""
        got = self.apply({"row7": {"deleted": True}})
        lines = self.files["place_order.goethe"].split("\n")
        self.assertEqual(got["place_order.goethe"], "\n".join(ln for ln in lines if not ln.startswith("  | 7 ")))

    def test_compose_builds_one_line_after_the_row(self):
        c = self.by["compose-row11"]
        fields = {"when": "any", "next": "Cancelled", "emits": "RefundRequested()"}
        got = self.apply({"compose-row11": {"fields": fields}})["place_order.goethe"].split("\n")
        lines = self.files["place_order.goethe"].split("\n")
        self.assertEqual(got, lines[:c["after"]] + ["  | 11 | Cancelled | PaymentApproved | any | Cancelled | nothing | RefundRequested() |"] + lines[c["after"]:])
        # 11행을 지우고 지으면 지은 행이 11행의 자리에 선다
        both = self.apply({"row11": {"deleted": True}, "compose-row11": {"fields": fields}})["place_order.goethe"].split("\n")
        self.assertEqual(len(both), len(lines))
        self.assertEqual(both[c["after"]], "  | 11 | Cancelled | PaymentApproved | any | Cancelled | nothing | RefundRequested() |")
        raw = self.apply({"compose-row11": {"raw": "  | 11 | x |"}})["place_order.goethe"].split("\n")
        self.assertEqual(raw[c["after"]], "  | 11 | x |")
        for none in ({"fields": None}, {"raw": ""}, {"raw": "   "}):
            self.assertEqual(self.apply({"compose-row11": none}), self.files, none)
        for bad in ({"fields": {"when": "any"}}, {"fields": dict(fields, next="Gone")}, {"raw": "a\nb"}, {"fields": fields, "raw": "x"}, {}):
            with self.subTest(bad=bad), self.assertRaises(slots.SlotError):
                self.apply({"compose-row11": bad})
        no_raw = [dict(s, raw=False) if s["id"] == "compose-row11" else s for s in self.specs]
        with self.assertRaises(slots.SlotError):
            self.apply({"compose-row11": {"raw": "  | 11 | x |"}}, no_raw)

    def test_text_replaces_its_lines(self):
        got = self.apply({"text-e2": {"text": "  E2  trace: Submit(o1)\n      expect: o1.state equals AwaitingPayment\n  -- 덧붙인 줄"}})
        lines = self.files["place_order.goethe"].split("\n")
        at = self.by["text-e2"]["line"] - 1
        self.assertEqual(got["place_order.goethe"].split("\n"),
                         lines[:at] + ["  E2  trace: Submit(o1)", "      expect: o1.state equals AwaitingPayment", "  -- 덧붙인 줄"] + lines[at + 2:])
        self.assertEqual(self.apply({"text-e2": {"text": "\n".join(lines[at:at + 2])}}), self.files)
        self.assertEqual(self.apply({"text-world": {"text": "  stock A: on_hand 4, max_per_line 2"}})["small.world"],
                         self.files["small.world"].replace("stock A: on_hand 3", "stock A: on_hand 4"))
        for sid, bad in (("text-world", {"text": "a\nb"}), ("text-e2", {"text": "a\r\nb"}), ("text-world", {"text": 3})):
            with self.subTest(bad=bad), self.assertRaises(slots.SlotError):
                self.apply({sid: bad})

    def test_slots_on_one_line_apply_from_the_back(self):
        files = {"a.goethe": "x\n  count at least 1 or 2\ny"}
        specs = [{"id": "w", "kind": "word", "file": "a.goethe", "line": 2, "text": "  count at least 1 or 2", "at": 8, "old": "at least",
                  "choices": ["at least", "more than"]},
                 {"id": "n", "kind": "number", "file": "a.goethe", "line": 2, "text": "  count at least 1 or 2", "at": 17, "old": "1", "min": 0, "max": 20},
                 {"id": "r", "kind": "row", "file": "a.goethe", "row": "9", "line": 3, "text": "y"}]
        got = slots.apply(files, specs, {"w": {"choice": "more than"}, "n": {"value": 12}, "r": {"deleted": True}})
        self.assertEqual(got["a.goethe"], "x\n  count more than 12 or 2")

    def test_bad_specs_are_refused(self):
        w = self.by["word-bound"]
        bad = [
            [dict(w, at=w["at"] + 1)],                                     # at 에 old 가 없음
            [dict(w, choices=["more than", "less than"])],                 # old 가 후보에 없음
            [dict(w, choices=["at least"])],                               # 후보 하나
            [dict(w, choices=["at least", "at least"])],                   # 후보가 겹침
            [dict(w, extra=1)],                                            # 모르는 것
            [dict(self.by["number-stock"], old="x", at=19)],               # 숫자가 아님
            [dict(self.by["number-stock"], min=2)],                        # old 가 범위 밖
            [dict(self.by["compose-row11"], template="  | {when} |")],     # 서식의 칸이 fields 와 맞지 않음
            [dict(self.by["compose-row11"], template="  | {when} | {when} | {next} | {emits} |")],
            [dict(self.by["text-world"], lines=["a", "b"])],               # 한 줄 칸인데 두 줄
            [w, dict(w)],                                                  # id 가 겹침
            [self.by["text-e2"], dict(self.by["row11"], line=self.by["text-e2"]["line"] + 1, text="x")],   # 원문 입력의 줄에 다른 자리
            [w, dict(w, id="w2", at=w["at"] + 3, old="least", choices=["least", "most"])],   # 같은 줄의 자리가 겹침
        ]
        for specs in bad:
            with self.subTest(specs=[s["id"] for s in specs]), self.assertRaises(slots.SlotError):
                slots.check_specs(specs)

    def test_changed_source_is_refused_for_every_kind(self):
        """원문이 바뀌어 적힌 줄이 적힌 글과 다르면 고치지 않고 멈춘다."""
        files = {n: "-- 머리 한 줄\n" + t for n, t in self.files.items()}
        for chosen in ({"word-bound": {"choice": "more than"}}, {"number-stock": {"value": 2}},
                       {"compose-row11": {"fields": {"when": "any", "next": "Paid", "emits": "nothing"}}},
                       {"text-world": {"text": "x"}}, {"text-e2": {"text": "x"}}):
            with self.subTest(chosen=chosen), self.assertRaises(slots.SlotError):
                self.apply(chosen, files=files)

    def test_unread_source_gets_the_parse_error_place(self):
        """원문 입력이 해석 오류를 내면 표를 짓지 않고 해석 오류의 자리(그 파일의 원문, 그 줄의 괘선, 줄 아래의 문장)를 짓는다."""
        with tempfile.TemporaryDirectory() as root:
            j = slots.plate_job(self.plate, {"text-world": {"text": "  stock A: on_hand 3, max_per_line"}}, root)
        self.assertEqual(j["runs"][0]["exit"], 2)
        self.assertIsNone(j["html"]["table"])
        self.assertIn('<div class="perror" data-file="small.world">', j["html"]["perror"])
        self.assertIn('<span class="l bad" data-line="3">  stock A: on_hand 3, max_per_line\n</span>', j["html"]["perror"])
        self.assertIn('class="pl chg"', j["html"]["proof"])   # 행을 지우지 않아도 고친 판의 교정지는 인쇄 상태와 견준다


class SlotSpecimenTest(unittest.TestCase):
    """자리의 견본(build.slot_specimen. PG-07a): 책에 싣지 않고 selftest.json 에 실려 자체 검사가 5장에 넣는다."""

    @classmethod
    def setUpClass(cls):
        cls.spec = specimen()

    def test_specimen_is_proved_and_not_in_the_book(self):
        s = self.spec
        self.assertEqual((s["plate"]["id"], s["plate"]["fig"], s["after"], s["chapter"]), ("s-1", "fig-s-1", "fig-5-1", "ch05.html"))
        self.assertTrue(s["html"].startswith('<figure class="plate" id="fig-s-1"'))
        self.assertIn('data-plate="s-1"', s["html"])
        self.assertEqual([x["id"] for x in s["samples"]], ["printed", "row7", "word", "number-2", "number-0", "compose-twice",
                                                           "compose", "compose-raw", "text-world", "text-e2"])
        for x in s["samples"]:
            e = x["expected"]
            self.assertIs(e["grade"], True, x["id"])
            self.assertEqual(e["html"]["table"] is None, bool(x.get("unread")), x["id"])
            self.assertEqual(bool(e["html"]["perror"]), bool(x.get("unread")), x["id"])
        for name in os.listdir(build.SITE):
            if name.endswith(".html"):
                self.assertNotIn("fig-s-1", build.read_text(os.path.join(build.SITE, name)), name)
        plates = build.read_json(os.path.join(build.ENGINE_DIR, "plates.json"))["plates"]
        self.assertEqual([p["id"] for p in plates], ["4-1", "5-1", "6-3", "11-2", "11-3", "11-4", "11-6", "11-7", "11-8", "11-9"])   # 연습의 도판(PG-07b, PG-07e), 감사 열(PG-07c)

    def test_marks_carry_what_the_strip_draws(self):
        fig = re.search(r'<figure[^>]*>', self.spec["html"]).group(0)
        marks = json.loads(html.unescape(re.search(r'data-slots="([^"]*)"', fig).group(1)))
        self.assertEqual(marks[:2], [{"id": "row11", "row": "11"}, {"id": "row7", "row": "7"}])
        self.assertEqual(marks[2:], self.spec["plate"]["slots"][2:])

    def test_slot_definitions_that_do_not_resolve_stop_the_build(self):
        feat = build.part_lines({"dir": "goethe-lang/prototype", "file": "place_order.goethe", "part": "lifecycle"}, "시험")[3]
        files = self.spec["plate"]["files"]
        base = build.SLOT_SPECIMEN

        def with_slot(k, **kw):
            d = json.loads(json.dumps(base))
            d["slots"][k].update(kw)
            return d
        cases = [
            (with_slot(2, find="at least"), "줄이 "),                       # 여러 줄에 있다
            (with_slot(2, find="nothing like this"), "줄이 0개"),
            (with_slot(3, old="o"), "find 에 한 번"),                       # old 가 find 에 두 번
            (with_slot(4, after_row="99"), "지울 수 있는 행 99"),
            (with_slot(2, file="other.goethe"), "함께 읽히지 않습니다"),
            (with_slot(2, choices=["at least"]), "후보"),
            (with_slot(5, extra=1), "자리의 꼴이 틀립니다"),
        ]
        for d, msg in cases:
            with self.subTest(msg=msg), self.assertRaises(build.BuildError) as cm:
                build.slot_specs(d, feat, files, "place_order.goethe", "시험")
            self.assertIn(msg, str(cm.exception))

    def test_book_script_handles_composition_and_commit_keys(self):
        """원문 입력(설계 3.5절): spellcheck 끔, 한 줄은 Enter 와 여러 줄은 Ctrl/⌘+Enter, 조합 중의 Enter 는 확정이 아님,
        조합 중에는 값을 건드리지 않음, 입력 옆의 [찍기]. 브라우저에서는 static/selftest.js 와 tools/selftest_browser.py 가 본다."""
        js = build.read_text(os.path.join(build.STATIC, "book.js"))
        for s in ("ta.spellcheck = false", "ev.isComposing || ev.keyCode === 229", "ev.ctrlKey || ev.metaKey",
                  '"compositionstart"', '"compositionend"', 'el("button", "print", "찍기")', "if (composing) later = v"):
            self.assertIn(s, js)


def page_font_bytes(record, mono_bytes, pixel_bytes):
    """커밋된 site/ 의 쪽마다 받는 글꼴의 바이트 {쪽: 바이트}. 본문 글꼴(IBM Plex Sans KR)은 굵기 셋(300, 400, 500. 결정 270)
    모두에서 unicode-range 가 쪽의 본문 글자에 걸리는 조각을 받는다고 세고(보수적. 쪽이 쓰지 않는 굵기는 브라우저가 받지 않는다),
    book.js 를 싣는 쪽은 그 스크립트의 글과 살아 있는 도판의 견본(engine/selftest.json)의 글자도 더한다(보수적).
    픽셀 글꼴(Galmuri11)은 한 파일이고 결과 자리가 있는 쪽이나 book.js 를 싣는 쪽(판정 줄을 다시 쓴다)에서 받는다고 센다(보수적).
    고정폭은 두 벌을 늘 센다(보수적)."""
    js = {ord(c) for c in build.script_text(build.read_text(os.path.join(build.STATIC, "book.js")))}
    samples = build.read_json(os.path.join(build.ENGINE_DIR, "selftest.json"))["plates"]
    live = set()
    for g in samples:
        for smp in g["samples"]:
            live |= {ord(c) for c in build.font_text("\n".join(v for v in smp["expected"]["html"].values() if v))[0]}
    ranges = [(sl["bytes"], build.parse_ranges(sl["unicodeRange"])) for face in record["faces"] for sl in face["slices"]]
    out = {}
    for dirpath, _d, files in os.walk(build.SITE):
        for fn in files:
            path = os.path.join(dirpath, fn)
            if not fn.endswith(".html"):
                continue
            text = build.read_text(path)
            # 머리의 주석이 파일 이름을 말할 수 있으므로(견본) 이름이 아니라 싣는 요소로 가린다
            if not re.search(r'<link rel="stylesheet" href="[^"]*static/book\.css">', text):
                continue
            sans, _mono, pixel = build.font_text(text)
            chars = {ord(c) for c in sans}
            loads_js = re.search(r'<script type="module" src="[^"]*static/book\.js">', text) is not None
            if loads_js:
                chars |= js | live
            px = pixel_bytes if pixel or loads_js else 0
            out[os.path.relpath(path, build.SITE)] = sum(b for b, r in ranges if r & chars) + mono_bytes + px
    return out


class FontTest(unittest.TestCase):
    """본문 글꼴 IBM Plex Sans KR 의 굵기 셋(300, 400, 500)의 조각과 픽셀 글꼴 Galmuri11 의 자체 호스팅과 글자 포함 검사(3단계
    PG-05d, 결정 258 의 PG-20, 결정 270. 설계 3.2절, 8.2절, 8.4절)."""

    @classmethod
    def setUpClass(cls):
        cls.record = build.read_json(build.SANS_RECORD)
        cls.pixel = build.read_json(build.PIXEL_RECORD)
        cls.mono = build.read_json(build.MONO_RECORD)
        sys.path.insert(0, os.path.join(build.PLAYGROUND, "tools"))
        import fetch_fonts   # fontTools 없이도 읽힌다(쓸 때만 부른다)
        cls.tool = fetch_fonts

    def test_ranges_round_trip(self):
        pts = {0x20, 0x21, 0x22, 0xA0, 0xAC00, 0xAC01, 0xD7A3}
        self.assertEqual(build.format_ranges(pts), ["0020-0022 00A0 AC00-AC01 D7A3"])
        self.assertEqual(build.parse_ranges(build.format_ranges(pts)), pts)
        self.assertEqual(build.parse_ranges("U+20-22,U+a0,U+ac00-ac01"), {0x20, 0x21, 0x22, 0xA0, 0xAC00, 0xAC01})
        self.assertEqual(build.parse_ranges(self.mono["charset"]["ranges"]).__len__(), self.mono["charset"]["count"])

    def test_record_matches_the_tool(self):
        """기록의 출처는 도구에 고정한 판과 해시다. 조각과 파일은 받은 그대로 두고, 같은 출처의 파일만 싣는다. 본문 글꼴은
        IBM Plex Sans KR 의 정적 굵기 셋(300, 400, 500)이고 굵기마다 같은 규칙으로 고른 조각을 싣는다(결정 270)."""
        src = self.record["source"]
        self.assertEqual({k: src[k] for k in self.tool.SANS}, self.tool.SANS)
        self.assertEqual((src["package"], src["version"]), ("@ibm/plex-sans-kr", "1.1.0"))
        self.assertEqual(self.record["family"], "IBM Plex Sans KR")
        faces = self.record["faces"]
        self.assertEqual([(f["weight"], f["style"]) for f in faces], [(300, "Light"), (400, "Regular"), (500, "Medium")])
        self.assertEqual([(f["weight"], f["style"]) for f in faces], list(self.tool.SANS_WEIGHTS.items()))
        self.assertNotIn("axes", self.record)   # 가변 글꼴이 아니다
        self.assertEqual(self.record["display"], "swap")
        for f in faces:
            self.assertEqual(f["bytes"], sum(s["bytes"] for s in f["slices"]))
        self.assertEqual(self.record["bytes"], sum(f["bytes"] for f in faces))
        # 지금의 판은 세 굵기의 조각 차례와 unicode-range 가 같아, 굵기마다 같은 조각을 고른다
        picked = [[(s["key"], s["unicodeRange"]) for s in f["slices"]] for f in faces]
        self.assertEqual(picked[1:], [picked[0], picked[0]])
        self.assertNotIn("tools", self.record)   # 도구의 판을 적지 않는다. 판이 달라도 cmap 이 같으면 기록이 같다
        # IBM Plex Sans KR 은 예약 글꼴 이름 "Plex" 를 선언한다. 조각을 고치지 않고 싣으므로(고친 판이 아니다) 원래 이름을 쓸 수 있다
        self.assertEqual(self.record["ofl"]["reserved_font_names"], ["Plex"])
        self.assertEqual((self.record["ofl"]["file"], self.record["ofl"]["holder"]), ("OFL-Plex.txt", "IBM Corp."))
        ofl = build.read_bytes(os.path.join(build.FONTS_DIR, self.record["ofl"]["file"]))
        self.assertEqual(build.sha256(ofl), self.record["ofl"]["sha256"])
        self.assertIn('Copyright © 2017 IBM Corp. with Reserved Font Name "Plex"\r\n'.encode("utf-8"),
                      ofl.split(b"This Font Software")[0])   # 받은 그대로라 줄 끝이 CRLF 다(판권은 LF 로 찍는다)
        for f in faces:
            for s in f["slices"]:
                self.assertRegex(s["file"], self.tool.SANS_SLICE)
                self.assertEqual(s["file"], "IBMPlexSansKR-%s-%s.woff2" % (f["style"], s["key"]))
                self.assertEqual(build.sha256(build.read_bytes(os.path.join(build.FONTS_DIR, s["file"]))), s["sha256"])
        psrc = self.pixel["source"]
        self.assertEqual({k: psrc[k] for k in self.tool.PIXEL}, self.tool.PIXEL)
        self.assertEqual((self.pixel["family"], self.pixel["file"], self.pixel["weight"], self.pixel["display"]),
                         ("Galmuri11", "Galmuri11.woff2", 400, "swap"))
        data = build.read_bytes(os.path.join(build.FONTS_DIR, self.pixel["file"]))
        self.assertEqual((len(data), build.sha256(data)), (self.pixel["bytes"], self.pixel["sha256"]))
        self.assertEqual(self.pixel["ofl"]["reserved_font_names"], ["Galmuri"])   # 꾸러미 CSS 의 머리가 적는 이름
        pofl = build.read_bytes(os.path.join(build.FONTS_DIR, self.pixel["ofl"]["file"]))
        self.assertEqual(build.sha256(pofl), self.pixel["ofl"]["sha256"])
        # 걷어 낸 본명조(결정 258)와 Pretendard(결정 270)의 산출물은 남지 않는다
        self.assertEqual([n for n in os.listdir(build.FONTS_DIR) if "noto" in n.lower() or "pretendard" in n.lower()], [])
        # 3단계 조건 6의 한도(1.5MB)는 쪽이 받는 글꼴만 센다(selftest_browser.py 가 5장을 잰다). 브라우저는 unicode-range 가
        # 쪽의 본문 글자에 걸리는 조각만 받는다. 본문 글꼴은 굵기 셋을 모두, 픽셀 글꼴은 결과 자리가 있는 쪽에서, 고정폭은 두 벌을
        # 늘 센다(보수적)
        mono = sum(f["bytes"] for f in self.mono["faces"].values())
        worst = max(page_font_bytes(self.record, mono, self.pixel["bytes"]).items(), key=lambda kv: kv[1])
        self.assertLessEqual(worst[1], 1500000, worst[0])

    def test_font_files_check_hashes_and_css_block(self):
        names = [n for n, _ in build.font_files()]
        slices = [s for f in self.record["faces"] for s in f["slices"]]
        self.assertEqual(sorted(names), sorted(["GoetheMono-Regular.woff2", "GoetheMono-Bold.woff2", "OFL.txt",
                                                self.record["ofl"]["file"], self.pixel["file"], self.pixel["ofl"]["file"]]
                                               + [s["file"] for s in slices]))
        block = build.font_css(self.record, self.pixel)
        self.assertEqual(block.count("@font-face"), len(slices) + 1)
        # 본문 글꼴은 굵기마다 조각의 @font-face 다(가변 글꼴의 굵기 범위가 아니다). 기기의 글꼴(local())은 부르지 않는다
        for f in self.record["faces"]:
            self.assertEqual(block.count(f"  font-weight: {f['weight']}; font-style: normal; font-display: swap;\n  unicode-range:"),
                             len(f["slices"]))
        self.assertEqual(block.count('font-family: "IBM Plex Sans KR";'), len(slices))
        self.assertNotIn("local(", block)
        for name in build.FONT_CSS_FILES:   # 책과 작업실이 같은 구간을 싣는다
            css = build.read_text(os.path.join(build.STATIC, name))
            with self.subTest(css=name):
                self.assertEqual(build.css_block(css, name), block)
                with self.assertRaises(build.BuildError):   # 손으로 고친 구간
                    build.font_files({name: css.replace("font-display: swap", "font-display: block", 1)})
                with self.assertRaises(build.BuildError):   # 표지가 없음
                    build.font_files({name: css.replace(build.FONT_CSS_END, "")})
        tmp = tempfile.mkdtemp()
        try:
            for name in names:
                shutil.copy(os.path.join(build.FONTS_DIR, name), tmp)
            saved = build.FONTS_DIR   # 기록은 static/fonts/ 의 것을 그대로 읽는다
            build.FONTS_DIR = tmp
            try:
                self.assertEqual(sorted(n for n, _ in build.font_files()), sorted(names))
                for bad in (slices[0]["file"], slices[-1]["file"], self.pixel["file"]):
                    with self.subTest(bad=bad):
                        path = os.path.join(tmp, bad)
                        keep = build.read_bytes(path)
                        with open(path, "ab") as fh:
                            fh.write(b"\0")
                        with self.assertRaises(build.BuildError):
                            build.font_files()
                        os.remove(path)
                        with self.assertRaises(build.BuildError):
                            build.font_files()
                        with open(path, "wb") as fh:
                            fh.write(keep)
            finally:
                build.FONTS_DIR = saved
        finally:
            shutil.rmtree(tmp)

    def test_font_text_follows_book_css(self):
        """갈래는 book.css 를 따른다: code, pre, table.lc, .trace 는 고정폭, table.lc 의 tr.res 와 tr.gloss 의 칸, .ftype 의
        p.ask 는 본문.
        결과 자리(판정 줄, 교정지의 머리 줄, 도판 밖의 줄을 가리키는 줄, 상태 낱말)는 픽셀이고 그 안의 code 는 고정폭이다.
        교정지(pre), 힌트, 이름 풀이, 읽으면서 물을 것, 조판자 주 안의 상태 낱말은 둘레를 따른다(결정 258).
        가제본 도장과 장 번호도 픽셀이다(결정 269, 270, 271. 271 에서 장 번호는 제목 앞의 보조색 글이다)."""
        frag = ('<title>타</title><p>가<code>나</code></p><pre class="src"><span class="l" data-line="7">다</span></pre>'
                '<table class="lc"><tr><td>라</td></tr><tr class="res"><td>마<code>바</code>'
                '<p class="trace">사</p></td></tr></table><script>"아"</script><!-- 자 --><p title="차">카</p>'
                '<p class="trace">파</p>')
        serif, mono, pixel = build.font_text(frag)
        self.assertEqual(serif, set("가마카파"))   # .trace 는 tr.res 안에서만 고정폭이다
        self.assertEqual(mono, set("나7다라바사"))
        self.assertEqual(pixel, set())
        # 닫지 않은 tr.res 의 칸은 다음 행이 닫는다(브라우저와 같이). 뒤 행은 다시 고정폭이다
        serif, mono, pixel = build.font_text('<table class="lc"><tr class="res"><td>설명<tr><td>코드─</table>')
        self.assertEqual((serif, mono, pixel), (set("설명"), set("코드─"), set()))
        # 표 안의 이름 풀이(tr.gloss > td:last-child)와 .ftype 의 읽으면서 물을 것(p.ask)은 본문이고, 그 머리 낱말도
        # 둘레를 따라 본문이다. 그 안의 code 와 pre 는 고정폭이다
        frag = ('<div class="ftype"><table class="lc"><tbody><tr><td>칸</td></tr><tr class="gloss"><td></td><td>'
                '<p class="gh"><span class="lab">이름 풀이</span> <code>값</code></p><pre class="def">정의</pre></td></tr>'
                '</tbody><tbody class="ask"><tr><td></td><td><p class="ask"><span class="lab">물을 것</span> 왜'
                '<code>뜻</code></p></td></tr></tbody></table></div>')
        serif, mono, pixel = build.font_text(frag)
        self.assertEqual((serif, mono, pixel), (set("이름 풀물을것왜"), set("칸값정의뜻"), set()))
        frag = ('<p class="verdict" role="status">결과: <span class="lab">통과</span> · 오류 0<code>둘</code></p>'
                '<div class="proof"><p class="ph">교정지 · <code>셋</code> · <a class="legend">범례</a></p>'
                '<pre class="out"><span class="lab">넷</span></pre></div><p class="away">다섯</p><div class="verdict">여섯</div>'
                '<p class="msg"><a><span class="lab">일곱</span></a></p><p class="hint"><span class="lab">여덟</span>아홉</p>'
                '<p class="gh"><span class="lab">열</span></p><div class="tnote"><p><span class="lab">하나</span></p></div>')
        serif, mono, pixel = build.font_text(frag)
        self.assertEqual(pixel, set("결과: 통과·오류0교정지범례다섯일곱"))
        self.assertEqual(mono, set("둘셋넷"))
        self.assertEqual(serif, set("여섯덟아홉열하나"))   # div.verdict 는 결과 자리가 아니다(책의 판정 줄은 p 다)
        # 기계의 이름표(결정 269, 270): 가제본 도장(p.stamp)과 장 번호(span.chap)는 픽셀이다. 절 번호(h2 의 span.no)와 h1 의
        # 제목, 다른 태그의 stamp 는 본문이다
        frag = ('<p class="stamp">도장</p><h1><span class="no chap">5.</span> 제목</h1><h2><span class="no">1.</span> 절</h2>'
                '<div class="stamp">틀</div><h1><span class="no chap">부록 가</span> 문법</h1>')
        serif, mono, pixel = build.font_text(frag)
        self.assertEqual((serif, mono, pixel), (set("제목1.절틀문법 "), set(), set("도장5.부록 가")))

    def test_pixel_rules_match_the_build(self):
        """book.css 의 픽셀 규칙은 둘이다. 찍힌 쪽의 규칙은 빌드가 글자를 나누는 자리(PIXEL_PLACES, PIXEL_KEEP)와 같은
        선택자이고, 스크립트가 붙이는 픽셀 자리(읽기 설정의 이름표, 독해 기록의 수)의 규칙은 PIXEL_KEYS 의 선택자다(그 글은
        book.js 와 reading.js 의 글로 대조한다. 결정 271 의 상태 표시창인 도판의 알림, 교정지의 띠, 면주의 적재 표시도 그 규칙에 든다).
        작업실은 픽셀 글꼴을 결과의 영수증(판정 줄, 교정지의 머리)과 이름표(면주의 범위 LCD, 틀과 견본의 이름표, [찍기]의
        단축키)와 상태 표시창(진행, 낡은 판의 알림, 짧은 알림, 넣어 보는 띠. 결정 271)에 쓴다(결정 258, 270, 271). 주 동작의
        단추는 산세리프다."""
        places, keep = build.pixel_selectors()
        css = build.read_text(os.path.join(build.STATIC, "book.css"))
        self.assertIn(places + " { font-family: var(--pixel); }", css)
        self.assertIn(keep + " { font-family: inherit; font-size: inherit; }", css)
        self.assertIn(", ".join(build.PIXEL_KEYS) + " { font-family: var(--pixel); }", css)
        self.assertEqual(css.count("var(--pixel)"), 2)
        js = build.read_text(os.path.join(build.STATIC, "book.js"))
        # 이름표의 글은 reading.js 에, 수의 글은 book.js 에 있다(그래서 빌드가 두 스크립트를 픽셀 갈래로 대조한다)
        self.assertIn('legend: "지면"', build.read_text(os.path.join(build.STATIC, "reading.js")))
        self.assertEqual(sorted(build.glyph_inputs({}, [])[2]), ["static/book.js", "static/reading.js"])
        self.assertIn("`적어 둔 기록 ${n}개`", js)
        ws = build.read_text(os.path.join(build.STATIC, "workshop.css"))
        # 작업실에서 픽셀 글꼴을 쓰는 규칙의 선택자(주석을 빼고 읽음)
        rules = re.sub(r"/\*.*?\*/", "", ws, flags=re.S)
        uses = [re.sub(r"\s+", " ", m.group(1)).strip() for m in re.finditer(r"([^{};]+)\{[^}]*var\(--pixel\)", rules)]
        self.assertEqual(uses, [".runhead .scope", "legend", "button.primary kbd", ".verdict",
                                ".busy > span, .stale, .toast, .trial-bar", ".proof-head"])
        self.assertEqual(rules.count("var(--pixel)"), 6)
        for name in ("book.css", "workshop.css"):
            text = build.read_text(os.path.join(build.STATIC, name))
            self.assertIn('--pixel: "Galmuri11", "Goethe Mono", monospace;', text)
            self.assertIn('--sans: "IBM Plex Sans KR",', text)
            self.assertNotIn("Noto Serif", text)
            self.assertNotIn("fonts.googleapis", text)

    def test_js_strings_skip_comments(self):
        js = ('// "주석" 안의 글\nconst a = "가\\"나"; /* \'주석\' */ const b = `다 ${x + "라"}`;\n'
              "const c = '마'; // 끝의 '주석'\n")
        self.assertEqual(build.js_strings(js), ['가"나', "라", "다 ", "마"])
        self.assertEqual(build.script_text(js), set("가나다라마"))

    def test_js_strings_do_not_lose_text(self):
        """정규식 글자, 템플릿 안의 템플릿, 이스케이프, 글자 참조에서도 쪽에 붙는 글자를 놓치지 않는다."""
        for js, want in [('x = /"/.test(a) ? "▸" : "";', {"▸"}),
                         ("return /`/.test(x) && '나';", {"나"}),
                         ('t = `a ${b ? `▸` : ""} 끝`;', {"▸", "끝"}),
                         ('el.textContent = "\\u25B8 안" + "\\u{1F600}" + "\\xD7";', {"▸", "안", "\U0001F600", "×"}),
                         ('el.innerHTML = "&#x25B8; 안";', {"▸", "안"}),
                         ('a = b / c; d = "가" / 2;', {"가"})]:
            with self.subTest(js=js):
                self.assertEqual(build.script_text(js), want)
        for js in ['a = "닫히지 않음', "b = `열린 ${x", "c = /열린", "/* 열린"]:
            with self.subTest(js=js), self.assertRaises(build.ScriptError):
                build.js_strings(js)

    def test_coverage_needs_every_weight_and_takes_the_last_face_first(self):
        """본문 글자는 굵기 셋(결정 270) 모두가 찍을 수 있어야 덮인다. 같은 굵기에서 unicode-range 가 겹치면 뒤에 적힌 조각부터
        본다. IBM 의 조각은 겹치지 않고, ASCII 의 대부분과 자주 쓰는 한글은 굵기마다 조각 92 가 담는다."""
        cov = build.sans_coverage(self.record)
        common = tuple("IBMPlexSansKR-%s-92.woff2" % f["style"] for f in self.record["faces"])
        self.assertEqual({cov[ord(c)] for c in "Goethe check 0-8 가 이"}, {common})
        self.assertNotIn(ord("힣"), cov)   # 원고와 찍은 쪽과 작업실에 없는 글자의 조각은 두지 않았다
        self.assertNotIn(ord("힣"), {c for f in self.record["faces"] for s in f["slices"] for c in build.parse_ranges(s["unicodeRange"])})
        self.assertIn(ord("힣"), build.parse_ranges(self.pixel["cmap"]))   # 픽셀 글꼴은 통째로 싣는다

        def face(weight, *slices):
            return {"weight": weight, "slices": [{"file": f, "unicodeRange": r, "cmap": c} for f, r, c in slices]}
        # 300 에서는 B 를 뒤의 조각 b 가 찍는다. C 는 400 의 cmap 에 없으므로 덮이지 않는다
        made = {"faces": [face(300, ("a", "U+41-43", ["0041-0043"]), ("b", "U+42", ["0042"])),
                          face(400, ("c", "U+41-43", ["0041-0042"]))]}
        self.assertEqual(build.sans_coverage(made), {0x41: ("a", "c"), 0x42: ("b", "c")})

    def test_check_glyphs(self):
        """찍히는 글자가 글꼴에 없으면 멈추고, 그 글자와 자리를 알린다. 알고 둔 예외(KNOWN_FALLBACK)는 지나간다."""
        counts = build.check_glyphs({"a.html": "<p>가 Goethe</p><pre>나 → ⇒</pre>"}, {}, {"b.js": '"▸ 다"'})
        # 스크립트의 글은 본문 자리에도 결과 자리(픽셀)에도 붙으므로 두 갈래에서 센다
        self.assertEqual(counts, {"본문": len(set("가 Goethe▸다")), "고정폭": len(set("나 →⇒")), "픽셀": len(set("▸다"))})   # 공백은 쪽에서만 센다
        for pages, scripts, want in [({"a.html": "<p>힣</p>"}, {}, "본문 '힣'(U+D7A3) · a.html"),
                                     ({"a.html": "<pre>✓</pre>"}, {}, "고정폭 '✓'(U+2713) · a.html"),
                                     ({"a.html": '<p class="verdict">✓</p>'}, {}, "픽셀 '✓'(U+2713) · a.html"),
                                     ({}, {"b.js": '"✓"'}, "본문 '✓'(U+2713) · b.js"),
                                     ({}, {"b.js": '"✓"'}, "픽셀 '✓'(U+2713) · b.js")]:
            with self.subTest(want=want), self.assertRaises(build.BuildError) as cm:
                build.check_glyphs(pages, {}, scripts)
            self.assertIn(want, str(cm.exception))

    def test_build_ships_fonts_only_after_the_glyph_check(self):
        """build() 는 book_fonts 로 글꼴을 싣는다. 찍힌 글자가 글꼴에 없거나, 예외가 낡았으면 싣지 않고 멈춘다."""
        live = []
        chapters = build.build_chapters(live=live)
        js = build.read_text(os.path.join(build.STATIC, "book.js"))
        # build() 처럼 같은 판면의 쪽도 함께 넘긴다. 고정폭 ⏎(KNOWN_FALLBACK)는 언어 안내서의 쪽에만 찍힌다(PG-16b)
        printed = dict(chapters, **build.build_language())
        self.assertEqual([n for n, _ in build.book_fonts(printed, live, js)], [n for n, _ in build.font_files()])
        with self.assertRaises(build.BuildError) as cm:   # 안내서가 빠지면 ⏎ 의 예외가 낡았다고 한다
            build.book_fonts(chapters, live, js)
        self.assertIn("'⏎'(U+23CE)는 더는 예외가 아닙니다", str(cm.exception))
        pages, frags, scripts = build.glyph_inputs(chapters, live, js)
        self.assertEqual(sorted(pages), sorted(BOOK_PAGES))   # 책의 쪽 모두(PG-06a)
        # 도판 5-1 의 견본 넷과 연습의 도판(PG-07b)의 견본 열다섯(4-1 둘, 11-2 셋, 11-3 셋, 11-4 넷, 11-6 셋), 감사 열(PG-07c)의 열 넷,
        # 원문 입력의 연습(PG-07e)의 견본 마흔넷(11-7 열셋, 11-8 열다섯, 11-9 열여섯. 자리와 문항의 답이 같은 견본은 하나만 싣고,
        # 작업 전체에 30초를 걸던 때 끊기던 견본 하나는 cut 에 따로 싣는다. PG-18)
        self.assertEqual(len(frags), 4 + 15 + 4 + 44)
        bad = dict(chapters, **{"ch05.html": chapters["ch05.html"].replace("차례".encode("utf-8"), "차례뷁".encode("utf-8"))})
        with self.assertRaises(build.BuildError) as cm:
            build.book_fonts(bad, live, js)
        self.assertIn("'뷁'(U+BDC1) · ch05.html", str(cm.exception))
        with self.assertRaises(build.BuildError) as cm:   # ▸ 를 더는 쓰지 않으면 예외를 지우라고 한다
            build.book_fonts(printed, live, js.replace("▸", "▶"))
        self.assertIn("KNOWN_FALLBACK", str(cm.exception))
        with self.assertRaises(build.BuildError):   # 끝까지 읽지 못한 스크립트
            build.book_fonts(printed, live, js + "\nconst broken = `열린 ${x")

    def test_chapter_glyphs_are_all_in_the_committed_fonts(self):
        """찍힌 5장과 살아 있는 도판의 견본, book.js 의 글이 모두 커밋된 글꼴에 있다(빌드가 멈추지 않은 까닭)."""
        pages = {"ch05.html": build.read_text(os.path.join(build.SITE, "ch05.html"))}
        st = build.read_json(os.path.join(build.ENGINE_DIR, "selftest.json"))
        frags = {f"{g['chapter']} {s['id']}": "\n".join(v for v in s["expected"]["html"].values() if v)   # 읽지 못한 판에는 표가 없다
                 for g in st["plates"] for s in g["samples"]}
        counts = build.check_glyphs(pages, frags, {"book.js": build.read_text(os.path.join(build.STATIC, "book.js"))})
        self.assertGreater(counts["본문"], 200)
        self.assertGreater(counts["고정폭"], 150)


    def test_workshop_glyphs_are_all_in_the_committed_fonts(self):
        """작업실(static/workshop.html, workshop.js, reading.js, 틀의 카드)의 글자가 모두 커밋된 본문 글꼴의 조각에 있고, 판정 줄과 교정지의
        머리와 [찍기]의 단축키를 쓰는 workshop.js 의 글은 모두 픽셀 글꼴에 있다(결정 258, 270. 작업실도 같은 글꼴을 같은
        출처에서 받는다). 빌드는 작업실을 대조하지 않으므로(build.workshop_glyph_inputs) 여기서 본다. 본문 글꼴의 알고 둔
        예외는 셋이다. 단축키의 표지 ⌘ 와 ↵ 는 본문 글꼴에 없으나 [찍기] 단추 안의 픽셀 글꼴(Galmuri11)로 찍히고 그 글꼴에는
        둘이 있다(결정 269, 270. 그 전에는 기기의 기호 글꼴로 찍혔다). U+FEFF 는 들인 파일의 BOM 을 지우는 글이라 찍히지 않는다."""
        pages, frags, scripts = build.workshop_glyph_inputs()
        self.assertEqual(sorted(pages), ["static/workshop.html"])
        self.assertEqual(sorted(scripts), ["static/reading.js", "static/workshop.js"])
        self.assertIn("frames/common.json", frags)
        cover = build.coverages()
        known = {"⌘", "↵", "\ufeff"}
        chars = {ch for (_k, ch) in build.book_chars(pages, frags, scripts)}
        self.assertGreater(len(chars), 300)
        self.assertEqual(sorted(c for c in chars if ord(c) not in cover["본문"]), sorted(known))
        js = build.script_text(scripts["static/workshop.js"])
        self.assertEqual(sorted(c for c in js if ord(c) not in cover["픽셀"]), ["\ufeff"])


class DocumentPagesTest(unittest.TestCase):
    """문서 한 벌의 쪽(치트북, AI용 작성법, 어휘 정리, 언어 안내서)이 함께 갖는 것과, 빌드가 찍는 작업실의 쪽(PG-22)."""

    @classmethod
    def setUpClass(cls):
        out = {}
        for made in (build.build_sheets(), build.build_guides(), build.build_vocabularies(), build.build_language()):
            out.update(made)
        cls.html = {n: d.decode("utf-8") for n, d in out.items()}

    def test_every_page_takes_the_reading_settings_and_links_the_workshop(self):
        """책에서 고른 지면이 문서의 쪽에서도 든다: 쪽 머리의 짧은 스크립트가 값을 달고, reading.js 하나가 고르는 판을 붙인다. 찍힌 쪽에
        단추는 없다. 면주에서 작업실로 가고, 쪽의 이름을 누르면 쪽의 머리로 간다."""
        self.assertGreaterEqual(len(self.html), 20)
        for name, h in self.html.items():
            up = "../" if "/" in name else ""
            with self.subTest(page=name):
                p = page(h)
                self.assertEqual([a for t, a in p.order if t == "script"], [{}, {"type": "module", "src": up + "static/reading.js"}])
                self.assertIn(build.READING_BOOT, h)
                self.assertEqual([t for t, _ in p.order if t in ("button", "input", "select", "textarea")], [])
                self.assertIn(f'<link rel="icon" href="{up}static/icon.svg" type="image/svg+xml">', h)
                toc = r'\./">안내서 차례' if "/" in name and not name.endswith("/index.html") else r'(?:\./|\.\./)">차례'
                self.assertRegex(h, r'<div class="r" data-reading="theme justify"><a href="' + toc + r'</a> · <span class="ws"><a href="' + re.escape(up)
                                 + r'workshop\.html">작업실</a> · </span><a href="#colophon">판</a></div>')
                article = next(a for t, a in p.order if t == "article")
                self.assertIn(f'<a class="ch" href="#{article["id"]}">', h)

    def test_the_tab_icon_is_well_formed(self):
        """브라우저는 SVG 를 XML 로 읽는다. 주석 안의 붙임표 둘처럼 XML 에서 오류인 것이 하나라도 있으면 탭의 그림이 뜨지 않는다."""
        root = xml.dom.minidom.parse(os.path.join(build.STATIC, "icon.svg")).documentElement
        self.assertEqual((root.tagName, root.getAttribute("viewBox")), ("svg", "0 0 32 32"))

    def test_every_table_is_named_by_the_heading_before_it(self):
        """원고의 표에는 이름이 없으므로 바로 앞 제목을 이름으로 삼는다(설계 3.8절). 이름이 가리키는 자리는 그 쪽의 제목이고 표보다 앞이다.
        어휘 정리의 표는 어휘마다 같은 제목이 되풀이되므로 어휘의 제목을 앞에 붙인다."""
        n = 0
        for name, h in self.html.items():
            heads = [(m.start(), (re.search(r'\bid="([^"]+)"', m.group(0)) or [None, None])[1]) for m in re.finditer(r"<h[1-6]\b[^>]*>", h)]
            for m in re.finditer(r"<table\b[^>]*>", h):
                n += 1
                by = re.search(r'aria-labelledby="([^"]+)"', m.group(0))
                with self.subTest(page=name, table=m.group(0)):
                    self.assertTrue(by, "이름 없는 표")
                    before = [i for at, i in heads if at < m.start()]
                    self.assertEqual(by.group(1).split()[-1], before[-1])
                    self.assertLessEqual(set(by.group(1).split()), set(before))
        self.assertGreater(n, 60)
        # 제목이 없으면 그대로 두고, 이름(caption)이 있는 표는 건드리지 않는다
        self.assertEqual(build.name_tables('<table class="tb"><thead>'), '<table class="tb"><thead>')
        self.assertEqual(build.name_tables('<h2 id="a">가</h2><table class="tb"><caption>표</caption>'), '<h2 id="a">가</h2><table class="tb"><caption>표</caption>')

    def test_the_workshop_page_is_printed_with_the_frames(self):
        """작업실의 쪽에는 틀의 탭과 첫 틀의 이름과 상한이 찍혀 있다. 스크립트가 자료를 받은 뒤 같은 글을 다시 그리므로 아래의 칸이 밀리지
        않는다. 그 네 자리 말고는 static/workshop.html 의 글자 그대로이고, 찍을 자리가 사라지면 멈춘다."""
        site = build.read_text(os.path.join(build.SITE, "workshop.html"))
        src = build.read_text(os.path.join(build.STATIC, "workshop.html"))
        frames = build.read_json(os.path.join(build.ENGINE_DIR, "frames.json"))["frames"]
        limit = build.read_json(os.path.join(build.ENGINE_DIR, "frames.json"))["maxStates"]
        tabs = re.findall(r'<label><input type="radio" name="frame" value="([^"]+)"( checked)? disabled> ([^<]+)</label>', site)
        self.assertEqual([(i, html.unescape(t)) for i, _c, t in tabs], [(f["id"], f["title"]) for f in frames])
        self.assertEqual([bool(c) for _i, c, _t in tabs], [True] + [False] * (len(frames) - 1))
        self.assertIn(f'<span id="frame-name">{typeset.esc(frames[0]["title"])}</span>', site)
        self.assertIn(f'id="scope">checked up to — · 상한 {limit}</p>', site)
        back = re.sub(r'(<div id="frame-list" class="radios">).*?(</div>)', r"\1\2", site)
        back = re.sub(r'(<span id="frame-name">)[^<]*', r"\1…", back).replace('<fieldset id="sample-box" hidden>', '<fieldset id="sample-box">')
        self.assertEqual(back.replace(f"checked up to — · 상한 {limit}</p>", "checked up to —</p>"), src)
        with mock.patch.object(build, "read_text", lambda path: src.replace('<span id="frame-name">…</span>', "")), \
                self.assertRaises(build.BuildError) as cm:
            build.workshop_page(frames, limit)
        self.assertIn("frame-name", str(cm.exception))

    def test_the_proof_hint_points_at_the_sections_that_explain_the_words(self):
        """교정지의 안내가 "…의 뜻은 …에"라고 보내는 절은 그 낱말을 풀이하는 절이다(PG-22). 한때 라벨의 뜻을 범례로 보냈는데, 범례는
        책의 자리의 이름만 적은 목록이라 라벨의 뜻이 없다."""
        hint = re.search(r'<p class="hint" id="proof-hint">(.*?)</p>', build.read_text(os.path.join(build.STATIC, "workshop.html")), re.S).group(1)
        doc = build.read_text(os.path.join(build.SITE, "language", "14-mistakes.html"))
        sections = {m.group(1): m.group(0) for m in re.finditer(r'<h2 id="(s\d+)">.*?(?=<h2 |</main>)', doc, re.S)}
        m = re.search(r'([가-힣, ]+)의 뜻은 [^<]*<a href="language/14-mistakes\.html#(s\d+)">[^<]*</a>에, '
                      r'자주 나오는 메시지의 까닭은 같은 장의 <a href="language/14-mistakes\.html#(s\d+)">([^<]*)</a>에 있습니다\.', hint)
        self.assertIsNotNone(m, hint)
        words, labels, messages, name = m.groups()
        words = [w.strip() for w in words.split(",")]
        self.assertEqual(words, ["오류", "주의", "참고"])
        for w in words:
            self.assertRegex(sections[labels], rf"<code[^>]*>{w}(:[^<]*)?</code>", w)
        self.assertIn(name, text_of(re.search(r"<h2 .*?</h2>", sections[messages], re.S).group(0)))
        # 그 절의 표는 메시지마다의 뜻이 아니라 흔한 원인을 적고, 검사기의 메시지를 다 싣지는 않는다(PG-23)
        self.assertRegex(sections[messages], r'<th[^>]*>흔한 원인</th>')

    def test_the_workshop_is_shut_until_it_opens(self):
        """자료를 받는 동안 누른 단추가 헛돌거나 친 글이 사라지지 않게, 찍힌 쪽의 단추와 틀의 탭은 꺼져 있고 칸은 읽기 전용이며 여는 중이라고 적는다.
        다 받으면 workshop.js 의 openUp 이 켠다. 원고의 칸 셋은 이름과 언어를 갖는다(PG-22)."""
        site = build.read_text(os.path.join(build.SITE, "workshop.html"))
        p = page(site)
        for t, a in p.order:
            with self.subTest(tag=t, id=a.get("id") or a.get("value")):
                if t == "button" and a.get("id") != "btn-stop" or t == "input" and a.get("name") == "frame":   # [그만두기]는 감춰 두었다가 일이 돌 때 보인다
                    self.assertIn("disabled", a)
                elif t == "textarea":
                    self.assertIn("readonly", a)
        self.assertRegex(site, r'<span id="busy-text"[^>]*>작업실을 여는 중입니다…</span>')
        script = build.read_text(os.path.join(build.STATIC, "workshop.js"))
        opens = script[script.index("function openUp() {"):script.index("\n}\n", script.index("function openUp() {"))]
        for x in ("btn-print", "btn-import", "btn-download", "btn-reset", 'ta("vocab")', 'ta("world")', '$("request")'):
            self.assertIn(x, opens)
        for role in ("vocab", "world", "feature"):
            self.assertRegex(site, rf'<label for="f-{role}"')
            self.assertRegex(site, rf'<textarea id="f-{role}" class="src" lang="en"')


class BuildTest(unittest.TestCase):
    """build.py --check 의 길(main): 커밋된 site/ 와의 일치, 다른 바이트, 빌드가 찍지 않은 파일.

    빌드는 같은 프로세스에서 한 번만 돌리고(앞 시험들이 돌린 검사기의 결과를 다시 쓴다) 세 시험이 그 산출물을 함께 쓴다. 예전에는
    별도 프로세스의 build.py --check 를 한 번 더 돌렸으나(3.9 에서 그 시험 하나가 약 170초), 같은 명령을 scripts/check.py 의 검사
    pg-site(커밋된 site/ 와 원본의 일치)가 별도 프로세스로 돌리므로 여기서는 돌리지 않는다(PG-07c. 빌드의 테스트가
    check.sh 의 검사마다의 제한 20분에 가까워져서다). 남은 파일은 진짜 site/ 에 파일을 만들지 않고 산출물에서 한 파일을 빼서 본다
    (같은 때에 다른 build.py --check 가 돌아도 거짓으로 실패하지 않는다)."""

    @classmethod
    def setUpClass(cls):
        cls.built = build.build()
        cls.report = build.citation_report()

    def check(self, outputs=None):
        built = self.built if outputs is None else (outputs, self.built[1])
        out = io.StringIO()
        with mock.patch.object(build, "build", lambda: built), \
                mock.patch.object(build, "citation_report", lambda *a, **k: self.report), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = build.main(["--check"])
        return code, out.getvalue()

    def test_check_passes_on_committed_site(self):
        """커밋된 site/ 가 지금의 원본에서 찍은 것과 같다."""
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("site/ 가 지금의 원본과 같습니다", out)

    def test_check_flags_bytes_that_differ(self):
        path = os.path.join(build.SITE, "ch06.html")
        outputs = dict(self.built[0], **{path: self.built[0][path] + b"\n"})
        code, out = self.check(outputs)
        self.assertEqual(code, 1)
        self.assertEqual([ln.strip() for ln in out.splitlines() if ln.startswith("  ")], ["다름  goethe-playground/site/ch06.html"])

    def test_check_flags_files_the_build_did_not_write(self):
        """빌드가 맡는 폴더에 남은 파일(옛 스크립트 따위)은 --check 가 잡는다."""
        drop = os.path.join(build.SITE, "static", "book.js")
        outputs = {k: v for k, v in self.built[0].items() if k != drop}
        code, out = self.check(outputs)
        self.assertEqual(code, 1)
        self.assertIn("남음  goethe-playground/site/static/book.js (빌드가 찍지 않은 파일)", out)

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


class ExampleNamesTest(unittest.TestCase):
    """example_names() 가 싣는 예시 파일(PG-19). 진술 옆의 승인 기록 <진술>.approval 도 싣는다. audit 이 그 파일을 읽으므로, 빠지면
    빌드의 임시 폴더에서 돈 audit 이 run_demo.sh 의 audit(진짜 prototype/ 에서 돎)과 달라져 demo_expected 가 멈춘다."""

    # 승인 기록이 없을 때 audit 이 내는 주의의 줄과 그 뒤의 빈 줄. 기록이 맞으면 이것만 빠진다
    NOT_BOUND = re.compile(r"^  주의  승인이 기록 파일 place_order\.approval 에 묶여 있지 않습니다\. .*?지금의 해시 ([0-9a-f]{12}) .*\n\n", re.M)

    def test_names_take_approval_records(self):
        with tempfile.TemporaryDirectory() as d:
            for fn in ("a.goethe", "a.approval", "b.world", "c.jsonl", "svc.py", "test_x.py", "goethe.py",
                       "demo_output.txt", "run_demo.sh", "a.request.md"):
                with open(os.path.join(d, fn), "w", encoding="utf-8"):
                    pass
            os.mkdir(os.path.join(d, "x.approval"))   # 폴더는 싣지 않는다
            with mock.patch.object(build, "PROTOTYPE", d):
                self.assertEqual(build.example_names(), ["a.approval", "a.goethe", "b.world", "c.jsonl", "svc.py"])

    def test_audit_in_the_build_reads_the_approval_record(self):
        """예시 폴더의 사본에 place_order.approval 을 지금의 승인 해시로 두면, 빌드가 예시 파일을 실어 돌린 audit 이 그 기록을 본다.
        출력에서 승인이 기록 파일에 묶이지 않았다는 주의만 빠진다. 진짜 prototype/ 에 기록이 있든 없든 같은 것을 본다(C-32 앞뒤)."""
        tree, src = build.engine_tree(), build.PROTOTYPE

        def audit():
            files = {n: build.read_text(os.path.join(build.PROTOTYPE, n)) for n in build.example_names()}
            return build.cli_run(tree, files, [["audit", "place_order.goethe"]])[0]["stdout"]

        with tempfile.TemporaryDirectory() as d, mock.patch.object(build, "PROTOTYPE", d):
            for n in os.listdir(src):
                if os.path.isfile(os.path.join(src, n)) and n != "place_order.approval":
                    shutil.copy(os.path.join(src, n), d)
            bare = audit()
            m = self.NOT_BOUND.search(bare)
            self.assertIsNotNone(m, bare)
            questions = re.search(r"^approved: .*?(\d+) questions", example("place_order.goethe"), re.M).group(1)
            with open(os.path.join(d, "place_order.approval"), "w", encoding="utf-8") as fh:
                fh.write(f"# 시험이 쓴 승인 기록\napproved by: test\ndate: 2026-12-01\nquestions: {questions}\nhash: {m.group(1)}\n")
            self.assertIn("place_order.approval", build.example_names())
            bound = audit()
        self.assertEqual(bound, bare[:m.start()] + bare[m.end():])


LESSON_NAMES = ["ex01-read-the-table", "ex02-make-a-gap", "ex03-move-the-bound", "ex04-world-changes-questions",
                "ex05-review-a-change", "ex06-raise-the-evidence"]
WRITING_NAMES = ["ex07-fix-a-bad-world", "ex08-record-the-answer", "ex09-loosened-assumption"]   # 원문 입력의 연습 셋(PG-07e)
EX9_BROKEN = "\n      if broken: drop, emit AssumptionAlert"       # 연습 9 의 자리의 둘째 줄(goethe-lang C-70, 결정 388)
# 연습 1~6 의 새 글(힌트의 say, 연습 1 의 보기와 풀이, 연습 5 의 물음과 항목과 풀이)과 조판자 주 주-1 은 프로젝트 세션이 초안을 쓰고
# 소유자가 2026-11-28 에 "초안대로 승인"한 글이다(새 글 (가). 결정 72의 3). 아래 approved_texts 의 차례로 모은 글의 해시다. 글을
# 바꾸면 이 값이 어긋나 시험이 실패한다. 바꾸려면 문장의 승인을 다시 받고 이 값을 고친다. 소유자가 2026-11-29 에 풀이 1-Q1 의
# 한 문장("11행의 쓰임 보기를 펴면" → "5장 도판 5-1의 교정지에서 행별 시나리오의 #11을 보면")을 바꾸게 정했다(결정 75의 2).
# C-44(평가 반복 4바퀴의 오류 3)가 questions 를 원본에서 어긋나는 예시가 있으면 충돌로 끝내게 고쳐, 연습 4 의 힌트 4-2 가 가리키던
# 출력("질문 0개", "이미 답한 변이 10개")이 없어졌다. 그 PR(PR #175)이 4-2 의 조건을 고치고 끝의 두 문장 앞의 네 문장을 새
# 두 문장으로 바꾼 초안을 넣었고, 소유자가 2026-12-09 에 그 초안대로 승인했다(결정 203. 그 PR 의 남은 질문 1의 (가)). 값은
# 72107bca0595 에서 d923bc329b67 로 바뀌었다. 소유자가 2026-12-27 에 연습 1 의 풀이 1-Q4 와 연습 4 의 힌트 4-1 의 한 토막씩을 지금의
# 표와 검사기에 맞춘 글로 다시 승인했다(결정 345). 이 값은 그 글의 것이다
APPROVED_LESSON_SHA = "82277cea8658"


def lesson_of(name):
    return build.read_json(os.path.join(build.LESSONS, name, "lesson.json"))


def approved_texts():
    """승인된 글을 정해진 차례로 모은다: 연습 1 의 문항마다 보기 넷과 풀이, 연습 1 의 힌트 다섯, 연습 2~4 의 힌트, 연습 5 의 물음과
    항목 여덟과 풀이 여덟과 힌트 셋, 연습 6 의 힌트, 조판자 주."""
    out = []
    e1 = lesson_of(LESSON_NAMES[0])
    for it in e1["quiz"]["items"]:
        out += [o["text"] for o in it["options"]] + [it["explain"]]
    out += [h["say"] for h in e1["hints"]]
    for n in LESSON_NAMES[1:4]:
        out += [h["say"] for h in lesson_of(n)["hints"]]
    e5 = lesson_of(LESSON_NAMES[4])
    out += [e5["quiz"]["ask"]] + [it["text"] for it in e5["quiz"]["items"]] + [it["explain"] for it in e5["quiz"]["items"]]
    out += [h["say"] for h in e5["hints"]]
    out += [h["say"] for h in lesson_of(LESSON_NAMES[5])["hints"]]
    out += [n["text"] for n in build.read_json(build.IMPOSITION)["notes"]]
    return out


class LessonGradeTest(unittest.TestCase):
    """채점기의 나머지(PG-07b. 설계 6.2절, 6.3절): 위에서부터 처음 맞는 힌트 하나, 합격이면 힌트 없음, first_is 의 조건, 진술의 구조."""

    G = {"pass": {"run": 0, "path": "exit", "eq": 1},
         "hints": [{"id": "a", "when": {"run": 0, "path": "x", "eq": 1}}, {"id": "b", "when": {"run": 0, "path": "y", "eq": 1}}]}

    def runs(self, exit_, x, y):
        return [{"exit": exit_, "x": x, "y": y}]

    def test_the_first_matching_hint_wins_and_pass_hides_hints(self):
        self.assertEqual(grade.verdict(self.G, self.runs(0, 1, 1))["hint"], "a")
        self.assertEqual(grade.verdict(self.G, self.runs(0, 0, 1))["hint"], "b")
        v = grade.verdict(self.G, self.runs(0, 0, 0))
        self.assertEqual((v["pass"], v["hint"], v["fired"]), (False, None, []))
        v = grade.verdict(self.G, self.runs(1, 1, 1))
        self.assertEqual((v["pass"], v["hint"], v["fired"]), (True, None, ["a", "b"]))

    def test_first_is_agrees_with_verdict_on_every_state(self):
        for e in (0, 1):
            for x in (0, 1):
                for y in (0, 1):
                    r = self.runs(e, x, y)
                    v = grade.verdict(self.G, r)
                    shown = "pass" if v["pass"] else v["hint"]
                    for h in ("pass", "a", "b", None):
                        self.assertEqual(grade.evaluate(grade.first_is(self.G, h), r), h == shown, (e, x, y, h))

    def test_bad_grading_is_refused(self):
        for bad in ({"pass": {}}, {"pass": {"run": 0, "path": "exit", "eq": 0}, "hints": [{"id": "pass", "when": {}}]},
                    {"pass": {"run": 0, "path": "exit", "eq": 0}, "hints": [{"id": "a", "when": {}}, {"id": "a", "when": {}}]}):
            with self.assertRaises(grade.GradeError):
                grade.check_grading(bad)
        with self.assertRaises(grade.GradeError):
            grade.first_is(self.G, "z")

    def test_source_view_reads_what_the_parser_read(self):
        runner.prepare(build.PROTOTYPE)
        import goethe
        _v, feat, _w = goethe.load(os.path.join(build.PROTOTYPE, "place_order.goethe"))
        view = grade.source_view(feat)
        self.assertEqual(view["lifecycle"]["resting"], ["Draft", "Paid", "Cancelled"])
        self.assertEqual(view["lifecycle"]["rows"]["11"]["next"], "Cancelled")
        self.assertEqual(view["lifecycle"]["rows"]["8"]["kind"], "handled")
        self.assertEqual(view["lifecycle"]["rows"]["1"]["emits"], ["for every line in order.lines: StockReserved(line: line)", "PaymentRequested()"])
        self.assertEqual(view["statements"]["I1"], {"section": "always", "requires": ["checked"]})
        self.assertTrue(grade.evaluate({"source": "f", "path": "lifecycle.rows.11.kind", "eq": "transition"}, [], {"f": view}))


class LessonTest(unittest.TestCase):
    """연습 1~6 (5단계 PG-07b. 설계 6.1절~6.4절): 레슨 데이터, 승인된 글, 빌드의 증명, 11장과 4장의 도판, 조판자 주."""

    @classmethod
    def setUpClass(cls):
        cls.proofs = build.read_json(os.path.join(build.ENGINE_DIR, "proofs.json"))["lessons"]
        cls.by = {p["lesson"]: p for p in cls.proofs}
        cls.html = {n: build.read_bytes(os.path.join(build.SITE, n)).decode("utf-8") for n in ("ch04.html", "ch11.html", "index.html")}
        cls.plates = {p["id"]: p for p in build.read_json(os.path.join(build.ENGINE_DIR, "plates.json"))["plates"]}

    def test_the_approved_text_is_unchanged(self):
        texts = approved_texts()
        self.assertEqual(len(texts), 56)
        self.assertEqual(build.sha256(json.dumps(texts, ensure_ascii=False).encode("utf-8"))[:12], APPROVED_LESSON_SHA)

    def test_approved_text_is_printed_word_for_word(self):
        """승인된 글이 쪽에 글자 그대로 있다(인라인 코드의 백틱만 빠진다)."""
        page_text = text_of(self.html["ch11.html"])
        for t in approved_texts()[:-1]:
            self.assertIn(t.replace("`", ""), page_text, t)
        for name in ("index.html", "ch11.html"):
            self.assertEqual(text_of(self.html[name]).count(approved_texts()[-1]), 1, name)

    def test_lessons_are_the_nine_folders_and_each_is_proved(self):
        self.assertEqual(sorted(os.listdir(build.LESSONS)), LESSON_NAMES + WRITING_NAMES)
        self.assertEqual([p["lesson"] for p in self.proofs], LESSON_NAMES + WRITING_NAMES)
        self.assertEqual([p["states"] for p in self.proofs], [1024, 2, 2, 4, 256, 2, 8, 2, 32])
        for p in self.proofs:
            samples = {s["name"]: s for s in p["samples"]}
            self.assertNotEqual(samples["시작 상태"]["is"], "pass", p["lesson"])
            self.assertEqual(samples["모범 답안"]["is"], "pass", p["lesson"])
            les = lesson_of(p["lesson"])
            for w in les["wrong"]:
                self.assertEqual(samples[w["name"]]["is"], w["fires"])
            # 힌트마다 보이는 조합이 있다. 연습 7 의 받침 힌트 7-4 만은 견본이 없다(승인된 초안이 찾지 못했다. PG-07e)
            self.assertEqual(p["hints"], sorted(h["id"] for h in les["hints"] if h["id"] != "7-4"))

    def test_exercise_six_has_six_unmet_and_runs_five_commands(self):
        p = self.by["ex06-raise-the-evidence"]
        ref = next(s for s in p["samples"] if s["name"] == "모범 답안")
        self.assertEqual(ref["exits"], [0, 0, 0, 0, 1])
        self.assertIn("결과: 실패. 요구 증거 미달 6건.", ref["stdout"])
        self.assertIn("  I1        proved              미달  [checked up to small]", ref["stdout"])
        self.assertEqual(len(self.plates["11-6"]["runs"]), 5)
        # 워커는 test --impl 을 돌리지 못하므로(Pyodide 에는 프로세스가 없다) 빌드가 두 조합의 결과를 싣고 책은 그것을 놓는다
        states = self.plates["11-6"]["states"]
        self.assertEqual(sorted(states), ['{"choice":"checked"}', '{"choice":"proved"}'])
        self.assertEqual(states['{"choice":"proved"}']["lesson"]["pass"], True)
        self.assertEqual(states['{"choice":"checked"}']["lesson"]["hint"], "6-1")
        self.assertIn('data-states="1"', self.html["ch11.html"])
        self.assertNotIn("states", self.plates["11-2"])

    def test_quiz_tables_cover_every_answer(self):
        e1 = self.by["ex01-read-the-table"]["table"]
        self.assertEqual(len(e1), 1024)
        self.assertEqual(e1["②|④|②|③|①"], "pass")
        self.assertEqual(e1["①|③|③|②|②"], "1-1")
        self.assertEqual(e1["②|④|②|③|②"], "1-5")
        e5 = self.by["ex05-review-a-change"]["table"]
        self.assertEqual(len(e5), 256)
        pick = lambda *on: "|".join("달라졌습니다" if i in on else "그대로입니다" for i in range(1, 9))  # noqa: E731
        self.assertEqual(e5[pick(3, 4, 6)], "pass")
        self.assertEqual(e5[pick(3, 4)], "5-1")
        self.assertEqual(e5[pick(3, 6)], "5-2")
        self.assertEqual(e5[pick(3, 4, 6, 8)], "5-3")

    def build_variant(self, name, change, entry_id="11-2"):
        les = build.read_lesson(name)
        change(les)
        orig = build.read_lesson
        build.read_lesson = lambda n: les
        try:
            parsed = build.manuscript_book(build.read_text(GUIDE_HUMAN), "g")
            ex = next(p["blocks"] for p in parsed["chapters"] if p["number"] == 11)
            build.lesson_html({"id": entry_id, "lesson": name, "after": {}}, ex, "시험", None, [])
        finally:
            build.read_lesson = orig

    def test_proof_failures_stop_the_build(self):
        cases = [
            ("ex02-make-a-gap", lambda l: l["wrong"][0].update(fires="pass"), "판정이"),
            ("ex02-make-a-gap", lambda l: l["expect"].pop(), "규칙이 없습니다"),
            ("ex02-make-a-gap", lambda l: l["hints"][0].update(say='검사기는 "없는 문구"라고 합니다.'), "없는 문구"),
            ("ex02-make-a-gap", lambda l: l["shell"][0].update(cmd='grep -v "^  | 8 " place_order.goethe > ex2.goethe'), "셸 명령"),
            ("ex02-make-a-gap", lambda l: l.update(title="빈칸 고치기"), "문단이 0개"),
            ("ex03-move-the-bound", lambda l: l["reference_says"].append("없는 줄"), "모범 답안의 출력"),
            ("ex05-review-a-change", lambda l: l["quiz"]["items"][7].update(explain='"없는 절"을 보십시오.'), "풀이가 인용한"),
            ("ex01-read-the-table", lambda l: l["quiz"]["items"][0].update(ask="다른 물음"), "물음이 원고의"),
        ]
        for name, change, msg in cases:
            with self.subTest(name=name, msg=msg):
                with self.assertRaises(build.BuildError) as cm:
                    self.build_variant(name, change, "11-1" if name.startswith("ex01") or name.startswith("ex05") else "11-2")
                self.assertIn(msg, str(cm.exception))

    def test_constants_are_read_from_the_checker(self):
        self.assertEqual(build.fill_constants("상한 {{CAP}}회", "시험"), "상한 3회")
        with self.assertRaises(build.BuildError):
            build.fill_constants("{{NOPE}}", "시험")

    def test_chapter_eleven_carries_nine_lesson_plates(self):
        h = self.html["ch11.html"]
        for n in range(1, 10):
            self.assertEqual(h.count(f'id="fig-11-{n}"'), 1, n)
        for pid in ("11-2", "11-3", "11-4", "11-6", "11-7", "11-8", "11-9"):
            self.assertIn(f'data-plate="{pid}"', h)
        self.assertEqual(h.count('data-quiz="'), 4)   # 연습 1, 5 와 연습 7, 9 의 도판 아래의 문항(PG-07e)
        # 연습 1 은 원문 얼굴에서 시작한다(조판은 접어 둔다)
        self.assertIn('<div class="faces" id="fig-11-1-faces" data-face="source">', h)
        # 인쇄 상태의 힌트는 시작 상태의 판정이다(연습 2 는 2-1, 연습 1 은 보이는 힌트가 없다)
        def shown(fid):
            box = re.search(rf'<div class="hints" id="{fid}-hints".*?</div>', h).group(0)
            return re.findall(r'data-hint="([^"]+)">', box.split("<template")[0])
        self.assertEqual(shown("fig-11-2"), ["2-1"])
        self.assertEqual(shown("fig-11-4"), ["4-1"])
        self.assertEqual(shown("fig-11-6"), ["6-1"])
        self.assertEqual(shown("fig-11-1"), [])
        # 연습 5 의 diff 는 답을 낸 뒤에 보인다(스크립트가 없으면 인쇄 상태로 보인다)
        self.assertIn('<div class="after" data-after="answer">', h)

    def test_the_hints_of_exercise_one_name_their_question(self):
        """연습 1 은 문항이 다섯이고 힌트는 그 아래에 하나만 나온다. 이름표가 되짚을 문항을 말한다(PG-23, 결정 346). 조건이 고르는
        꼴의 문항 하나만 보는 힌트에만 번호가 붙는다. 둘 가운데 하나를 고르는 연습 5 의 힌트에 붙이면 번호가 곧 답이고, 문항이 하나이거나
        힌트의 글이 문항을 나눠 말하는 연습(7, 9)은 그대로다."""
        labels = dict(re.findall(r'<p class="hint" data-hint="([^"]+)"><span class="lab">([^<]*)</span>', self.html["ch11.html"]))
        self.assertEqual({k: v for k, v in labels.items() if v != "힌트"}, {f"1-{n}": f"힌트 · {n}번 문항" for n in range(1, 6)})
        self.assertEqual(sorted(labels), sorted(h["id"] for n in LESSON_NAMES + WRITING_NAMES for h in lesson_of(n)["hints"] if h["say"] is not None))
        # 쪽에 찍힌 번호와 같은 문항이다
        e1 = lesson_of(LESSON_NAMES[0])
        for no, it in enumerate(e1["quiz"]["items"], 1):
            self.assertEqual(build.hint_question(e1, next(h for h in e1["hints"] if h["id"] == f"1-{no}")), no)
            self.assertIn(f'"quiz": "{it["id"]}"', json.dumps(e1["hints"][no - 1]["when"]))
        # 두 문항을 함께 보는 조건, 문항이 아닌 것을 함께 보는 조건에는 번호가 없다
        when = lambda c: build.hint_question(e1, {"id": "x", "when": c})  # noqa: E731
        self.assertEqual(when({"not": {"quiz": "q2", "eq": "④"}}), 2)
        self.assertIsNone(when({"any": [{"quiz": "q1", "eq": "①"}, {"quiz": "q2", "eq": "①"}]}))
        self.assertIsNone(when({"all": [{"quiz": "q1", "eq": "①"}, {"run": 0, "path": "exit", "eq": 0}]}))

    def test_plate_four_one_uses_lesson_three_without_hints(self):
        h = self.html["ch04.html"]
        self.assertIn('data-plate="4-1"', h)
        self.assertNotIn('class="hints"', h)
        self.assertNotIn("grading", self.plates["4-1"])
        self.assertEqual(self.plates["4-1"]["slots"], self.plates["11-3"]["slots"])

    def test_typesetter_note_is_after_the_two_cli_paragraphs(self):
        for name, before in (("index.html", "폴더에서 실행합니다."),
                             ("ch11.html", "끝나면 복사한 폴더를 지웁니다.")):
            h = self.html[name]
            k = h.index("</p>", h.index(before)) + len("</p>")
            self.assertTrue(re.match(r'\s*<p class="tnote" id="note-1-\d" data-note="주-1"><span class="lab">조판자 주</span> ', h[k:]), name)
            # 스크립트가 꺼져 있으면 도판을 고칠 수 없으므로 고치라는 말의 끝에 그렇다고 적는다. 켜져 있으면 브라우저가 그리지 않는다(PG-23)
            self.assertTrue(h[k:].split("</p>", 1)[0].endswith("인쇄된 상태로 돌아옵니다.<noscript> 지금은 스크립트가 꺼져 있어 고칠 수 없습니다.</noscript>"), name)
        self.assertEqual(sorted(n for n, h in self.html.items() if "<noscript>" in h), ["ch11.html", "index.html"])

    def test_the_worker_path_grades_lessons_like_the_build(self):
        """워커가 쓰는 함수(slots.plate_job)가 연습의 도판에서 판정(lesson)을 내고, 그것이 증명의 판정과 같다."""
        p = self.plates["11-4"]
        with tempfile.TemporaryDirectory() as root:
            j = slots.plate_job(p, {"stock-b": {"value": 0}}, root)
        self.assertEqual(j["lesson"]["hint"], "4-2")
        self.assertFalse(j["lesson"]["pass"])



# 연습 7~9 의 새 글(본문 셋, 힌트 열여덟, 정답 대조 문항 셋의 물음과 보기와 풀이, 모범 답안 셋)은 프로젝트 세션이 초안을 쓰고 소유자가
# 2026-11-29 에 "초안대로 승인"한 글이다(새 글 (다). 결정 78의 1). 연습 8 본문의 질문 블록의 `현재 진술:` 한 줄은 C-37 사의 PR
# (PR #180)이 questions 출력에 맞춘 대로 소유자가 2026-12-14 에 다시 승인했다(goethe-lang 결정 243. 08ba7addbeab → 9e90f6290bfa).
# 힌트 7-1, 8-1, 8-2, 8-3, 9-1 과 연습 7 의 풀이는 지금의 표와 검사기에 맞춘 글을 소유자가 2026-12-27 에 다시 승인했다(결정 345).
# 새 힌트 9-8 과 문항 9-Q2 의 풀이의 ③ 은 같은 날 소유자가 정한 글이다(결정 381. aa2378d28345 → 77d8ed670a14). 힌트 9-9 의 글도
# 소유자가 정했다(결정 394. 77d8ed670a14 → af6bff73ad19). 아래
# writing_texts 의 차례로 모은 글의 해시다. 글을 바꾸면 이 값이 어긋나 시험이 실패한다. 바꾸려면 문장의 승인을 다시 받고 이 값을 고친다
APPROVED_WRITING_SHA = "af6bff73ad19"


def writing_bodies(text=None):
    """원고 11절의 연습 7~9 의 본문(머리 문단부터 다음 연습의 머리 앞까지, 연습 9 는 12절의 머리 앞까지). 끝의 빈 줄은 뺀다."""
    text = build.read_text(GUIDE_HUMAN) if text is None else text
    heads = ["**연습 7. 나쁜 범위 고치기.**", "**연습 8. 답을 예시로 남기기.**", "**연습 9. 느슨해진 가정.**", "## 12. "]
    at = [text.index("\n" + h) + 1 for h in heads]
    return [text[a:b].rstrip("\n") for a, b in zip(at, at[1:])]


def writing_reference(les):
    """모범 답안의 글: 연습 7 은 고친 한 줄(edit 의 새 글), 연습 8 과 9 는 자리에 쓴 글. 연습 9 의 자리의 둘째 줄은 원본 그대로라 뺀다."""
    v = les["reference"]["slots"]
    (sid, val), = v.items()
    return val["edit"][0][1] if "edit" in val else val["text"].replace(EX9_BROKEN, "")


def writing_texts():
    """승인된 글을 정해진 차례로 모은다: 본문 셋, 연습마다 힌트, 문항마다 물음과 보기 넷과 풀이, 모범 답안 셋."""
    out = writing_bodies()
    for n in WRITING_NAMES:
        out += [h["say"] for h in lesson_of(n)["hints"]]
    for n in WRITING_NAMES:
        for it in (lesson_of(n).get("quiz") or {}).get("items", []):
            out += [it["ask"]] + [o["text"] for o in it["options"]] + [it["explain"]]
    out += [writing_reference(lesson_of(n)) for n in WRITING_NAMES]
    return out


class WritingLessonTest(unittest.TestCase):
    """연습 7~9 (5단계 PG-07e. 설계 6.4절): 원문 입력으로 쓰는 연습 셋. 레슨 데이터, 승인된 글, 빌드의 증명(견본 마흔다섯), 11장의
    도판과 그 아래의 문항, 원고에 증보한 본문과 그 코드 블록."""

    @classmethod
    def setUpClass(cls):
        cls.proofs = {p["lesson"]: p for p in build.read_json(os.path.join(build.ENGINE_DIR, "proofs.json"))["lessons"]}
        cls.html = build.read_bytes(os.path.join(build.SITE, "ch11.html")).decode("utf-8")
        cls.plates = {p["id"]: p for p in build.read_json(os.path.join(build.ENGINE_DIR, "plates.json"))["plates"]}
        cls.groups = {g["plate"]: g for g in build.read_json(os.path.join(build.ENGINE_DIR, "selftest.json"))["plates"]}

    def test_the_approved_text_is_unchanged(self):
        texts = writing_texts()
        self.assertEqual(len(texts), 3 + 20 + 3 * 6 + 3)
        self.assertEqual(build.sha256(json.dumps(texts, ensure_ascii=False).encode("utf-8"))[:12], APPROVED_WRITING_SHA)

    def test_approved_text_is_printed_word_for_word(self):
        """승인된 힌트, 물음, 보기, 풀이가 11장의 쪽에 글자 그대로 있다(인라인 코드의 백틱만 빠진다). 본문은 원고에서 찍힌다."""
        page_text = text_of(self.html)
        for t in writing_texts()[3:-3]:
            self.assertIn(t.replace("`", ""), page_text, t)
        for body in writing_bodies():
            for para in body.split("\n\n"):
                if not para.startswith("```"):
                    self.assertIn(plain(para.replace("**", "")), page_text, para[:40])

    def test_each_is_proved_with_its_samples(self):
        self.assertEqual([self.proofs[n]["states"] for n in WRITING_NAMES], [8, 2, 32])
        self.assertEqual([len(self.proofs[n]["samples"]) for n in WRITING_NAMES], [13, 15, 17])
        for n in WRITING_NAMES:
            p = self.proofs[n]
            samples = {s["name"]: s for s in p["samples"]}
            self.assertNotEqual(samples["시작 상태"]["is"], "pass", n)
            self.assertEqual(samples["모범 답안"]["is"], "pass", n)
            for w in lesson_of(n)["wrong"]:
                self.assertEqual(samples[w["name"]]["is"], w["fires"], (n, w["name"]))
        # 받침 힌트 7-4 는 보이는 견본이 없다(초안이 찾지 못했다). 나머지 힌트는 모두 보이는 조합이 있다
        self.assertEqual(self.proofs[WRITING_NAMES[0]]["hints"], ["7-1", "7-2", "7-3", "7-5", "7-6"])
        self.assertEqual(self.proofs[WRITING_NAMES[1]]["hints"], ["8-1", "8-2", "8-3", "8-4", "8-5"])
        self.assertEqual(self.proofs[WRITING_NAMES[2]]["hints"], [f"9-{k}" for k in range(1, 10)])
        # 읽지 못하는 원문(종료 코드 2)도 견본이다
        self.assertEqual(next(s for s in self.proofs[WRITING_NAMES[1]]["samples"] if s["name"] == "expect 줄이 없는 E3")["exits"], [2, 2])
        # 들여쓰지 않은 예시는 답이 맞아도 읽지 못한다. 두 힌트가 그 말을 한다(PG-23, 결정 345)
        self.assertEqual(next(s for s in self.proofs[WRITING_NAMES[1]]["samples"] if s["name"] == "맨 앞을 들여쓰지 않은 두 줄")["is"], "8-1")
        says = {h["id"]: h["say"] for h in lesson_of(WRITING_NAMES[1])["hints"]}
        self.assertEqual([k for k in says if "두 줄 모두 맨 앞을 한 칸 이상 들여씁니다" in says[k]], ["8-1", "8-3"])
        # 차례만 바꾼 A1: diff 는 달라졌다고 하면서 종료 0 이다(종료 코드로는 동치를 가리지 못한다)
        self.assertEqual(next(s for s in self.proofs[WRITING_NAMES[2]]["samples"] if s["name"] == "사건의 차례를 바꿈")["exits"], [0, 0])

    def test_what_the_texts_say_about_the_checker_holds(self):
        """견본과 인용이 묶지 못하는 말(결정 345). 빌드는 따옴표로 인용한 말이 그 견본의 출력에 있는지만 보므로, 표의 글을 옮긴 풀이와
        "꼴이 틀리면 …, 이름이 틀리면 …"처럼 때를 나눈 힌트는 검사기에 바로 물어 지킨다."""
        files = {n: example(n) for n in ("place_order.goethe", "commerce.goethe", "small.world")}

        def said(cmd, name="place_order.goethe", old="", new=""):
            self.assertEqual(files[name].count(old) if old else 1, 1, old)
            r = build.cli_run(build.engine_tree(), {**files, name: files[name].replace(old, new) if old else files[name]}, [[cmd, "place_order.goethe"]])[0]
            return r["exit"], r["stdout"]

        say = lambda n, h: next(x["say"] for x in lesson_of(n)["hints"] if x["id"] == h)  # noqa: E731
        why = lambda n, q: next(x["explain"] for x in lesson_of(n)["quiz"]["items"] if x["id"] == q)  # noqa: E731
        cells = {r[1].strip(): [c.strip() for c in r] for r in (ln.split("|") for ln in files["place_order.goethe"].split("\n") if ln.startswith("  | "))}
        # 연습 1 의 4번 문항: 2행의 when 칸의 글 그대로다
        when = re.search(r"`(all_lines_fit[^`]*)`가 성립해 2행에 걸립니다", why(LESSON_NAMES[0], "q4")).group(1)
        self.assertEqual(when, cells["2"][4])
        # 연습 7 의 풀이: 1행과 6행의 emits 칸은 줄마다 그 사건을 내보낸다
        got = re.search(r"줄마다 일어나는 일\(1행의 `(\w+)`, 6행의 `(\w+)`\)", why(WRITING_NAMES[0], "q1")).groups()
        for row, ev in zip("16", got):
            self.assertIn(f"for every line in order.lines: {ev}(line: line)", cells[row][7])
        # 힌트 4-1: at least → more than 의 변이 둘 가운데 line_fits 의 것만 "이미 답한 변이"다
        self.assertIn("`line_fits`의 `at least`를 `more than`으로 바꾼 변이는", say(LESSON_NAMES[3], "4-1"))
        out = said("questions")[1]
        done = out[out.index("\n이미 답한 변이 1개"):out.index("\n사람이 답해야 하는 질문 8개")]
        moved = [ln for ln in out.split("\n") if "at least → more than" in ln]
        self.assertEqual(sorted(re.search(r"정의 (\w+) 의", ln).group(1) for ln in moved), ["line_fits", "line_reserved"])
        self.assertEqual([ln for ln in moved if ln in done], [ln for ln in moved if "line_fits" in ln])
        # 힌트 7-1: 대개는 범위 파일의 줄을, 예시가 쓰는 o1 을 지웠으면 예시의 줄을 가리킨다
        self.assertIn("범위 파일이 아니라 예시 E1과 E2의 줄을 가리키면", say(WRITING_NAMES[0], "7-1"))
        o1 = next(ln for ln in files["small.world"].split("\n") if ln.strip().startswith("order o1:"))
        code, out = said("check", "small.world", o1 + "\n", "")
        self.assertEqual(code, 2)
        self.assertRegex(out, r"place_order\.goethe:\d+: E1: .*\bo1\b")
        self.assertNotIn("세계 파일을 해석하지 못했습니다", out)
        # 힌트 9-1: 꼴이 틀렸을 때와 사건 이름이 틀렸을 때의 말이 다르다
        self.assertIn("꼴이 틀리면 검사기는 \"가정의 형식을 해석하지 못했습니다\"라고 하고, 사건 이름이 틀리면 그 이름이 `observes`에 없다고 합니다.", say(WRITING_NAMES[2], "9-1"))
        a1 = next(ln for ln in files["place_order.goethe"].split("\n") if ln.startswith("  A1  "))
        code, out = said("check", old=a1, new=a1.replace("only after", "after"))
        self.assertEqual((code, "가정의 형식을 해석하지 못했습니다" in out), (2, True), out)
        code, out = said("check", old=a1, new=a1.replace("PaymentApproved,", "PaymentAproved,"))
        self.assertEqual((code, "가정의 형식을 해석하지 못했습니다" in out), (2, False), out)
        self.assertRegex(out, r"PaymentAproved 은\(는\) observes 의 \w+ 에 없는 사건입니다")
        # 힌트 8-2 는 읽힌 예시의 충돌에만 뜬다. 이름의 철자가 틀리면 읽지 못한다(8-1)
        self.assertNotIn("철자", say(WRITING_NAMES[1], "8-2"))
        e1 = next(ln for ln in files["place_order.goethe"].split("\n") if ln.startswith("  E1  "))
        code, out = said("check", old=e1, new=e1.replace("Submit(", "Submitt(", 1))
        self.assertEqual((code, "충돌" in out), (2, False), out)

    def test_text_slots_are_the_approved_places(self):
        w = self.plates["11-7"]["slots"]
        self.assertEqual([(s["kind"], s["file"], s["line"], len(s["lines"]), s["multiline"]) for s in w], [("text", "small.world", 3, 10, True)])
        self.assertEqual(w[0]["lines"][1], "  stock B: on_hand 2, max_per_line 1")
        e3 = self.plates["11-8"]["slots"]
        self.assertEqual([(s["file"], s["line"], s["lines"], s["multiline"]) for s in e3], [("ex8.goethe", 78, [""], True)])
        self.assertEqual(self.plates["11-8"]["files"]["ex8.goethe"].split("\n")[76], "      expect: (count of RefundRequested(o1)) equals 1")
        a1 = self.plates["11-9"]["slots"]
        # 연습 9 의 자리는 if broken 줄까지다(goethe-lang C-70, 결정 388). 힌트 9-8 대로 drop 을 지울 수 있다
        self.assertEqual([(s["file"], s["line"], s["multiline"]) for s in a1], [("ex9.goethe", 5, True)])
        self.assertEqual(a1[0]["lines"], ["  A1  PaymentApproved, PaymentDeclined: only after PaymentRequested, at most 2 in total",
                                          "      if broken: drop, emit AssumptionAlert"])
        self.assertEqual([p["runs"] for p in (self.plates["11-7"], self.plates["11-8"], self.plates["11-9"])],
                         [[["check", "place_order.goethe"], ["questions", "place_order.goethe"]],
                          [["check", "ex8.goethe"], ["questions", "ex8.goethe"]],
                          [["check", "ex9.goethe"], ["diff", "place_order.goethe", "ex9.goethe"]]])

    def test_the_quiz_sits_under_the_plate_and_does_not_judge(self):
        """연습 7, 9 의 문항은 도판 바로 아래의 문항 도판이다. 판정표의 값이 모두 null 이어서 문항만으로는 합격도 힌트도 보이지 않는다
        (합격은 자리의 결과와 함께 보아야 한다). 진행 표시는 위의 살아 있는 도판에 달린다."""
        for fid, lesson, n in (("fig-11-7", "ex07-fix-a-bad-world", 4), ("fig-11-9", "ex09-loosened-assumption", 16)):
            end = self.html.index("</figure>", self.html.index(f'id="{fid}"')) + len("</figure>")
            self.assertTrue(self.html[end:].startswith(f'<figure class="plate lesson" id="{fid}-q" data-quiz="{lesson}"'), fid)
            self.assertNotIn("<figcaption>", self.html[end:self.html.index("</figure>", end)])
            table = self.proofs[lesson]["table"]
            self.assertEqual(len(table), n)
            self.assertEqual(set(table.values()), {None})
            self.assertIn(f'id="{fid}" data-src="lessons/{lesson}:', self.html)
            self.assertRegex(self.html, rf'<figure class="plate"[^>]* id="{fid}"[^>]*data-exercise="{fid[-1]}"')
        self.assertNotIn('id="fig-11-8-q"', self.html)
        self.assertEqual(self.html.count('data-quiz="'), 4)

    def test_worker_samples_carry_the_quiz(self):
        """워커의 요청에 문항의 답을 싣는다(PG-18). 자체 검사의 견본은 그 답으로 채점한 판정이다: 연습 7 의 모범 답안(문항 ①)은 합격이고,
        문항에 답하기 전의 모범 답안은 7-6 이다. 자리와 답이 같은 견본은 하나만 싣는다."""
        g = self.groups["11-7"]
        by = {s["id"]: s for s in g["samples"]}
        self.assertEqual(by["모범 답안"]["quiz"], {"q1": "①"})
        self.assertTrue(by["모범 답안"]["expected"]["lesson"]["pass"])
        self.assertNotIn("quiz", by["모범 답안, 문항에 답하기 전"])
        self.assertEqual(by["모범 답안, 문항에 답하기 전"]["expected"]["lesson"]["hint"], "7-6")
        self.assertEqual(by["모범 답안의 범위에 문항 ④"]["expected"]["lesson"]["hint"], "7-6")
        self.assertNotIn("모범 답안의 범위에 문항을 답하지 않음", by)   # 자리와 답이 "문항에 답하기 전"과 같다
        self.assertEqual(len(g["samples"]), 13)
        self.assertEqual(by["world small 아래에 customer c1 한 줄"]["expected"]["exits"], [2, 2])
        self.assertIsNone(by["world small 아래에 customer c1 한 줄"]["expected"]["html"]["table"])
        self.assertEqual(len(self.groups["11-8"]["samples"]), 15)
        self.assertEqual(len(self.groups["11-9"]["samples"]), 16)
        # 작업 전체에 30초를 걸던 때 끊기던 견본은 cut 에 따로 싣는다. 자체 검사는 문항에 정답을 낸 뒤에 찍으므로 그 답으로 채점한다
        key = {"q1": "①", "q2": "①"}
        self.assertEqual(self.groups["11-9"]["cut"], [{"id": "기점 사건을 Submit 으로 바꿈", "is": "9-2", "quiz": key, "slots": by_text(
            "a1", "  A1  PaymentApproved, PaymentDeclined: only after Submit, at most 1 in total" + EX9_BROKEN)}])
        self.assertNotIn("cut", self.groups["11-7"])
        self.assertIn("기점 사건을 Submit 으로 바꿈", [s["name"] for s in self.proofs[WRITING_NAMES[2]]["samples"]])   # 증명에는 있다
        ref = by_text("a1", "  A1  PaymentApproved, PaymentDeclined: only after PaymentRequested, at most 1 in total" + EX9_BROKEN)
        with tempfile.TemporaryDirectory() as root:
            self.assertTrue(slots.plate_job(self.plates["11-9"], ref, root, quiz=key)["lesson"]["pass"])
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(slots.plate_job(self.plates["11-9"], ref, root)["lesson"]["hint"], "9-7")
        with tempfile.TemporaryDirectory() as root:
            j = slots.plate_job(self.plates["11-9"], by_text("a1", "  A1  PaymentApproved, PaymentDeclined: only after PaymentRequested, at most 0 in total" + EX9_BROKEN), root)
        self.assertEqual(j["lesson"]["hint"], "9-4")

    def test_the_worker_regrades_new_answers_without_running_again(self):
        """워커의 입구(plate_request)는 같은 원문과 명령이면 명령을 다시 돌리지 않고 문항의 답만 바꿔 채점한다(PG-18). 책이 문항
        도판의 [답 내기] 뒤에 고친 도판을 다시 물을 때다. 빌드의 plate_job 은 다시 쓰지 않는다(reuse 는 워커만)."""
        plate = self.plates["11-9"]
        ref = by_text("a1", "  A1  PaymentApproved, PaymentDeclined: only after PaymentRequested, at most 1 in total" + EX9_BROKEN)
        real = runner.run
        calls = []

        def counted(*a, **k):
            calls.append(a[1])
            return real(*a, **k)

        slots._REUSE.clear()
        with tempfile.TemporaryDirectory() as root, mock.patch.object(runner, "run", counted):
            first = json.loads(slots.plate_request(json.dumps({"plate": plate, "slots": ref}), root))
            again = json.loads(slots.plate_request(json.dumps({"plate": plate, "slots": ref, "quiz": {"q1": "①", "q2": "①"}}), root))
            other = json.loads(slots.plate_request(json.dumps({"plate": plate, "slots": {}, "quiz": {"q1": "①", "q2": "①"}}), root))
        slots._REUSE.clear()
        self.assertEqual(len(calls), 4)   # 명령 둘이 두 원문에서 한 번씩
        self.assertEqual((first["lesson"]["hint"], again["lesson"]["pass"]), ("9-7", True))
        self.assertEqual(first["html"], again["html"])
        self.assertEqual(first["runs"], again["runs"])
        self.assertEqual(other["lesson"]["hint"], "9-3")   # 인쇄 상태는 문항의 정답과 함께여도 합격이 아니다

    def test_the_worker_reports_progress_per_command_and_mutant(self):
        """plate_job 은 명령 하나가 끝날 때마다 {i, run}, questions 의 변이 하나가 끝날 때마다 {i, mutant} 를 알린다(PG-18). 책의
        감시 장치가 이것을 진전으로 세어, 명령이 둘인 도판도 명령 하나와 변이 하나마다 30초를 받는다(설계 4절)."""
        events = []
        with tempfile.TemporaryDirectory() as root:
            j = slots.plate_job(self.plates["11-8"], {}, root, progress=lambda t: events.append(json.loads(t)))
        runs = [e for e in events if "run" in e]
        self.assertEqual([e["i"] for e in runs], [0, 1])
        self.assertEqual([e["run"]["exit"] for e in runs], [r["exit"] for r in j["runs"]])
        mutants = [e for e in events if "mutant" in e]
        self.assertGreater(len(mutants), 1)
        self.assertEqual({e["i"] for e in mutants}, {1})   # 질문 뽑기(둘째 명령)에서만
        self.assertLess(events.index(runs[0]), events.index(mutants[0]))
        self.assertEqual(events[-1], runs[-1])

    def test_two_command_plates_show_each_proof(self):
        """명령이 둘인 연습의 도판(연습 7, 8, 9)은 교정지 뒤에 앞서 돈 check 의 교정지(div.prior)를 싣는다(PG-18). 힌트가 인용하는
        check 의 문구("충돌")가 독자가 보는 교정지에 있다. 인쇄 상태와 워커가 다시 지은 판은 같은 함수에서 나온다(빌드가 견준다)."""
        for pid, cmd in (("11-7", "check place_order.goethe"), ("11-8", "check ex8.goethe"), ("11-9", "check ex9.goethe")):
            plate = self.plates[pid]
            self.assertTrue(plate["prior"], pid)
            self.assertEqual(len(plate["printed_prior"]), 1, pid)
            head = (f'<div class="prior"><p class="ph">교정지 · <code lang="en" translate="no">python3 goethe.py {cmd}</code>'
                    ' · <a class="legend" href="reading.html#legend">범례</a></p>'
                    f'<pre class="out" id="fig-{pid}-c1-proof">')
            self.assertEqual(self.html.count(head), 1, pid)
            fig = self.html[self.html.index(f'id="fig-{pid}"'):]
            fig = fig[:fig.index("</figure>")]
            self.assertLess(fig.index(f'id="fig-{pid}-proof"'), fig.index(head))   # 도판의 교정지(마지막 명령) 뒤다
            pre = fig[fig.index(head) + len(head) - len(f'<pre class="out" id="fig-{pid}-c1-proof">'):]
            self.assertEqual(text_of(pre[:pre.index("</pre>") + 6]), plate["printed_prior"][0], pid)
        self.assertNotIn("prior", self.plates["5-1"])
        self.assertNotIn("prior", self.plates["11-6"])   # 명령이 다섯인 연습 6 은 그대로다(질문 2 는 명령이 둘인 도판)
        self.assertNotIn('id="fig-11-6-c1-proof"', self.html)
        world = self.plates["11-7"]["slots"][0]
        lines = list(world["lines"])
        lines[0] = "  stock A: on_hand 1, max_per_line 2"   # 견본 "재고 A 1개"(힌트 7-2: 예시 E1이 "충돌")
        with tempfile.TemporaryDirectory() as root:
            j = slots.plate_job(self.plates["11-7"], {"world": {"text": "\n".join(lines)}}, root)
        self.assertEqual(j["lesson"]["hint"], "7-2")
        self.assertIn("충돌", text_of(j["html"]["prior"]))
        proof = text_of(j["html"]["proof"])   # questions 도 원본 진술에서 예시를 먼저 돌려 check 의 충돌로 끝난다(C-44 오류 3)
        self.assertIn("충돌", proof)
        self.assertIn("변이를 만들지 않았습니다", proof)
        self.assertIn("결과: 실패", proof)
        self.assertIn(' chg"', j["html"]["prior"])   # 인쇄 상태와 달라진 줄의 표시

    def test_the_cut_note_is_in_one_place(self):
        """끊겼을 때의 알림은 static/book.js 의 CUT_NOTE 한 곳에 있다(PG-18. 문구는 소유자가 고른다). 감시 장치는 마지막 진전 뒤의
        시간으로 끊고, 끊긴 뒤에도 원문 칸의 글은 남긴다. 워커는 진행과 문항의 답을 넘긴다."""
        js = build.read_text(os.path.join(build.STATIC, "book.js"))
        self.assertEqual(js.count("const CUT_NOTE = {"), 1)
        self.assertNotIn("30초를 넘어", js)
        self.assertEqual(len(re.findall(r'"[^"\n]*끊었습니다[^"\n]*"', js)), 1)
        self.assertIn("cur.sinceProgressMs > jobLimitMs", js)
        self.assertIn("kept = this.resetControls(true)", js)
        self.assertIn("quiz: entry.request.quiz || null", js)
        worker = build.read_text(os.path.join(build.STATIC, "worker.js"))
        self.assertIn('quiz: req.quiz || null }),\n    "/run", onProgress)', worker)

    def test_a_failed_load_keeps_the_plate_open_and_says_what_failed(self):
        """검사기나 찍어 둔 결과를 받지 못한 때의 알림과, 책이 검사기를 부르는 이름(PG-23, 결정 352와 353). 받지 못한 것은 이 기기가 못
        하는 것이 아니므로 자리를 닫지 않는다(닫는 갈래가 스크립트에 없다). 기기는 작업실과 같은 셈으로 가른다(단축키의 이름)."""
        js = build.read_text(os.path.join(build.STATIC, "book.js"))
        for line in ('  engine: "검사기를 받지 못했습니다. 인쇄된 결과로 되돌렸습니다.",', '  result: "결과를 받지 못했습니다. 인쇄된 결과로 되돌렸습니다.",',
                     '  advice: "인터넷 연결을 확인하고 다시 누르십시오.",'):
            self.assertEqual(js.count(line), 1, line)
        self.assertNotIn("이 기기에서는", js)
        self.assertNotIn("this.disabled", js)
        # 독자가 고칠 때 돌아가는 것은 검사기다(작업실과 판정의 글도 그렇게 부른다). 조판기는 이 책을 찍은 도구의 이름으로 판권에 남는다
        self.assertNotIn("조판기를", js)
        self.assertEqual(js.count('"검사기를 받는 중입니다 (약 6MB, 처음 한 번)"'), 3)   # 도판의 알림, 면주의 적재 표시, 그 주석
        self.assertEqual(js.count('"검사기를 다시 띄우는 중입니다"'), 1)
        mac = re.compile(r"^const IS_MAC = (.*?;)", re.M)
        self.assertEqual(mac.search(js).group(1), mac.search(build.read_text(os.path.join(build.STATIC, "workshop.js"))).group(1))

    def test_shell_commands_make_the_start_files_from_the_originals(self):
        for name, change, msg in (
                ("ex07-fix-a-bad-world", lambda l: l["shell"][0].update(cmd="sed -e 's/A x 1/A x 2/' small.world > ex7.world"), "셸 명령"),
                ("ex09-loosened-assumption", lambda l: l["shell"][0].update(cmd="sed 's/at most 1 in total/at most 2 in total/' place_order.goethe > ex9.goethe"), "셸 명령"),
                ("ex07-fix-a-bad-world", lambda l: l["wrong"][0]["slots"]["world"].update(edit=[["stock A: on_hand 7", "x"]]), "0번 있습니다"),
                ("ex07-fix-a-bad-world", lambda l: l["slots"][0].update(after="world small"), "find 와 count, 또는 after"),
                ("ex08-record-the-answer", lambda l: l["slots"][0].update(after="  E1  trace: Submit(o1)"), "끝 줄"),
                ("ex09-loosened-assumption", lambda l: l["evidence"][0]["says"].append("없는 줄"), "없는 줄"),
                ("ex09-loosened-assumption", lambda l: l["evidence"][0].update(says=[]), "says 는"),
                ("ex09-loosened-assumption", lambda l: l["evidence"][0].update(says="약화"), "says 는"),
                ("ex09-loosened-assumption", lambda l: l["quiz"]["items"][1].update(explain='`diff`는 이것을 "강화"로 알립니다.'), "풀이가 인용한 '강화'"),
                ("ex09-loosened-assumption", lambda l: l["expect"][0]["match"]["slots"].update(a1="모범"), "start, reference"),
                ("ex07-fix-a-bad-world", lambda l: l["wrong"][-1].update(fires="pass"), "판정이"),
                ("ex07-fix-a-bad-world", lambda l: l["wrong"][-1].update(browser="slow"), "browser"),
                ("ex07-fix-a-bad-world", lambda l: l["wrong"][-2].update(quiz={"q1": "4"}), "문항의 답이"),
                ("ex07-fix-a-bad-world", lambda l: l["wrong"][-2].update(quiz={"qq": "①"}), "문항의 답이"),
                ("ex08-record-the-answer", lambda l: l["wrong"][0].update(quiz={"q1": "①"}), "문항의 답이"),
        ):
            with self.subTest(name=name, msg=msg):
                with self.assertRaises(build.BuildError) as cm:
                    LessonTest.build_variant(self, name, change, "11-" + name[3])
                self.assertIn(msg, str(cm.exception))
        # 자리가 있는 연습의 문항 도판은 choose 꼴만 짓는다(mark 꼴의 견본은 위의 문항의 답 검사가 먼저 멈추므로 따로 본다)
        les = build.read_lesson("ex07-fix-a-bad-world")
        les["quiz"] = {"form": "mark", "ask": "물음", "values": ["예", "아니요"], "items": [{"id": "q1", "text": "가", "answer": "예", "explain": "풀이"}]}
        with self.assertRaises(build.BuildError) as cm:
            build.plate_quiz(les, "fig-x")
        self.assertIn("choose 꼴만", str(cm.exception))

    def test_manuscript_bodies_and_their_blocks(self):
        """본문 셋은 원고 11절의 연습 6 뒤, 12절 앞에 있고(결정 72의 4, 결정 78의 1), 5장은 74행에서 시작한다(PG-21 이 4절의 표에
        두 줄을 더하기 전에는 72행). 본문 셋은 그 앞의 블록의 행을 옮기지 않았다. 연습 8 의 질문 블록은 검사기의 실제 출력에서 줄 다섯을 그대로 옮긴 것이다."""
        text = build.read_text(GUIDE_HUMAN)
        lines = text.split("\n")
        self.assertTrue(lines[73].startswith("## 5. "))
        self.assertEqual([no for no, _f in manuscript_fences(text)], [78, 97, 108, 114, 142, 158, 177, 194, 230, 245, 308, 315, 347,
                                                                   358, 371, 381, 393])
        block = writing_bodies(text)[1].split("```\n")[1].rstrip("\n").split("\n")
        q = build.cli_run(build.engine_tree(), {n: example(n) for n in ("place_order.goethe", "commerce.goethe", "small.world")},
                          [["questions", "place_order.goethe"]])[0]["stdout"].split("\n")
        k = q.index(block[0])
        self.assertEqual(q[k:k + 5], block)
        self.assertTrue(lines[368].startswith("**연습 7. "))
        self.assertNotIn("goethe-output", "\n".join(lines[368:]))


def by_text(sid, text):
    return {sid: {"text": text}}


class AuditColumnTest(unittest.TestCase):
    """6장의 감사 열(5단계 조건 3, PG-07c. cur 3절 레슨 11): 빈 장부에서 check, test, monitor 를 하나씩 더하며 다시 돌린 감사의 열.
    미달이 13 → 5 → 2 → 0 으로 준다. 워커는 test --impl 과 감사가 다시 돌리는 test 를 돌리지 못하므로 빌드가 열마다의 결과를
    plates.json 에 싣고 책은 그것을 놓는다(연습 6 과 같은 꼴)."""

    @classmethod
    def setUpClass(cls):
        cls.h = build.read_text(os.path.join(build.SITE, "ch06.html"))
        cls.plate = next(p for p in build.read_json(os.path.join(build.ENGINE_DIR, "plates.json"))["plates"] if p["id"] == "6-3")
        cls.group = next(g for g in build.read_json(os.path.join(build.ENGINE_DIR, "selftest.json"))["plates"] if g["plate"] == "6-3")
        cls.fig = re.search(r'<figure class="plate column" id="fig-6-3".*?</figure>', cls.h, re.S).group(0)
        cls.imp = next(c for c in build.read_json(build.IMPOSITION)["chapters"] if c["chapter"] == 6)["columns"][0]

    def test_unmet_falls_thirteen_five_two_zero(self):
        self.assertTrue(self.plate["column"])
        self.assertNotIn("files", self.plate)   # 워커에 보내지 않는다
        # 빈 장부의 미달은 lifecycle, A1, I1~I10, L1 의 13건이다(새 꼴은 I6~I10 을 더했다. 조판 지시서의 expect 와 같다)
        self.assertEqual([s["unmet"] for s in self.plate["stages"]], [13, 5, 2, 0])
        self.assertEqual([s["exits"] for s in self.plate["stages"]], [[1], [0, 1], [0, 0, 1], [0, 0, 0, 1]])   # 승인이 낡음(아래)
        self.assertEqual(self.plate["heads"], ["빈 장부", "check", "test", "monitor"])
        self.assertTrue(self.group["column"])
        self.assertEqual([s["stage"] for s in self.group["samples"]], [0, 1, 2, 3])
        last = self.group["samples"][-1]["expected"]["stdout"]
        # 임시: C-54 의 바가 주문 접수의 진술을 옮겨 승인 기록이 낡았다. 미달은 0건이지만 감사는 승인 때문에 실패한다. 소유자가 다시
        # 승인하면 마지막 열의 종료 코드는 0, 판정 줄은 "결과: 통과. 문장 14개 가운데 13개가 요구한 증거를 갖췄고, …" 로 돌아간다.
        self.assertIn("결과: 실패. 승인 뒤에 진술이 바뀌었습니다.", last)
        self.assertIn("결과: 실패. 요구 증거 미달 13건.", self.group["samples"][0]["expected"]["stdout"])

    def test_the_column_follows_plate_six_two(self):
        k = self.h.index('<figure class="plate" id="fig-6-2"')
        end = self.h.index("</figure>", k) + len("</figure>")
        self.assertEqual(self.h.index('<figure class="plate column" id="fig-6-3"'), end + 1)
        self.assertNotIn("data-plate=", self.fig)   # 자리가 있는 도판이 아니다(워커에 묻지 않는다)

    def test_printed_state_is_every_column_and_the_last_audit(self):
        """인쇄 상태: 열 넷(빈 장부, check, test, monitor), 문장마다의 상태, 끝 행의 미달 건수, 마지막 감사의 판정 줄과 교정지."""
        heads = re.findall(r'<th scope="col" data-stage="(\d)">(.*?)</th>', self.fig)
        self.assertEqual([k for k, _ in heads], ["0", "1", "2", "3"])
        self.assertEqual(text_of(heads[0][1]), "빈 장부")
        self.assertEqual([text_of(h) for _k, h in heads[1:]], ["check", "test", "monitor"])
        foot = re.search(r"<tfoot>.*?</tfoot>", self.fig).group(0)
        self.assertEqual(re.findall(r'<td data-stage="\d">(\d+)건</td>', foot), ["13", "5", "2", "0"])
        rows = dict(re.findall(r'<tr id="fig-6-3-c([^"]+)">(.*?)</tr>', self.fig))
        self.assertEqual(list(rows), ["lifecycle", "A1", "A2"] + [f"I{k}" for k in range(1, 11)] + ["L1"])
        status = lambda sid: re.findall(r'<td data-stage="\d"><span class="lab[^"]*">([^<]+)</span></td>', rows[sid])  # noqa: E731
        self.assertEqual(status("lifecycle"), ["미달", "미달", "충족", "충족"])
        self.assertEqual(status("A1"), ["미달", "미달", "미달", "충족"])
        self.assertEqual(status("A2"), ["신뢰"] * 4)
        self.assertEqual(status("I1"), ["미달", "충족", "충족", "충족"])
        self.assertEqual(status("L1"), ["미달", "미달", "미달", "충족"])
        self.assertEqual(rows["A1"].count('class="lab spot"'), 3)   # 미달만 별색
        last = self.group["samples"][-1]["expected"]
        self.assertEqual(page(self.fig).texts["fig-6-3-proof"], last["stdout"])
        self.assertIn(last["html"]["verdict"], self.fig)
        self.assertIn(last["html"]["head"], self.fig)
        self.assertNotIn("pl chg", self.fig)   # 인쇄 상태의 교정지에는 세로줄이 없다

    def test_each_stage_marks_the_lines_that_changed_from_the_column_before(self):
        st = self.plate["stages"]
        self.assertNotIn("pl chg", st[0]["html"]["proof"])
        for k in (1, 2, 3):
            self.assertIn("pl chg", st[k]["html"]["proof"], k)
            self.assertEqual(st[k]["html"]["proof"], typeset.proof_sheet(self.group["samples"][k]["expected"]["stdout"], "fig-6-3",
                                                                         self.group["samples"][k - 1]["expected"]["stdout"]))
        self.assertIn("앞서 <code", st[3]["html"]["head"])
        self.assertNotIn("앞서", st[0]["html"]["head"])
        self.assertIn('<a class="legend" href="reading.html#legend">범례</a>', st[0]["html"]["head"])

    def test_bad_columns_stop_the_build(self):
        cases = [
            (dict(self.imp, expect=[8, 5, 2]), "expect 는 열마다"),
            (dict(self.imp, steps=["audit place_order.goethe"]), "증거를 쌓는 명령"),
            (dict(self.imp, audit="check place_order.goethe"), "audit 명령"),
            (dict(self.imp, steps=["check place_order.goethe", "check other.goethe"]), "예시에 없는 파일"),
            (dict(self.imp, expect=[13, 5, 2, 1]), "미달 건수가 [13, 5, 2, 0]"),
        ]
        for col, msg in cases:
            with self.subTest(msg=msg):
                with self.assertRaises(build.BuildError) as cm:
                    build.column_html(col, "시험")
                self.assertIn(msg, str(cm.exception))


class VersionsLeafTest(unittest.TestCase):
    """연습 5 의 전환 도판(5단계 PG-07c. 설계 3.7절): 살아 있는 별지에 판 둘(원본, v2)을 같은 자리에 두고, 판마다 두 얼굴(조판이
    먼저)과 달라진 줄의 번호를 싣는다. 승인된 글(물음, 항목, 풀이, 힌트)은 그대로다(LessonTest 의 승인본 해시)."""

    @classmethod
    def setUpClass(cls):
        cls.h = build.read_text(os.path.join(build.SITE, "ch11.html"))
        cls.fig = re.search(r'<figure class="plate lesson sheet" id="fig-11-5".*?</figure>', cls.h, re.S).group(0)

    def test_version_changes_are_the_lines_that_differ(self):
        self.assertEqual(build.version_changes("a\nb\nc\n", "a\nB\nc\n"), ([2], [2]))
        self.assertEqual(build.version_changes("a\nb\nc", "a\nc"), ([2], []))
        self.assertEqual(build.version_changes(example("place_order.goethe"), example("place_order_v2.goethe")), ([30, 31, 48], [30, 47]))

    def test_the_leaf_carries_both_versions_in_one_place(self):
        vers = re.findall(r'<(div|details) class="ver" data-ver="(\d)" data-file="([^"]+)" data-label="([^"]+)" data-chg="([^"]*)">', self.fig)
        self.assertEqual(vers, [("div", "0", "place_order.goethe", "원본", "30 31 48"),
                                ("details", "1", "place_order_v2.goethe", "v2", "30 47")])
        self.assertIn('<div class="leaf" id="fig-11-5-leaf" data-version="0">', self.fig)
        # 판마다 두 얼굴: 조판이 먼저이고 원문은 접어 둔다. 원문은 파일과 글자까지 같다
        for k, name in ((0, "place_order.goethe"), (1, "place_order_v2.goethe")):
            self.assertIn(f'<div class="faces" id="fig-11-5-v{k}-faces" data-face="typeset"><div class="face ts-face"><div class="ftype" id="fig-11-5-v{k}-t">', self.fig)
            self.assertEqual(page(self.fig).texts[f"fig-11-5-v{k}-src"], example(name).rstrip("\n") + "\n")
        # v2 에는 11행이 없고 12행에 PaymentApproved 가 더해졌다
        self.assertIn('id="fig-11-5-v0-t-r11"', self.fig)
        self.assertNotIn('id="fig-11-5-v1-t-r11"', self.fig)
        # 세로줄은 답을 낸 뒤에 static/book.js 가 긋는다: 찍힌 쪽에는 없다
        self.assertNotIn(' chg"', self.fig.split('<div class="quiz"')[0])
        self.assertNotIn('class="chg"', self.fig)
        self.assertNotIn("<details class=\"srcview\">", self.fig.split('<div class="quiz"')[0])   # PG-07b 의 접은 원문 블록 둘을 대신한다

    def test_the_quiz_hints_and_after_are_kept(self):
        self.assertIn('data-quiz="ex05-review-a-change"', self.fig)
        self.assertIn('<div class="after" data-after="answer">', self.fig)
        self.assertEqual(self.fig.count('<div class="quiz"'), 1)
        self.assertLess(self.fig.index('<div class="leaf"'), self.fig.index('<div class="quiz"'))

    def test_bad_versions_stop_the_build(self):
        les = build.read_lesson("ex05-review-a-change")
        files = build.lesson_files(les, "시험")
        for show, msg in ((dict(les["show"], labels=["원본"]), "이름 둘"),
                          (dict(les["show"], sources=["place_order.goethe", "place_order.goethe"]), "기능 파일 둘"),
                          (dict(les["show"], sources=["place_order.goethe", "small.world"]), "기능 파일을 싣습니다")):
            with self.subTest(msg=msg):
                with self.assertRaises(build.BuildError) as cm:
                    build.versions_leaf(les, files, "fig-x", show, "시험")
                self.assertIn(msg, str(cm.exception))


QA_JSON = os.path.join(build.PLAYGROUND, "manuscript", "qa.json")
# 문답 도판의 글(lead, 답마다의 say, after)은 소유자가 2026-11-29 에 프로젝트 세션에서 승인한 새 글 (나)다. 글을 바꾸면 이 값이
# 어긋나 시험이 실패한다. 바꾸려면 문장의 승인을 다시 받고 이 값을 고친다
APPROVED_QA_SHA = "b39d2622bb4b"


def qa_texts(data):
    """승인된 글을 정해진 차례로 모은다: 문항마다 lead, 답(answers 의 차례)마다 say 와 after."""
    out = []
    for it in data["items"]:
        if "lead" in it:
            out.append(it["lead"])
        for a in data["answers"]:
            x = it["answers"][a]
            out.append(x["say"])
            if "after" in x:
                out.append(x["after"])
    return out


class QaPlateTest(unittest.TestCase):
    """7장의 문답 도판(도판 7-1. 5단계 조건 4, PG-07d): 검사기의 질문에 무게가 같은 답 단추 셋을 붙인 문항 둘. 답한 뒤의 글과 결과는
    빌드가 찍어 문항마다 template 에 두고(찍힌 쪽에 단추와 감춘 글이 없다), 첫 문항의 [현재 진술]은 예시 E3 를 놓은 사본에서 질문을
    다시 뽑아 이미 답한 변이 3개, 질문 6개가 되고, 답마다의 첫 문장이 의뢰서 3번으로 간다."""

    @classmethod
    def setUpClass(cls):
        cls.h = build.read_text(os.path.join(build.SITE, "ch07.html"))
        cls.fig = re.search(r'<figure class="plate qa" id="fig-7-1".*?</figure>', cls.h, re.S).group(0)
        cls.data = build.read_json(QA_JSON)
        cls.group = next(g for g in build.read_json(os.path.join(build.ENGINE_DIR, "selftest.json"))["dialogues"] if g["plate"] == "7-1")
        cls.items = {it["item"]: it for it in cls.group["items"]}
        cls.entry = next(c for c in build.read_json(build.IMPOSITION)["chapters"] if c["chapter"] == 7)["qa"][0]

    def pane(self, item, answer):
        return self.items[item]["panes"][answer]

    def test_the_approved_text_is_unchanged(self):
        texts = qa_texts(self.data)
        self.assertEqual(len(texts), 8)
        self.assertEqual(build.sha256(json.dumps(texts, ensure_ascii=False).encode("utf-8"))[:12], APPROVED_QA_SHA)
        say = {(it["id"], a): it["answers"][a]["say"] for it in self.data["items"] for a in self.data["answers"]}
        self.assertEqual(say[("q2", "현재 진술")], say[("q2", "변이")])   # 나-2-현과 나-2-변은 같은 글이다

    def test_approved_text_is_printed_word_for_word(self):
        page_text = text_of(self.fig)
        for t in qa_texts(self.data):
            self.assertIn(t.replace("`", ""), page_text, t)

    def test_the_plate_follows_the_questions_session(self):
        k = self.h.index("$ python3 goethe.py questions place_order.goethe")
        end = self.h.index("</pre></div>", k) + len("</pre></div>")
        self.assertEqual(self.h.index('<figure class="plate qa" id="fig-7-1"'), end + 1)
        self.assertNotIn("data-plate=", self.fig)   # 워커에 묻지 않는다
        self.assertEqual(self.h.count('<figure class="plate'), 1)

    def test_question_one_is_the_checkers_question_one_of_eight(self):
        q1 = self.items["q1"]
        sec = re.search(r'<section class="q" id="fig-7-1-q1".*?</section>', self.fig, re.S).group(0)
        self.assertEqual(text_of(sec), "질문 1 / 8 lifecycle #2 의 emits OrderRejected"
                         "시나리오 Submit(o1) → Submit(o3) [o3: A x 2]"
                         "현재 진술 o3: Draft → Draft, emits OrderRejected(o3)  (lifecycle #2)"
                         "변이 o3: Draft → Draft, emits nothing  (lifecycle #2) (OrderRejected 을(를) 내보내지 않음)")
        self.assertIn("  질문 1 / 8     대상: lifecycle #2 의 emits OrderRejected", q1["printed"]["stdout"])
        self.assertEqual(q1["legend"], "어느 쪽이 의도입니까?")
        self.assertEqual(q1["answers"], ["현재 진술", "변이", "둘 다 아님"])
        self.assertIn("    어느 쪽이 의도입니까?   [현재 진술]   [변이]   [둘 다 아님]", q1["printed"]["stdout"])
        # 답의 자리는 그 질문의 지문 바로 뒤다(스크립트가 그 앞에 단추를 붙인다)
        self.assertIn('</section><div class="qa-ans" id="fig-7-1-ans"><template>', self.fig)

    def test_condition_four_current_answer_records_e3_and_leaves_three_and_six(self):
        """조건 4: 첫 문항에 [현재 진술]을 누르면 이미 답한 변이 3개, 사람이 답해야 하는 질문 6개(판정 줄 아래 검사기의 두 줄)."""
        h = self.pane("q1", "현재 진술")
        self.assertIn("<pre class=\"ex\" lang=\"en\" translate=\"no\">  E3  trace: Submit(o1), Submit(o3)\n"
                      "      expect: (o3.state equals Draft) and ((count of OrderRejected(o3)) equals 1)</pre>", h)
        t = text_of(h)
        self.assertIn("이미 답한 변이 3개  (examples 가 배제합니다)", t)
        self.assertIn("사람이 답해야 하는 질문 6개", t)
        self.assertIn("lifecycle #2 의 emits OrderRejected: OrderRejected 을(를) 내보내지 않음  ⇒  E3", t)
        self.assertIn("lifecycle #2 의 다음 상태: Draft → Cancelled  ⇒  E3", t)
        order = [t.index(x) for x in ("결과: 통과", "이미 답한 변이 3개", "사람이 답해야 하는 질문 6개", "질문 하나에 답했는데")]
        self.assertEqual(order, sorted(order))
        proof = page(h).texts["fig-7-1-a1-proof"]
        self.assertIn("이미 답한 변이 3개  (examples 가 배제합니다)\n", proof)
        self.assertIn("\n사람이 답해야 하는 질문 6개\n", proof)
        self.assertIn("pl chg", h)   # 인쇄 상태의 교정지와 견줘 달라진 줄에 세로줄
        self.assertIn("앞서 <code", h)
        self.assertEqual(h.count('role="status"'), 1)   # 알리는 것은 판정 줄뿐이다(설계 3.8절). 답의 자리는 알림 영역이 아니다
        self.assertNotIn("aria-live", self.fig)

    def test_mutant_answer_conflicts_with_e3(self):
        h = self.pane("q1", "변이")
        self.assertIn("(count of OrderRejected(o3)) equals 0)</pre>", h)
        t = text_of(h)
        self.assertIn("결과: 실패 · 오류 0 · 충돌 1", t)
        self.assertIn("충돌 E3 Submit(o1) → Submit(o3)  ⇒  (o3.state equals Draft) and ((count of OrderRejected(o3)) equals 0)", t)
        proof = page(h).texts["fig-7-1-a2-proof"]
        self.assertIn("  충돌  E3  Submit(o1) → Submit(o3)  ⇒  (o3.state equals Draft) and ((count of OrderRejected(o3)) equals 0)\n", proof)
        self.assertIn("결과: 실패. 위 오류를 해결해야 합니다.", proof)

    def test_every_answer_starts_with_the_link_to_brief_three(self):
        """조건 4의 뒤: 답한 뒤에는 정답 표시 대신 의뢰서의 문장 번호(의뢰서 3번, brief.html#brief-3)가 보인다."""
        for it in ("q1", "q2"):
            for a in ("현재 진술", "변이", "둘 다 아님"):
                h = self.pane(it, a)
                self.assertTrue(h.startswith(f'<div class="ans" id="'), (it, a))
                self.assertIn('<p class="say"><a class="brief" href="brief.html#brief-3">의뢰서 3번과 견주어 보십시오.</a>', h, (it, a))
                self.assertIn(h, self.fig)   # 쪽의 template 에 그대로 있다
        brief = build.read_text(os.path.join(build.SITE, "brief.html"))
        self.assertIn('id="brief-3"', brief)
        self.assertIn("주문은 작성 중인 채로 남습니다", text_of(brief))

    def test_second_item_is_the_variant_without_examples(self):
        q2 = self.items["q2"]
        self.assertIn("    현재 진술: o3: Draft → Cancelled, emits OrderRejected(o3)  (lifecycle #2)", q2["printed"]["stdout"])
        self.assertIn("  질문 1 / 8     대상: lifecycle #2 의 emits OrderRejected", q2["printed"]["stdout"])
        self.assertIn("앞서 <code", q2["printed"]["head"])   # 고쳐진 진술도 check 를 통과했다
        for a in ("현재 진술", "변이", "둘 다 아님"):
            self.assertNotIn("<pre", self.pane("q2", a))   # 둘째 문항에서는 어느 답 뒤에도 예시를 제안하지 않는다
            self.assertNotIn("class=\"proof\"", self.pane("q2", a))
        item = re.search(r'<div class="qa-item" id="fig-7-1-i2-item".*', self.fig, re.S).group(0)
        self.assertTrue(item.startswith('<div class="qa-item" id="fig-7-1-i2-item" data-item="q2" data-q="fig-7-1-i2-q1"'))
        self.assertIn('<p class="lead">이번에는 진술이 한 군데 고쳐져서 돌아왔습니다.', item)
        # 변형 진술은 원본의 21행(표의 2행) 하나만 다르다
        files = {n: build.read_text(os.path.join(build.PROTOTYPE, n)) for n in build.example_names()}
        got, ln = build.qa_edit(files, "place_order.goethe", self.data["items"][1]["edit"], "시험")
        self.assertEqual(ln, 21)
        a, b = files["place_order.goethe"].split("\n"), got["place_order.goethe"].split("\n")
        self.assertEqual([k + 1 for k in range(len(a)) if a[k] != b[k]], [21])
        self.assertEqual(b[20], a[20].replace("| Draft           | nothing | OrderRejected", "| Cancelled           | nothing | OrderRejected"))

    def test_printed_state_has_no_buttons_no_answers_and_no_right_answer(self):
        outside = re.sub(r"<template>.*?</template>", "", self.fig, flags=re.S)
        self.assertNotIn("<button", self.fig)
        self.assertNotIn('class="ans"', outside)
        self.assertNotIn("의뢰서 3번", outside)
        self.assertNotIn("정답", text_of(self.fig))
        self.assertEqual(self.fig.count("<template>"), 2)
        for it in self.group["items"]:
            self.assertIn(it["printed"]["verdict"], outside)
            self.assertIn(it["printed"]["head"], outside)
            self.assertEqual(page(self.fig).texts[f"{it['fig']}-proof"], it["printed"]["stdout"])

    def test_bad_data_stops_the_build(self):
        briefs = {f"brief-{n}": "brief.html" for n in range(1, 16)}

        def broken(fn):
            d = json.loads(json.dumps(self.data))
            fn(d)
            return d
        q1, q2 = 0, 1
        cases = [
            (broken(lambda d: d["items"][q1]["pick"].update(target="lifecycle #5 의 emits OrderConfirmed")), "pick 과 다릅니다"),
            (broken(lambda d: d["items"][q1]["answers"]["현재 진술"]["expect"].update(answered=2)), "이미 답한 변이 3개, 질문 6개"),
            (broken(lambda d: d["items"][q1]["answers"]["변이"].update(say="이 답은 진술을 고치라는 지시입니다.")), "로 시작합니다"),
            (broken(lambda d: d["items"][q1]["answers"]["둘 다 아님"].update(brief=99)), "의뢰서에 문장"),
            (broken(lambda d: d["items"][q2]["answers"]["현재 진술"].update(
                example=self.data["items"][q1]["answers"]["현재 진술"]["example"], expect={"check": 0, "answered": 3, "open": 6})),
             "예시를 두지 않습니다"),
            (broken(lambda d: d["items"][q2]["edit"].update(row="3")), "행 3 이 아닙니다"),
            (broken(lambda d: d.update(answers=["현재 진술", "변이", "모름"])), "답 단추"),
            (broken(lambda d: d["items"][q1]["answers"]["변이"]["expect"].update(conflict="E2")), "충돌이"),
            (broken(lambda d: d["items"][q1]["answers"]["변이"].update(after="글")), "after 는 check 를 통과하는"),
            (broken(lambda d: d["items"][q1]["answers"]["현재 진술"].update(expect=3)), "사전이어야"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for data, msg in cases:
                with self.subTest(msg=msg):
                    path = os.path.join(tmp, "qa.json")
                    with open(path, "w", encoding="utf-8") as f:
                        json.dump(data, f, ensure_ascii=False)
                    entry = dict(self.entry, data=os.path.relpath(path, build.REPO).replace(os.sep, "/"))
                    with self.assertRaises(build.BuildError) as cm:
                        build.qa_html(entry, "시험", briefs)
                    self.assertIn(msg, str(cm.exception))


FRONTMATTER_MD = os.path.join(build.PLAYGROUND, "manuscript", "frontmatter.md")
WORKSHOP_MD = os.path.join(build.PLAYGROUND, "manuscript", "workshop.md")
DECISIONS = os.path.join(build.REPO, "goethe-lang", "docs", "decisions.md")
# 서장과 다리의 글은 소유자가 2026-11-29 에 프로젝트 세션에서 승인한 새 글 (라)다(decisions.md 의 결정 77의 2). 글을 바꾸면 이 값이
# 어긋나 시험이 실패한다. 바꾸려면 문장의 승인을 다시 받고 이 값을 고친다
APPROVED_ROUND_SHA = {"frontmatter.md": "5567e0d828c4", "workshop.md": "9ede6d37f005"}
ROUND_STEPS = ("한 바퀴", "하나", "둘", "셋", "넷", "다섯", "여섯", "일곱")


def approved_round():
    """결정 77의 2 에 적힌 승인된 글: {라-머리, 라-1 … 라-7, 라-맺음, 다리: 글}."""
    src = build.read_text(DECISIONS)
    seg = src[src.index("2. 새 글 (라)."):src.index("3. PG-16b의 표지 문구.")]
    pat = re.compile(r'^\s+- (라-머리|라-[1-7]|라-맺음|다리)(?:\(.*?\))?: "(.*)"$', re.M)
    return {m.group(1): m.group(2) for m in pat.finditer(seg)}


class RoundTest(unittest.TestCase):
    """서장 도판 "한 바퀴"와 12장 끝의 다리(5단계 PG-07f. 설계 6.5절): 승인된 글을 글자 그대로 싣고, 단계마다 인쇄 상태의 도판을
    붙인다. 도판의 글은 검사기가 실제로 낸 글이다. 차례의 연습 목록(진행 표시의 자리)과, 독해 기록이 쓰는 정답표도 본다."""

    @classmethod
    def setUpClass(cls):
        cls.html = {n: build.read_text(os.path.join(build.SITE, n)) for n in ("round.html", "ch12.html", "index.html", "ch11.html", "ch04.html")}
        cls.pages = {n: page(h) for n, h in cls.html.items()}
        cls.approved = approved_round()
        cls.selftest = build.read_json(os.path.join(build.ENGINE_DIR, "selftest.json"))
        cls.qa = build.read_json(QA_JSON)
        files = {n: example(n) for n in build.example_names()}
        tree = build.engine_tree()
        cls.native = {}
        for name, argvs in (("place_order_missing_row.goethe", [["check"]]), ("place_order.goethe", [["check"], ["questions"]])):
            for argv, r in zip(argvs, build.cli_run(tree, files, [a + [name] for a in argvs])):
                cls.native[(name, argv[0])] = r
        e3 = cls.qa["items"][0]["answers"]["현재 진술"]["example"]
        efiles, _ = build.qa_example(files, "place_order.goethe", e3, "시험")
        cls.e3 = e3
        for argv, r in zip(("check", "questions"), build.cli_run(tree, efiles, [["check", "place_order.goethe"], ["questions", "place_order.goethe"]])):
            cls.native[("E3", argv)] = r

    def fig(self, n):
        return re.search(rf'<figure class="plate round" id="fig-0-{n}".*?</figure>', self.html["round.html"], re.S).group(0)

    def excerpt(self, fig, which):
        return text_of(re.search(rf'<pre class="out" id="fig-0-{fig}-{which}-proof">.*?</pre>', self.fig(fig), re.S).group(0)).split("\n")

    def test_the_approved_text_is_unchanged(self):
        for path in (FRONTMATTER_MD, WORKSHOP_MD):
            self.assertEqual(build.sha256(build.read_bytes(path))[:12], APPROVED_ROUND_SHA[os.path.basename(path)], path)

    def test_the_text_is_the_approved_text_word_for_word(self):
        """글의 문단이 결정 77의 2 의 따옴표 안 글과 글자까지 같다(단계의 머리 낱말에 굵게를 단 것만 다르다)."""
        self.assertEqual(len(self.approved), 10)
        blocks = markdown.document(build.read_text(FRONTMATTER_MD), extended=True)
        self.assertEqual(blocks[0]["kind"], "title")
        paras = [b["text"] for b in blocks[1:]]
        self.assertTrue(all(b["kind"] == "paragraph" for b in blocks[1:]))
        want = [self.approved["라-머리"]] + [self.approved[f"라-{k}"] for k in range(1, 8)] + [self.approved["라-맺음"]]
        self.assertEqual([t.replace("**", "") for t in paras], want)
        for t, head in zip(paras, ROUND_STEPS):
            self.assertTrue(t.startswith(f"**{head}.** "), t[:20])
        self.assertEqual(build.read_text(WORKSHOP_MD), self.approved["다리"] + "\n")

    def test_the_round_is_front_matter_after_the_reading_guide(self):
        toc = re.search(r'<nav class="toc book-toc".*?</nav>', self.html["index.html"]).group(0)
        self.assertIn('<li><a href="reading.html">이 책을 읽는 법</a></li><li><a href="round.html">서장</a></li><li><a href="ch01.html">', toc)
        self.assertIn("<title>서장 · Goethe 읽는 법 · Goethe 가제본</title>", self.html["round.html"])
        flow = self.pages["round.html"].texts["round"]
        pos = 0
        for t in [self.approved["라-머리"]] + [self.approved[f"라-{k}"] for k in range(1, 8)] + [self.approved["라-맺음"]]:
            at = flow.find(plain(t), pos)
            self.assertGreaterEqual(at, 0, t[:30])
            pos = at + len(plain(t))
        for path in (FRONTMATTER_MD, QA_JSON, os.path.join(build.PROTOTYPE, "place_order.goethe"),
                     os.path.join(build.PROTOTYPE, "place_order_missing_row.goethe")):
            self.assertIn(f'{build.rel(path)}</code> (파일의 sha256 <code lang="en" translate="no">{build.sha256(build.read_bytes(path))[:12]}</code>)',
                          self.html["round.html"])

    def test_each_step_has_its_plate_right_after_it(self):
        h = self.html["round.html"]
        for n, head in enumerate(ROUND_STEPS[1:], 1):
            p = h.index(f"<p><strong>{head}.</strong> ")
            end = h.index("</p>\n", p) + len("</p>\n")
            self.assertTrue(h.startswith(f'<figure class="plate round" id="fig-0-{n}"', end), head)
        self.assertEqual(len(re.findall(r'<figure class="plate round"', h)), 7)
        self.assertNotIn("data-plate=", h)   # 모두 인쇄 상태다
        self.assertNotIn('class="verdict"', h)

    def test_plate_1_is_brief_sentence_9(self):
        f = self.fig(1)
        self.assertIn('<figcaption>도판 0-1 · <a class="brief" href="brief.html#brief-9">의뢰서 9번</a></figcaption>', f)
        items = [b for b in markdown.document(build.read_text(BRIEF_MD), extended=True) if b["kind"] == "list"][0]["items"]
        self.assertIn(f'<ol class="brief-q" start="9"><li>{items[8]["html"]}</li></ol>', f)
        self.assertIn("취소된 주문에 결제 승인이 뒤늦게 오면 환불을 요청합니다.", text_of(f))

    def test_plate_2_is_the_draft_cancelled_group_with_one_row(self):
        f = self.fig(2)
        self.assertIn('도판 0-2 · <code lang="en" translate="no">place_order_missing_row.goethe</code> 30행</figcaption>', f)
        rows = build.printed_rows(f)
        self.assertEqual(list(rows), ["12"])
        self.assertEqual(rows["12"], build.source_cells(example("place_order_missing_row.goethe").split("\n")[29]))
        self.assertEqual(re.findall(r'<tbody data-in="([^"]*)">', f), ["Cancelled"])
        self.assertNotIn('class="empty"', f)   # 검사 전의 초안이다(빈칸은 다음 단계의 도판이 보인다)
        self.assertNotIn('class="mn"', f)

    def test_plate_3_is_the_checkers_text_for_the_gap(self):
        native = self.native[("place_order_missing_row.goethe", "check")]
        self.assertEqual(native["exit"], 1)
        lines = native["stdout"].split("\n")
        got = self.excerpt(3, "c")
        self.assertEqual(got, [ln for ln in lines if ln.strip().startswith(("오류  빈칸:", "오류  [lifecycle] 빈칸에 도달", "시나리오:", "결과:"))])
        self.assertEqual(len(got), 4)
        self.assertEqual(got[-1], "결과: 실패. 위 오류를 해결해야 합니다.")
        self.assertIn("Submit(o1) → Cancel(o1) → PaymentApproved(o1)", got[2])
        f = self.fig(3)
        self.assertEqual(re.findall(r'<span class="(pl(?: gap)?)" id="fig-0-3-c-p(\d+)"', f),
                         [("pl", str(lines.index(got[0]) + 1)), ("pl gap", str(lines.index(got[1]) + 1)), ("pl", str(lines.index(got[2]) + 1)),
                          ("pl gap", str(lines.index(got[3]) + 1))])
        self.assertIn("python3 goethe.py check place_order_missing_row.goethe</code> · 발췌 · ", f)

    def test_plate_4_fills_row_11_and_passes(self):
        f = self.fig(4)
        self.assertIn('<code lang="en" translate="no">place_order.goethe</code> 30–31행', f)
        self.assertEqual(list(build.printed_rows(f)), ["11", "12"])
        self.assertEqual(self.excerpt(4, "c"), ["결과: 통과. 'checked up to small' 증거를 장부에 기록했습니다."])
        self.assertEqual(self.native[("place_order.goethe", "check")]["exit"], 0)

    def test_plate_5_is_question_1_of_8(self):
        got = self.excerpt(5, "q")
        lines = self.native[("place_order.goethe", "questions")]["stdout"].split("\n")
        k = lines.index(got[0])
        self.assertEqual(got, lines[k:k + 5])
        self.assertTrue(got[0].startswith("  질문 1 / 8 "))
        self.assertTrue(got[-1].strip().startswith("어느 쪽이 의도입니까?") and "[현재 진술]" in got[-1])

    def test_plate_6_and_7_are_the_answer_as_example_e3(self):
        self.assertIn('<pre class="ex" lang="en" translate="no">' + build.html_escape("\n".join(self.e3)) + "</pre>", self.fig(6))
        self.assertIn("도판 0-6 · 예시 E3</figcaption>", self.fig(6))
        check = self.native[("E3", "check")]["stdout"].split("\n")
        self.assertEqual(self.excerpt(7, "c"), [ln for ln in check if ln.strip().startswith(("통과  E3", "결과:"))])
        self.assertIn("결과: 통과.", self.excerpt(7, "c")[-1])
        q = self.excerpt(7, "q")
        self.assertEqual(len(q), 2)
        self.assertTrue(q[0].startswith("이미 답한 변이 3개") and q[1] == "사람이 답해야 하는 질문 6개", q)
        self.assertIn("도판 0-7 · 예시 E3를 넣은 판 · ", self.fig(7))

    def test_the_bridge_closes_chapter_12_and_goes_to_workshop_zero(self):
        h = self.html["ch12.html"]
        m = re.search(r'</ul>\n<p class="bridge" id="bridge">(.*?)</p>\n<nav class="pager"', h, re.S)
        self.assertIsNotNone(m)
        self.assertEqual(text_of(m.group(1)), self.approved["다리"])
        self.assertEqual(re.findall(r'<a href="([^"]+)">([^<]+)</a>', m.group(1)), [("workshop.html", "작업실")])
        self.assertTrue(m.group(1).startswith("여기까지가 책입니다. 책의 도판은 주문 접수의 진술 하나를 고쳐 보는 자리였습니다. "
                                              "자기 기능으로 같은 고리를 돌려 보시려면 <a href=\"workshop.html\">작업실</a>로 가십시오."))
        # 다리의 [찍기]는 작업실 0의 단추 이름 그대로다(단추의 글은 "찍기"와 단축키의 표시)
        ws = build.read_text(os.path.join(build.STATIC, "workshop.html"))
        btn = re.search(r'<button type="button" id="btn-print"[^>]*>(.*?)</button>', ws).group(1)
        self.assertEqual(re.sub(r"<kbd[^>]*>.*?</kbd>", "", btn).strip(), "찍기")
        self.assertIn("[찍기]", self.approved["다리"])
        self.assertIn("다리의 글 · <code", h)

    def test_contents_lists_the_exercises_and_only_chapter_11_marks_them(self):
        toc = re.search(r'<nav class="toc book-toc".*?</nav>', self.html["index.html"]).group(0)
        got = re.findall(r'<li data-exercise="(\d+)"><a href="ch11.html#ex-11-(\d+)">연습 (\d+)\. ([^<]+)</a></li>', toc)
        want = [(str(n), str(n), str(n), build.read_lesson(name)["title"]) for n, name in enumerate(LESSON_NAMES + WRITING_NAMES, 1)]
        self.assertEqual(got, want)
        self.assertIn('<li><a href="ch11.html">11장 연습 문제</a><ol class="exercises">', toc)
        self.assertEqual(re.findall(r'<figure class="plate[^"]*" id="fig-11-(\d+)"[^>]* data-exercise="(\d+)">', self.html["ch11.html"]),
                         [(str(n), str(n)) for n in range(1, 10)])
        self.assertNotIn("data-exercise", self.html["ch04.html"])   # 도판 4-1 은 미리 만져 보는 것뿐이다(설계 6.4절)
        self.assertNotIn("span", toc.split('<ol class="exercises">')[1].split("</ol>")[0])   # ✓ 는 스크립트가 붙인다

    def test_quiz_lessons_carry_their_key_for_the_reading_log(self):
        lessons = {x["lesson"]: x for x in build.read_json(os.path.join(build.ENGINE_DIR, "proofs.json"))["lessons"]}
        for name in ("ex01-read-the-table", "ex05-review-a-change"):
            les = build.read_lesson(name)
            self.assertEqual(lessons[name]["key"], {it["id"]: it["answer"] for it in les["quiz"]["items"]})
            # 정답을 고른 열쇠가 판정표의 pass 다
            self.assertEqual(lessons[name]["table"]["|".join(lessons[name]["key"][it["id"]] for it in les["quiz"]["items"])], "pass")
        self.assertNotIn("key", lessons["ex02-make-a-gap"])

    def test_selftest_carries_the_round_samples(self):
        groups = {g["plate"]: g for g in self.selftest["round"]}
        self.assertEqual(sorted(groups), [f"0-{n}" for n in range(1, 8)])
        for g in groups.values():
            self.assertEqual(g["page"], "round.html")
            self.assertIn(g["html"], self.html["round.html"])
        self.assertNotIn("runs", groups["0-1"])
        self.assertEqual(groups["0-3"]["feature"], example("place_order_missing_row.goethe"))
        self.assertEqual(groups["0-3"]["runs"]["check"]["stdout"], self.native[("place_order_missing_row.goethe", "check")]["stdout"])
        self.assertEqual(groups["0-7"]["runs"]["questions"]["stdout"], self.native[("E3", "questions")]["stdout"])
        self.assertEqual(groups["0-7"]["feature"].count("  E3  trace: Submit(o1), Submit(o3)"), 1)
        lines = groups["0-5"]["runs"]["questions"]["stdout"].split("\n")
        self.assertEqual([lines[n - 1] for n in groups["0-5"]["picks"]["questions"]["lines"]], self.excerpt(5, "q"))

    def test_build_stops_on_a_bad_round_plate(self):
        imp = build.read_json(build.IMPOSITION)
        entry = next(w for w in imp["front"] if "plates" in w)
        briefs = {f"brief-{n}": "brief.html" for n in range(1, 16)}
        bhtml = build.brief_items(BRIEF_MD, "시험")

        def plate(n, **kw):
            p = json.loads(json.dumps(entry["plates"][n - 1]))
            p.update(kw)
            return p
        cases = [
            (plate(1, id="1-1"), "0-<번호>"),
            (plate(1, pieces=[{"brief": 16}]), "문장 16"),
            (plate(1, pieces=[]), "비지 않은"),
            (plate(2, pieces=[{"table": "Archived"}]), "in 칸이 'Archived'"),
            (plate(2, pieces=[{"table": "Cancelled", "results": True, "x": 1}]), "모르는 열쇠"),
            (plate(3, pieces=[{"proof": "check", "lines": ["오류"]}]), "줄이 3개"),
            (plate(3, pieces=[{"proof": "check", "lines": ["결과: ", "오류  빈칸: "]}]), "차례대로"),
            (plate(3, pieces=[{"proof": "audit", "lines": ["결과: "]}]), "proof 는"),
            (plate(3, file="none.goethe"), "file 에"),
            (plate(1, file="none.goethe"), "file 에"),   # 의뢰서만 싣는 도판이어도 적은 파일은 예시여야 한다
            # 결과를 실은 초안의 묶음: 빈칸의 방주가 교정지의 줄로 가는데 서장 도판에는 교정지의 전문이 없다
            (plate(2, pieces=[{"table": "Cancelled", "results": True}, {"proof": "check", "lines": ["결과: "]}]), "고리가 갈 교정지의 줄"),
            (plate(6, pieces=[{"example": True}], example={"data": "goethe-playground/manuscript/qa.json", "item": "q1", "answer": "변이"}),
             "통과하는 예시"),
            (plate(6, example=None), "사전이어야"),
            ({k: v for k, v in plate(6).items() if k != "example"}, "example 조각은"),
        ]
        for p, msg in cases:
            with self.subTest(msg=msg), self.assertRaises(build.BuildError) as cm:
                build.round_plate(p, "시험", briefs, bhtml, None, [])
            self.assertIn(msg, str(cm.exception))
        # 번호가 차례대로가 아니거나, 붙일 문단이 없거나, 장 앞의 새 글에 붙이거나, 다리의 자리와 고리와 글이 어긋나거나, 조판자 주를 목록에
        # 붙이면 멈춘다
        front = lambda imp: next(w for w in imp["front"] if "plates" in w)
        bad_imps = [
            (lambda imp: front(imp)["plates"].reverse(), "0-1 부터 차례대로"),
            (lambda imp: front(imp)["plates"][0].update(after={"paragraph_starts_with": "**영.**"}), "블록이 원고에 0개"),
            (lambda imp: chapter_entry(imp)["before"][0].update(plates=[]), "앞붙이(front)의 새 글에만"),
            (lambda imp: chapter_entry(imp, 12)["bridge"].update(after={"list_starts_with": "없는 항목"}), "블록이 원고에 0개"),
            (lambda imp: chapter_entry(imp, 12)["bridge"]["link"].update(text="공방"), "고리의 글 '공방'"),
            (lambda imp: chapter_entry(imp, 12)["bridge"].update(source="goethe-playground/manuscript/brief.md"), "비지 않은 한 줄"),
            (lambda imp: imp["notes"][0]["at"].append({"page": "ch12.html", "after": {"list_starts_with": "증명이 없습니다."}, "sentence": "증명"}),
             "조판자 주는 문단 뒤에"),
        ]
        for fn, msg in bad_imps:
            bad = json.loads(json.dumps(imp))
            fn(bad)
            with self.subTest(msg=msg), self.assertRaises(build.BuildError) as cm:
                build.build_chapters(imposition=bad)
            self.assertIn(msg, str(cm.exception))

if __name__ == "__main__":
    unittest.main()
