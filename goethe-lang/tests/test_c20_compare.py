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

from tests.conformance import copy_prototype, run_goethe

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
        self.assertEqual(m["params"]["actual"], "emits nothing")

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
        self.assertEqual(lines[0], "불러옴")
        self.assertTrue(lines[1].startswith("구현 chatty.py 을(를)"))
        self.assertIn("취소 o1", lines)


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
        d = folder()
        try:
            cls.demo = run_json(d, "questions place_order.goethe")
            cls.g6 = run_json(d, "questions c20_compare_g6.goethe")
        finally:
            shutil.rmtree(d, True)

    def test_new_operators(self):
        ops = {x["operator"] for k in ("excluded", "answered", "open", "indistinguishable") for x in self.demo[k]}
        self.assertEqual(ops, {"flip", "emit", "next", "guard", "ignore"})
        self.assertEqual(self.demo["mutants"], 34)

    def test_inactive_statement_is_reported(self):
        """출고된 예시에서 연산자 둘로는 I1, I3, I4 가 비활성이었다. 연산자를 넓히면 I1 만 남는다."""
        self.assertEqual([d["statement"] for d in (x["location"] for x in self.demo["inactive"])], ["I1"])
        self.assertEqual({d["code"] for d in self.demo["inactive"]}, {"statement-inactive"})

    def test_rejected_mutants_name_who_rejected_them(self):
        self.assertTrue(all(x["by"] for x in self.demo["excluded"]))

    def test_defect_row_is_asked(self):
        """결제 완료 주문을 늦은 타이머가 취소하고 환불하는 틀린 행(G6)은 이제 질문에 오른다(예전에는 질문이 원본과 같았다)."""
        self.assertTrue(any("#13" in q["target"] for q in self.g6["open"]))
        self.assertFalse(any("#13" in q["target"] for q in self.demo["open"]))


if __name__ == "__main__":
    unittest.main()
