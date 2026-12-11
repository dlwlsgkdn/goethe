# -*- coding: utf-8 -*-
"""P-06: 소유자가 2026-11-25에 확정한 환불과 도서 대출의 어휘와 범위(결정 64, 65).

  cd goethe-lang
  python3 -m unittest tests.test_p06_confirmed

확정본은 예시 자리 prototype/ 에 있다. 기능 파일은 아직 없으므로(C-07의 몫) 생애 주기의 대상만 정한
빈 기능으로 어휘와 범위를 읽는다. 지키는 것은 셋이다.
  1. 환불의 줄은 commerce.goethe 의 끝에 있고, 엔티티 Refund 와 상태 넷, 사건 다섯이다. 범위 refund.world 가 읽힌다.
  2. 새 어휘 library.goethe 와 범위 library.world 가 읽힌다. 엔티티 셋, Loan 의 상태 일곱, 정의 둘이다(C-37 사의 이전에서
     모음을 읽던 정의 여섯을 기능의 행에 펼쳐 지우고(S-3), 반납의 근거 has_loan 을 더했다(결정 169)).
  3. 요청문 두 개가 그 자리에 있고, 소유자가 정한 문장이 들어 있다.
"""
import os
import sys
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PROTOTYPE = os.path.join(os.path.dirname(HERE), "prototype")
if PROTOTYPE not in sys.path:
    sys.path.insert(0, PROTOTYPE)

from goethe_lang import syntax  # noqa: E402


def read(name):
    with open(os.path.join(PROTOTYPE, name), encoding="utf-8") as fh:
        return fh.read()


def load(vocab_name, world_name, subject):
    """기능 파일 없이, 생애 주기의 대상만 정해 어휘와 범위를 읽는다."""
    vocab = syntax.parse_vocab(os.path.join(PROTOTYPE, vocab_name))
    feat = types.SimpleNamespace(subject=subject, path=os.path.join(PROTOTYPE, "none.goethe"), section_lines={})
    syntax.bind_subject(vocab, feat)
    return vocab, syntax.parse_world(os.path.join(PROTOTYPE, world_name), vocab)


class RefundTest(unittest.TestCase):
    def setUp(self):
        self.vocab, self.world = load("commerce.goethe", "refund.world", ("Refund", "state"))

    def test_refund_entity(self):
        self.assertEqual([name for name, _ in self.vocab.entities["Refund"].fields], ["order", "state"])
        self.assertEqual(self.vocab.states, ["NotRequested", "AwaitingRefund", "Refunded", "RefundFailed"])

    def test_refund_events(self):
        for ev in ["RefundSubmitted", "RefundApproved", "RefundDeclined", "RefundTimeout", "RefundCompleted"]:
            self.assertIn(ev, self.vocab.events)
            self.assertFalse(self.vocab.events[ev]["effect"], ev)

    def test_lines_at_the_end(self):
        # 환불의 줄은 끝에 더했다. 그 앞의 줄(StockReleased 의 효과까지)은 그대로다
        text = read("commerce.goethe")
        head, sep, tail = text.partition("  effect: stock of line.sku reserved decreases by line.quantity\n")
        self.assertTrue(sep)
        self.assertNotIn("Refund", head)
        self.assertIn("entity Refund\n", tail)
        self.assertNotIn("Refund", self.vocab.entities["Order"].spec("state")[1])

    def test_world(self):
        self.assertEqual(self.world.name, "refund_small")
        refunds = {r: rec["fields"]["order"] for r, rec in self.world.ents["Refund"].items()}
        self.assertEqual(refunds, {"r1": "o1", "r2": "o2"})
        states = {o: rec["fields"]["state"] for o, rec in self.world.ents["Order"].items()}
        self.assertEqual(states, {"o1": "Paid", "o2": "Paid"})


class LibraryTest(unittest.TestCase):
    def setUp(self):
        self.vocab, self.world = load("library.goethe", "library.world", ("Loan", "state"))

    def test_vocabulary(self):
        self.assertEqual(self.vocab.name, "Library")
        self.assertEqual(sorted(self.vocab.entities), ["Copy", "Loan", "Member"])
        self.assertEqual(self.vocab.states, ["Idle", "Waiting", "Held", "OnLoan", "Overdue", "Returned", "Expired"])
        text = read("library.goethe")
        for name in ["has_room", "has_loan"]:
            self.assertIn("define %s(" % name, text)
        for name in ["copy_free", "no_hold_queue", "in_good_standing", "member_ok", "can_borrow", "can_reserve"]:
            self.assertNotIn("define %s(" % name, text)     # 모음을 읽던 정의는 lend_book.goethe 의 행에 펼쳤다(S-3)
        self.assertEqual(text.count("\ndefine "), 2)

    def test_world(self):
        self.assertEqual(self.world.name, "library_small")
        kinds = {m: rec["fields"]["kind"] for m, rec in self.world.ents["Member"].items()}
        self.assertEqual(kinds, {"m1": "Student", "m2": "Staff"})
        pairs = sorted((rec["fields"]["member"], rec["fields"]["copy"]) for rec in self.world.ents["Loan"].values())
        self.assertEqual(pairs, [("m1", "b1"), ("m1", "b2"), ("m2", "b1"), ("m2", "b2")])   # 짝마다 대출 자리 하나


class RequestTest(unittest.TestCase):
    def test_refund_request(self):
        text = read("refund_order.request.md")
        self.assertIn("소유자가 2026-11-25에 확정", text)
        self.assertNotIn("확정 전 초안", text)
        for n in range(1, 13):
            self.assertIn("| RQ%d |" % n, text)
        self.assertIn("이 기능의 범위는 결제된 주문의 취소뿐이다.", text)
        self.assertIn("결제사의 답을 기다리는 동안 같은 주문의 취소가 다시 오면 무시하고 멱등성을 유지한다.", text)
        self.assertIn("실패로 끝난 환불은 고객이 다시 요청할 수 없다.", text)

    def test_library_request(self):
        text = read("lend_book.request.md")
        self.assertIn("소유자가 2026-11-25에 확정", text)
        self.assertNotIn("확정 전 초안", text)
        for n in range(1, 11):
            self.assertIn("| LQ%d |" % n, text)
        self.assertIn("대출을 거절하고 보관을 잇는다. 보관 기한 3일은 늘어나지 않는다.", text)
        self.assertIn("작은 범위에서는 회원과 책의 짝마다 한 번의 대출만 다룬다.", text)


if __name__ == "__main__":
    unittest.main()
