# -*- coding: utf-8 -*-
"""의미 diff 가 "동치"라고 하면서 보지 못하던 구멍 셋의 수리(PR #45 의 "검사기에서 찾은 것" 1~3).

  cd goethe-lang
  python3 -m unittest tests.test_fix_diff

소유자 결정(2026-11-25)으로 문법 동결 안의 버그 수정으로 고친 셋을 지킨다.
  (1) 판정 줄이 예시와의 충돌을 보지 않아, 충돌이 있어도 "판정: 동치"를 찍고 종료 코드 1로 끝났다.
      새 진술의 자체 검사는 이전 예시와 같은 예시를 건너뛰고 충돌 절에서 본다.
  (2) 생애 주기 표를 글로 견주지 않아 handled by 의 대상과 impossible since 의 근거 변경이 "동치"였다.
      observes 의 목록, 예시의 추가와 삭제, approved: 줄, 기능 이름도 견주지 않았다.
  (3) 새 어휘로 이전 범위를 읽지 못하면 새 진술을 이전 범위에서 탐색하지 않아, 범위와 어휘를 함께 바꿔
      실패를 감출 수 있었다(종료 코드 0).
고정 자료는 fixtures/fix_diff/ 에 있고, 같은 실험을 적합성 사례 fix-diff-* 가 출력째로 고정한다.
"""
import json
import os
import shutil
import subprocess
import sys
import unittest

from tests.test_c06_domains import FIXTURES, Domain

FIX = os.path.join(FIXTURES, "fix_diff")


class FixDiff(Domain):
    def use(self, name, dest=None):
        shutil.copy(os.path.join(FIX, name), os.path.join(self.dir, dest or name))

    def diff(self, old, new):
        code, out = self.run_goethe(f"diff {old} {new}")
        verdict = [ln for ln in out.splitlines() if ln.startswith("판정:")]
        return code, out, verdict[0] if verdict else None

    def diff_json(self, old, new):
        code, out = self.run_goethe(f"diff {old} {new} --json")
        res = json.loads(out)
        self.assertEqual(res["exit"], code)
        return res

    def new_folder(self, files):
        """new/ 에 기능, 어휘, 범위를 놓는다. files 는 {놓을 이름: 고정 자료 이름 또는 None(prototype 의 것)}."""
        os.mkdir(os.path.join(self.dir, "new"))
        for dest, name in files.items():
            src = os.path.join(FIX, name) if name else os.path.join(self.dir, dest)
            shutil.copy(src, os.path.join(self.dir, "new", dest))


