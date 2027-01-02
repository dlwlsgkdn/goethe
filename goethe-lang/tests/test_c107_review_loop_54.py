# -*- coding: utf-8 -*-
"""C-107 의 시험: 평가 반복 54바퀴의 발견 셋과 C-106 이 넘긴 이웃 하나.

1. 'if' 와 'broken' 사이가 빈칸 하나가 아닌 글(54-1, 결정 496). opaque 가정에서는 적은 동작이, delegated 와 outside 에서는 결정 361의 오류가 말없이
   사라지고 설명이 되었다.
2. 이름만 바뀐 것을 diff 가 글자까지 같은 두 줄로 보이던 것(54-2). 두 글이 같을 때만 인자의 이름을 붙인다.
3. 타입이 다른 값을 돌려준 구현에서 test 의 두 글이 같던 것(54-3).
4. 인자를 적지 않고 선언한 사건과 어휘에 선언하지 않은 사건을 대상이 아닌 개체로 세던 것(결정 497).
자료는 fixtures/c107 의 named, sized 와 fixtures/c106 의 answers, tallied 다.

  cd goethe-lang
  python3 -m unittest tests.test_c107_review_loop_54
"""
import unittest

from tests.test_c105_review_loop_44 import two_versions
from tests.test_c106_answers import Answers
from tests.test_c106_review_loop_51 import Shop
from tests.test_c42_review_fixes import codes, read
from tests.test_c94_review_loop_32 import folder
from goethe_lang.fmt import describe_pair, fmt_named
from goethe_lang.impl import place_kinds, shown, told
from goethe_lang.ir import NV
from goethe_lang.model import Model
from goethe_lang.syntax import load

WIDE = ("if  broken", "if\tbroken", "if   broken", "if \t broken", "if\u00a0broken", "if\u3000broken")


class BlankTest(Answers):
    """54-1. same.goethe 는 설명에 이어 적은 것, apart.goethe 는 다음 줄에 바르게 적은 것이다."""
    WORLDS = {}
    LINE, SAID = "      if broken: emit Odd\n", "opaque: the clerk calls the owner if broken"

    def put(self, old, new, want, feature="apart.goethe"):
        with self.subTest(new):
            self.setUp()
            self.c.edit(feature, old, new)
            self.assertEqual(self.said(feature), want)
            return self.on("check", feature)

    def test_the_line_below(self):
        """바른 자리에 적은 줄. 그 줄의 오류 하나이고, 메시지가 말한 대로 고치면 읽힌다."""
        for words in WIDE:
            for rest in (": emit Odd", " : emit Odd", " emit Odd"):
                res = self.put(self.LINE, f"      {words}{rest}\n", (2, [("assumption-form", 6, "broken-blank")]))
                d = res["errors"][0]
                self.assertEqual((d["params"]["broken"], d["location"]["statement"]), ("if broken" + rest, "A1"))
                self.assertIn(f"{'if broken' + rest!r} 처럼 빈칸 하나로 적습니다", d["message"])
                self.assertNotIn("다음 줄에", d["message"])
                self.put(self.LINE, f"      {d['params']['broken']}\n", (0, []))

    def test_the_rest_of_that_line_is_read(self):
        """그 줄을 if broken 줄로 읽어 두므로, 틀린 동작과 둘째 줄은 전처럼 함께 알린다."""
        self.put(self.LINE, "      if  broken: emit Odd loudly\n", (2, [("assumption-form", 6, "broken-blank"), ("broken-action", 5, "opaque")]))
        self.put(self.LINE, "      if  broken: emit Odd\n" + self.LINE, (2, [("assumption-form", 6, "broken-blank"), ("clause-twice", 7, "if-broken")]))

    def test_the_same_line(self):
        """설명에 이어 적은 것은 결정 493의 오류이고, 옮겨 적을 글은 빈칸 하나다."""
        for words in WIDE:
            for said, line in ((f"opaque: the clerk never sleeps; {words}: emit Odd", 5), (f"opaque: the clerk\n      never sleeps; {words} : emit Odd", 6)):
                res = self.put(self.SAID, said, (2, [("assumption-form", line, "opaque-same-line")]))
                self.assertRegex(res["errors"][0]["params"]["broken"], r"^if broken ?: emit Odd$")

    def test_plain_words_are_still_a_description(self):
        for said in (self.SAID.replace("if b", "if  b"), "opaque: the gif  broken: still fine", "opaque: if  it is broken: call", "opaque: the clerk never sleeps"):
            self.put(self.SAID, said, (0, []))

    def test_other_spellings_are_left(self):
        """다른 글은 막지 않는다(기록에만 적었다). 행이 Odd 를 내보내지 않으므로 emitted 의 Odd 는 빠진 것이 된다."""
        for words in ("If broken", "ifbroken", "if-broken", "when broken"):
            with self.subTest(words):
                self.setUp()
                self.c.edit("apart.goethe", self.LINE, f"      {words}: emit Odd\n")
                res = self.on("check", "apart.goethe")
                self.assertEqual((res["exit"], codes(res)), (1, ["unused-emitted"]))

    def test_the_fixed_form(self):
        """고정된 꼴의 가정은 전에도 2였다. 이제 같은 글로 말한다."""
        self.NAME = "tallied"
        below, same = "total\n      if broken: drop", "total; {}: drop"
        for words in WIDE:
            self.put(below, f"total\n      {words}: drop", (2, [("assumption-form", 6, "broken-blank")]), "tally.goethe")
            res = self.put(below, same.format(words), (2, [("assumption-form", 5, "same-line")]), "tally.goethe")
            self.assertEqual(res["errors"][0]["params"]["broken"], "if broken: drop")

    def test_the_other_sections(self):
        """delegated 와 outside 의 그 줄은 결정 361의 오류다. 글에 이어 적은 것은 전처럼 보지 않는다(결정 493의 3)."""
        for section in ("delegated", "outside"):
            for words in ("if broken", *WIDE):
                line = read(self.c.path("apart.goethe")).split("\n").index(section) + 3
                self.put(f"{section}\n  none", f"{section}\n  X1  the order of the lamps\n      {words}: emit Odd", (2, [("clause-unread", line, f"{section}-if-broken")]))
            self.put(f"{section}\n  none", f"{section}\n  X1  the order of the lamps; if  broken: any", (0, []))

    def test_the_sections_with_a_form(self):
        """불변식, 기한, 예시에서는 전에도 2였다(식과 사건열의 오류)."""
        self.NAME = "tallied"
        for old, line, form in (("(count of Told(line)) at most 1\n", 23, "always"), ("(count of Told(line)) at least 1\n", 27, "within"), ("(count of Told(p)) equals 1\n", 32, "examples")):
            for words in ("if broken", "if  broken"):
                self.put(old, f"{old}      {words}: drop\n", (2, [("clause-unread", line, f"{form}-if-broken")]), "tally.goethe")

    def test_requires_has_no_such_gap(self):
        """같은 글의 다른 부속 절은 낱말이 하나라 뒤의 빈칸이 몇이든 읽는다."""
        for words in ("requires  assumed", "requires\tassumed", "requires :  assumed"):
            self.put("requires assumed", words, (0, []))


