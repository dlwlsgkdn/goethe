# -*- coding: utf-8 -*-
"""C-111 의 시험: 평가 반복 57바퀴의 글 하나와 작은 글 하나. 도구는 바꾸지 않았고, 안내서가 적은 것이 사실인지 본다.

1. 표의 does 가 바꾸는 필드는 수, 열거, 예·아니오뿐이다(57-1, 결정 177). (changes) 는 어느 타입의 필드에나 붙는다. 자료는 fixtures/c111/kinds 로,
   언어 안내서 2장이 적은 필드의 타입마다 필드가 하나씩 있다.
2. 예·아니오를 내는 부름끼리는 equals 와 is not 으로 견준다(결정 275).

  cd goethe-lang
  python3 -m unittest tests.test_c111_review_loop_57
"""
import os
import unittest

from tests.test_c42_review_fixes import codes, errors, read
from tests.test_c94_review_loop_32 import folder

DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
ADD = "box.held increases by 1 since guard"
# 필드: (becomes 로 담을 수 있는 값, 늘릴 수 있는가)
CHANGED = {"held": ("2", True), "lamp": ("Off", False), "hue": ("Blue", False), "lit": ("yes", False)}
KEPT = ("shelf", "label", "lines")      # 다른 엔티티를 가리키는 필드, 이름 필드, 목록


class KindsTest(unittest.TestCase):
    def does(self, text, field):
        c = folder(self, "kinds", "c111")
        c.edit("put_box.goethe", ADD, text)
        c.edit("put_box.goethe", "state    : Box.held", f"state    : Box.{field}")
        return c.check("put_box.goethe")

    def test_the_statement_passes(self):
        """(changes) 는 바꾸지 못하는 필드에 붙어 있어도 어휘의 오류가 아니다."""
        for name in ("put_box.goethe", "big.goethe", "heavy.goethe"):
            with self.subTest(name):
                self.assertEqual(folder(self, "kinds", "c111").check(name)["exit"], 0)

    def test_does_changes_three_kinds(self):
        for field, (value, number) in CHANGED.items():
            with self.subTest(field):
                # 9 에서만 쓰이는 행 2에 닿지 않아 check 는 1일 수 있다. 여기서는 읽는지만 본다
                self.assertNotEqual(self.does(f"box.{field} becomes {value}", field)["exit"], 2)
                res = self.does(f"box.{field} increases by 1 since guard", field)
                self.assertEqual("row-update" in codes(res), not number)

    def test_does_keeps_the_other_kinds(self):
        for field in KEPT:
            for text in (f"box.{field} becomes box.{field}", f"box.{field} increases by 1"):
                with self.subTest(text):
                    res = self.does(text, field)
                    self.assertEqual((res["exit"], codes(res)), (2, ["row-update"]))
                    self.assertIn("수, 열거, 예·아니오 필드가 아닙니다", errors(res)[0]["message"])

    def test_an_effect_changes_numbers_only(self):
        for field in ("held", "lamp", "hue", "lit", "near", "label", "lines"):
            with self.subTest(field):
                c = folder(self, "kinds", "c111")
                c.edit("boxes.goethe", "event Kept(box)", f"event Kept(box)\n  effect: box.shelf.{field} increases by 1")
                self.assertEqual("effect-target" in codes(c.check("put_box.goethe")), field != "held")

    def test_the_guides(self):
        for path, want in (("language/02-vocabulary.md", "지금 바꿀 수 있는 것은 수, `one of`, `yes or no` 필드뿐입니다"),
                           ("language/05-lifecycle.md", "수, 열거 값, 예·아니오를 담는 필드만 바꿀 수 있습니다"),
                           ("language/appendix-d-limits.md", "`does`는 수, 열거, 예·아니오 필드만 바꿉니다"),
                           ("cheatsheet.md", "대상의 `(changes)` 필드 가운데 수, 열거, 예·아니오 필드만 바꾸고"),
                           ("guide-ai.md", "바꿀 수 있는 것은 수, 열거, 예·아니오 필드뿐이다"),
                           ("guide-human.md", "대상의 상태와 수, 열거, 예·아니오 필드")):
            with self.subTest(path):
                self.assertIn(want, read(os.path.join(DOCS, path)))


class CallsTest(unittest.TestCase):
    """예·아니오를 내는 부름끼리는 견준다. 필드가 끼면 전처럼 오류다(결정 161, 275)."""
    CALLS = ("full(box: box)", "light(box: box)", "Big(n: box.held)", "Heavy(n: box.held, lamp: box.lamp)")

    def law(self, text):
        return folder(self, "kinds", "c111").edit("put_box.goethe", "box.held at most 9", text).check("put_box.goethe")

    def test_calls_with_calls(self):
        for a in self.CALLS:
            for b in self.CALLS:
                same = ("light" in a) == ("light" in b)
                with self.subTest((a, b)):
                    self.assertEqual(self.law(f"{a} {'equals' if same else 'is not'} {b}")["exit"], 0)
                    self.assertEqual(codes(self.law(f"{a} {'is not' if same else 'equals'} {b}")), ["invariant-broken"])

    def test_a_field_is_not_compared(self):
        for text in ("box.lit equals box.lit", *(f"{a} equals box.lit" for a in self.CALLS), *(f"box.lit is not {a}" for a in self.CALLS)):
            with self.subTest(text):
                res = self.law(text)
                self.assertEqual((res["exit"], codes(res)), (2, ["expr-kind"]))

    def test_the_guide(self):
        self.assertIn("예·아니오를 내는 부름끼리는 `equals`와 `is not`으로 견준다. 결정 275", read(os.path.join(DOCS, "guide-ai.md")))


if __name__ == "__main__":
    unittest.main()
