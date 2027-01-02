# -*- coding: utf-8 -*-
"""C-112 의 시험: 평가 반복 59바퀴의 글 둘과 이웃. 오류의 글이 시키는 대로 고치면 같은 곳에서 다시 걸리지 않는지를 본다. 종료 코드는 모두 전과 같다.

1. 표의 대상과 같은 엔티티의 다른 인스턴스와 목록의 항목을 바꾸는 효과와 does 는 아직 바꾸지 못한다고 말한다. 다른 엔티티면 사건의 효과로
   바꾸라고 하고, 그대로 하면 통과한다(59-1).
2. 모음의 in 뒤의 모르는 이름에는 상태가 아닌 열거 값과 같은 글이 난다(59-2).
3. (changes) 를 붙이라는 오류는 담을 수 있는 값일 때만 난다.
4. 기한의 모르는 단위에는 쓸 수 있는 단위를 말한다.

자료는 fixtures/c112/tank 로, 대상(Tank)에 같은 엔티티를 가리키는 peer, 다른 엔티티를 가리키는 shelf, 목록 lines 가 있다.

  cd goethe-lang
  python3 -m unittest tests.test_c112_review_loop_59
"""
import os
import unittest

from tests.test_c42_review_fixes import codes, errors, read
from tests.test_c94_review_loop_32 import folder

DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
MAIN, WORDS = "fill_tank.goethe", "tanks.goethe"
DOES = "tank.n increases by 1 since guard   "
ALWAYS = "for every tank in tanks in Wait: tank.n at least 1"
EVENT = "event Poured(tank)"
CANNOT, BY_EFFECT, OWN = "아직 바꾸지 못합니다", "내보내는 사건의 효과(어휘의 effect:)로 늘리고 줄입니다", "대상 자신의 필드는 행의 does 로 바꾸고"


class Case(unittest.TestCase):
    def go(self, *edits):
        c = folder(self, "tank", "c112")
        for name, old, new in edits:
            c.edit(name, old, new)
        return c.check(MAIN)

    def one(self, code, *edits):
        res = self.go(*edits)
        self.assertEqual((res["exit"], codes(res)), (2, [code]))
        return errors(res)[0]["message"]


class TargetTest(Case):
    OTHERS = ("tank.peer", "tank.peer.peer")

    def effect(self, target):
        return (WORDS, EVENT, f"{EVENT}\n  effect: {target} increases by 1")

    def test_the_statement_passes(self):
        self.assertEqual(self.go()["exit"], 0)

    def test_an_effect_on_another_instance(self):
        for target in [f"{p}.n" for p in self.OTHERS] + ["tank.peer.plain", "tank of tank.peer n"]:
            with self.subTest(target):
                text = self.one("effect-target", self.effect(target))
                self.assertIn(CANNOT, text)
                self.assertNotIn(OWN, text)

    def test_an_effect_on_the_subject_itself(self):
        """대상 자신이면 전처럼 does 로 바꾸라고 하고, 그 말대로 적은 행(고정 자료의 행 1)은 통과한다."""
        for target in ("tank.n", "tank of tank n", "tank of tank.id n"):
            with self.subTest(target):
                self.assertIn(OWN, self.one("effect-target", self.effect(target)))

    def test_does_on_another_instance(self):
        for path in [f"{p}.n" for p in self.OTHERS] + ["tank of tank.peer n"]:
            for how in ("increases by 1 since guard", "becomes 1"):
                with self.subTest(path=path, how=how):
                    self.assertIn(CANNOT, self.one("row-update", (MAIN, DOES, f"{path} {how} ")))
        for loop in ("for every other in tanks: other.n", "for every other in tanks in Wait: other.peer.n"):
            with self.subTest(loop):
                self.assertIn(CANNOT, self.one("row-update", (MAIN, DOES, f"{loop} increases by 1 ")))

    def test_does_on_an_item(self):
        for loop in ("for every line in tank.lines", "for every line in lines of tanks"):
            with self.subTest(loop):
                text = self.one("row-update", (MAIN, DOES, f"{loop}: line.quantity increases by 1 "))
                self.assertIn("목록의 항목은", text)
                self.assertIn(CANNOT, text)

    def test_does_on_another_entity_says_what_works(self):
        for path in ("tank.shelf.n", "shelf of tank.shelf n", "shelf.n"):
            with self.subTest(path):
                text = self.one("row-update", (MAIN, DOES, f"{path} increases by 1 "))
                self.assertIn(BY_EFFECT, text)
                self.assertNotIn(CANNOT, text)
        for target in ("tank.shelf.n", "shelf of tank.shelf n"):
            with self.subTest(target):
                self.assertEqual(self.go(self.effect(target), (MAIN, "Tank.state, Tank.n", "Tank.state, Tank.n, Shelf.n"))["exit"], 0)

    def test_an_unknown_path_is_a_form_error(self):
        for path in ("tank.nope.n", "tank.n.x", "tank.lines.quantity", "tank of tank n"):
            with self.subTest(path):
                self.one("row-form", (MAIN, DOES, f"{path} increases by 1 "))


