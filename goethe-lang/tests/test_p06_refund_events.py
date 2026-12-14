# -*- coding: utf-8 -*-
"""P-06: 환불 진술(PR #73)이 남긴 넷을 소유자가 2026-11-26에 정한 대로 넣었는지 본다(결정 68~71).

  cd goethe-lang
  python3 -m unittest tests.test_p06_refund_events

지키는 것은 넷이다.
  1. 환불 진술의 O2 는 전액 환불을 결제사와의 대사가 다룬다고 적는다(결정 68).
  2. 어휘 commerce.goethe 에 금액 필드가 없다(결정 69).
  3. 어휘가 Cancel(order), RefundCancelRequested(refund), Alert 를 선언하고, 환불은 Cancel 이 아니라
     RefundCancelRequested 를 받는다. 구현도 같은 낱말을 쓴다(결정 70).
  4. 어휘가 AssumptionAlert 를 선언하고, 주문 접수와 환불의 if broken 이 Alert 대신 그것을 낸다.
     구현도 깨진 가정에 AssumptionAlert 를 낸다(결정 71).
     C-37 사(grammar 2)에서 경보의 인자는 그 기능의 대상이다. 주문 접수는 AssumptionAlert(order),
     환불은 RefundAssumptionAlert(refund) 를 낸다(이전 지침의 AssumptionAlert 처리). 구현도 같은 낱말을 쓴다.
"""
import os
import re
import subprocess
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PROTOTYPE = os.path.join(os.path.dirname(HERE), "prototype")
if PROTOTYPE not in sys.path:
    sys.path.insert(0, PROTOTYPE)

from goethe_lang import syntax  # noqa: E402


def read(name):
    with open(os.path.join(PROTOTYPE, name), encoding="utf-8") as fh:
        return fh.read()


def feature(name):
    vocab = syntax.parse_vocab(os.path.join(PROTOTYPE, "commerce.goethe"))
    return syntax.parse_feature(os.path.join(PROTOTYPE, name), vocab.enums, names=vocab.names)


def broken_emits(feat):
    """가정과 타이머의 if broken 이 내는 사건의 이름."""
    out = set()
    for a in feat.assumptions:
        if a["broken"]:
            out.update(x.split()[1] for x in a["broken"].split(",") if x.strip().startswith("emit"))
        if a["constraint"]:
            out.update(a["constraint"]["broken_emits"])
    for t in feat.timers:
        out.update(t["broken_emits"])
    return out


class VocabularyTest(unittest.TestCase):
    def setUp(self):
        self.vocab = syntax.parse_vocab(os.path.join(PROTOTYPE, "commerce.goethe"))

    def test_events_declared(self):
        for name, params in [("Cancel", ["order"]), ("RefundCancelRequested", ["refund"]),
                             ("Alert", ["refund"]), ("AssumptionAlert", ["order"]),
                             ("RefundAssumptionAlert", ["refund"])]:
            self.assertIn(name, self.vocab.events)
            self.assertEqual(self.vocab.events[name]["params"], params, name)
            self.assertFalse(self.vocab.events[name]["effect"], name)

    def test_pairing_comment(self):
        # 주문 접수 8행과 환불이 받는 취소의 짝은 어휘의 주석으로 적는다
        text = read("commerce.goethe")
        self.assertIn("handled by RefundOrder", text)
        self.assertIn("8행의 Cancel 과 이 사건이 짝이다", text)

    def test_no_amount(self):
        for ent in ("Order", "Refund", "Line"):
            names = [n for n, _ in self.vocab.entities[ent].fields]
            self.assertFalse([n for n in names if "amount" in n or "total" in n or "price" in n], ent)

    def test_lines_above_unchanged(self):
        # 2026-11-26의 줄은 끝에 더했다. 환불의 사건 다섯까지의 줄은 그대로다
        text = read("commerce.goethe")
        head, sep, _ = text.partition("event RefundCompleted(refund)\n")
        self.assertTrue(sep)
        for name in ("RefundCancelRequested", "AssumptionAlert", "event Cancel", "event Alert"):
            self.assertNotIn(name, head)


