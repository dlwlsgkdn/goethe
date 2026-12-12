# -*- coding: utf-8 -*-
"""P-06: 예시 어휘 commerce.goethe 를 장바구니, 주문서, 주문까지 넓혔다(소유자 결정, 2026-11-24·25).

  cd goethe-lang
  python3 -m unittest tests.test_p06_vocabulary

지키는 것은 둘이다.
  1. 넓힌 어휘와 범위가 읽힌다. 엔티티 다섯(Stock, Line, Cart, Checkout, Order)과 정의 여덟이 있고
     (그 뒤에 더한 환불의 Refund 까지 여섯이다. P-06, 결정 64),
     범위의 장바구니, 주문서, 주문이 서로를 가리킨다.
     C-37 사(grammar 2)에서 정의의 인자는 엔티티의 이름(order)이 되었고, 아무도 부르지 않던 orders_of 는 지웠고,
     결제를 기다리는 주문의 취소가 기대는 line_reserved, all_lines_reserved 를 더했다(결정 169).
  2. 기존 기능 place_order.goethe 가 이전과 같은 결과로 통과한다.
     check, test 의 출력은 C-01 의 시연 사례(c01-demo-*)의 기대 출력과 글자까지 같다.
     C-37 사에서 기능을 새 꼴로 옮기며 목록 필드의 제약을 불변식 I6~I10 으로 옮겼다(그래서 불변식이 열이다).
"""
import os
import shutil
import sys
import tempfile
import unittest

from tests.conformance import copy_prototype, read_expected, run_goethe

HERE = os.path.dirname(os.path.abspath(__file__))
PROTOTYPE = os.path.join(os.path.dirname(HERE), "prototype")
CONFORMANCE = os.path.join(HERE, "conformance")
if PROTOTYPE not in sys.path:
    sys.path.insert(0, PROTOTYPE)

from goethe_lang import syntax  # noqa: E402


class WidenedVocabularyTest(unittest.TestCase):
    def setUp(self):
        self.vocab = syntax.parse_vocab(os.path.join(PROTOTYPE, "commerce.goethe"))

    def fields(self, entity):
        return [name for name, _ in self.vocab.entities[entity].fields]

    def test_entities(self):
        # Refund 는 환불의 줄이다(P-06, 소유자가 2026-11-25에 확정, 결정 64). tests/test_p06_confirmed.py 가 지킨다
        self.assertEqual(sorted(self.vocab.entities), ["Cart", "Checkout", "Line", "Order", "Refund", "Stock"])
        self.assertEqual(self.fields("Stock"), ["sku", "on_hand", "reserved", "max_per_line"])
        self.assertEqual(self.fields("Line"), ["sku", "quantity"])
        self.assertEqual(self.fields("Cart"), ["lines", "state"])
        self.assertEqual(self.fields("Checkout"), ["cart", "lines", "state"])
        self.assertEqual(self.fields("Order"), ["checkout", "lines", "state"])

    def test_no_total_yet(self):
        # 소유자 결정(2026-11-25): 금액(total)은 그것을 쓰는 문장이 생길 때 넣는다. type Money 는 그대로 둔다
        # C-37 사: 새 꼴의 수 타입은 integer 와 위·아래 한계를 쓴다(위 한계 1000000 은 이전 도구의 초안을 소유자가 2026-12-12에 확정한 값, 결정 216)
        for ent in self.vocab.entities.values():
            self.assertNotIn("total", [name for name, _ in ent.fields], ent.name)
        with open(os.path.join(PROTOTYPE, "commerce.goethe"), encoding="utf-8") as fh:
            self.assertIn("type Money is integer KRW, between 0 and 1000000 inclusive, step 1\n", fh.read())

    def test_states(self):
        for state in ["Active", "Frozen", "Ordered", "Open", "Expired",
                      "Draft", "AwaitingPayment", "Paid", "Cancelled"]:
            self.assertIn(state, self.vocab.enums)

    def test_definitions(self):
        with open(os.path.join(PROTOTYPE, "commerce.goethe"), encoding="utf-8") as fh:
            text = fh.read()
        for head in ["define available(stock) : Count",
                     "define line_fits(stock, line) : yes or no",
                     "define line_within_limit(stock, line) : yes or no",
                     "define all_lines_fit(order) : yes or no",
                     "define all_lines_within_limit(order) : yes or no",
                     "define submittable(order) : yes or no",
                     "define line_reserved(stock, line) : yes or no",
                     "define all_lines_reserved(order) : yes or no"]:
            self.assertIn(head + "\n", text)
        self.assertEqual(text.count("\ndefine "), 8)
        self.assertNotIn("orders_of", text)       # 아무도 부르지 않아 지웠다(C-37 사)
        self.assertNotIn("holder", text)
        self.assertIn(" since PlaceOrder.I1          -- 뺄셈 결과가 음수가 아니라는 근거\n", text)


