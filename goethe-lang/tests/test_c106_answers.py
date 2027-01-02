# -*- coding: utf-8 -*-
"""C-106 의 시험: 뜻 없이 받아들이던 두 글을 읽을 때의 오류로 막음(평가 반복 51바퀴의 남은 둘에 대한 사용자의 답).

1. 행의 emits 가 표의 대상을 적을 자리에 목록의 항목을 적은 것(결정 492). 항목에는 이름이 없어 누구의 사건인지 정해지지 않는다.
2. opaque 가정의 글에 이어 적은 'if broken:'(결정 493). 설명의 일부로 읽혀 적은 동작이 말없이 사라졌다.
둘 다 예전에는 check 가 통과하고 증거를 남겼다. 자료는 fixtures/c106/answers 다.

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
