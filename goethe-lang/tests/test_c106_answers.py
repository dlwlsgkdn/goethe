# -*- coding: utf-8 -*-
"""C-106 의 시험: 뜻 없이 받아들이던 세 글을 읽을 때의 오류로 막음(평가 반복 51바퀴의 남은 둘과 그 이웃 하나에 대한 사용자의 답).

1. 행의 emits 가 표의 대상을 적을 자리에 목록의 항목을 적은 것(결정 492). 항목에는 이름이 없어 누구의 사건인지 정해지지 않는다.
2. opaque 가정의 글에 이어 적은 'if broken:'(결정 493). 설명의 일부로 읽혀 적은 동작이 말없이 사라졌다.
3. count of 로 목록의 항목의 사건을 세는 것(결정 495). 항목에는 이름이 없어 누구의 사건을 셀지 정해지지 않는다.
앞의 둘은 예전에 check 가 통과하고 증거를 남겼다. 셋째는 돌 항목이 범위에 있으면 틀린 까닭으로 멈추고 없으면 통과했다. 자료는
fixtures/c106/answers 와 tallied 다.

  cd goethe-lang
  python3 -m unittest tests.test_c106_answers
"""
import unittest

from tests.test_c106_review_loop_51 import Shop
from tests.test_c42_review_fixes import read

SAME = "\ndefine same(line) : Line\n  is line\n"
AGAIN = "\ndefine again(one: Line) : Line\n  is same(line: one)\n"
FAV = "\ndefine best(cart) : Line\n  is cart.fav\n"


class Answers(Shop):
    NAME, WORLD = "answers", "one.world"

    def said(self, feature, command="check"):
        """(종료 코드, 오류마다 (코드, 줄, form))."""
        res = self.on(command, feature)
        return res["exit"], [(d["code"], d["location"]["line"], d["params"].get("form")) for d in res["errors"]]


class ItemTest(Answers):
    OLD = "for every x in line.cart.lines: Told(line: x)"
    ERROR = (2, [("row-emit", 14, None)])

    def send(self, emits, want, vocab=""):
        with self.subTest(emits):
            self.setUp()
            self.c.write("shop.goethe", read(self.c.path("shop.goethe")) + vocab)
            self.c.edit("item.goethe", self.OLD, emits)
            self.assertEqual(self.said("item.goethe"), want)

    def test_every_way_to_name_an_item(self):
        """필드의 목록, 모음의 목록, 받은 항목을 그대로 내는 정의(정의가 정의를 불러도)."""
        self.send(self.OLD, self.ERROR)
        self.send("for every x in lines of carts: Told(line: x)", self.ERROR)
        self.send("for every x in line.cart.lines: Told(line: same(line: x))", self.ERROR, SAME)
        self.send("for every x in line.cart.lines: Told(line: again(one: x))", self.ERROR, SAME + AGAIN)

    def test_an_instance_is_still_taken(self):
        for emits, vocab in (("Told()", ""), ("for every x in lines: Told(line: x)", ""), ("Told(line: line.cart.fav)", ""),
                             ("for every x in line.cart.lines: Told()", ""), ("for every x in line.cart.lines: Told(line: x.cart.fav)", ""),
                             ("for every x in lines: Told(line: same(line: x))", SAME), ("Told(line: same(line: line.cart.fav))", SAME),
                             ("for every x in line.cart.lines: Told(line: best(cart: x.cart))", FAV)):
            self.send(emits, (0, []), vocab)

    def test_an_item_in_another_place_is_still_taken(self):
        """대상이 아닌 엔티티의 자리에는 항목을 싣는다. 대상의 사건에는 항목의 값을 싣는다."""
        self.assertEqual(self.said("named.goethe"), (0, []))
        self.NAME = "roles"
        self.WORLD = "carts.world"
        self.setUp()
        self.assertEqual(self.said("listing.goethe"), (0, []))

    def test_each_row_and_each_event(self):
        self.c.edit("item.goethe", "| any  |", "| line.need at least 1 |")
        text = read(self.c.path("item.goethe"))
        row = next(l for l in text.split("\n") if l.startswith("  | 1 |"))
        self.c.write("item.goethe", text.replace(row, row + "\n" + row.replace("| 1 |", "| 2 |", 1).replace("at least 1", "less than 1")))
        self.assertEqual(self.said("item.goethe"), (2, [("row-emit", 14, None), ("row-emit", 15, None)]))

    def test_every_command_stops_there(self):
        for command in ("check", "expand", "questions", "audit"):
            with self.subTest(command):
                self.assertEqual(self.said("item.goethe", command), self.ERROR)

    def test_the_message_says_what_to_write(self):
        d = self.on("check", "item.goethe")["errors"][0]
        for words in ("Told: line 은(는) 행의 대상 Line", "x 은(는) 목록의 항목이라 이름이 없습니다", "'for every x in lines'", "line 을(를) 지우고"):
            self.assertIn(words, d["message"])
        self.assertEqual((d["location"]["section"], d["location"]["row"]), ("reactions", "1"))


