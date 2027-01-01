# -*- coding: utf-8 -*-
"""C-65 의 시험. 언어의 원칙(docs/principles.md)과 문장마다 적지 않는 법칙(언어 안내서 부록 바)의 글이다.

  cd goethe-lang
  python3 -m unittest tests.test_c65_principles

LawTest 는 부록 바의 법칙 열넷을 하나씩 검사기로 돌려 글이 사실인지 본다. 법칙의 글을 고치면 여기도 고친다. OrderTest 는
뜻 없는 차례를 맡기던 위임 D1 이 예제에 돌아오지 않는지(결정 341), DocsTest 는 작업 규칙과 문서가 원칙을 가리키는지 본다.
"""
import glob
import json
import os
import re
import unittest

from tests.test_c42_review_fixes import Copy, codes, read
from tests.test_c61_review_fixes import messages
from tests.test_c63_review_fixes import FIX, shell

DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
REPO = os.path.dirname(os.path.dirname(DOCS))
LAWS = os.path.join(DOCS, "language", "appendix-f-laws.md")
CH10 = os.path.join(DOCS, "language", "examples", "ch10")
CH15 = os.path.join(DOCS, "language", "examples", "ch15")
BASKET = ("share_basket.goethe", "pantry.goethe", "small.world")
VEND = ("vend.goethe", "wallet.goethe", "small.world")

BANK = """vocabulary Bank                               owner: human  grammar: 2

type Won is integer KRW, between 0 and 300 inclusive

entity Book
  sent : Won (changes)

entity Wallet
  checking : Won (changes)
  savings  : Won (changes)
  book     : Book

event Save(wallet)
event Moved(wallet, left: Won)
  effect: book of wallet.book sent increases by left
"""
SAVE = """feature Save                                  uses Bank  grammar: 2
unapproved

assumes
  none

observes
  received : Save
  emitted  : Moved
  state    : Wallet.checking, Wallet.savings, Book.sent

reactions Wallet
  | # | on   | when                       | does | emits |
  | 1 | Save | wallet.checking at least 200 | wallet.checking decreases by 200 since guard; wallet.savings becomes wallet.checking | Moved(left: wallet.checking) |
  | 2 | Save | wallet.checking less than 200 | nothing | nothing |

always
  none

within
  none

delegated
  none

outside
  none

examples
  E1  trace: Save(w1)
      expect: EXPECT
"""