class WidenedWorldTest(unittest.TestCase):
    def setUp(self):
        self.vocab, self.feat, self.world = syntax.load(os.path.join(PROTOTYPE, "place_order.goethe"))

    def records(self, entity):
        return self.world.ents.get(entity, {})

    def test_counts(self):
        self.assertEqual(sorted(self.records("Stock")), ["A", "B"])
        self.assertEqual(sorted(self.records("Cart")), ["c1", "c2"])
        self.assertEqual(sorted(self.records("Checkout")), ["k1", "k2", "k3"])
        self.assertEqual(sorted(self.records("Order")), ["o1", "o2", "o3"])

    def test_references(self):
        carts = {k: r["fields"]["cart"] for k, r in self.records("Checkout").items()}
        self.assertEqual(carts, {"k1": "c1", "k2": "c1", "k3": "c2"})   # c1 에 주문서가 둘
        checkouts = {o: r["fields"]["checkout"] for o, r in self.records("Order").items()}
        self.assertEqual(checkouts, {"o1": "k1", "o2": "k2", "o3": "k3"})

    def test_limits(self):
        limits = {s: r["fields"]["max_per_line"] for s, r in self.records("Stock").items()}
        self.assertEqual(limits, {"A": 2, "B": 1})
        self.assertEqual(self.world.stocks, {"A": 3, "B": 1})

    def test_order_lines_unchanged(self):
        # 주문의 줄은 넓히기 전의 small.world 와 같다
        self.assertEqual(self.world.orders, {"o1": [("A", 2), ("B", 1)], "o2": [("A", 1)], "o3": [("A", 2)]})


class ExistingFeatureTest(unittest.TestCase):
    """기존 기능은 넓힌 어휘로도 이전과 같은 결과다. 기대 출력은 C-01 의 시연 사례의 것이다."""

    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-p06-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        copy_prototype(self.dir)

    def same_as(self, case, line):
        code, out, err = run_goethe(self.dir, line)
        self.assertNotIn("Traceback", err, err)
        want_out, want_code = read_expected(os.path.join(CONFORMANCE, case))
        self.assertEqual(out, want_out)
        self.assertEqual(code, want_code)
        return out

    def test_check(self):
        out = self.same_as("c01-demo-1-check", "check place_order.goethe")
        self.assertIn("도달 가능한 상태 1232개, 전이 11022개를 모두 확인했습니다", out)
        self.assertIn("불변식 10개", out)          # I6~I10 은 목록 필드의 제약을 옮긴 것이다(C-37 사, S-1)
        self.assertIn("통과  E1", out)
        self.assertIn("통과  E2", out)

    def test_missing_row(self):
        self.same_as("c01-demo-2-check-missing-row", "check place_order_missing_row.goethe")

    def test_implementation(self):
        self.same_as("c01-demo-3-test", "test place_order.goethe --impl order_service.py")

    def test_buggy_implementation(self):
        self.same_as("c01-demo-4-test-buggy", "test place_order.goethe --impl order_service_buggy.py")

    def test_diff(self):
        self.same_as("c01-demo-6-diff", "diff place_order.goethe place_order_v2.goethe")


if __name__ == "__main__":
    unittest.main()
