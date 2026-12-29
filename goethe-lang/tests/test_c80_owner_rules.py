# -*- coding: utf-8 -*-
"""C-80 의 시험. 소유자가 2026-12-29 에 정한 규칙 셋이다(결정 432~434).

  cd goethe-lang
  python3 -m unittest tests.test_c80_owner_rules

표의 행의 규칙은 lifecycle, reactions, 결정표에서 같다(432). state 줄에서 필드를 빼면 diff 가 약화라고 한다(433). monitor 는 깨진 타이머를
타이머라고 적는다(434). 출력째로 지키는 것은 적합성 사례 c80-* 이다. 표의 대상이 바뀐 진술의 state 줄이 전처럼 변경인 것은
c66-diff-other-subject 와 c66-diff-other-table 이 지킨다.
"""
import os
import unittest

from tests.test_c42_review_fixes import read
from tests.test_c61_review_fixes import messages
from tests.test_c63_review_fixes import shell
from tests.test_c77_owner_rules import told
from tests.test_c79_review_loop_22 import C79, Case

ORDINAL = "은(는) 1 이상의 정수가 아닙니다"
BAR = "은(는) 세로 막대 하나로 열고 하나로 닫아야 합니다"


class RowTest(Case):
    """규칙 1(결정 432): 표의 줄은 막대 하나로 열고 하나로 닫고, 번호는 겹치지 않는 1 이상의 정수다."""

    FOLDER = "lamps"
    HEAD = "| # | on    | when                | does                 | emits   |"
    ROW = "|   | Press | lamp.lit equals yes | lamp.lit becomes no  | nothing |"
    FINE = ROW.replace("|   |", "| 2 |")
    BARS = (lambda x: x[:-1].rstrip(), lambda x: "|" + x, lambda x: x + "|", lambda x: "||" + x + "||")

    def ticks(self, *edits):
        """lifecycle 표가 있는 견본(c79/ticks/auto.goethe)을 고쳐 돌린 결과."""
        text = read(os.path.join(C79, "ticks", "auto.goethe"))
        for old, new in edits:
            self.assertIn(old, text)
            text = text.replace(old, new)
        self.c.write("ticks.goethe", read(os.path.join(C79, "ticks", "ticks.goethe")))
        self.c.write("ticks.world", "world small\n  lamp l1: -\n")
        self.c.write("auto.goethe", text)
        return self.c.run("check", "auto.goethe", "--world", "ticks.world")

    def test_bars_in_reactions(self):
        self.assertEqual(self.run_on("toggle.goethe", (self.ROW, self.FINE))["exit"], 0)
        for line in (self.HEAD, self.FINE):
            for change in self.BARS:
                with self.subTest(line=change(line)):
                    edits = [(self.ROW, self.FINE), (line, change(line))]
                    text = self.one(self.run_on("toggle.goethe", *edits), 2, BAR)
                    self.assertIn(f"'{change(line)}'", text)       # 적은 줄을 그대로 보인다

    def test_bars_in_lifecycle(self):
        """7칸 행, 4칸 행, 머리 행이 모두 같다. 머리 행의 막대만 틀렸으면 머리 행이 없다는 오류가 따라 나오지 않는다."""
        self.assertEqual(self.ticks()["exit"], 0)
        for line in ("| # | in  | on    | when | next | does    | emits   |", "| 1 | Off | Press | any  | On   | nothing | nothing |",
                     "| 2 | On  | Press | ignored |", "| 4 | Off | Tick  | impossible since T1 |"):
            for change in self.BARS:
                with self.subTest(line=change(line)):
                    self.one(self.ticks((line, change(line))), 2, BAR)

    def test_a_comment_after_the_last_bar(self):
        """줄 끝의 주석은 줄에 들지 않는다."""
        self.assertEqual(self.ticks(("| 2 | On  | Press | ignored |", "| 2 | On  | Press | ignored |   -- 켜져 있다 | 둘"))["exit"], 0)

    def test_numbers(self):
        for bad in ("?", "0", "01", "1a", "-1", "+1", "1.0", "첫째", "１", "²", "1 2"):
            with self.subTest(bad=bad):
                self.one(self.ticks(("| 2 | On", f"| {bad} | On")), 2, f"{bad!r} {ORDINAL}")
                self.one(self.run_on("toggle.goethe", (self.ROW, self.ROW.replace("|   |", f"| {bad} |"))), 2, f"{bad!r} {ORDINAL}")

    def test_numbers_need_no_order(self):
        """차례와 빈 번호는 보지 않는다. 겹친 번호는 전부터 오류다(결정 225)."""
        self.assertEqual(self.ticks(("| 1 | Off", "| 30 | Off"), ("| 2 | On", "| 7 | On"))["exit"], 0)
        self.assertEqual(told(self.ticks(("| 2 | On", "| 1 | On")))[1][0][0], "duplicate-row-id")

    def test_a_number_too_long(self):
        """결정표의 번호처럼 읽을 수 있는 자릿수까지다."""
        self.assertEqual(told(self.ticks(("| 2 | On", f"| {'1' * 5000} | On")))[1][0][0], "number-digits")

    def test_the_same_words_as_a_decision_table(self):
        """결정표의 번호의 글과 같다."""
        self.c.write("d.goethe", "decision Pick(lit: yes or no) : yes or no  uses Lamps  grammar: 2\nunapproved\n\ntable\n"
                                 "  | # | lit | result |\n  | 1 | yes | no |\n  | 0 | no | yes |\n\nalways\n  none\n")
        self.assertIn(f"행의 번호 '0' {ORDINAL}", " ".join(messages(self.c.run("check", "d.goethe", "--world", self.WORLD))))

    def test_the_old_form_is_as_before(self):
        """grammar: 2 가 없는 옛 꼴에는 대지 않는다."""
        old = ("feature Old   uses Lamps\nunapproved\n\nlifecycle Lamp.lit\n"
               "  | # | in | on | when | next | emits |\n  | 1a | A | Press | always | A | nothing\n")
        self.c.write("old.goethe", old)
        text = " ".join(messages(self.c.run("check", "old.goethe", "--world", self.WORLD)))
        self.assertNotIn(ORDINAL, text)
        self.assertNotIn(BAR, text)