class CountTest(Answers):
    """이웃(결정 497). Tick 은 인자 없이 선언했고, Tock 은 어휘에 선언하지 않고 행이 내보낸다."""
    NAME, WORLDS = "tallied", {}
    ALWAYS, TOCK = "(count of Told(line)) at most 1", (("Asked, Packed\n", "Asked, Packed, Tock\n"), ("Packed(cart: line.cart) ", "Packed(cart: line.cart), Tock() "))
    PLACES = (("(count of Told(line)) less than 1", "(count of {}(line.cart)) less than 1", 16), (ALWAYS, "(count of {}(line.cart)) at most 1", 22),
              (ALWAYS, "whenever line.need more than 9: (count of {}(line.cart)) at most 1", 22), ("(count of Told(line)) at least 1\n", "(count of {}(line.cart)) at most 1\n", 26),
              ("(count of Told(p)) equals 1", "(count of {}(c)) equals 0", 31), ("for every line in lines: (count of Told(line)) at most 1", "for every cart in carts: (count of {}(cart)) at most 1", 22))

    def put(self, event, old, new, want):
        for world in ("one.world", "bare.world"):
            with self.subTest(new.format(event), event=event, world=world):
                self.WORLD = world
                self.setUp()
                self.c.edit("tally.goethe", old, new.format(event))
                if event == "Tick":
                    self.c.write("shop.goethe", read(self.c.path("shop.goethe")) + "\nevent Tick()\n")
                for a, b in self.TOCK if event == "Tock" else ():
                    self.c.edit("tally.goethe", a, b)
                res = self.on("check", "tally.goethe")
                self.assertEqual((res["exit"], [(d["code"], d["location"]["line"]) for d in res["errors"]]), want)
                if want[0]:
                    self.assertIn("은(는) count of 의 사건 인자가 될 수 없습니다", res["errors"][0]["message"])

    def test_another_entity(self):
        """인자를 적은 사건에서는 전부터 그랬다. 견주지 않는 자리(늘 거짓인 조건 뒤)에서도 같다."""
        for event in ("Told", "Tick", "Tock"):
            for old, new, line in self.PLACES:
                self.put(event, old, new, (2, [("expr-kind", line)]))

    def test_the_subject_is_still_counted(self):
        for event in ("Tick", "Tock"):
            for new in ("(count of {}(line)) at most 9", "(count of {}(line.cart.fav)) at most 9", "for every x in lines: (count of {}(x)) at most 9"):
                self.put(event, self.ALWAYS, new, (0, []))