class CountTest(Answers):
    """표의 대상이 Line 인 tally.goethe 는 count of 를 적을 수 있는 자리마다 맞는 글을 하나씩 적었다."""
    NAME, WORLDS, STATE = "tallied", {}, "state    : Line.need"
    EVERY = "for every x in line.cart.lines: "
    GUARD, DOES, SENDS = "(count of Told(line)) less than 1", "line.need becomes (count of Told(line)) since I1", "Told(n: (count of Told(line)) since I1)"
    AGAIN, EMITS = "| 3 | Again | any                               | nothing  ", "Packed(cart: line.cart)"
    ALWAYS, WITHIN, EXPECT = "(count of Told(line)) at most 1", "(count of Told(line)) at least 1\n", "(count of Told(p)) equals 1"

    def put(self, old, new, line=None, vocab="", var="x", event="Told", role="feature", state=STATE):
        """old 를 new 로 바꾼 진술. line 이 있으면 그 줄의 오류이고 없으면 통과한다. 돌 항목이 있는 범위와 없는 범위의 답이 같다."""
        got = []
        for world in ("one.world", "bare.world"):
            with self.subTest(new, world=world):
                self.WORLD = world
                self.setUp()
                self.c.edit("tally.goethe", old, new)
                self.c.edit("tally.goethe", self.STATE, state)
                self.c.write("shop.goethe", read(self.c.path("shop.goethe")) + vocab)
                res = self.on("check", "tally.goethe")
                if line is None:
                    self.assertEqual((res["exit"], res["errors"]), (0, []))
                    continue
                self.assertEqual([(d["code"], d["location"]["role"], d["location"]["line"]) for d in res["errors"]], [("expr-kind", role, line)])
                self.assertEqual(res["exit"], 2)
                got.append(res["errors"][0]["message"])
                for words in (f"은(는) 목록의 항목이라 이름이 없습니다. 누구의 {event} 을(를) 셀지", f"'for every {var} in lines'", "참조가 가리키는 개체"):
                    self.assertIn(words, got[-1])
        self.assertEqual(len(set(got)), 0 if line is None else 1)

    def test_every_place_that_counts(self):
        """행의 when, does(for every 안도), emits 의 값, 불변식, 기한, 예시의 expect."""
        self.put(self.GUARD, self.EVERY + "(count of Told(x)) less than 1", 16)
        self.put(self.DOES, "line.need becomes (sum of (count of Told(x)) for x in line.cart.lines) since I1", 16)
        self.put(self.AGAIN, "| 3 | Again | any | " + self.EVERY + "line.need increases by (count of Told(x)) since I1 ", 18)
        self.put(self.SENDS, self.EVERY + "Told(n: (count of Told(x)) since I1)", 16)
        self.put(self.ALWAYS, self.EVERY + "(count of Told(x)) at most 1", 22)
        self.put(self.WITHIN, self.EVERY + "(count of Told(x)) at least 1\n", 26)
        self.put(self.EXPECT, "for every x in p.cart.lines: (count of Told(x)) equals 1", 31)

    def test_the_effect_of_an_event(self):
        """어휘의 효과의 양에서도 같다. 오류는 어휘의 그 줄을 가리킨다."""
        self.put(self.EMITS, self.EMITS, 19, "  effect: cart.total increases by (sum of (count of Told(x)) for x in cart.lines)\n", role="vocabulary",
                 state=self.STATE + ", Cart.total")

    def test_every_way_to_reach_an_item(self):
        """모음의 목록, 겹친 목록, for some, sum of 와 그 where, 같은 이름으로 가린 대상, 받은 항목을 그대로 내는 정의(정의가 정의를 불러도)."""
        for new, more in (("for every x in lines of carts: (count of Told(x)) at most 1", {}),
                          (self.EVERY + "for every y in x.cart.lines: (count of Told(y)) at most 1", {"var": "y"}),
                          ("not (for some x in line.cart.lines: (count of Told(x)) at least 2)", {}),
                          ("(sum of (count of Told(x)) for x in line.cart.lines) at most 9", {}),
                          ("(sum of x.need for x in line.cart.lines where (count of Told(x)) at least 2) at most 9", {}),
                          ("for every line in line.cart.lines: (count of Told(line)) at most 1", {"var": "line"}),
                          (self.EVERY + "(count of Told(same(line: x))) at most 1", {"vocab": SAME}),
                          (self.EVERY + "(count of Told(again(one: x))) at most 1", {"vocab": SAME + AGAIN})):
            self.put(self.ALWAYS, new, 22, **more)
        self.put(self.EXPECT, "for every x in lines of carts: (count of Told(x)) equals 1", 31)

    def test_every_event(self):
        """받은 사건, 대상이 아닌 인자도 싣는 사건, 인자를 적지 않은 사건도 횟수는 대상의 인스턴스로 센다."""
        for event, vocab in (("Go", ""), ("Packed", ""), ("Tick", "\nevent Tick()\n")):
            self.put(self.ALWAYS, self.EVERY + f"(count of {event}(x)) at most 1", 22, vocab, event=event)

    def test_an_instance_is_still_counted(self):
        """대상, 범위의 개체를 도는 변수, 참조가 가리키는 개체(항목의 참조도), 개체를 내는 정의, 범위의 이름."""
        for new, vocab in (("(count of Told(line)) at most 1", ""), ("for every x in lines: (count of Told(x)) at most 1", ""),
                           ("(count of Told(line.cart.fav)) at most 1", ""), (self.EVERY + "(count of Told(x.cart.fav)) at most 1", ""),
                           (self.EVERY + "(x.need at most 9) and ((count of Told(line)) at most 1)", ""),
                           ("(sum of (count of Told(x)) for x in lines) at most 2", ""),
                           ("for every x in lines: (count of Told(same(line: x))) at most 1", SAME),
                           ("(count of Told(same(line: line.cart.fav))) at most 1", SAME),
                           (self.EVERY + "(count of Told(best(cart: x.cart))) at most 1", FAV)):
            self.put(self.ALWAYS, new, vocab=vocab)
        self.put(self.EXPECT, "for every x in lines: (count of Told(x)) at most 1")
        self.put(self.EXPECT, "(count of Told(p.cart.fav)) equals 1")

    def test_what_is_counted_is_the_named_one(self):
        """받아들인 글은 그 개체의 것을 센다. c 의 fav 는 p 이므로 q 의 불변식도 p 의 횟수를 본다."""
        self.c.edit("tally.goethe", self.EXPECT, "(count of Told(q.cart.fav)) equals 1")
        self.assertEqual(self.said("tally.goethe"), (0, []))
        self.c.edit("tally.goethe", "(count of Told(q.cart.fav)) equals 1", "(count of Told(q)) equals 1")
        self.assertEqual(self.on("check", "tally.goethe")["exit"], 1)

    def test_assumptions_and_timers_have_no_such_place(self):
        """가정과 타이머는 고정된 꼴이라 count of 를 적지 못한다. 전부터 그 꼴의 오류다."""
        for new, code in (("A1  Again: only after Told, " + self.EVERY + "(count of Told(x)) at most 2", "assumption-form"),
                          ("A1  Again: only after Told, (count of Told(line)) at most 2", "assumption-form")):
            with self.subTest(new):
                self.setUp()
                self.c.edit("tally.goethe", "A1  Again: only after Told, at most 2 in total", new)
                code_, errors = self.said("tally.goethe")
                self.assertEqual((code_, errors[0][:2]), (2, (code, 5)))

    def test_every_command_stops_there(self):
        log = self.c.write("x.jsonl", '{"at": "2027-01-02T00:00:00Z", "in": "Go", "line": "p"}\n').path("x.jsonl")
        for command, more in (("check", ()), ("expand", ()), ("questions", ()), ("audit", ()), ("monitor", (log,))):
            with self.subTest(command):
                res = self.on(command, "items.goethe", *more)
                self.assertEqual((res["exit"], [(d["code"], d["location"]["line"]) for d in res["errors"]]), (2, [("expr-kind", 24)]))


