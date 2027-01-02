# -*- coding: utf-8 -*-
"""C-111 의 시험: 평가 반복 57바퀴의 글 하나와 작은 글 하나. 안내서가 적은 것이 사실인지와, 오류가 (changes) 를 붙이라고 하는 때를 본다.

1. 표의 does 가 바꾸는 필드는 수, 열거, 예·아니오뿐이다(57-1, 결정 177). (changes) 는 어느 타입의 필드에나 붙는다. 자료는 fixtures/c111/kinds 로,
   언어 안내서 2장이 적은 필드의 타입마다 필드가 하나씩 있다.
2. 예·아니오를 내는 부름끼리는 equals 와 is not 으로 견준다(결정 275).
3. (changes) 를 붙이라는 오류는 그것을 붙이면 풀리는 갱신과 효과와 bound 에만 난다.

  cd goethe-lang
  python3 -m unittest tests.test_c111_review_loop_57
"""
import os
import re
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


class MarkTest(unittest.TestCase):
    """예전에는 (changes) 가 없으면 바꿀 수 없는 필드나 없는 필드에도 그것을 붙이라고 했다. 붙이면 다른 오류가 났다."""
    ADVICE = "(changes) 가 붙은 필드만"

    def told(self, edits, marked=()):
        """어휘의 (changes) 를 모두 떼고 marked 의 (엔티티, 필드)에만 붙인 진술의 오류."""
        c = folder(self, "kinds", "c111")
        out, ent = [], None
        for ln in read(c.path("boxes.goethe")).replace(" (changes)", "").split("\n"):
            ent = ln.split()[1] if ln.startswith("entity ") else ent
            out.append(ln + " (changes)" if re.match(r"  \w+ +: ", ln) and (ent, ln.split()[0]) in marked else ln)
        c.write("boxes.goethe", "\n".join(out))
        for name, old, new in edits:
            c.edit(name, old, new)
        res = c.check("put_box.goethe")
        return res["exit"], [d for d in errors(res) if d["code"] in ("row-update", "effect-target", "world-bound")]

    def test_the_advice_works_when_followed(self):
        """필드와 갱신의 꼴을 모두 짝지어, 붙이라고 한 것은 붙이면 풀리고 그 밖에는 붙이라고 하지 않는다."""
        values = {"held": "2", "lamp": "Off", "hue": "Blue", "lit": "yes"}
        advised = set()
        for field in ("held", "lamp", "hue", "lit", "shelf", "label", "lines", "id", "typo"):
            value = values.get(field, f"box.{field}")
            for form in (f"becomes {value}", "increases by 1", "decreases by 1", f"becomes {value} since guard", f"becomes {value}; box.{field} becomes {value}"):
                with self.subTest((field, form)):
                    edits = [("put_box.goethe", ADD, f"box.{field} {form}"), ("put_box.goethe", "state    : Box.held", "state    : none")]
                    code, before = self.told(edits)
                    after = self.told(edits, {("Box", field)})[1]
                    self.assertEqual(code, 2)
                    self.assertTrue(before)
                    wrong = [d["message"] for d in before if self.ADVICE not in d["message"]]
                    self.assertEqual([d["message"] for d in after], wrong)
                    if len(before) > len(wrong):
                        advised.add(field)
        self.assertEqual(advised, set(values))

    def test_what_it_says_instead(self):
        for field, want in (("label", "Box.label 은(는) 수, 열거, 예·아니오 필드가 아닙니다"), ("id", "Box.id 은(는) 수, 열거, 예·아니오 필드가 아닙니다"),
                            ("typo", "Box 에는 필드 typo 이(가) 없습니다. Box 의 필드는 shelf, held, lamp, hue, lit, label, lines 입니다")):
            with self.subTest(field):
                d, = self.told([("put_box.goethe", ADD, f"box.{field} becomes box.{field}"), ("put_box.goethe", "state    : Box.held", "state    : none")])[1]
                self.assertEqual(d["code"], "row-update")
                self.assertIn(want, d["message"])

    def test_an_entity_without_fields(self):
        """머리만 남은 엔티티(필드의 줄을 내어 써서 잃은 것 따위). 있는 필드를 적을 것이 없다."""
        c = folder(self, "kinds", "c111")
        text = read(c.path("boxes.goethe"))
        c.write("boxes.goethe", re.sub(r"(entity Box\n)(?:  .*\n)+", r"\1", text))
        d, = [d for d in errors(c.check("put_box.goethe")) if d["code"] == "row-update"]
        self.assertIn("Box 에는 필드 held 이(가) 없습니다. 어휘의 entity Box 아래에 적은 필드가 없습니다", d["message"])

    def test_a_type_that_is_not_declared_right(self):
        """타입의 선언이 틀렸으면 그 선언의 오류가 말한다. 그 필드가 수가 아니라고 하지 않는다."""
        for ty in ("integer", "Bad"):
            for marked, n in (((), 1), ({("Box", "held")}, 0)):
                with self.subTest((ty, marked)):
                    edits = [("boxes.goethe", "type Lamp", "type Bad is integer, between 5 and 1 inclusive\ntype Lamp"),
                             ("boxes.goethe", "  shelf : Shelf\n  held  : Count", f"  shelf : Shelf\n  held  : {ty}")]
                    code, got = self.told(edits, marked)
                    self.assertEqual((code, [self.ADVICE in d["message"] for d in got]), (2, [True] * n))

    def test_effects(self):
        """다른 엔티티의 수 필드에만 붙이라고 한다. 대상 자신의 필드는 붙여도 does 가 바꾼다."""
        for path, key in (("box.shelf.held", ("Shelf", "held")), ("box.shelf.label", ("Shelf", "label")), ("box.held", ("Box", "held"))):
            with self.subTest(path):
                edits = [("boxes.goethe", "event Kept(box)", f"event Kept(box)\n  effect: {path} increases by 1"), ("put_box.goethe", ADD, "nothing"),
                         ("put_box.goethe", "state    : Box.held", "state    : Shelf.held")]
                d, = self.told(edits)[1]
                after = self.told(edits, {key})[1]
                self.assertEqual(d["code"], "effect-target")
                self.assertEqual(self.ADVICE in d["message"], not after)
                self.assertEqual(not after, path == "box.shelf.held")

    def test_bounds(self):
        for field in ("held", "label"):
            with self.subTest(field):
                edits = [("small.world", "  values Count", f"  bound Shelf.{field}: up to 5\n  values Count"), ("put_box.goethe", ADD, "nothing"),
                         ("put_box.goethe", "state    : Box.held", "state    : none")]
                d, = self.told(edits)[1]
                after = self.told(edits, {("Shelf", field)})[1]
                self.assertEqual(d["code"], "world-bound")
                self.assertEqual(("(changes) 필드가 아닙니다" in d["message"], not after), (field == "held", field == "held"))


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