class SameTextTest(unittest.TestCase):
    """54-2. 행은 카트의 항목마다 Did(line: x, shelf: cart.at, k: 1) 를 낸다. 범위의 항목은 Large x 2, 선반의 이름은 7 이다."""
    SHOP, ORDER, WORLD = "shop.goethe", "order.goethe", "one.world"
    KIND = (SHOP, "  size : Size", "  kind : Size")
    ROW = ((SHOP, "entity Line", "entity Row"), (SHOP, "list of Line", "list of Row"), (SHOP, "Did(cart, line,", "Did(cart, row,"), (ORDER, "Did(line: x", "Did(row: x"))
    SENT = "c1: seen 0 → 2, emits Did(c1, {})  (reactions #1)"

    def diff(self, *edits):
        each = {}
        for name, old, new in edits:
            each.setdefault(name, []).append((old, new))
        return two_versions(self, folder(self, "named", "c107"), self.ORDER, self.WORLD, each)

    def same(self, edits, before, after):
        with self.subTest(after):
            res = self.diff(*edits)
            self.assertEqual([(x["before"], x["after"]) for x in res["behaviour"]], [(self.SENT.format(before), self.SENT.format(after))])
            self.assertEqual((res["exit"], res["changed"]), (0, True))      # 판정은 전과 같다(결정 483의 4)

    def test_a_new_name_is_shown(self):
        was = "line: {size: Large, need: 2}, shelf: 7, k: 1"
        self.same([self.KIND], was, was.replace("size", "kind"))
        self.same(self.ROW, was, was.replace("line", "row"))

    def test_other_texts_stay(self):
        """두 글이 다르면 이름을 붙이지 않는다. 이름도 함께 바뀌었어도 그렇다."""
        k = (self.ORDER, "k: 1", "k: 3")
        self.same([k], "Large, 2, 7, k: 1", "Large, 2, 7, k: 3")
        self.same([self.KIND, k], "Large, 2, 7, k: 1", "Large, 2, 7, k: 3")
        self.same([(self.SHOP, "k: Num", "n: Num"), (self.ORDER, "k: 1", "n: 1")], "Large, 2, 7, k: 1", "Large, 2, 7, n: 1")

    def test_what_has_no_names(self):
        """이름을 붙일 수 없는 사건(경보처럼 대상만 낸 것, 어휘에 없는 사건)과 빈 목록은 전처럼 적는다."""
        c = folder(self, "named", "c107")
        vocab, feat, world = load(c.path(self.ORDER), c.path(self.WORLD))[:3]
        m = Model(vocab, feat, world)
        self.assertEqual(fmt_named(m, []), "nothing")
        self.assertEqual(fmt_named(m, [("Did", "c1"), ("Alarm", "c1")]), "Alarm(c1), Did(c1)")
        self.assertEqual(fmt_named(m, [("Did", "c1", "Large", 2, "7", NV("k", 1))]), "Did(c1, line: {size: Large, need: 2}, shelf: 7, k: 1)")
        st = m.initial()
        step = (m, st, m.step(st, "Go", "c1"), "c1")
        one, two = describe_pair(step, step)
        self.assertEqual((one, one), (two, self.SENT.format("line: {size: Large, need: 2}, shelf: 7, k: 1")))


