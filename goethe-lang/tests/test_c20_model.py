# -*- coding: utf-8 -*-
"""C-20 모델 단위: 평가 보고서 v0.1.0 의 발견 5, 8, 13(카운터 포화)에서 고친 구멍을 고정한다.

  cd goethe-lang
  python3 -m unittest tests.test_c20_model

고친 구멍마다 "반드시 실패해야 하는 입력"을 prototype/place_order.goethe 에서 한 군데만 바꿔 만든다.
같은 입력은 0.1.13 까지의 검사기에서 모두 통과했다. 적합성 사례 c20-* 가 같은 입력의 출력을 고정한다.
"""
import json
import os
import shutil
import tempfile
import unittest

from tests.conformance import copy_prototype, run_goethe

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures")


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-c20-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        copy_prototype(self.dir)

    def variant(self, name, *edits):
        with open(os.path.join(self.dir, "place_order.goethe"), encoding="utf-8") as fh:
            text = fh.read()
        for old, new in edits:
            self.assertIn(old, text)
            text = text.replace(old, new, 1)
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as fh:
            fh.write(text)
        return name

    def check(self, feature):
        code, out, err = run_goethe(self.dir, f"check {feature} --json")
        self.assertNotIn("Traceback", err, err)
        res = json.loads(out)
        self.assertEqual(res["exit"], code)
        return code, [d["code"] for d in res["diagnostics"]]


class MustFail(Base):
    """고친 구멍: 예전에는 통과하던 입력이 이제 실패해야 한다."""

    CASES = {
        # 발견 5: 대상 없는 기능 사이의 참조 가운데 이 기능 안에서 판정할 수 있는 것
        "handled-no-target": [("| handled by RefundOrder |", "| handled by |")],
        # (C-37 사에서 주문 접수의 불변식이 I10 까지 늘어 없는 문장을 I19 로 가리킨다)
        "given-unknown-statement": [("given Inventory.I2", "given PlaceOrder.I19")],
        "given-form": [("given Inventory.I2", "given Inventory")],
        # 발견 5의 남은 부분 가운데 찾는 범위와 무관한 것: 자기 자신에게 넘김, 꼴이 틀린 이름, 자기 문장에 기댐
        "handled-self": [("| handled by RefundOrder |", "| handled by PlaceOrder |")],
        "handled-form": [("| handled by RefundOrder |", "| handled by refund order |")],
        "given-circular": [("given Inventory.I2", "given PlaceOrder.I1")],
        # 발견 8: 기한이 가리키는 없는 사건과 상태, 시험되지 않은 기한
        "within-unknown-event": [("seconds of PaymentRequested(order)", "seconds of PaymentRequsted(order)")],
        "within-vacuous": [("seconds of PaymentRequested(order)", "seconds of AssumptionAlert(order)")],
    }

    def test_each_hole_fails_with_its_code(self):
        for code_name, edits in self.CASES.items():
            with self.subTest(code=code_name):
                code, codes = self.check(self.variant(f"{code_name}.goethe", *edits))
                self.assertEqual(code, 1)
                self.assertIn(code_name, codes)

    def test_unknown_state_of_a_deadline_fails_when_read(self):
        # 발견 8의 없는 상태: C-37 사(grammar 2)부터는 기한의 조건이 대상의 상태가 아닌 값을 가리키면 읽을 때
        # 식의 종류(expr-kind, 종료 코드 2)로 실패한다. 닫힘 검사의 within-unknown-state 까지 가지 않는다
        code, codes = self.check(self.variant("within-unknown-state.goethe",
                                              ("is one of Paid, Cancelled\n", "is one of Paid, Cancelled, Refunded\n")))
        self.assertEqual(code, 2)
        self.assertEqual(codes, ["expr-kind"])

    def test_a_list_of_givens_is_read_one_by_one(self):
        code, codes = self.check(self.variant("g.goethe", ("given Inventory.I2", "given Inventory.I2, PlaceOrder.I99")))
        self.assertEqual(code, 1)
        self.assertEqual(codes.count("given-unknown-statement"), 1)
        self.assertNotIn("given-form", codes)

    def test_a_circular_given_in_a_list_is_reported_alone(self):
        code, codes = self.check(self.variant("g.goethe", ("given Inventory.I2", "given Inventory.I2, PlaceOrder.I1")))
        self.assertEqual(code, 1)
        self.assertEqual(codes.count("given-circular"), 1)
        self.assertNotIn("given-unknown-statement", codes)

    def test_a_misformed_handler_is_not_also_reported_as_self(self):
        _, codes = self.check(self.variant("h.goethe", ("| handled by RefundOrder |", "| handled by PlaceOrder now |")))
        self.assertIn("handled-form", codes)
        self.assertNotIn("handled-self", codes)

    def test_a_bad_handler_is_not_also_reported_as_handed_off(self):
        for old, new in (("| handled by RefundOrder |", "| handled by PlaceOrder |"),
                         ("| handled by RefundOrder |", "| handled by refund order |")):
            with self.subTest(new=new):
                name = self.variant("h.goethe", (old, new))
                _, out, _ = run_goethe(self.dir, f"check {name} --json")
                res = json.loads(out)
                self.assertEqual(res["exploration"]["frontier"], [])
                self.assertNotIn("handed-off", [d["code"] for d in res["diagnostics"]])

    def test_unknown_trigger_is_not_also_reported_as_vacuous(self):
        _, codes = self.check(self.variant("w.goethe", ("seconds of PaymentRequested(order)", "seconds of Nope(order)")))
        self.assertIn("within-unknown-event", codes)
        self.assertNotIn("within-vacuous", codes)