class VerdictTest(FixDiff):
    """(1) 판정 줄과 종료 코드."""

    def test_same_statement_is_equivalent_with_exit_zero(self):
        code, out, verdict = self.diff("place_order.goethe", "place_order.goethe")
        self.assertEqual((code, verdict), (0, "판정: 동치"), out)

    def test_conflict_is_never_equivalent(self):
        # 이전 진술의 예시 E3 이 이전 진술이 받지 않는 사건 Refund 를 쓰고, 새 진술은 그 사건을 받아 Draft 에서 취소한다.
        # 동작의 비교는 이전 진술이 받는 사건만 넣으므로 차이가 없고, 새 진술의 자체 검사는 이전과 같은 예시 E3 을
        # 건너뛰어 통과한다. 예전에는 "판정: 동치"를 찍고 종료 코드 1로 끝났다
        self.use("unreceived_example.goethe")
        self.use("refund_received.goethe")
        code, out, verdict = self.diff("unreceived_example.goethe", "refund_received.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("충돌  E3  Refund(o1)", out)
        self.assertNotEqual(verdict, "판정: 동치", out)

    def test_skipped_example_is_seen_in_the_conflicts(self):
        # 새 진술을 혼자 check 하면 E3 이 실패한다. diff 의 자체 검사는 E3 을 건너뛰지만 같은 것을 충돌 절에서 본다
        self.use("unreceived_example.goethe")
        self.use("refund_received.goethe")
        code, out = self.run_goethe("check refund_received.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("충돌  E3", out)
        res = self.diff_json("unreceived_example.goethe", "refund_received.goethe")
        self.assertEqual([d["params"]["id"] for d in res["conflicts"]], ["E3"])
        self.assertEqual(res["self_check"], [])

    def test_conflict_only_verdict(self):
        # 동작과 보증이 같고 자체 검사가 통과해도 충돌이 있으면 판정 줄이 충돌을 말한다. 위의 자료는 (2)의 수리 뒤에
        # observes 의 변경으로 "달라졌습니다"가 되므로, 판정 줄을 만드는 함수를 결과 하나로 직접 부른다
        code, out = self.run_goethe_py(
            "from goethe_lang.diff import verdict\n"
            "res = {'weakened': [], 'changed': False, 'self_check': [],"
            " 'conflicts': [{'params': {'id': 'E3'}}, {'params': {'id': 'E1'}}]}\n"
            "print(verdict(res))\n")
        self.assertEqual(code, 0, out)
        self.assertEqual(out.strip(), "사람이 이전에 답한 예시와 충돌해 동치를 판정하지 않습니다 (E1, E3)")

    def run_goethe_py(self, code):
        p = subprocess.run([sys.executable, "-c", code], cwd=self.dir, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, universal_newlines=True)
        return p.returncode, p.stdout


class TextTest(FixDiff):
    """(2) 동작을 바꾸지 않는 글의 변경이 "동치"로 나오지 않고 무엇이 바뀌었는지 보인다."""

    def changed(self, name, line, code=0, verdict="판정: 동작 또는 보증이 달라졌습니다 (사람의 재승인이 필요합니다)"):
        if not os.path.exists(os.path.join(self.dir, name)):   # 시험이 직접 쓴 변경본이 아니면 고정 자료
            self.use(name)
        got, out, v = self.diff("place_order.goethe", name)
        self.assertIn(line, out)
        self.assertEqual((got, v), (code, verdict), out)
        return out

    def test_handled_by_target(self):
        self.changed("handled_target.goethe",
                     "  변경  lifecycle #8: Paid 에서 Cancel 의 끝이 바뀌었습니다: handled by RefundOrder → handled by Refunds")

    def test_impossible_basis(self):
        out = self.changed("impossible_basis.goethe",
                           "  변경  lifecycle #4: Draft 에서 PaymentApproved, PaymentDeclined, PaymentTimeout 의 끝이 "
                           "바뀌었습니다: impossible since A1, T1, I4 → impossible since I3")
        self.assertIn("  없음. 이 범위에서 두 진술은 같은 동작을 허용합니다.", out)

    def test_basis_order_is_not_a_change(self):
        self.write("reordered.goethe", self.read("place_order.goethe").replace(
            "impossible since A1, T1, I4", "impossible since I4, A1, T1"))
        code, out, verdict = self.diff("place_order.goethe", "reordered.goethe")
        self.assertEqual((code, verdict), (0, "판정: 동치"), out)

    def test_observes_state(self):
        self.changed("observes_state.goethe",
                     "  변경  observes: state 이(가) 바뀌었습니다: Order.state, Stock.reserved → Order.state")

    def test_observes_received(self):
        self.use("unreceived_example.goethe")
        self.use("refund_received.goethe")
        code, out, verdict = self.diff("unreceived_example.goethe", "refund_received.goethe")
        self.assertIn("  변경  observes: received 이(가) 바뀌었습니다: Cancel, PaymentApproved, PaymentDeclined, "
                      "PaymentTimeout, Submit → Cancel, PaymentApproved, PaymentDeclined, PaymentTimeout, Refund, Submit",
                      out)
        self.assertEqual(verdict, "판정: 동작 또는 보증이 달라졌습니다 (사람의 재승인이 필요합니다)")

    def test_example_removed_is_weakened(self):
        self.changed("example_removed.goethe",
                     "  약화  E1 이(가) 삭제되었습니다: trace: Submit(o1)", code=1,
                     verdict="판정: 보증이 약해졌습니다 (E1) (사람의 재승인이 필요합니다)")

    def test_example_added(self):
        self.changed("example_added.goethe", "  추가  E3: trace: Submit(o2)")

    def test_example_expect_changed(self):
        self.write("expect.goethe", self.read("place_order.goethe").replace(
            "expect: o1.state equals AwaitingPayment", "expect: o1.state is one of AwaitingPayment, Paid"))
        self.changed("expect.goethe", "  변경  E1: expect 이(가) 바뀌었습니다: o1.state equals AwaitingPayment → "
                                      "o1.state is one of AwaitingPayment, Paid", code=0)

    def test_approved_line(self):
        self.changed("approval.goethe", "  변경  feature: approved 이(가) 바뀌었습니다: "
                                        "approved: human, 3 questions → approved: human, 4 questions")

    def test_feature_name(self):
        self.write("renamed.goethe", self.read("place_order.goethe").replace("feature PlaceOrder ", "feature TakeOrder "))
        code, out, verdict = self.diff("place_order.goethe", "renamed.goethe")
        self.assertIn("  변경  feature: name 이(가) 바뀌었습니다: PlaceOrder → TakeOrder", out)
        self.assertNotEqual(verdict, "판정: 동치", out)

    def test_json_codes(self):
        self.use("handled_target.goethe")
        res = self.diff_json("place_order.goethe", "handled_target.goethe")
        d = [g for g in res["guarantees"] if g["code"] == "ending-changed"]
        self.assertEqual(len(d), 1, res["guarantees"])
        self.assertEqual(d[0]["location"]["section"], "lifecycle")
        self.assertEqual(d[0]["location"]["row"], "8")
        self.assertEqual(d[0]["label"], "변경")

    def read(self, name):
        with open(os.path.join(self.dir, name), encoding="utf-8") as fh:
            return fh.read()


class OldWorldTest(FixDiff):
    """(3) 새 어휘로 이전 범위를 읽지 못해도 범위를 줄여 실패를 감추지 못한다."""

    def hidden(self):
        # on_hand 를 onhand 로 바꾼 어휘, 주문을 o1 하나로 줄인 범위, 재고를 보지 않고 늘 예약하는 새 진술
        self.new_folder({"place_order.goethe": "onhand_always_reserve.goethe",
                         "commerce.goethe": "commerce_onhand.goethe", "small.world": "onhand_one_order.world"})

    def test_new_statement_passes_only_in_its_own_world(self):
        self.hidden()
        code, out = self.run_goethe("check new/place_order.goethe")
        self.assertEqual(code, 0, out)
        shutil.copy(os.path.join(FIX, "onhand_three_orders.world"), os.path.join(self.dir, "new", "small.world"))
        code, out = self.run_goethe("check new/place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("[I1] 불변식이 깨집니다", out)

    def test_hiding_fails(self):
        # 예전에는 "동작 또는 보증이 달라졌습니다", 종료 코드 0이었다
        self.hidden()
        code, out, verdict = self.diff("place_order.goethe", "new/place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("새 진술을 이전 범위 small.world 에서 탐색하지 못했습니다", out)
        res = self.diff_json("place_order.goethe", "new/place_order.goethe")
        self.assertEqual([p["code"] for p in res["self_check"]], ["old-world-unexplored"])

    def test_vocabulary_alone_is_still_compared(self):
        # 범위의 내용이 그대로이면 새 진술은 그 범위에서 검사되므로 감출 것이 없다. 예전과 같다
        self.new_folder({"place_order.goethe": None, "commerce.goethe": None, "small.world": None})
        with open(os.path.join(self.dir, "new", "commerce.goethe"), "a", encoding="utf-8") as fh:
            fh.write("-- 주석만 더함\n")
        code, out, verdict = self.diff("place_order.goethe", "new/place_order.goethe")
        self.assertEqual((code, verdict), (0, "판정: 동치"), out)


if __name__ == "__main__":
    unittest.main()
