# -*- coding: utf-8 -*-
"""C-65 의 시험. 언어의 원칙(docs/principles.md)과 문장마다 적지 않는 법칙(언어 안내서 부록 바)의 글이다.

  cd goethe-lang
  python3 -m unittest tests.test_c65_principles

LawTest 는 부록 바의 법칙 스물셋을 하나씩 검사기로 돌려 글이 사실인지 본다. 법칙의 글을 고치면 여기도 고친다. OrderTest 는
뜻 없는 차례를 맡기던 위임 D1 이 예제에 돌아오지 않는지(결정 341), DocsTest 는 작업 규칙과 문서가 원칙을 가리키는지 본다.
"""
import glob
import json
import os
import re
import sys
import unittest

from tests.test_c42_review_fixes import Copy, codes, read
from tests.test_c61_review_fixes import messages
from tests.test_c63_review_fixes import FIX, shell

DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
REPO = os.path.dirname(os.path.dirname(DOCS))
LAWS = os.path.join(DOCS, "language", "appendix-f-laws.md")
CH10 = os.path.join(DOCS, "language", "examples", "ch10")
CH15 = os.path.join(DOCS, "language", "examples", "ch15")
ALARM = os.path.join(FIX, "c105", "alarm")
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

    def basket(self, expect, trace="Submit(b1)", world=None, vocab=None, row=None):
        """나눔 창고(10장)에서 예시 하나의 expect 가 성립하는지. 바꾼 세계에서 다른 행이 공허한 것은 보지 않는다."""
        c = Copy(self, BASKET, CH10)
        c.append("share_basket.goethe", f"\nexamples\n  E1  trace: {trace}\n      expect: {expect}\n")
        if world:
            c.write("small.world", "world pantry_small\n" + world)
        if vocab:
            c.edit("pantry.goethe", *vocab)
        if row:
            c.edit("share_basket.goethe", *row)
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
        # 다른 꾸러미를 적은 사건은 그 꾸러미의 것이다(결정 485)
        row = ("PickupNotice()  ", "for every other in baskets: PickupNotice(basket: other)")
        for expect, want in (("((count of PickupNotice(b1)) equals 1) and ((count of PickupNotice(b2)) equals 1)", True),
                             ("(count of PickupNotice(b1)) equals 2", False)):
            holds, said = self.basket(expect, row=row)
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

    def test_14_id_is_the_name_of_the_instance(self):
        """선언하지 않은 id 는 이름이다. 선언했으면 다른 필드와 똑같이 읽는다."""
        world = "  shelf rice: on_hand 2\n  basket b1: rice x 1\n"
        declared = ("entity Basket\n", "entity Basket\n  id    : Count\n")
        for who, want in (("b1", True), ("rice", False)):
            holds, said = self.basket(f"for every basket in baskets: basket.id equals {who}", world=world)
            self.assertEqual(holds, want, said)
        holds, said = self.basket("for every basket in baskets: basket.id equals 7", world=world.replace("b1: ", "b1: id 7, "), vocab=declared)
        self.assertTrue(holds, said)
        # 목록의 항목에는 이름이 없다
        c = Copy(self, BASKET, CH10).append("share_basket.goethe", "\nexamples\n  E1  trace: Submit(b1)\n      expect: for every line in b1.lines: line.id equals rice\n")
        res = c.check("share_basket.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["example-expect"]), messages(res))

    def test_15_without_a_values_line_every_value_is_tried(self):
        """Cold 의 행을 지우면 values Kind 줄이 없는 범위에서 그 빈틈이 나온다. 받는 사건의 값도 같다. 수 타입은 줄이 없으면 읽지 못한다.
        내보내는 사건이 싣는 수(Moved.left)에는 줄이 없어도 된다(47-1)."""
        c = Copy(self, ("place.goethe", "pantry.goethe", "small.world"), CH15)
        self.assertNotIn("values Kind", read(c.path("small.world")))
        self.assertEqual(c.check("place.goethe")["exit"], 0)
        days = "  values Days: 0, 1, 7, 8, 365\n"
        c.edit("small.world", days, "")
        self.assertEqual(c.check("place.goethe")["exit"], 2)
        c.edit("small.world", "  values Count: all\n", "  values Count: all\n" + days)
        row = "  | 2 | Cold | at least 1                | Fridge          |\n"
        c.edit("place.goethe", row, "").edit("place.goethe", "  | 3 | Dry  |", "  | 2 | Dry  |").edit("place.goethe", "  | 4 | Dry  |", "  | 3 | Dry  |")
        res = c.check("place.goethe")
        self.assertEqual(res["exit"], 1, messages(res))
        self.assertTrue([m for m in messages(res) if "Cold" in m], messages(res))
        vocab = BANK.replace("\nentity", "\ntype Kind is one of Big, Small\n\nentity", 1).replace("event Save(wallet)", "event Save(wallet, kind: Kind)")
        big = SAVE.replace("wallet.checking at least 200 |", "(wallet.checking at least 200) and (kind equals Big) |").replace("Save(w1)", "Save(w1, kind: Big)")
        res = self.bank("w1.savings equals 300", vocab=vocab, feature=big)
        self.assertEqual((res["exit"], [m for m in messages(res) if "0개가 성립합니다" in m] != []), (1, True), messages(res))
        won = (BANK.replace("event Save(wallet)", "event Save(wallet, left: Won)"), SAVE.replace("Save(w1)", "Save(w1, left: 10)"))
        for line, want in (("", 2), ("  values Won: 10, 300\n", 0)):
            res = self.bank("w1.savings equals 300", world=line + "  wallet w1: checking 300, savings 50, book k1\n", vocab=won[0], feature=won[1])
            self.assertEqual(res["exit"], want, messages(res))
        self.assertEqual(self.bank("w1.savings equals 300")["exit"], 0)     # Moved(left: …) 만 있다
        last = [l for l in big.splitlines() if l.startswith("  | 2 |")][0]
        small = last.replace("| 2 |", "| 3 |").replace("wallet.checking less than 200", "(wallet.checking at least 200) and (kind equals Small)")
        res = self.bank("w1.savings equals 300", vocab=vocab, feature=big.replace(last, last + "\n" + small))
        self.assertEqual(res["exit"], 0, messages(res))

    def test_16_a_list_that_is_not_written_is_empty(self):
        for written in ("", " -"):
            world = f"  shelf rice: on_hand 2\n  basket b1:{written}\n  basket b2: rice x 1\n"
            for name, want in (("b1", False), ("b2", True)):
                with self.subTest(written=written, basket=name):
                    holds, said = self.basket(f"for some line in {name}.lines: line.quantity at least 0", world=world)
                    self.assertEqual(holds, want, said)

    def log(self, c, *rows):
        """(방향, 사건, 인자) 의 줄로 로그 x.jsonl 을 쓰고 share_basket.goethe 와 대조한 결과의 오류 코드들."""
        c.write("x.jsonl", "".join(json.dumps({"v": 2, "seq": i, "t": i, "dir": way, "event": event, "args": args}) + "\n"
                                   for i, (way, event, args) in enumerate(rows)))
        res = c.run("monitor", "share_basket.goethe", c.path("x.jsonl"), "--world", "small.world")
        return [d["code"] for d in res["diagnostics"] if d["severity"] == "error"]

    def held(self, basket, item):
        """꾸러미 하나의 신청과 그것이 요구하는 출력."""
        who = {"basket": basket}
        return [("in", "Submit", who), ("out", "ItemHeld", {**who, "line": {"item": item, "quantity": 1}}), ("out", "PickupNotice", who)]

    def given(self, basket, item):
        who = {"basket": basket}
        line = {**who, "line": {"item": item, "quantity": 1}}
        return [("in", "Collect", who), ("out", "ItemFreed", line), ("out", "ItemGiven", line)]

    def test_17_an_assumption_counts_for_each_subject(self):
        """Collect 는 꾸러미마다 그 꾸러미의 알림 뒤에만, 한 번까지다. 다른 꾸러미의 알림은 치지 않는다. 타이머도 같다."""
        c = Copy(self, BASKET, CH10)
        self.assertIn("Collect: only after PickupNotice, at most 1 in total", read(c.path("share_basket.goethe")))
        both = self.held("b2", "rice") + self.held("b3", "beans")
        self.assertEqual(self.log(c, *both, *self.given("b2", "rice"), *self.given("b3", "beans")), [])
        alarm = [("in", "Collect", {"basket": "b3"}), ("out", "Alarm", {"basket": "b3"})]
        self.assertEqual(self.log(c, *self.held("b2", "rice"), *alarm), ["assumption-broken"])
        # 타이머 T1 도 같다
        late = {b: [("in", "PickupExpired", {"basket": b}), ("out", "ItemFreed", {"basket": b, "line": {"item": item, "quantity": 1}})]
                for b, item in (("b2", "rice"), ("b3", "beans"))}
        self.assertEqual(self.log(c, *both, *late["b2"], *late["b3"]), [])
        early = [("in", "PickupExpired", {"basket": "b3"}), ("out", "Alarm", {"basket": "b3"})]
        self.assertEqual(self.log(c, *self.held("b2", "rice"), *early), ["assumption-broken"])

    def test_18_without_drop_the_row_runs_too(self):
        """둘째 Fix 는 A1 을 깬다. drop 이 없으면 행 2 도 따라 Dim 이 되고, 있으면 Bright 그대로다."""
        impl = """class Service:
    def __init__(self, world):
        self.state, self.n = {x: "Dim" for x in world["entities"]["Lamp"]}, {}

    def handle(self, event, lamp, **values):
        seen, self.n[event, lamp] = self.n.get((event, lamp), 0), self.n.get((event, lamp), 0) + 1
        if event == "Go":
            self.state[lamp] = "Bright"
            return [("Out", lamp)]
        broken = seen or not self.n.get(("Go", lamp))
        if event == "Fix" and not (broken and DROP):
            self.state[lamp] = "Dim"
        elif event == "Fix":
            self.n[event, lamp] = seen
        return [{"Fix": ("Alarm", lamp), "Call": ("Buzz", lamp), "Knock": ("Bell", lamp)}[event]] if broken else []

    def observe(self):
        return {"Lamp.state": dict(self.state)}
"""
        for written in (False, True):
            for done in (False, True):
                with self.subTest(written=written, done=done):
                    c = Copy(self, os.listdir(ALARM), ALARM)
                    c.edit("mend_lamp.goethe", "  | 2 | Dim, Bright | Fix   | ignored |", "  | 2 | Dim, Bright | Fix   | any  | Dim    | nothing | nothing |")
                    if written:
                        c.edit("mend_lamp.goethe", "emit Alarm", "drop, emit Alarm")
                    c.write("impl.py", impl.replace("DROP", str(done)))
                    code, out, err = shell(c, "test", "mend_lamp.goethe", "--impl", "impl.py", "--world", "hall.world")
                    self.assertEqual(code, int(written != done), out + err)

    def test_18_an_impossible_row_has_nothing_to_follow(self):
        """Draft 에서 온 Collect 는 A1 을 깬다. 그 칸은 impossible 이라, drop 이 없어도 경보만 나가고 꾸러미는 Draft 그대로여서 신청이 통한다(47-1)."""
        c = Copy(self, BASKET, CH10).edit("share_basket.goethe", "if broken: drop, emit Alarm\n      requires monitored", "if broken: emit Alarm\n      requires monitored")
        self.assertIn("| impossible since A1, T1 |", read(c.path("share_basket.goethe")))
        self.assertEqual(c.check("share_basket.goethe")["exit"], 0)
        early = [("in", "Collect", {"basket": "b2"}), ("out", "Alarm", {"basket": "b2"})]
        self.assertEqual(self.log(c, *early, *self.held("b2", "rice")), ["assumption-broken"])
        self.assertEqual(self.log(c, early[0], *self.held("b2", "rice")), ["assumption-broken", "missing-output"])

    def test_19_the_values_an_alarm_carries_are_not_compared(self):
        """if broken 의 경보는 대상만 견준다. 로그와 어댑터의 답에서는 level 이 1이든 3이든 같고, 대상이 다르면 다르다(C-105, 45-2).

        Python 클래스는 표가 값을 읽거나 싣는 기능에서만 값을 실은 경보를 낼 수 있다. 그 밖의 기능에서는 대상만 낸다
        (12장 4절, 46-3). 그 기능도 로그와 어댑터의 답은 값을 싣는다."""
        impl = """class Service:
    def __init__(self, world):
        self.state, self.n = {x: "Dim" for x in world["entities"]["Lamp"]}, {}

    def handle(self, event, lamp, **values):
        seen, self.n[event, lamp] = self.n.get((event, lamp), 0), self.n.get((event, lamp), 0) + 1
        if event == "Go":
            self.state[lamp] = "Bright"
            return [OUT]
        last = {"Fix": ("Alarm", ALARM), "Call": BUZZ, "Knock": ("Bell", lamp)}[event]
        return [last] if seen or not self.n.get(("Go", lamp)) else []

    def observe(self):
        return {"Lamp.state": dict(self.state)}
"""
        broken, other = ["assumption-broken"], ["assumption-broken", "unexpected-output", "missing-output"]
        for valued, who, level, want in ((True, "a", None, (0, broken)), (True, "a", 1, (0, broken)), (True, "a", 3, (0, broken)), (True, "b", 1, (1, other)),
                                         (False, "a", None, (0, broken)), (False, "a", 1, (1, broken)), (False, "a", 3, (1, broken)), (False, "b", None, (1, other))):
            with self.subTest(valued=valued, who=who, level=level):
                c, more = Copy(self, os.listdir(ALARM), ALARM), {"level": 1} if valued else {}
                if valued:
                    c.edit("lamps.goethe", "event Out(lamp)", "event Out(lamp, level: Level)").edit("mend_lamp.goethe", "Out()", "Out(level: 1)")
                carried = "" if level is None else ', {"level": %d}' % level
                c.write("impl.py", impl.replace("ALARM", ("lamp" if who == "a" else '"b"') + carried).replace("BUZZ", '("Buzz", lamp, "r1")' if valued else '("Buzz", lamp)').replace(
                    "OUT", '("Out", lamp, {"level": 1})' if valued else '("Out", lamp)'))
                rows = [("in", "Go", "a", {}), ("out", "Out", "a", more), ("in", "Fix", "a", {}), ("in", "Fix", "a", {}), ("out", "Alarm", who, {"level": level or 2})]
                c.write("x.jsonl", "".join(json.dumps({"v": 2, "seq": i, "t": i, "dir": way, "event": event, "args": {"lamp": lamp, **args}}) + "\n"
                                           for i, (way, event, lamp, args) in enumerate(rows)))
                seen = c.run("monitor", "mend_lamp.goethe", c.path("x.jsonl"), "--world", "hall.world")
                code, out, err = shell(c, "test", "mend_lamp.goethe", "--impl", "impl.py", "--world", "hall.world")
                self.assertNotEqual(code, 2, out + err)
                self.assertEqual((code, [d["code"] for d in seen["diagnostics"] if d["severity"] == "error"]), want, out + err)

    def test_19_an_adapter_carries_any_value(self):
        """표가 값을 쓰지 않는 기능의 어댑터도 경보에 선언한 값을 싣고, 그 값이 무엇이든 답이 같다."""
        program = """#!%s
import json, sys
for text in sys.stdin:
    ask = json.loads(text)
    answer = {"v": 2, "op": ask["op"]}
    if ask["op"] == "reset":
        state, n = {x: "Dim" for x in ask["world"]["Lamp"]}, {}
    elif ask["op"] == "handle":
        got, out = ask["record"], []
        event, lamp = got["event"], got["args"]["lamp"]
        n[event, lamp] = n.get((event, lamp), 0) + 1
        if event == "Go":
            state[lamp] = "Bright"
            out = [("Out", {})]
        elif n[event, lamp] > 1 or not n.get(("Go", lamp)):
            out = [{"Fix": ("Alarm", {"level": %d}), "Call": ("Buzz", {"room": "r1"}), "Knock": ("Bell", {})}[event]]
        answer["records"] = [{"v": 2, "seq": got["seq"] + k, "t": got["t"], "dir": "out", "event": e, "args": {"lamp": lamp, **more}}
                             for k, (e, more) in enumerate(out, 1)]
    else:
        answer["state"] = {"Lamp.state": state}
    print(json.dumps(answer), flush=True)
"""
        for level in (1, 3):
            with self.subTest(level=level):
                c = Copy(self, os.listdir(ALARM), ALARM).edit("lamps.goethe", "event Bell(room, lamp)", "event Bell(lamp)")
                c.write("lamp_adapter", program % (sys.executable, level))
                os.chmod(c.path("lamp_adapter"), 0o755)
                code, out, err = shell(c, "test", "mend_lamp.goethe", "--impl", "lamp_adapter", "--world", "hall.world", "--walks", "20")
                self.assertEqual(code, 0, out + err)

    def test_20_a_limit_is_for_the_place_that_holds_a_value(self):
        """음수가 되는 뺄셈을 비교에만 쓰면 근거가 없어도 되고, Count 를 내는 정의의 결과이면 막힌다."""
        less = "shelf.set_aside - shelf.on_hand"
        c = Copy(self, BASKET, CH10)
        c.edit("share_basket.goethe", "  I4  for every basket", f"  I6  for every shelf in shelfs: ({less}) at most 0\n      requires checked\n  I4  for every basket")
        res = c.check("share_basket.goethe")
        self.assertEqual(res["exit"], 0, messages(res))
        c.edit("share_basket.goethe", f"({less}) at most 0", "over(shelf: shelf) at most 0")
        c.append("pantry.goethe", f"\ndefine over(shelf) : Count\n  is {less}\n")
        self.assertNotEqual(c.check("share_basket.goethe")["exit"], 0)
        # 사건이 싣는 값도 담는 자리다. 표가 내는 값은 check 가, 로그에 실린 값은 monitor 가 본다
        res = self.bank("w1.savings equals 300", feature=SAVE.replace("left: wallet.checking", "left: wallet.checking + 1"))
        self.assertEqual(res["exit"], 1, messages(res))
        self.assertIn(("negative-reached", "reactions"), [(d["code"], d["location"]["section"]) for d in res["diagnostics"]], messages(res))      # 예시의 충돌(결정 486)만으로 1 인 것이 아니다
        c = Copy(self, os.listdir(ALARM), ALARM)
        for level, want in ((3, 1), (9, 2)):
            rows = [("in", "Fix", {}), ("out", "Alarm", {"level": level})]
            c.write("x.jsonl", "".join(json.dumps({"v": 2, "seq": i, "t": i, "dir": way, "event": event, "args": {"lamp": "a", **args}}) + "\n"
                                       for i, (way, event, args) in enumerate(rows)))
            self.assertEqual(c.run("monitor", "mend_lamp.goethe", c.path("x.jsonl"), "--world", "hall.world")["exit"], want)

    def test_21_an_undeclared_type_holds_a_name(self):
        """Item 은 어디에도 선언하지 않았다. 이름끼리 같은지만 견주고, 크기를 견주면 읽지 못한다."""
        c = Copy(self, BASKET, CH10)
        self.assertNotIn("type Item", read(c.path("pantry.goethe")))
        world = "  shelf s1: item rice, on_hand 2\n  shelf rice: on_hand 2\n  basket b1: rice x 1\n"
        holds, said = self.basket("for every shelf in shelfs: shelf.item equals rice", world=world)
        self.assertTrue(holds, said)
        c.edit("share_basket.goethe", "  I4  for every basket", "  I6  for every shelf in shelfs: shelf.item at most shelf.item\n      requires checked\n  I4  for every basket")
        res = c.check("share_basket.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["expr-kind"]), messages(res))

    def test_21_only_a_field_and_a_definition_may_leave_it_undeclared(self):
        """자리마다 대어 본다(47-1). 선언하지 않은 이름은 필드와 정의의 결과에서만 이름 타입이고, Count 와 integer 는 거기에서도 읽지 못한다."""
        item, count = "define kept(shelf) : {}\n  is shelf.item\n", "  on_hand   : Count"
        for what, name, old, new, want in (
                ("필드", "pantry.goethe", "entity Shelf\n", "entity Shelf\n  maker     : Maker\n", 0), ("정의의 결과", "pantry.goethe", "event Cancel(basket)", item.format("Item") + "\nevent Cancel(basket)", 0),
                ("받는 사건", "pantry.goethe", "event Cancel(basket)", "event Cancel(basket, item: Item)", 2), ("내보내는 사건", "pantry.goethe", "event Refused(basket)", "event Refused(basket, item: Item)", 2),
                ("받는 사건의 yes or no", "pantry.goethe", "event Cancel(basket)", "event Cancel(basket, loud: yes or no)", 0),
                ("쓰지 않는 사건", "pantry.goethe", "event Cancel(basket)", "event Other(basket, item: Item)\nevent Cancel(basket)", 2),
                ("필드의 Count", "pantry.goethe", count, "  on_hand   : Count_\n  spare     : integer", 2)):
            with self.subTest(what):
                res = Copy(self, BASKET, CH10).edit(name, old, new.replace("Count_", "Count")).check("share_basket.goethe")
                self.assertEqual(res["exit"], want, messages(res))
        for what, name, old, new, want in (
                ("그대로", "left.goethe", "(people: People,", "(people: People,", 0), ("함수의 입력", "left.goethe", "(people: People,", "(people: Folk,", 2), ("함수의 결과", "left.goethe", ") : Count,", ") : Sum,", 2),
                ("결정표의 입력", "place.goethe", "(kind: Kind,", "(kind: Sort,", 2), ("결정표의 결과", "place.goethe", ") : Spot,", ") : Where,", 2),
                ("결정표의 입력의 yes or no", "place.goethe", None, None, 0), ("타입을 적지 않은 입력(22)", "left.goethe", "(people: People,", "(people,", 2)):
            with self.subTest(what):
                c = Copy(self, ("left.goethe", "allowance.goethe", "place.goethe", "pantry.goethe", "small.world"), CH15)
                for a, b in ((old, new),) if old else (("(kind: Kind,", "(kind: yes or no,"), ("| Cold ", "| yes  "), ("  | 3 | Dry  |", "  | 3 | no   |"), ("  | 4 | Dry  |", "  | 4 | no   |"), ("equals Cold", "equals yes")):
                    c.edit(name, a, b)
                self.assertEqual(c.check(name)["exit"], want)

    def test_22_an_untyped_argument_is_the_entity_of_that_name(self):
        head, body = "define fits(basket) : yes or no\n  is for every line in basket.lines", "define fits({}) : yes or no\n  is for every line in {}.lines"
        for arg, name, want in (("basket", "basket", 0), ("basket: Basket", "basket", 0), ("b", "b", 2)):
            with self.subTest(argument=arg):
                c = Copy(self, BASKET, CH10).edit("pantry.goethe", head, body.format(arg, name))
                self.assertEqual(c.check("share_basket.goethe")["exit"], want)
        for arg, want in (("basket", 0), ("b", 2)):
            with self.subTest(event=arg):
                c = Copy(self, BASKET, CH10).edit("pantry.goethe", "event Cancel(basket)", f"event Cancel({arg})")
                self.assertEqual(c.check("share_basket.goethe")["exit"], want)

    def test_23_an_event_that_is_not_observed_is_not_its_own(self):
        """어휘에만 있는 Thanks 는 세면 0이고, 로그에 나와도 위반이 아니다. emitted 에 있는 Refused 는 위반이다."""
        more = ("event Alarm(basket)\n", "event Alarm(basket)\nevent Thanks(basket)\n")
        for n, want in ((0, True), (1, False)):
            holds, said = self.basket(f"(count of Thanks(b1)) equals {n}", vocab=more)
            self.assertEqual(holds, want, said)
        c = Copy(self, BASKET, CH10).edit("pantry.goethe", *more)
        for event, want in (("Thanks", []), ("Refused", ["unexpected-output"])):
            with self.subTest(event=event):
                self.assertEqual(self.log(c, *self.held("b2", "rice"), ("out", event, {"basket": "b2"})), want)
        # 효과가 있으면 그 효과가 바꾼 수는 반영한다: 쌀 둘이 Thanks 로 모두 떼어졌으면 b2 의 신청은 거절이라야 한다(47-1)
        taken = (more[0], more[1].replace("Thanks(basket)", "Thanks(basket, line)") + "  effect: shelf of line.item set_aside increases by line.quantity\n")
        c = Copy(self, BASKET, CH10).edit("pantry.goethe", *taken)
        thanks = ("out", "Thanks", {"basket": "b1", "line": {"item": "rice", "quantity": 1}})
        for n, want in ((1, []), (2, ["missing-output", "unexpected-output", "unexpected-output"])):
            with self.subTest(thanks=n):
                self.assertEqual(sorted(self.log(c, *[thanks] * n, *self.held("b2", "rice"))), want)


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

    def test_ten_principles_and_twenty_three_laws(self):
        self.assertEqual(re.findall(r"(?m)^\| \*\*(\d+)\. ", self.PRINCIPLES), [str(n) for n in range(1, 11)])
        self.assertEqual(re.findall(r"(?m)^\| (\d+) \| ", read(LAWS)), [str(n) for n in range(1, 24)])
        tests = [m for m in dir(LawTest) if re.match(r"test_\d+_", m)]
        self.assertEqual(sorted({int(m.split("_")[1]) for m in tests}), list(range(1, 24)))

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