class StateTest(Case):
    """상태를 적는 자리마다, 없는 상태의 글은 상태가 아닌 열거 값(Large)의 글에서 그 이름만 바뀐 것이다."""
    PLACES = {"always": (MAIN, ALWAYS, "for every tank in tanks in {}: tank.n at least 1"),
              "for some": (MAIN, ALWAYS, "for some tank in tanks in {}: tank.n at least 1"),
              "sum": (MAIN, ALWAYS, "(sum of tank.n for tank in tanks in {}) at least 0"),
              "sum where": (MAIN, ALWAYS, "(sum of tank.n for tank in tanks in {} where tank.lit equals no) at least 0"),
              "list of": (MAIN, ALWAYS, "for every line in lines of tanks in {}: line.quantity at least 0"),
              "another entity": (MAIN, ALWAYS, "for every shelf in shelfs in {}: shelf.n at least 0"),
              "within": (MAIN, "tank.state is one of Wait, Done", "for every x in tanks in {}: x.n at least 0"),
              "when": (MAIN, "| Close | any                |", "| Close | (sum of x.n for x in tanks in {}) at least 0 |"),
              "does": (MAIN, DOES, "for every x in tanks in {}: tank.n increases by 1 since guard ")}

    def both(self, name, edit, *states):
        file, old, new = edit
        known, unknown = (self.go((file, old, new.format(s))) for s in states)
        with self.subTest(place=name, states=states):
            self.assertEqual(unknown["exit"], 2)
            self.assertEqual((known["exit"], codes(known)), (2, codes(unknown)))
            self.assertEqual([e["message"].replace("Large", "Dune") for e in errors(known)], [e["message"] for e in errors(unknown)])

    def test_every_place(self):
        for name, edit in self.PLACES.items():
            self.both(name, edit, "Large", "Dune")
            self.both(name, edit, "Wait, Large", "Wait, Dune")
            self.both(name, edit, "Large, Wait", "Dune, Wait")

    def test_the_emits_cell(self):
        self.both("emits", (MAIN, "Poured() |\n  | 2", "for every x in tanks in {}: Poured() |\n  | 2"), "Large", "Dune")

    def test_it_names_the_states(self):
        text = self.one("unknown-state", (MAIN, ALWAYS, ALWAYS.replace("Wait", "Dune")))
        self.assertIn("Dune 은(는) 상태가 아닙니다", text)
        self.assertIn("Tank.state 의 상태(Open, Wait, Done)", text)

    def test_what_follows_a_collection_is_read_as_before(self):
        """상태를 적지 않은 모음, 여러 상태, 부름의 다음 인자(콜론이 붙은 이름)를 전처럼 가른다."""
        for text in ("for every tank in tanks: tank.n at least 0", "for every tank in tanks in Wait, Done: tank.n at least 1",
                     "(sum of tank.n for tank in tanks) at least 0", "(sum of tank.n for tank in tanks where tank.lit equals no) at least 0"):
            with self.subTest(text):
                self.assertEqual(self.go((MAIN, ALWAYS, text))["exit"], 0)
        for state in ("Wait", "Dune"):
            with self.subTest(state):
                res = self.go((MAIN, ALWAYS, f"Most(a: sum of x.n for x in tanks in {state}, b: 3) at least 0"),
                              (WORDS, EVENT, EVENT + "\n"))
                self.assertEqual((res["exit"], codes(res)), (2, ["unknown-define" if state == "Wait" else "unknown-state"]))

    def test_an_effect_the_feature_does_not_emit(self):
        """기능이 내보내지 않는 사건의 효과에 적어도 전처럼 오류다."""
        for event in (EVENT, "event Spare(tank)"):
            with self.subTest(event):
                text = self.one("unknown-state", (WORDS, EVENT, f"{event}\n  effect: tank.shelf.n increases by sum of x.n for x in tanks in Dune"
                                                  + ("" if event == EVENT else "\n" + EVENT)))
                self.assertIn("Dune 은(는) 어휘에 없는 이름입니다", text)

    def test_an_unknown_collection_too(self):
        text = self.one("unknown-name", (MAIN, ALWAYS, "for every tank in tankz in Dune: tank.n at least 1"))
        self.assertIn("tankz", text)


