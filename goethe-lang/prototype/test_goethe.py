#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""검사기의 회귀 테스트. 약한 진술이나 빈 증거가 통과로 기록되지 않는지 본다.

  python3 -m unittest test_goethe

예시 파일을 임시 폴더에 복사해서 돌리므로 이 폴더의 장부는 건드리지 않는다.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ["goethe.py", "commerce.goethe", "small.world", "place_order.goethe",
         "place_order_v2.goethe", "order_service.py", "order_service_buggy.py",
         "log_ok.jsonl", "log_late.jsonl"]
PACKAGE = "goethe_lang"   # goethe.py 가 부르는 검사기의 본체


class GoetheCase(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="goethe-test-")
        self.addCleanup(shutil.rmtree, self.dir, True)
        for fn in FILES:
            shutil.copy(os.path.join(HERE, fn), self.dir)
        shutil.copytree(os.path.join(HERE, PACKAGE), os.path.join(self.dir, PACKAGE),
                        ignore=shutil.ignore_patterns("__pycache__"))

    def run_goethe(self, *args):
        p = subprocess.run([sys.executable, "goethe.py", *args], cwd=self.dir,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
        return p.returncode, p.stdout

    def path(self, name):
        return os.path.join(self.dir, name)

    def variant(self, name, old, new):
        """place_order.goethe 에서 한 군데를 바꾼 변경본을 만든다."""
        with open(self.path("place_order.goethe"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(old, text)
        with open(self.path(name), "w", encoding="utf-8") as fh:
            fh.write(text.replace(old, new, 1))

    def ledger(self):
        p = self.path(".goethe-evidence.json")
        if not os.path.exists(p):
            return {}
        with open(p, encoding="utf-8") as fh:
            return json.load(fh).get("PlaceOrder", {}).get("items", {})


class CheckTest(GoetheCase):
    def test_reference_statement_passes(self):
        code, out = self.run_goethe("check", "place_order.goethe")
        self.assertEqual(code, 0, out)
        self.assertIn("checked", self.ledger()["L1"])

    def test_truncated_exploration_is_a_failure(self):
        code, out = self.run_goethe("check", "place_order.goethe", "--max-states", "100")
        self.assertEqual(code, 1, out)
        self.assertIn("상태 상한 100개에 걸려", out)
        self.assertNotIn("공허함", out)          # 끝내지 못한 탐색으로 "도달 불가"를 말하지 않는다
        self.assertEqual(self.ledger(), {})

    def test_truncated_comparison_is_an_error(self):
        for args in (("diff", "place_order.goethe", "place_order_v2.goethe"),
                     ("questions", "place_order.goethe"),
                     ("test", "place_order.goethe", "--impl", "order_service.py")):
            code, out = self.run_goethe(*args, "--max-states", "100")
            self.assertNotEqual(code, 0, out)
            self.assertNotIn("판정: 동치", out)
        self.assertEqual(self.ledger(), {})

    def test_within_condition_is_evaluated(self):
        # 시간 초과로 취소된 주문은 Paid 가 아니므로, 조건을 Paid 만으로 좁힌 기한은 지킬 수 없다.
        self.variant("v.goethe", "order.state is one of Paid, Cancelled", "order.state is one of Paid")
        code, out = self.run_goethe("check", "v.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("[L1]", out)
        self.assertIn("기한의 조건이 성립하지 않는데", out)
        self.assertEqual(self.ledger(), {})


class DiffTest(GoetheCase):
    def test_same_statement_is_equivalent(self):
        shutil.copy(self.path("place_order.goethe"), self.path("copy.goethe"))
        code, out = self.run_goethe("diff", "place_order.goethe", "copy.goethe")
        self.assertEqual(code, 0, out)
        self.assertIn("판정: 동치", out)

    def test_if_broken_change_is_a_behaviour_difference(self):
        self.variant("v.goethe",
                     "at most 1 in total\n      if broken: drop, emit AssumptionAlert",
                     "at most 1 in total\n      if broken: drop")
        _, out = self.run_goethe("diff", "place_order.goethe", "v.goethe")
        self.assertNotIn("판정: 동치", out)
        self.assertIn("가정 A1 위반으로 처리", out)          # 동작의 차이에 시나리오가 나온다
        self.assertIn("A1: if broken 이(가) 바뀌었습니다", out)       # 보증의 변화에도 나온다

    def test_timer_if_broken_change_is_reported(self):
        self.variant("v.goethe", "; if broken: drop, emit AssumptionAlert", "; if broken: drop")
        _, out = self.run_goethe("diff", "place_order.goethe", "v.goethe")
        self.assertNotIn("판정: 동치", out)
        self.assertIn("T1: if broken 이(가) 바뀌었습니다", out)

    def test_relaxed_assumption_is_a_behaviour_difference(self):
        self.variant("v.goethe",
                     "A1  PaymentApproved, PaymentDeclined: only after PaymentRequested, at most 1",
                     "A1  PaymentApproved, PaymentDeclined: only after PaymentRequested, at most 2")
        _, out = self.run_goethe("diff", "place_order.goethe", "v.goethe")
        self.assertNotIn("판정: 동치", out)
        self.assertIn("가정 A1 위반으로 처리", out)
        self.assertIn("A1: 문장이 바뀌었습니다", out)

    def test_removed_given_is_reported(self):
        self.variant("v.goethe", "      given Inventory.I2\n", "")
        _, out = self.run_goethe("diff", "place_order.goethe", "v.goethe")
        self.assertNotIn("판정: 동치", out)
        self.assertIn("I1: given 이(가) 바뀌었습니다: Inventory.I2 → (없음)", out)


class MonitorTest(GoetheCase):
    def test_empty_log_is_not_evidence(self):
        open(self.path("empty.jsonl"), "w").close()
        code, out = self.run_goethe("monitor", "place_order.goethe", "empty.jsonl")
        self.assertEqual(code, 0, out)
        self.assertIn("증거도 없습니다", out)
        self.assertEqual(self.ledger(), {})

    def test_evidence_only_for_exercised_statements(self):
        # 결제 응답이 오지 않는 로그: 기한 L1 은 판정되지만 가정 A1 은 시험되지 않는다.
        # 기록 형식 2판의 줄. 줄마다 내보낸 사건의 항목은 항목의 필드를 이름으로 가진 사전이다(S-4)
        line = {"sku": "A", "quantity": 1}
        recs = [(0, "in", "Submit", {"order": "o2"}),
                (0, "out", "StockReserved", {"order": "o2", "line": line}),
                (0, "out", "PaymentRequested", {"order": "o2"}),
                (30, "in", "PaymentTimeout", {"order": "o2"}),
                (30, "out", "StockReleased", {"order": "o2", "line": line}),
                (60, "in", "Submit", {"order": "o2"})]
        recs = [{"v": 2, "seq": i, "t": t, "dir": d, "event": e, "args": a} for i, (t, d, e, a) in enumerate(recs)]
        with open(self.path("partial.jsonl"), "w", encoding="utf-8") as fh:
            fh.writelines(json.dumps(r) + "\n" for r in recs)
        code, out = self.run_goethe("monitor", "place_order.goethe", "partial.jsonl")
        self.assertEqual(code, 0, out)
        items = self.ledger()
        self.assertIn("monitored", items.get("L1", {}))
        self.assertNotIn("A1", items)

    def test_full_log_records_both(self):
        code, out = self.run_goethe("monitor", "place_order.goethe", "log_ok.jsonl")
        self.assertEqual(code, 0, out)
        items = self.ledger()
        self.assertIn("monitored", items["A1"])
        self.assertIn("monitored", items["L1"])


class AuditTest(GoetheCase):
    def gather(self):
        # test 는 기본 크기로 돌린다. 줄인 것은 감사가 치지 않는다(결정 475)
        for args in (("check", "place_order.goethe"),
                     ("test", "place_order.goethe", "--impl", "order_service.py"),
                     ("monitor", "place_order.goethe", "log_ok.jsonl")):
            code, out = self.run_goethe(*args)
            self.assertEqual(code, 0, out)

    def test_passes_with_all_evidence(self):
        self.gather()
        code, out = self.run_goethe("audit", "place_order.goethe")
        self.assertEqual(code, 0, out)

    def test_changed_implementation_voids_tested(self):
        self.gather()
        with open(self.path("order_service.py"), "a", encoding="utf-8") as fh:
            fh.write("\n# 테스트한 뒤에 바뀜\n")
        code, out = self.run_goethe("audit", "place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("tested 증거를 무효로 처리했습니다", out)
        self.assertIn("요구 증거 미달 3건", out)

    def test_missing_implementation_voids_tested(self):
        self.gather()
        os.remove(self.path("order_service.py"))
        code, out = self.run_goethe("audit", "place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("찾을 수 없습니다", out)


if __name__ == "__main__":
    unittest.main()
