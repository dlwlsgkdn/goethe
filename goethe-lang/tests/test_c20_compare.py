# -*- coding: utf-8 -*-
"""C-20 비교 단위: 평가 보고서 v0.1.0 의 발견 1, 6, 7, 12, 13("약화"의 종료 코드)에서 고친 구멍을 고정한다.

  cd goethe-lang
  python3 -m unittest tests.test_c20_compare

고친 구멍마다 "반드시 실패해야 하는 입력"이 tests/fixtures/c20_compare_*.goethe 와 c20_impl_*.py 에 있다.
같은 입력은 0.1.13 과 그 뒤의 C-20 증거·모델 단위까지의 검사기에서 모두 통과했거나, 검사기를 함께 멈추게 했다.
적합성 사례 c20-compare-* 가 같은 입력의 출력을 고정한다. 명령은 모두 별도 프로세스(CLI)로 돌린다.
구현이 프로세스를 끝내는 입력이 있어서, 예전 검사기라면 이 시험의 프로세스까지 끝났을 것이기 때문이다.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from tests.conformance import copy_prototype, read_expected, run_goethe

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures")


def folder():
    d = tempfile.mkdtemp(prefix="goethe-c20c-")
    copy_prototype(d)
    for name in os.listdir(FIXTURES):
        if name.startswith(("c20_compare_", "c20_impl_")):
            shutil.copy(os.path.join(FIXTURES, name), d)
    return d


def run_json(d, line):
    code, out, err = run_goethe(d, line + " --json")
    assert "Traceback" not in err, err
    res = json.loads(out)
    assert res["exit"] == code, (res["exit"], code)
    return res


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = folder()
        self.addCleanup(shutil.rmtree, self.dir, True)

    def run_json(self, line):
        return run_json(self.dir, line)

    def write(self, name, text):
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as fh:
            fh.write(text)


class ImplementationApart(Base):
    """발견 7: 구현은 별도 프로세스에서 돌고, 검사기는 그 출력만 견준다. 무작위 실행은 더 길다."""

    def mismatch(self, impl, walks=50):
        res = self.run_json(f"test place_order.goethe --impl {impl} --walks {walks}")
        self.assertEqual(res["exit"], 1, res["errors"])
        self.assertIsNone(res["evidence"])
        return res["mismatch"]

    def test_patching_the_checker_does_not_pass(self):
        """검사기의 비교 함수를 바꿔치기하는 버그 구현은 늦은 승인의 반례로 실패한다(예전에는 통과)."""
        m = self.mismatch("c20_impl_patch.py")
        self.assertEqual(m["trace"], [["Submit", "o1"], ["Cancel", "o1"], ["PaymentApproved", "o1"]])

    def test_forged_output_does_not_pass(self):
        """불러올 때 통과한 것처럼 찍고 끝나는 구현은 불러오지 못한 구현이다(예전에는 종료 코드 0)."""
        code, out, err = run_goethe(self.dir, "test place_order.goethe --impl c20_impl_forge.py")
        self.assertEqual(code, 2, out)
        self.assertNotIn("결과: 통과", out)
        res = self.run_json("test place_order.goethe --impl c20_impl_forge.py")
        self.assertEqual([d["code"] for d in res["errors"]], ["impl-load"])
        self.assertIsNone(res["evidence"])

    def test_longer_walks_reach_late_bugs(self):
        """사건 40개 뒤에 환불을 잃는 구현은 기본 길이의 무작위 실행에서 실패한다(예전의 30걸음에서는 통과)."""
        m = self.mismatch("c20_impl_late_loss.py", walks=100)
        self.assertGreater(len(m["trace"]), 40)
        self.assertEqual(m["params"]["actual"], "o3: Cancelled → Cancelled, emits nothing")

    def test_exception_is_a_counterexample(self):
        """사건을 처리하다 예외를 내는 구현은 그 사건까지의 가장 짧은 반례로 실패한다(예전에는 Traceback)."""
        m = self.mismatch("c20_impl_raises.py")
        self.assertEqual(m["trace"], [["Submit", "o1"], ["PaymentDeclined", "o1"]])
        self.assertEqual(m["params"]["actual"], "예외 ValueError: 결제 거절을 처리하지 못함")

    def test_dying_process_is_a_counterexample(self):
        """프로세스를 끝내는 구현은 끝나게 한 사건까지의 가장 짧은 반례로 실패한다(예전에는 검사기도 끝남)."""
        m = self.mismatch("c20_impl_dies.py")
        self.assertEqual(m["trace"], [["Cancel", "o1"], ["PaymentApproved", "o1"]])
        self.assertEqual(m["params"]["actual"], "구현의 프로세스가 끝났습니다 (종료 코드 3)")

    def test_time_limit(self):
        """끝나지 않는 구현은 시간 제한에서 멈춘다(예전에는 검사기도 끝나지 않음). 제한을 2초로 줄여 본다."""
        self.write("loops.py", "from order_service import Service as _S\n\n\nclass Service(_S):\n"
                               "    def handle(self, event, order_id):\n        while True:\n            pass\n")
        self.write("short.py", "import sys\nsys.path.insert(0, '.')\nimport goethe_lang.impl as impl\n"
                               "if not hasattr(impl, 'IMPL_TIMEOUT'):\n    sys.exit('시간 제한이 없습니다')\n"
                               "impl.IMPL_TIMEOUT = 2\nimport goethe\nsys.exit(goethe.main(sys.argv[1:]))\n")
        p = subprocess.run([sys.executable, "short.py", "test", "place_order.goethe", "--impl", "loops.py", "--json"],
                           cwd=self.dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        self.assertEqual(p.returncode, 2, p.stderr.decode("utf-8"))
        res = json.loads(p.stdout.decode("utf-8"))
        self.assertEqual([d["code"] for d in res["errors"]], ["impl-timeout"])

    def test_output_of_the_implementation_is_kept(self):
        """구현이 찍는 글은 예전처럼 머리 앞(불러올 때)과 머리 뒤(돌릴 때)에 찍힌다."""
        self.write("chatty.py", "print('불러옴')\nfrom order_service import Service as _S\n\n\nclass Service(_S):\n"
                                "    def handle(self, event, order_id):\n        if event == 'Cancel':\n"
                                "            print('취소', order_id)\n        return super().handle(event, order_id)\n")
        code, out, _ = run_goethe(self.dir, "test place_order.goethe --impl chatty.py --walks 1 --length 3")
        self.assertEqual(code, 0, out)
        lines = out.splitlines()
        self.assertIn("선언되어 있지 않습니다", lines[0])      # 진술을 읽을 때의 주의(결정 361, C-66)가 먼저다
        lines = [ln for ln in lines[1:] if ln]
        self.assertEqual(lines[0], "불러옴")
        self.assertTrue(lines[1].startswith("구현 chatty.py 을(를)"))
        self.assertIn("취소 o1", lines)


class ImplementationApartEdges(Base):
    """PR #27 의 독립 검토가 찾은 구멍: 다시 일어나지 않는 끝남, 끝나기 전의 불일치, 수 열쇠, PYTHONPATH."""

    def test_unrepeatable_death_does_not_pass(self):
        """앞선 건들에 기대어 프로세스를 끝내는 구현(전역 카운터)은 하나씩 다시 보내도 끝나지 않지만 통과하면 안 된다."""
        res = self.run_json("test place_order.goethe --impl c20_impl_unstable.py --walks 10")
        self.assertEqual(res["exit"], 2)
        self.assertIsNone(res["evidence"])
        self.assertEqual([(d["code"], d["params"]["status"]) for d in res["errors"]], [("impl-unstable", 9)])

    def test_mismatch_before_death_is_reported_first(self):
        """사건 40개 뒤 아무것도 내보내지 않다가 50개 뒤 끝나는 구현은 먼저 난 불일치로 보고한다."""
        self.write("lossdie.py", "import os\nfrom order_service import Service as B\n\n\nclass Service(B):\n    seen = 0\n\n"
                                 "    def handle(self, e, o):\n        self.seen += 1\n        if self.seen > 50:\n"
                                 "            os._exit(5)\n        out = super().handle(e, o)\n"
                                 "        return out if self.seen <= 40 else []\n")
        res = self.run_json("test place_order.goethe --impl lossdie.py --walks 50")
        self.assertEqual(res["exit"], 1)
        self.assertEqual(res["mismatch"]["params"]["actual"], "o3: Cancelled → Cancelled, emits nothing")
        self.assertLessEqual(len(res["mismatch"]["trace"]), 50)

    def test_number_keys_are_not_names(self):
        """observe() 가 이름 대신 수를 열쇠로 쓰는 구현은 예전처럼 불일치다(JSON 이 수 열쇠를 글로 바꾸지 않게)."""
        with open(os.path.join(self.dir, "small.world"), encoding="utf-8") as fh:
            world = fh.read()
        self.write("num.world", world.replace("stock A", "stock 1").replace("stock B", "stock 2")
                   .replace("A x", "1 x").replace("B x", "2 x"))
        self.write("intkeys.py", "from order_service import Service as B\n\n\nclass Service(B):\n"
                                 "    def observe(self):\n        d = super().observe()\n"
                                 "        d['reserved'] = {int(k): v for k, v in d['reserved'].items()}\n        return d\n")
        code, out, _ = run_goethe(self.dir, "check place_order.goethe --world num.world")
        self.assertEqual(code, 0, out)
        res = self.run_json("test place_order.goethe --world num.world --impl intkeys.py --walks 10")
        self.assertEqual(res["exit"], 1)

    def test_pythonpath_reaches_the_implementation(self):
        """구현은 예전처럼 PYTHONPATH 의 모듈을 가져올 수 있다."""
        lib = os.path.join(self.dir, "lib")
        os.mkdir(lib)
        os.mkdir(os.path.join(self.dir, "elsewhere"))
        shutil.copy(os.path.join(self.dir, "order_service.py"), os.path.join(lib, "helper_service.py"))
        self.write(os.path.join("elsewhere", "pp.py"), "from helper_service import Service  # noqa: F401\n")
        saved = os.environ.get("PYTHONPATH")
        os.environ["PYTHONPATH"] = lib
        try:
            res = self.run_json("test place_order.goethe --impl elsewhere/pp.py --walks 10")
        finally:
            if saved is None:
                del os.environ["PYTHONPATH"]
            else:
                os.environ["PYTHONPATH"] = saved
        self.assertEqual(res["exit"], 0, res["errors"])