class RefundStatementTest(unittest.TestCase):
    def setUp(self):
        self.feat = feature("refund_order.goethe")

    def test_receives_refund_cancel(self):
        self.assertIn("RefundCancelRequested", self.feat.received)
        self.assertNotIn("Cancel", self.feat.received)
        for r in self.feat.rows:
            self.assertNotIn("Cancel", r["on"], r["id"])

    def test_if_broken_emits_assumption_alert(self):
        # 환불의 깨진 가정은 환불 자리의 경보 RefundAssumptionAlert(refund) 를 낸다
        self.assertEqual(broken_emits(self.feat), {"RefundAssumptionAlert"})
        self.assertIn("RefundAssumptionAlert", self.feat.emitted)
        self.assertNotIn("AssumptionAlert", self.feat.emitted)
        self.assertIn("Alert", self.feat.emitted)     # 실패한 환불의 경보(4행)는 그대로 Alert 다

    def test_o2_place(self):
        o2 = [ln for ln in read("refund_order.goethe").splitlines() if ln.strip().startswith("O2")]
        self.assertEqual(len(o2), 1)
        self.assertIn("reconciliation with PaymentGateway", o2[0])
        self.assertNotIn("place not decided", o2[0])

    def test_still_unapproved(self):
        self.assertEqual(self.feat.approval, "unapproved")


class PlaceOrderStatementTest(unittest.TestCase):
    def test_if_broken_emits_assumption_alert(self):
        for name in ("place_order.goethe", "place_order_v2.goethe", "place_order_missing_row.goethe"):
            feat = feature(name)
            self.assertEqual(broken_emits(feat), {"AssumptionAlert"}, name)
            self.assertIn("AssumptionAlert", feat.emitted, name)
            self.assertNotIn("Alert", feat.emitted, name)

    def test_approval_line_left_as_is(self):
        # 소유자가 다시 승인하기 전까지 approved: 줄은 이 작업이 고치지 않는다
        self.assertEqual(read("place_order.goethe").splitlines()[1], "approved: human, 3 questions")


class ImplementationTest(unittest.TestCase):
    def test_refund_service_words(self):
        for name in ("refund_service.py", "refund_service_buggy.py", "refund_service_buggy_answers.py"):
            text = read(name)
            self.assertNotIn("_on_Cancel", text, name)
            self.assertIn('("RefundAssumptionAlert"', text, name)
            self.assertIsNone(re.search(r'\("AssumptionAlert"', text), name)
        self.assertIn("_on_RefundCancelRequested", read("refund_service.py"))

    def test_order_service_words(self):
        for name in ("order_service.py", "order_service_buggy.py"):
            self.assertIsNone(re.search(r'\("Alert"', read(name)), name)
            self.assertIn('("AssumptionAlert"', read(name), name)

    def test_refund_impls_against_statement(self):
        # 구현은 통과하고, 결함 구현 둘은 반례로 잡힌다
        def run(impl):
            env = dict(os.environ, GOETHE_NO_LEDGER="1")
            return subprocess.run([sys.executable, "goethe.py", "test", "refund_order.goethe", "--world", "refund.world",
                                   "--impl", impl, "--walks", "50"], cwd=PROTOTYPE, env=env,
                                  capture_output=True, text=True, timeout=600)
        ok = run("refund_service.py")
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        for impl, scenario in [("refund_service_buggy.py",
                                "RefundCancelRequested(r1) → RefundTimeout(r1) → RefundApproved(r1)"),
                               ("refund_service_buggy_answers.py",
                                "RefundCancelRequested(r1) → RefundApproved(r1) → RefundDeclined(r1)")]:
            bad = run(impl)
            self.assertEqual(bad.returncode, 1, impl + bad.stdout + bad.stderr)
            self.assertIn(scenario, bad.stdout, impl)


if __name__ == "__main__":
    unittest.main()