class ReturnedTest(Shop):
    """54-3. 판정은 전과 같고(1), 진술이 요구하는 것과 구현이 한 것의 글이 갈린다."""
    WORLD, WANT = "one.world", "c1: seen 0 → 2, emits Did(c1, Large, 2, 7, k: 1)"
    LINE = 'LINE, SHELF, REST, SEEN = ("Large", 2), "7", {"k": 1}, 2'

    def setUp(self):
        self.c = folder(self, "named", "c107")

    def test_each_place(self):
        for old, new, actual in (('("Large", 2)', '("Large", "2")', 'Large, "2", 7, k: 1'), ('"7"', "7", "Large, 2, 수 7, k: 1"), ('"k": 1', '"k": "1"', 'Large, 2, 7, k: "1"'),
                                 ('("Large", 2)', '("Large, 2",)', '"Large, 2", 7, k: 1'), ('("Large", 2)', '("Large", 3)', "Large, 3, 7, k: 1"),
                                 ('("Large", 2)', '("Large", 2.5)', "Large, 2.5, 7, k: 1"), ('("Large", 2)', '("Large", None)', "Large, null, 7, k: 1"),
                                 ('("Large", 2)', '("Small", 2)', "Small, 2, 7, k: 1")):
            with self.subTest(new):
                self.setUp()
                self.c.edit("service.py", self.LINE, self.LINE.replace(old, new))
                d = self.wrong()
                self.assertEqual(d["actual"], f"c1: seen 0 → 2, emits Did(c1, {actual})")

    def wrong(self):
        res = self.on("test", "order.goethe", "--impl", self.c.path("service.py"), *self.SMALL)
        self.assertEqual(res["exit"], 1)
        d = res["mismatch"]["params"]
        self.assertTrue(d["expected"].startswith(self.WANT))
        self.assertNotEqual(d["actual"], self.WANT)
        return d

    def test_the_state_beside_the_events(self):
        """내보낸 사건이 다를 때 함께 적는 상태도 같다."""
        self.c.edit("service.py", self.LINE, self.LINE.replace('"Large"', '"Small"').replace("}, 2", '}, "2"'))
        self.assertEqual(self.wrong()["actual"], 'c1: seen 0 → "2", emits Did(c1, Small, 2, 7, k: 1)')

    def test_a_right_one(self):
        self.assertEqual(self.on("test", "order.goethe", "--impl", self.c.path("service.py"), *self.SMALL)["exit"], 0)

    def test_the_rule(self):
        for v, kind, want in ((2, "number", "2"), ("2", "number", '"2"'), (True, "number", "true"), ("Large", "word", "Large"), (7, "word", "수 7"), (-1, "word", "수 -1"), ("7", "word", "7"),
                              ("a b", "word", '"a b"'), ("", "word", '""'), (None, "word", "None (수나 글이 아닌 객체)"), ("7", None, '"7"'), (7, None, "7"), ("a", None, "a"), ("a, b", None, '"a, b"')):
            with self.subTest(v=v, kind=kind):
                self.assertEqual(told(v, kind), want)

    def test_places_without_a_type(self):
        """선언과 자리의 수가 다르면 대상 뒤의 타입을 모른다. 목록의 항목이기도 한 엔티티는 자리의 수로 가른다."""
        m = self.model("order.goethe")
        self.assertEqual([place_kinds(m, "Did", n) for n in (1, 2, 4)], [["word"], ["word", None], ["word", "word", "number", "word"]])
        self.assertEqual(place_kinds(m, "Did", 3), ["word"] * 3)            # line 을 인스턴스의 이름으로 읽는 꼴
        self.assertEqual(place_kinds(m, "Alarm", 2), ["word", None])
        self.assertEqual(shown([("Did", "c1", "Large", "2", "7", "x")], m), 'Did(c1, Large, "2", "7", x)')
        self.assertEqual(shown([("Did", 1), 3, [], ("Alarm",)], m), "3, Alarm(), Did(수 1), []")


class ReturnedNameTest(Shop):
    """54-3 을 함수에도 댄 것. 결과가 수이면 전부터 글을 따옴표로 적었다. 결과가 이름이면 거절의 글을 돌려준 것이 거절과 같은 글이었다."""
    WORLD = "one.world"

    def setUp(self):
        self.c = folder(self, "sized", "c107")

    def test_the_text_of_a_refusal(self):
        for old, new, want in (("raise Bad()", 'return "refused Bad"', ("refused Bad", '"refused Bad"')), ('"Small"', '"Small "', ("Small", '"Small "')),
                               ('"Small"', '"Large"', ("Small", "Large")), ('"Small"', "7", ("Small", "수 7"))):      # C-108: 이름 7 과 가른다(55-3)
            with self.subTest(new):
                self.setUp()
                self.c.edit("sized.py", old, new)
                res = self.on("test", "size.goethe", "--impl", self.c.path("sized.py"))
                d = res["mismatch"]["params"]
                self.assertEqual((res["exit"], d["expected"], d["actual"]), (1, *want))

    def test_a_right_one(self):
        self.assertEqual(self.on("test", "size.goethe", "--impl", self.c.path("sized.py"))["exit"], 0)


if __name__ == "__main__":
    unittest.main()