class StateFieldTest(Case):
    """규칙 2(결정 433): observes 의 state 줄에서 필드를 빼면 약화, 더하면 강화다."""

    FOLDER = "refunds"

    def diff(self, before, after):
        """state 줄의 글이 before 인 진술과 after 인 진술의 diff: (종료 코드, 보증의 변화 [(라벨, 코드, 글)], 결과)."""
        text = read(os.path.join(C79, "refunds", "send_refund.goethe"))
        for name, line in (("old.goethe", before), ("new.goethe", after)):
            self.c.write(name, text.replace("Refund.state, Order.state", line))
        res = self.c.run("diff", "old.goethe", self.c.path("new.goethe"), "--world", self.WORLD)
        return res["exit"], [(d["label"], d["code"], d["message"]) for d in res["guarantees"]], res

    def test_removed(self):
        code, got, res = self.diff("Refund.state, Order.state", "Refund.state")
        self.assertEqual((code, got), (1, [("약화", "state-field-removed", "observes: state 에서 Order.state 이(가) 빠졌습니다. "
                                                                            "test 가 더는 꼭 견주지 않습니다")]))
        self.assertEqual(res["weakened"], ["observes"])

    def test_added(self):
        code, got, res = self.diff("Refund.state", "Refund.state, Order.state")
        self.assertEqual((code, [x[:2] for x in got], res["weakened"]), (0, [("강화", "state-field-added")], []))

    def test_swapped(self):
        """하나를 빼고 하나를 더하면 둘 다 적는다. 더한 것이 뺀 것을 가리지 않는다."""
        code, got, _ = self.diff("Refund.state, Order.state", "Refund.state, Refund.order")
        self.assertEqual((code, [x[:2] for x in got]), (1, [("약화", "state-field-removed"), ("강화", "state-field-added")]))

    def test_order_does_not_matter(self):
        self.assertEqual(self.diff("Refund.state, Order.state", "Order.state, Refund.state")[:2], (0, []))

    def test_what_the_word_means(self):
        """약화라고 한 말이 맞는지 본다. 필드를 뺀 진술은 그 필드를 바꾸는 구현을 통과시킨다."""
        self.assertEqual(self.tried("send_refund.goethe", "cancels.py")[0], 1)
        self.assertEqual(self.tried("send_refund.goethe", "cancels.py", ("Refund.state, Order.state", "Refund.state"))[0], 0)

    def test_the_other_lists_are_as_before(self):
        text = read(os.path.join(C79, "refunds", "send_refund.goethe"))
        self.c.write("new.goethe", text.replace("emitted  : Sent", "emitted  : Sent, Ask"))
        res = self.c.run("diff", "send_refund.goethe", self.c.path("new.goethe"), "--world", self.WORLD)
        self.assertEqual([(d["label"], d["params"]["clause"]) for d in res["guarantees"] if d["code"] == "clause-changed"], [("변경", "emitted")])

    def test_a_mismatch_forbids_it(self):
        """test 의 불일치에 붙는 금지된 수리에 이 필드를 빼는 것이 있다."""
        self.run_on("send_refund.goethe")
        res = self.c.run("test", "send_refund.goethe", "--impl", "cancels.py", "--world", self.WORLD, "--walks", "10")
        found = next(d for d in res["diagnostics"] if d["code"] == "test-mismatch")
        self.assertIn("drop-state", [x["id"] for x in found["repairs"]["forbidden"]])


class TimerWordTest(Case):
    """규칙 3(결정 434): 깨진 타이머는 타이머, 깨진 가정은 가정이라고 적는다. 코드와 종료 코드는 그대로다."""

    FOLDER = "ticks"

    def test_both(self):
        self.run_on("auto.goethe")
        code, out, _ = shell(self.c, "monitor", "auto.goethe", "early.jsonl", "--world", self.WORLD)
        self.assertEqual(code, 1)
        self.assertIn("타이머 T1 이(가) 깨진 것이 관측되었습니다", out)
        self.assertNotIn("가정 T1", out)
        res = self.c.run("monitor", "auto.goethe", self.c.path("early.jsonl"), "--world", self.WORLD)
        self.assertEqual([d["code"] for d in res["diagnostics"] if d["severity"] == "error"], ["assumption-broken"])

    def test_a_real_assumption(self):
        self.run_on("auto.goethe", ("assumes\n  none", "assumes\n  A1  Press: only after Tick, at most 1 in total\n      if broken: drop\n"
                                                       "      requires monitored"))
        self.c.write("press.jsonl", read(self.c.path("early.jsonl")).replace("Tick", "Press"))
        out = shell(self.c, "monitor", "auto.goethe", "press.jsonl", "--world", self.WORLD)[1]
        self.assertIn("가정 A1 이(가) 깨진 것이 관측되었습니다", out)


if __name__ == "__main__":
    unittest.main()