class DropIsRead(Base):
    """발견 12: if broken 의 drop 이 뜻을 가진다. 없으면 깨진 사건도 표대로 처리한다."""

    def test_spec_without_drop_rejects_an_implementation_that_drops(self):
        res = self.run_json("test c20_compare_no_drop.goethe --impl order_service.py --walks 10")
        self.assertEqual(res["exit"], 1)
        self.assertEqual(res["mismatch"]["trace"], [["Cancel", "o1"], ["PaymentApproved", "o1"]])

    def test_diff_shows_the_behaviour_of_drop(self):
        res = self.run_json("diff place_order.goethe c20_compare_no_drop.goethe")
        self.assertTrue(res["behaviour"])

    def test_unknown_action_is_an_error(self):
        res = self.run_json("check c20_compare_broken_typo.goethe")
        self.assertEqual(res["exit"], 2)
        self.assertEqual([d["code"] for d in res["errors"]], ["broken-action"])


class WeakeningFails(Base):
    """발견 13: 보증만 약해진 변경도 diff 가 종료 코드 1로 끝난다."""

    def test_removed_invariant_fails(self):
        res = self.run_json("diff place_order.goethe c20_compare_weakened.goethe")
        self.assertEqual(res["exit"], 1)
        self.assertEqual(res["weakened"], ["I3"])
        self.assertEqual(res["self_check"], [])
        self.assertEqual(res["conflicts"], [])

    def test_same_spec_still_passes(self):
        res = self.run_json("diff place_order.goethe place_order.goethe")
        self.assertEqual((res["exit"], res["weakened"]), (0, []))