class LawTest(unittest.TestCase):
    def bank(self, expect, world="  wallet w1: checking 300, savings 50, book k1\n", vocab=BANK, feature=SAVE):
        c = Copy(self)
        c.write("bank.goethe", vocab).write("bank.world", "world bank\n  book k1:\n" + world)
        c.write("save.goethe", feature.replace("EXPECT", expect))
        return c.check("save.goethe", "--world", "bank.world")

    def basket(self, expect, trace="Submit(b1)", world=None, vocab=None):
        """나눔 창고(10장)에서 예시 하나의 expect 가 성립하는지. 바꾼 세계에서 다른 행이 공허한 것은 보지 않는다."""
        c = Copy(self, BASKET, CH10)
        c.append("share_basket.goethe", f"\nexamples\n  E1  trace: {trace}\n      expect: {expect}\n")
        if world:
            c.write("small.world", "world pantry_small\n" + world)
        if vocab:
            c.edit("pantry.goethe", *vocab)
        res = c.check("share_basket.goethe", "--world", "small.world")
        self.assertNotEqual(res["exit"], 2, messages(res))
        return "example-conflict" not in codes(res), messages(res)

    def test_1_expressions_read_the_value_before_the_event(self):
        res = self.bank("((w1.checking equals 100) and (w1.savings equals 300)) and (for every book in books: book.sent equals 300)")
        self.assertEqual(res["exit"], 0, messages(res))

    def test_2_a_field_that_is_not_written_stays(self):
        quiet = SAVE.replace("; wallet.savings becomes wallet.checking", "")
        res = self.bank("w1.savings equals 50", feature=quiet)
        self.assertEqual(res["exit"], 0, messages(res))

    def test_3_an_emitted_event_takes_the_subject_of_the_row(self):
        for expect, want in (("((count of PickupNotice(b1)) equals 1) and ((count of PickupNotice(b2)) equals 0)", True),
                             ("(count of PickupNotice(b2)) equals 1", False)):
            holds, said = self.basket(expect)
            self.assertEqual(holds, want, said)

    def test_4_for_every_adds_up(self):
        world = "  shelf rice: on_hand 3\n  basket b1: rice x 2, rice x 1\n"
        for n in (2, 1, 3):
            holds, said = self.basket(f"for every shelf in shelfs: shelf.set_aside equals {n}", world=world)
            self.assertEqual(holds, n == 3, said)

    def test_5_the_order_of_emitted_events_means_nothing(self):
        """두 사건의 자리를 바꾼 진술은 바꾸기 전과 동작이 같다. test 도 차례를 보지 않는다."""
        c = Copy(self, BASKET, CH10)
        pair = "for every line in basket.lines: ItemHeld(line: line), PickupNotice()"
        text = read(c.path("share_basket.goethe"))
        self.assertEqual(text.count(pair), 1)
        c.write("swapped.goethe", text.replace(pair, "PickupNotice(), for every line in basket.lines: ItemHeld(line: line)"))
        code, out, err = shell(c, "diff", "share_basket.goethe", "swapped.goethe")
        self.assertNotIn("판정: 동작", out)
        self.assertEqual(code, 0, out + err)

    def test_6_a_bare_number_takes_the_unit_of_the_other_side(self):
        for unit, want in (("KRW", 0), ("g", 2)):
            with self.subTest(unit=unit):
                c = Copy(self, VEND, os.path.join(FIX, "c37"))
                text = read(c.path("vend.goethe"))
                self.assertEqual(text.count("machine.credit + 500)"), 2)
                c.write("vend.goethe", text.replace("machine.credit + 500)", f"machine.credit + (500 as {unit}))"))
                self.assertEqual(c.check("vend.goethe", "--world", "small.world")["exit"], want)

    def test_7_for_every_over_nothing_is_true(self):
        world = "  shelf rice: on_hand 1\n  basket b1:\n  basket b2: rice x 1\n"
        holds, said = self.basket("b1.state equals Ready", world=world)
        self.assertTrue(holds, said)

    def test_8_the_audit_says_what_the_type_proves(self):
        c = Copy(self, VEND, os.path.join(FIX, "c37"))
        self.assertEqual(c.check("vend.goethe", "--world", "small.world")["exit"], 0)
        self.assertRegex(shell(c, "audit", "vend.goethe")[1], r"since +정의 change_due, half_credit, coins: 타입으로 확인")

    def divided(self, before, *shelves, close=""):
        """선반마다 내준 수로 나누는 불변식. before 와 close 는 나누는 식의 앞과 뒤에 적는 글이다."""
        c = Copy(self, BASKET, CH10)
        text = read(c.path("share_basket.goethe"))
        more = max(int(n) for n in re.findall(r"(?m)^  I(\d+)  ", text)) + 1
        rate = "((shelf.on_hand divided by shelf.given rounded down to 1) since I1) at least 0"
        c.write("share_basket.goethe", text.replace("always\n", f"always\n  I{more}  {before}{rate}{close}\n      requires checked\n\n", 1))
        c.write("small.world", "world pantry_small\n" + "".join(f"  shelf {n}: on_hand 1, given {g}\n" for n, g in shelves) + "  basket b1:\n")
        res = c.check("share_basket.goethe", "--world", "small.world")
        self.assertNotEqual(res["exit"], 2, messages(res))
        return [d["message"] for d in res["diagnostics"] if d["code"] == "invariant-broken" and d["who"] == f"I{more}"]

    def test_9_one_sentence_is_read_from_the_left(self):
        none = ("rice", 0)
        self.assertNotEqual(self.divided("for every shelf in shelfs: ", none), [])
        self.assertEqual(self.divided("for every shelf in shelfs: whenever shelf.given at least 1: ", none), [])
        self.assertEqual(self.divided("for every shelf in shelfs: either (shelf.given equals 0) or (", none, close=")"), [])
        self.assertEqual(self.divided("for every shelf in shelfs: not ((shelf.given at least 1) and (not (", none, close=")))"), [])

    def test_10_every_element_is_computed(self):
        """값이 정해지는 선반을 앞에 적든 뒤에 적든 같다."""
        rows = (("rice", 1), ("beans", 0))
        for shelves in (rows, rows[::-1]):
            self.assertNotEqual(self.divided("for some shelf in shelfs: ", *shelves), [])
        self.assertEqual(self.divided("for some shelf in shelfs: ", ("rice", 1), ("beans", 1)), [])

    def test_11_the_first_state_is_the_start(self):
        """상태 목록에서 Ready 를 앞에 두면 Submit 을 무시하는 Ready 에서 시작한다."""
        states = "one of Draft, Ready, Collected, Cancelled"
        swapped = (states, states.replace("Draft, Ready", "Ready, Draft"))
        for vocab, n in ((None, 1), (swapped, 0)):
            holds, said = self.basket(f"(count of PickupNotice(b1)) equals {n}", vocab=vocab)
            self.assertTrue(holds, said)

    def test_12_a_changing_number_starts_at_zero(self):
        res = self.bank("w1.savings equals 300", world="  wallet w1: checking 300, book k1\n")
        self.assertEqual(res["exit"], 0, messages(res))
        low = BANK.replace("  savings  : Won", "  savings  : Kept").replace(
            "\nentity", "\ntype Kept is integer KRW, between 1 and 300 inclusive\n\nentity", 1)
        res = self.bank("w1.savings equals 300", world="  wallet w1: checking 300, book k1\n", vocab=low)
        self.assertEqual((res["exit"], codes(res)), (2, ["world-field"]), messages(res))

    def test_12_a_world_for_a_function_writes_them_all(self):
        """기능의 범위에서는 적지 않아도 되는 필드가, 같은 범위로 함수나 결정표를 검사하면 빠진 값이다(15장 2절)."""
        c = Copy(self, BASKET + ("allowance.goethe", "left.goethe", "place.goethe"), CH15)
        world = read(c.path("small.world"))
        self.assertEqual(world.count(", set_aside 0, given 0"), 2)
        c.write("small.world", world.replace(", set_aside 0, given 0", ""))
        for name, want in (("share_basket", 0), ("allowance", 2), ("place", 2)):
            with self.subTest(file=name):
                res = c.check(name + ".goethe")
                self.assertEqual(res["exit"], want, messages(res))

    def test_13_an_unwritten_name_is_the_instance_itself(self):
        """선반의 item 을 적지 않아도 쌀의 줄은 rice 라는 선반에 닿는다. 적으면 적은 이름이다."""
        plain = "  shelf rice: on_hand 2\n  basket b1: rice x 1\n"
        for world in (plain, plain.replace("rice: on_hand", "rice: item rice, on_hand")):
            with self.subTest(world=world):
                holds, said = self.basket("for every shelf in shelfs: shelf.set_aside equals 1", world=world)
                self.assertTrue(holds, said)


    def test_14_the_values_an_alarm_carries_are_not_compared(self):
        """if broken 의 경보는 대상만 견준다. level 이 1이든 3이든 test 와 monitor 의 답이 같고, 대상이 다르면 다르다(C-105, 45-2)."""
        impl = """class Service:
    def __init__(self, world):
        self.state, self.n = {x: "Dim" for x in world["entities"]["Lamp"]}, {}

    def handle(self, event, lamp, **values):
        seen, self.n[event, lamp] = self.n.get((event, lamp), 0), self.n.get((event, lamp), 0) + 1
        if event == "Go":
            self.state[lamp] = "Bright"
            return [("Out", lamp, {"level": 1})]
        last = {"Fix": ("Alarm", ALARM), "Call": ("Buzz", lamp, "r1"), "Knock": ("Bell", lamp)}[event]
        return [last] if seen or not self.n.get(("Go", lamp)) else []

    def observe(self):
        return {"Lamp.state": dict(self.state)}
"""
        answers = []
        for who, level in (("a", 1), ("a", 3), ("b", 1)):
            c = Copy(self, os.listdir(os.path.join(FIX, "c105", "alarm")), os.path.join(FIX, "c105", "alarm"))
            c.edit("lamps.goethe", "event Out(lamp)", "event Out(lamp, level: Level)").edit("mend_lamp.goethe", "Out()", "Out(level: 1)")
            c.write("impl.py", impl.replace("ALARM", ("lamp" if who == "a" else '"b"') + ', {"level": %d}' % level))
            rows = [("in", "Go", "a", {}), ("out", "Out", "a", {"level": 1}), ("in", "Fix", "a", {}), ("in", "Fix", "a", {}), ("out", "Alarm", who, {"level": level})]
            c.write("x.jsonl", "".join(json.dumps({"v": 2, "seq": i, "t": i, "dir": way, "event": event, "args": {"lamp": lamp, **more}}) + "\n"
                                       for i, (way, event, lamp, more) in enumerate(rows)))
            seen = c.run("monitor", "mend_lamp.goethe", c.path("x.jsonl"), "--world", "hall.world")
            code, out, err = shell(c, "test", "mend_lamp.goethe", "--impl", "impl.py", "--world", "hall.world")
            self.assertNotEqual(code, 2, out + err)
            answers.append((code, [d["code"] for d in seen["diagnostics"] if d["severity"] == "error"]))
        self.assertEqual(answers, [(0, ["assumption-broken"])] * 2 + [(1, ["assumption-broken", "unexpected-output", "missing-output"])])


