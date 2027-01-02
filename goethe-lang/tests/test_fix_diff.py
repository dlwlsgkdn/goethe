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
import re
import shutil
import subprocess
import sys
import unittest

from tests.test_c06_domains import FIXTURES, Domain

FIX = os.path.join(FIXTURES, "fix_diff")


class FixDiff(Domain):
    def use(self, name, dest=None):
        shutil.copy(os.path.join(FIX, name), os.path.join(self.dir, dest or name))

    def use_recall(self):
        """Recall 을 받는 두 사본(unreceived_example, refund_received)과, Recall 을 선언한 사본 어휘(새 꼴은 받는 사건을
        어휘에 선언한다, 결정 190). 옛 사본은 선언 없이 Refund 를 받았는데 새 꼴에서 Refund 는 엔티티의 이름이다."""
        self.use("unreceived_example.goethe")
        self.use("refund_received.goethe")
        self.use("commerce_recall.goethe", "commerce.goethe")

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
        # 이전 진술의 예시 E3 은 Recall(o1) 뒤에 Draft 로 남는다고 답했고, 새 진술은 그 사건을 받아 Draft 에서 취소한다.
        # 새 진술의 자체 검사는 이전과 같은 예시 E3 을 건너뛰어 통과하고, 충돌 절에서 E3 을 본다. 예전에는 "판정: 동치"를
        # 찍고 종료 코드 1로 끝났다. 옛 꼴의 이전 진술은 Refund 를 받지 않으면서 예시에 썼으나(동작의 비교에 차이가 없음),
        # 새 꼴에서는 받지 않는 사건을 예시에 쓰면 example-trace 의 오류라(결정 211) 이전 진술도 Recall 을 받아 무시한다
        self.use_recall()
        code, out, verdict = self.diff("unreceived_example.goethe", "refund_received.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("충돌  E3  Recall(o1)", out)
        self.assertNotEqual(verdict, "판정: 동치", out)

    def test_skipped_example_is_seen_in_the_conflicts(self):
        # 새 진술을 혼자 check 하면 E3 이 실패한다. diff 의 자체 검사는 E3 을 건너뛰지만 같은 것을 충돌 절에서 본다
        self.use_recall()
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
        # C-80 전에는 '변경'이었다(결정 433)
        self.changed("observes_state.goethe", "  강화  observes: state 에 Stock.on_hand 이(가) 추가되었습니다. test 가 꼭 견줍니다")

    def test_observes_received(self):
        # 새 꼴의 unreceived_example 도 Recall 을 받으므로(위의 VerdictTest), received 를 바꾼 짝은 예시 진술과 refund_received 다
        self.use_recall()
        code, out, verdict = self.diff("place_order.goethe", "refund_received.goethe")
        self.assertIn("  변경  observes: received 이(가) 바뀌었습니다: Cancel, PaymentApproved, PaymentDeclined, "
                      "PaymentTimeout, Submit → Cancel, PaymentApproved, PaymentDeclined, PaymentTimeout, Recall, Submit",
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


class ReviewTest(FixDiff):
    """수리 뒤의 독립 검토가 찾은 것. 처음 수리에서 생긴 회귀와 남은 틈을 지킨다."""

    def read(self, name):
        with open(os.path.join(self.dir, name), encoding="utf-8") as fh:
            return fh.read()

    def variant(self, name, *pairs, base="place_order.goethe"):
        s = self.read(base)
        for a, b in pairs:
            self.assertIn(a, s)
            s = s.replace(a, b, 1)
        self.write(name, s)

    def assert_duplicate_id(self, old, new, sid, line):
        """새 꼴에서는 기능 안에서 같은 문장 번호를 두 번 쓰면 읽을 때의 오류다(duplicate-statement-id. 예전에는 주의).
        번호가 겹친 예시가 다른 문장을 가릴 수 없으므로, diff 는 견주지 않고 그 오류로 멈춘다."""
        code, out = self.run_goethe(f"check {new}")
        self.assertEqual(code, 2, out)
        self.assertIn(f"{new}:{line}: 문장 번호 {sid} 이(가) 여러 문장에 쓰였습니다", out)
        res = self.diff_json(old, new)
        self.assertEqual(res["exit"], 2)
        self.assertIn("duplicate-statement-id", [d["code"] for d in res["errors"]])
        self.assertNotIn("guarantees", res)

    def test_example_id_does_not_hide_an_invariant(self):
        # 예시의 번호가 불변식 I5 와 겹쳐도 I5 의 약화가 가려지지 않는다. 처음 수리에서는 예시가 I5 를 덮어 "동치", 종료 코드 0.
        # 옛 꼴에서는 번호의 겹침이 주의여서 diff 가 '약화', 종료 코드 1을 냈다. 새 꼴에서는 겹침이 오류라 견주지 않는다
        self.variant("c2.goethe", ("  E2  trace", "  I5  trace"))
        self.variant("c3.goethe", ("      (count of RefundRequested(order)) equals (count of PaymentApproved(order))\n"
                                   "      requires checked, tested",
                                   "      (count of RefundRequested(order)) at most (count of PaymentApproved(order))\n"
                                   "      requires checked"), base="c2.goethe")
        self.assert_duplicate_id("c2.goethe", "c3.goethe", "I5", 76)

    def test_example_id_does_not_hide_a_delegated_statement(self):
        # 옛 꼴에서는 '변경'으로 보였다. 새 꼴에서는 예시 D2 와 delegated D2 의 겹침이 오류다
        self.variant("d0.goethe", ("  E2  trace", "  D2  trace"))
        self.variant("d1.goethe", ("D2  storage layout and retries toward PaymentGateway: free, using one idempotency key per order",
                                   "D2  anything at all"), base="d0.goethe")
        self.assert_duplicate_id("d0.goethe", "d1.goethe", "D2", 76)

    def test_two_examples_with_one_id(self):
        # 옛 꼴에서는 같은 번호의 예시 둘 가운데 하나를 지우면 '약화'였다. 새 꼴에서는 같은 번호의 예시 둘이 오류라
        # 이전 진술(e1)이 읽히지 않는다
        self.variant("e1.goethe", ("  E2  trace", "  E1  trace"))
        s = self.read("e1.goethe")
        cut = s.index("  E1  trace: Submit(o1), PaymentTimeout")
        self.write("e3.goethe", s[:cut])
        code, out = self.run_goethe("check e3.goethe")
        self.assertEqual(code, 0, out)
        self.assert_duplicate_id("e3.goethe", "e1.goethe", "E1", 76)

    def test_impossible_to_unreachable_transition(self):
        # impossible 이던 칸(Paid 의 PaymentApproved)을, 다른 도달 가능한 칸과 함께 쓴 transition 행으로 옮긴다.
        # 그 칸은 A1 때문에 도달하지 않아 동작이 같다. 처음 수리에서는 "동치", 종료 코드 0이었다
        self.variant("t.goethe",
                     ("  | 5  | AwaitingPayment | PaymentApproved                                  |",
                      "  | 5  | AwaitingPayment, Paid | PaymentApproved                            |"),
                     ("  | 10 | Paid            | PaymentApproved, PaymentDeclined                 | impossible since A1 |",
                      "  | 10 | Paid            | PaymentDeclined                                  | impossible since A1 |"))
        code, out, verdict = self.diff("place_order.goethe", "t.goethe")
        self.assertIn("  약화  lifecycle #5: Paid 에서 PaymentApproved 이(가) 더는 impossible 이 아닙니다: "
                      "#10 impossible since A1 → transition → Paid", out)
        self.assertEqual(code, 1, out)

    def test_impossible_into_reachable_ignored_row(self):
        # impossible 을 도달 가능한 칸과 함께 쓴 ignored 행으로 옮기면 공허함 없이 check 를 통과한다. 그래도 '약화'다
        self.variant("i.goethe",
                     ("  | 9  | Paid            | Submit, PaymentTimeout                           | ignored |",
                      "  | 9  | Paid            | Submit, PaymentTimeout, PaymentApproved          | ignored |"),
                     ("  | 10 | Paid            | PaymentApproved, PaymentDeclined                 | impossible since A1 |",
                      "  | 10 | Paid            | PaymentDeclined                                  | impossible since A1 |"))
        code, out = self.run_goethe("check i.goethe")
        self.assertEqual(code, 0, out)
        code, out, verdict = self.diff("place_order.goethe", "i.goethe")
        self.assertIn("  약화  lifecycle #9: Paid 에서 PaymentApproved 이(가) 더는 impossible 이 아닙니다: "
                      "#10 impossible since A1 → ignored", out)
        self.assertEqual(code, 1, out)
        code, out, verdict = self.diff("i.goethe", "place_order.goethe")
        self.assertIn("  강화  lifecycle #10: Paid 에서 PaymentApproved 이(가) impossible 이 되었습니다", out)
        self.assertEqual(code, 0, out)

    def test_unapproved_reset_is_a_note(self):
        # 진술을 고치면 approved: 줄을 unapproved 로 되돌린다(guide-ai.md 1절). 그것만으로는 "동치"를 막지 않는다
        self.variant("u.goethe", ("approved: human, 3 questions", "unapproved"))
        code, out, verdict = self.diff("place_order.goethe", "u.goethe")
        self.assertIn("  참고  approved: 줄이 바뀌었습니다: approved: human, 3 questions → unapproved", out)
        self.assertEqual((code, verdict), (0, "판정: 동치"), out)

    def test_vocabulary_change_still_tells_identical_examples(self):
        # 이전 어휘에만 엔티티 Widget 이 있고, 두 진술에 같은 글의 예시 E3 'for every w in widgets: …' 가 있다.
        # 새 어휘로는 widgets 를 읽지 못해 새 진술의 check 가 E3 에서 실패한다. 예전에는 E3 을 건너뛰고 충돌 절은
        # 이전 어휘로 읽은 E3 을 돌려 통과시켜, 어디에도 나오지 않고 종료 코드 0이었다.
        # 1단계의 사(결정 213): 읽지 못하는 이름 widgets 는 이제 읽을 때의 오류라 check 도 diff 도 새 쪽을 읽지 못해 2로 끝난다.
        # 같은 글이 두 어휘에서 다르게 평가되는 길은 대상의 인스턴스의 필드(o1.size)로 남으므로 그것으로 원래의 뜻을 본다
        def pair(ex, vocab_old, world_old):
            for d in ("o", "n"):
                os.makedirs(os.path.join(self.dir, d), exist_ok=True)
            feat = self.read("place_order.goethe").rstrip("\n") + "\n" + ex
            voc, world = self.read("commerce.goethe"), self.read("small.world")
            for d, v, w in (("o", vocab_old(voc), world_old(world)), ("n", voc, world)):
                self.write(os.path.join(d, "place_order.goethe"), feat)
                self.write(os.path.join(d, "commerce.goethe"), v)
                self.write(os.path.join(d, "small.world"), w)

        pair("  E3  trace: Submit(o1)\n      expect: for every w in widgets: w.size at least 0\n",
             lambda v: v.replace("entity Stock", "entity Widget\n  size : Count\n\nentity Stock", 1), lambda w: w)
        code, out = self.run_goethe("check n/place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("E3: expect 의 widgets 을(를) 읽지 못했습니다", out)
        code, out, verdict = self.diff("o/place_order.goethe", "n/place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("E3: expect 의 widgets 을(를) 읽지 못했습니다", out)

        # 1단계의 사(PR #180 남은 질문 29, 결정 223): 대상의 인스턴스의 없는 필드(이전 어휘에만 있는 o1.size)도 이제 읽을 때의
        # 오류라 2로 끝난다. 같은 글이 두 어휘에서 다르게 평가되는 길은 정의의 본문으로 남으므로 그것으로 원래의 뜻을 본다
        state = "  state    : one of Draft, AwaitingPayment, Paid, Cancelled\n"
        pair("  E3  trace: Submit(o1)\n      expect: o1.size equals 0\n",
             lambda v: v.replace(state, state + "  size     : Count\n", 1),
             lambda w: re.sub(r"(?m)^(  order o\d: checkout k\d),", r"\1, size 0,", w))
        code, out = self.run_goethe("check n/place_order.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("E3: expect 의 o1.size 을(를) 읽지 못했습니다", out)

        # 이전 어휘에서만 all_lines_within_limit 가 줄마다 1개까지로 좁다(o1 의 A x 2 가 한도 밖). 새 어휘로는 o1 의 줄이 모두
        # 한도 안이라 새 진술의 check 가 E3 의 충돌로 실패하고, diff 도 그 E3 을 알린다
        head = "define all_lines_within_limit(order) : yes or no\n"
        body = "  is for every line in order.lines: line_within_limit(stock: stock of line.sku, line: line) equals yes\n"

        def narrower(v):
            self.assertIn(head + body, v)
            return v.replace(head + body, head + "  is for every line in order.lines: line.quantity at most 1\n", 1)
        pair("  E3  trace: Submit(o1)\n      expect: all_lines_within_limit(order: o1) equals no\n", narrower, lambda w: w)
        code, out = self.run_goethe("check n/place_order.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("충돌  E3  Submit(o1)  ⇒  all_lines_within_limit(order: o1) equals no", out)
        code, out = self.run_goethe("check o/place_order.goethe")
        self.assertNotIn("충돌  E3", out)
        code, out, verdict = self.diff("o/place_order.goethe", "n/place_order.goethe")
        self.assertEqual(code, 1, out)
        # 이 길에서는 충돌 절도 새 어휘로 E3 을 보므로 거기에 한 번 적는다. C-108(평가 반복 55바퀴의 55-2)까지는 같은 글을 자체 검사에도 적었다.
        # 까닭이 다르면 둘 다 적는다(tests/test_c108_review_loop_55.py 의 test_another_reason_is_still_told)
        own, told = out.split("두 진술의 자체 검사")[1].split("사람이 이전에 답한 예시와의 충돌")
        self.assertNotIn("E3", own)
        self.assertEqual(told.count("충돌  E3  Submit(o1)"), 1)

    def test_invariant_moved_to_delegated_is_weakened(self):
        # 같은 글의 I3 을 always 에서 delegated 로 옮기면 검사기가 더는 확인하지 않는다. 둘째 검토 전에는 "동치", 종료 코드 0
        self.variant("x_old.goethe", ("  I3  for every order in orders: (count of PaymentRequested(order)) at most 1\n"
                                      "      requires checked\n", "  I3  for every order in orders: (count of PaymentRequested(order)) at most 1\n"))
        s = self.read("x_old.goethe")
        line = "  I3  for every order in orders: (count of PaymentRequested(order)) at most 1\n"
        s = s.replace(line, "", 1).replace("  D2  storage layout", line + "  D2  storage layout", 1)
        self.write("x_new.goethe", s)
        code, out, verdict = self.diff("x_old.goethe", "x_new.goethe")
        self.assertIn("  약화  I3: always 에서 delegated 로 옮겼습니다. 검사기가 더는 확인하지 않습니다", out)
        self.assertEqual(code, 1, out)

    def test_delegated_to_outside_is_a_change(self):
        s = self.read("place_order.goethe")
        line = "  D2  storage layout and retries toward PaymentGateway: free, using one idempotency key per order\n"
        self.write("d2o.goethe", s.replace(line, "  none\n", 1).replace("  O1  latency", line + "  O1  latency", 1))
        code, out, verdict = self.diff("place_order.goethe", "d2o.goethe")
        self.assertIn("  변경  D2: delegated 에서 outside 로 옮겼습니다", out)
        self.assertEqual(code, 0, out)

    def test_example_does_not_pair_with_a_deleted_statement(self):
        # delegated D2 를 지우고 예시 D2 를 더함. 둘째 검토 전에는 둘을 한 문장으로 짝지어 '변경', 종료 코드 0
        s = self.read("place_order.goethe")
        s = s.replace("  D2  storage layout and retries toward PaymentGateway: free, using one idempotency key per order\n", "  none\n", 1)
        self.write("d1x.goethe", s.rstrip("\n") + "\n  D2  trace: Submit(o1), Cancel(o1)\n      expect: o1.state equals Cancelled\n")
        code, out, verdict = self.diff("place_order.goethe", "d1x.goethe")
        self.assertIn("  약화  D2 이(가) 삭제되었습니다: storage layout and retries", out)
        self.assertIn("  추가  D2: trace: Submit(o1), Cancel(o1)", out)
        self.assertEqual(code, 1, out)

    def test_skip_is_by_content_not_by_id(self):
        # 이전과 번호가 같고 틀린 예시 E1. 둘째 검토 전에는 번호로 건너뛰어 종료 코드 0. 옛 꼴은 이전과 같은 E1 옆에 틀린 E1 을
        # 더했으나 새 꼴에서는 같은 번호 둘이 오류라(duplicate-statement-id), E1 의 expect 만 틀리게 바꾼다. 이전 예시 E1 은 새
        # 진술에서도 통과하므로 충돌 절에는 나오지 않고, 번호로 건너뛰면 틀린 E1 이 어디에도 나오지 않는다
        s = self.read("place_order.goethe")
        self.write("dup.goethe", s.replace("  E1  trace: Submit(o1)\n      expect: o1.state equals AwaitingPayment\n",
                                           "  E1  trace: Submit(o1)\n      expect: o1.state equals Paid\n", 1))
        code, out = self.run_goethe("check dup.goethe")
        self.assertEqual(code, 1, out)
        code, out, verdict = self.diff("place_order.goethe", "dup.goethe")
        self.assertEqual(code, 1, out)
        self.assertIn("o1.state equals Paid", out.split("두 진술의 자체 검사")[1].split("사람이 이전에")[0])

    def test_unreadable_old_world_after_subject_change_does_not_abort(self):
        # 새 어휘가 생애 주기의 대상을 Basket 으로 옮기고 범위도 바뀜. 이전 범위의 basket c1 은 재고에 없는 Z 를 담는다
        # (이전 어휘로는 Basket 이 대상이 아니어서 check 가 보지 않는다). 셋째 검토 전에는 새 어휘로 읽은 이전 범위를
        # 탐색하다 종료 코드 2로 멈춰 자체 검사와 판정이 없어졌다. 지금은 탐색하지 못했다는 오류로 남고 종료 코드 1
        # P-06 뒤로 예시 어휘에 Cart 가 있어서, 더하는 엔티티의 이름을 Cart 에서 Basket 으로 바꿨다
        # 새 꼴(C-37 사의 이전): 목록 필드의 제약은 쓰지 않고(S-1), 대상을 Basket 으로 옮긴 새 어휘는 받는 사건과 내보내는
        # 사건의 엔티티 인자를 basket 으로 선언하며(결정 190, 113), 주문을 받는 정의는 바구니의 판을 따로 둔다(S-2)
        voc = self.read("commerce.goethe").replace("-- 장바구니, 주문서, 주문이 함께 쓰는 줄.\nentity Line",
                                                   "entity Basket\n  lines : list of Line\n\n"
                                                   "-- 장바구니, 주문서, 주문이 함께 쓰는 줄.\nentity Line", 1)
        state = "  state    : one of Draft, AwaitingPayment, Paid, Cancelled\n"
        self.assertIn(state, voc)
        cut = self.read("place_order.goethe")
        old = cut[:cut.index("examples")] + "examples\n  none\n"
        os.makedirs(os.path.join(self.dir, "c", "new"))
        self.write("c/commerce.goethe", voc)
        self.write("c/small.world", self.read("small.world") + "  basket c1: Z x 1\n")
        self.write("c/old.goethe", old)
        nv = voc.replace(state, "", 1).replace("entity Basket\n", "entity Basket\n" + state, 1)
        for ev in ("StockReserved(order, line)", "StockReleased(order, line)", "Cancel(order)", "AssumptionAlert(order)",
                   "Submit(order)", "PaymentApproved(order)", "PaymentDeclined(order)", "PaymentTimeout(order)",
                   "PaymentRequested(order)", "OrderRejected(order)", "OrderConfirmed(order)", "RefundRequested(order)"):
            self.assertIn("event " + ev, nv)
            nv = nv.replace("event " + ev, "event " + ev.replace("(order", "(basket"), 1)
        nv += ("\ndefine all_lines_fit_basket(basket) : yes or no\n"
               "  is for every line in basket.lines: line_fits(stock: stock of line.sku, line: line) equals yes\n"
               "\ndefine all_lines_reserved_basket(basket) : yes or no\n"
               "  is for every line in basket.lines: line_reserved(stock: stock of line.sku, line: line) equals yes\n")
        self.write("c/new/commerce.goethe", nv)
        self.write("c/new/small.world", self.read("small.world") + "  basket c1: A x 1\n  basket c2: B x 1\n")
        new = (old.replace("all_lines_fit(order: order)", "all_lines_fit_basket(basket: basket)")
               .replace("all_lines_reserved(order: order)", "all_lines_reserved_basket(basket: basket)")
               .replace("Order.state", "Basket.state").replace("orders", "baskets").replace("(order)", "(basket)")
               .replace("order.", "basket.").replace("every order ", "every basket "))
        self.write("c/new/new.goethe", new)
        code, out = self.run_goethe("check c/old.goethe")
        if code != 0:
            self.skipTest("이전 진술이 check 를 통과하지 않음: " + out[-300:])
        res = self.diff_json("c/old.goethe", "c/new/new.goethe")
        self.assertEqual(res["errors"], [], res["errors"])
        self.assertEqual(res["exit"], 1)
        self.assertIn("old-world-unexplored", [p["code"] for p in res["self_check"]])
        self.assertIn("conflicts", res)

    def test_examples_are_listed_after_statements(self):
        s = self.read("place_order.goethe").replace("given Inventory.I2", "given Inventory.I3", 1)
        cut = s.index("  E2  trace")
        self.write("ord.goethe", s[:cut])
        code, out, verdict = self.diff("place_order.goethe", "ord.goethe")
        self.assertLess(out.index("I1: given"), out.index("E2 이(가) 삭제"), out)

    def test_subject_written_or_not_is_the_same(self):
        # 옛 꼴은 lifecycle 머리줄이 대상을 적지 않으면 어휘에서 첫 'one of' 필드를 가진 엔티티를 대상으로 읽었고, 적은 것과
        # 적지 않은 것을 diff 가 같게 보았다. 새 꼴은 머리줄에 대상의 경로를 적어야 한다(row-form 의 path). Order 를 맨 앞에
        # 둔 사본 어휘(옛 꼴이면 Order 가 대상)에서도 대상을 적지 않은 머리줄은 오류이고, diff 는 견주지 않고 그 오류로 멈춘다
        self.use("commerce_order_first.goethe", "commerce.goethe")
        self.variant("s.goethe", ("lifecycle Order.state                     resting:",
                                  "lifecycle                                 resting:"))
        code, out = self.run_goethe("check place_order.goethe")
        self.assertEqual(code, 0, out)
        code, out = self.run_goethe("check s.goethe")
        self.assertEqual(code, 2, out)
        self.assertIn("s.goethe:18: lifecycle: 새 꼴의 lifecycle 머리줄은 대상을 'lifecycle <엔티티>.<필드>' 로 적습니다", out)
        res = self.diff_json("place_order.goethe", "s.goethe")
        self.assertEqual(res["exit"], 2)
        self.assertEqual([d["code"] for d in res["errors"]], ["row-form"])

    def test_ending_changed_json_has_a_line(self):
        self.use("handled_target.goethe")
        res = self.diff_json("place_order.goethe", "handled_target.goethe")
        d = [g for g in res["guarantees"] if g["code"] == "ending-changed"][0]
        self.assertEqual(d["location"]["line"], 27)   # 8행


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