class Questions(unittest.TestCase):
    """발견 1, 6: 변이 연산자 셋을 더하고, 기각된 변이와 비활성 문장을 보인다."""

    @classmethod
    def setUpClass(cls):
        # questions 의 출력은 적합성 사례(c03-json-demo-5-questions, c20-compare-questions-g6)가 고정한다. 시험을 가볍게
        # 하려고 그 기대 출력을 읽어 뜻을 본다. 적합성 묶음이 같은 출력을 지금의 검사기에서 다시 만든다
        out, _ = read_expected(os.path.join(HERE, "conformance", "c03-json-demo-5-questions"))
        cls.demo = json.loads(out)
        cls.g6_text, _ = read_expected(os.path.join(HERE, "conformance", "c20-compare-questions-g6"))

    def test_new_operators(self):
        ops = {x["operator"] for k in ("excluded", "answered", "open", "indistinguishable") for x in self.demo[k]}
        # C-37 사: 효과의 양을 바꾸는 변이(amount)가 새 꼴의 효과에도 붙는다
        self.assertEqual(ops, {"flip", "emit", "next", "guard", "ignore", "amount"})
        # P-06 의 어휘로 34 에서 35(정의 line_within_limit 의 변이). C-37 사에서 41(효과의 양 넷, 정의 line_reserved 의
        # 비교 하나, 6행의 조건 하나)
        self.assertEqual(self.demo["mutants"], 41)

    def test_inactive_statement_is_reported(self):
        """출고된 예시에서 연산자 둘로는 I1, I3, I4 가 비활성이었다. 연산자를 넓히면 I1 만 남는다.

        C-37 사: 효과의 양을 바꾸는 변이가 I1 을 깨뜨려 I1 도 활성이다. 목록 필드의 제약을 옮긴 I6~I10 은 줄을 바꾸는
        변이가 없어 비활성이다."""
        self.assertEqual([d["statement"] for d in (x["location"] for x in self.demo["inactive"])],
                         ["I6", "I7", "I8", "I9", "I10"])
        self.assertEqual({d["code"] for d in self.demo["inactive"]}, {"statement-inactive"})

    def test_rejected_mutants_name_who_rejected_them(self):
        self.assertTrue(all(x["by"] for x in self.demo["excluded"]))

    def test_guard_groups_follow_shared_cells(self):
        """조건 행들이 칸을 사슬로 나누면(A: E1, E2 / B: E1 / C: E2) 조건 뒤집기는 셋을 함께 뒤집는 변이 하나다."""
        d = folder()
        try:
            with open(os.path.join(d, "place_order.goethe"), encoding="utf-8") as fh:
                s = fh.read()
            row5 = [ln for ln in s.split("\n") if ln.startswith("  | 5 ")][0]
            row6 = [ln for ln in s.split("\n") if ln.startswith("  | 6 ")][0]
            s = s.replace(row5 + "\n" + row6, "\n".join([
                # 새 꼴(C-37 사)의 7칸 행. 6행의 조건은 예약을 푸는 근거(결정 169)로 원본과 같다
                "  | 5  | AwaitingPayment | PaymentApproved, PaymentDeclined | all_lines_fit(order: order) equals yes | Paid | nothing"
                " | OrderConfirmed() |",
                "  | 13 | AwaitingPayment | PaymentApproved | all_lines_fit(order: order) equals no | Paid | nothing"
                " | OrderConfirmed() |",
                "  | 14 | AwaitingPayment | PaymentDeclined | all_lines_fit(order: order) equals no | Cancelled | nothing"
                " | for every line in order.lines: StockReleased(line: line) |",
                "  | 6  | AwaitingPayment | PaymentTimeout, Cancel | all_lines_reserved(order: order) equals yes | Cancelled | nothing"
                " | for every line in order.lines: StockReleased(line: line) |"]))
            with open(os.path.join(d, "chain.goethe"), "w", encoding="utf-8") as fh:
                fh.write(s)
            self.assertEqual(run_goethe(d, "check chain.goethe")[0], 0)
            # questions 를 돌리지 않고 변이의 목록만 본다(시험을 가볍게. 목록은 questions 가 쓰는 것과 같다)
            code = ("import sys, json; sys.path.insert(0, '.'); import goethe; v, f, w = goethe.load('chain.goethe'); "
                    "print(json.dumps([m[0] for m in goethe.mutants(v, f)]))")
            p = subprocess.run([sys.executable, "-c", code], cwd=d, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertEqual(p.returncode, 0, p.stderr.decode("utf-8"))
            targets = json.loads(p.stdout.decode("utf-8"))
        finally:
            shutil.rmtree(d, True)
        guards = [t for t in targets if t.endswith("의 조건")]
        self.assertIn("lifecycle #5, #13, #14 의 조건", guards)
        self.assertEqual(len([g for g in guards if "#5" in g]), 1, guards)

    def test_defect_row_is_asked(self):
        """결제 완료 주문을 늦은 타이머가 취소하고 환불하는 틀린 행(G6)은 이제 질문에 오른다(예전에는 질문이 원본과 같았다)."""
        self.assertIn("대상: lifecycle #13 의 칸 Paid, PaymentTimeout", self.g6_text)
        self.assertFalse(any("#13" in q["target"] for q in self.demo["open"]))


if __name__ == "__main__":
    unittest.main()