class OpaqueTest(Answers):
    SAID = "opaque: the clerk never sleeps; if broken: emit Odd"

    def text(self, said, want, line=5, below="      if broken: emit Odd\n"):
        with self.subTest(said):
            self.setUp()
            self.c.edit("same.goethe", self.SAID + "\n", said + "\n" + below)
            self.assertEqual(self.said("same.goethe"), (2, [("assumption-form", line, "opaque-same-line")]) if want else (0, []))

    def test_an_action_in_the_description(self):
        for said in (self.SAID, self.SAID.replace(";", ","), self.SAID.replace(";", ""), self.SAID.replace("broken:", "broken :"),
                     "opaque: if broken: emit Odd", "opaque: nobody knows what to do if broken: the owner decides"):
            self.text(said, True)
            self.text(said, True, below="")

    def test_a_line_that_goes_on(self):
        """설명을 다음 줄로 이어 쓴 것도 설명이다. 오류는 그 줄을 가리킨다."""
        self.text("opaque: the clerk\n      never sleeps; if broken: emit Odd", True, line=6)

    def test_words_without_the_colon(self):
        for said in ("opaque: the clerk calls the owner if broken", "opaque: if broken the clerk calls the owner",
                     "opaque: the clerk never sleeps; if broken emit Odd", "opaque: the gif broken: still fine",
                     "opaque: the clerk says: if it is broken, call", "opaque: the clerk never sleeps"):
            self.text(said, False)

    def test_what_the_message_says(self):
        """메시지가 적은 두 길을 그대로 따르면 읽힌다."""
        d = self.on("check", "same.goethe")["errors"][0]
        self.assertIn("가정의 다음 줄에 'if broken: emit Odd' 을(를) 따로 적고, 설명이면 콜론을 뺍니다", d["message"])
        self.assertEqual((d["params"]["broken"], d["location"]["statement"]), ("if broken: emit Odd", "A1"))
        self.text("opaque: the clerk never sleeps", False, below="      " + d["params"]["broken"] + "\n")
        self.text(self.SAID.replace("broken:", "broken"), False)

    def test_the_action_was_lost(self):
        """막은 까닭: 다음 줄에 적은 동작만 읽는다. 행이 내보내지 않는 사건이면 그 차이가 보인다."""
        self.assertEqual(self.said("apart.goethe"), (0, []))
        self.c.edit("apart.goethe", "      if broken: emit Odd\n", "")
        self.assertEqual(self.on("check", "apart.goethe")["exit"], 1)

    def test_the_other_places(self):
        """사람이 읽는 delegated 와 outside 의 글은 보지 않는다. 다른 가정의 같은 꼴은 test_c106_review_loop_51 이 본다."""
        self.c.edit("apart.goethe", "delegated\n  none", "delegated\n  D1  the order of the lamps; if broken: any")
        self.assertEqual(self.said("apart.goethe"), (0, []))


if __name__ == "__main__":
    unittest.main()