class OrderTest(unittest.TestCase):
    def test_no_statement_delegates_an_order(self):
        """차례에는 뜻이 없으므로 맡길 것도 없다. 옛 꼴의 시험 자료와 연구 자료는 고치지 않았다."""
        files = glob.glob(os.path.join(REPO, "goethe-lang", "prototype", "*.goethe")) + glob.glob(
            os.path.join(DOCS, "language", "examples", "*", "*.goethe"))
        self.assertGreater(len(files), 30)
        for f in files:
            with self.subTest(file=os.path.relpath(f, REPO)):
                self.assertIsNone(re.search(r"(?m)^  D\d+  order of ", read(f)))


class DocsTest(unittest.TestCase):
    PRINCIPLES = read(os.path.join(DOCS, "principles.md"))

    def test_ten_principles_and_fourteen_laws(self):
        self.assertEqual(re.findall(r"(?m)^\| \*\*(\d+)\. ", self.PRINCIPLES), [str(n) for n in range(1, 11)])
        self.assertEqual(re.findall(r"(?m)^\| (\d+) \| ", read(LAWS)), [str(n) for n in range(1, 15)])
        tests = [m for m in dir(LawTest) if re.match(r"test_\d+_", m)]
        self.assertEqual(sorted({int(m.split("_")[1]) for m in tests}), list(range(1, 15)))

    def test_the_decisions_the_principles_name_exist(self):
        decisions = read(os.path.join(DOCS, "decisions.md"))
        named = set(re.findall(r"decisions\.md#d(\d+)", self.PRINCIPLES))
        self.assertGreater(len(named), 10)
        for n in sorted(named, key=int):
            with self.subTest(decision=n):
                self.assertEqual(decisions.count(f'<a id="d{n}"></a>'), 1)

    def test_the_working_rules_point_at_the_principles(self):
        for name in ("CLAUDE.md", "CONVENTIONS.md", ".github/pull_request_template.md", "goethe-lang/README.md",
                     "goethe-lang/docs/design.md", "goethe-lang/docs/guide-ai.md", "goethe-lang/docs/decisions.md",
                     "goethe-lang/docs/work/claude-code.md", "goethe-lang/docs/work/project-session.md"):
            with self.subTest(file=name):
                self.assertIn("principles.md", read(os.path.join(REPO, name)))
        self.assertIn("\n## 원칙\n", read(os.path.join(REPO, ".github", "pull_request_template.md")))

    def test_the_guide_points_at_the_laws(self):
        self.assertIn("appendix-f-laws.md", read(os.path.join(DOCS, "language", "README.md")))
        for name in ("00-preface.md", "03-world.md"):
            with self.subTest(chapter=name):
                self.assertIn("부록 바", read(os.path.join(DOCS, "language", name)))

    def test_the_answers_are_recorded(self):
        text = read(os.path.join(DOCS, "decisions.md"))
        for n in range(368, 373):
            with self.subTest(decision=n):
                part = text.split(f'<a id="d{n}"></a>\n', 1)[1].split('<a id="', 1)[0]
                self.assertIn("사용자가 직접 정했다", part)
                self.assertRegex(text, rf"(?m)^\| \[{n}\]\(#d{n}\) \| .+ \| 채택 \| 2026-12-2[67] \|$")
        for old, new in ((339, 368), (87, 372)):
            with self.subTest(replaced=old):
                part = text.split(f'<a id="d{old}"></a>\n', 1)[1].split('<a id="', 1)[0]
                self.assertIn("- 상태: 채택(일부 대체됨).", part)
                self.assertIn(f"[결정 {new}](#d{new})", part)


if __name__ == "__main__":
    unittest.main()