class StillPasses(Base):
    """같은 검사가 바르게 쓴 진술은 그대로 통과시킨다."""

    def test_the_example_passes(self):
        code, codes = self.check("place_order.goethe")
        self.assertEqual(code, 0)
        self.assertNotIn("saturated", codes)

    def test_given_to_an_existing_statement_of_this_feature(self):
        code, _ = self.check(self.variant("g.goethe", ("given Inventory.I2", "given PlaceOrder.I2")))
        self.assertEqual(code, 0)

    def test_given_to_another_statement_of_the_same_feature(self):
        code, codes = self.check(self.variant("g.goethe", ("given Inventory.I2", "given PlaceOrder.I3")))
        self.assertEqual(code, 0)
        self.assertNotIn("given-circular", codes)

    def test_references_to_other_features_are_not_looked_up_yet(self):
        """다른 기능을 가리키는 참조의 대상은 보지 않는다(파일 사이의 참조 해석은 보류, 소유자 결정 2026-11-24)."""
        code, codes = self.check(self.variant("o.goethe", ("| handled by RefundOrder |", "| handled by NoSuchFeature |"),
                                              ("given Inventory.I2", "given Nonexistent.I99")))
        self.assertEqual(code, 0)
        self.assertFalse({"handled-self", "handled-form", "given-circular"} & set(codes))

    def test_states_of_the_lifecycle_in_any_order(self):
        code, _ = self.check(self.variant("w.goethe", ("is one of Paid, Cancelled\n", "is one of Cancelled, Paid\n")))
        self.assertEqual(code, 0)


class Saturation(Base):
    """발견 13: 탐색 중에 횟수가 실제로 상한(3)을 넘은 경우만 주의로 보고하고, 통과와 실패는 바꾸지 않는다."""

    def test_reported_when_the_count_really_saturates(self):
        for fn in sorted(os.listdir(os.path.join(FIXTURES, "booking"))):
            shutil.copy(os.path.join(FIXTURES, "booking", fn), self.dir)
        code, codes = self.check("reserve_room.goethe")
        self.assertEqual(code, 0)
        self.assertEqual(codes.count("saturated"), 1)

    def test_not_reported_for_a_comparison_over_the_cap_alone(self):
        # C-03 의 정적 주의(count-over-cap)는 식을 보고 내고, 이 주의는 탐색이 실제로 포화된 때만 낸다
        code, codes = self.check(self.variant("c.goethe", ("(count of PaymentRequested(order)) at most 1",
                                                           "(count of PaymentRequested(order)) at most 5")))
        self.assertEqual(code, 0)
        self.assertIn("count-over-cap", codes)
        self.assertNotIn("saturated", codes)

    def test_human_output_shows_the_scenario(self):
        for fn in sorted(os.listdir(os.path.join(FIXTURES, "booking"))):
            shutil.copy(os.path.join(FIXTURES, "booking", fn), self.dir)
        code, out, _ = run_goethe(self.dir, "check reserve_room.goethe")
        self.assertEqual(code, 0)
        self.assertIn("  주의  사건 RequestDeclined 의 횟수가 상한 3 에 이른 뒤에도 일어나", out)
        self.assertIn("        시나리오: Request(r3) → Request(r3) → Request(r3) → Request(r3)", out)
        self.assertIn("결과: 통과.", out)


if __name__ == "__main__":
    unittest.main()