class ValueTest(Case):
    FIELDS = {"size": ("  size  : one of Small, Large\n  lit", "Large", ("tank.n", "Wait", "yes")),
              "lit": ("  lit   : yes or no", "yes", ("tank.n", "Small")),
              "plain": ("  plain : Count", "3", ("Small", "yes", "tank.peer"))}

    def test_the_kind_comes_before_the_mark(self):
        """(changes) 가 없을 때의 오류가 붙인 뒤의 오류와 같다. 담을 수 있는 값이면 붙이라고 하고, 붙이면 읽힌다."""
        for field, (line, fits, others) in self.FIELDS.items():
            first, rest = (line.split("\n") + [None])[:2]
            marked = (WORDS, line, first + " (changes)" + (f"\n{rest}" if rest else ""))
            state = (MAIN, "Tank.state, Tank.n", f"Tank.state, Tank.n, Tank.{field}")
            for value in others:
                with self.subTest(field=field, value=value):
                    does = (MAIN, DOES, f"tank.{field} becomes {value} ")
                    self.assertEqual(self.one("expr-kind", does), self.one("expr-kind", does, marked, state))
            with self.subTest(field=field, value=fits):
                does = (MAIN, DOES, f"tank.{field} becomes {fits} ")
                self.assertIn("(changes) 필드가 아닙니다", self.one("row-update", does))
                self.assertNotEqual(self.go(does, marked, state)["exit"], 2)

    def test_effects_too(self):
        plain = (WORDS, "  n    : Count (changes)", "  n    : Count")
        for value, code in (("1", "effect-target"), ("Large", "expr-kind"), ("tank.peer", "expr-kind"), ("nope", "unknown-name")):
            with self.subTest(value):
                self.one(code, plain, (WORDS, EVENT, f"{EVENT}\n  effect: tank.shelf.n increases by {value}"))

    def test_each_row_has_its_own(self):
        """담을 수 있는 값의 행에는 붙이라고 하고, 담을 수 없는 값의 행에는 값을 말한다."""
        res = self.go((MAIN, DOES, "tank.size becomes Large "), (MAIN, "nothing                              | Poured", "tank.size becomes Wait | Poured"))
        self.assertEqual((res["exit"], codes(res)), (2, ["row-update", "expr-kind"]))
        self.assertEqual([e["location"]["row"] for e in errors(res)], ["1", "2"])


class DeadlineTest(Case):
    def test_an_unknown_unit(self):
        for unit in ("months", "years", "min", "Days"):
            with self.subTest(unit):
                text = self.one("within-form", (MAIN, "within 2 days", f"within 5 {unit}"))
                self.assertIn(f"단위 {unit} 은(는) 쓸 수 없습니다", text)
                self.assertIn("seconds, minutes, hours, days, weeks", text)

    def test_every_unit_it_names_works(self):
        for unit in ("seconds", "minutes", "hours", "days", "weeks"):
            with self.subTest(unit):
                self.assertEqual(self.go((MAIN, "within 2 days", f"within 5 {unit}"))["exit"], 0)


class GuideTest(unittest.TestCase):
    def test_the_guides(self):
        limits = read(os.path.join(DOCS, "language", "appendix-d-limits.md"))
        self.assertIn("표의 대상과 같은 엔티티의 다른 인스턴스", limits)
        self.assertIn("대상이 아닌 인스턴스", read(os.path.join(DOCS, "language", "02-vocabulary.md")))


if __name__ == "__main__":
    unittest.main()
