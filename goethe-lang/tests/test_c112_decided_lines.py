# -*- coding: utf-8 -*-
"""C-112 의 시험: 소유자가 2027-01-02 에 정한 둘. 예전에는 둘 다 말없이 받았다(평가 반복 58바퀴의 기록 3절).

1. 이름이 대소문자만 다른 두 엔티티는 어휘의 오류다(결정 501). 오류는 뒤의 선언을 가리키고 앞의 이름과 줄을 말한다.
2. 설명만 적는 문장에 이어 쓴 줄이 문장 번호처럼 시작하면 그 줄의 오류다(결정 502). 그 꼴이 아닌 글은 전처럼 설명이다.

  cd goethe-lang
  python3 -m unittest tests.test_c112_decided_lines
"""
import json
import os
import unittest

from tests.test_c42_review_fixes import codes, errors, one, read
from tests.test_c94_review_loop_32 import folder

DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
MAIN, VOCAB, WORLD = "pay_cart.goethe", "shop.goethe", "small.world"
SHELF, CART = "entity Shelf\n  held : Big\n\n", "entity Cart\n  state : one of Open, Paid\n  n     : Num (changes)\n\n"
OTHER = "entity {}\n  held : Num\n\n"
COMMANDS = (("check", MAIN), ("questions", MAIN), ("audit", MAIN), ("monitor", MAIN, "x.jsonl"))


class Base(unittest.TestCase):
    def shop(self, *edits):
        c = folder(self, "shop", "c112")
        for e in edits:
            c.edit(*e)
        return c.write("x.jsonl", json.dumps({"v": 2, "seq": 0, "t": 1, "dir": "in", "event": "Pay", "args": {"cart": "c1"}}) + "\n")

    def run_all(self, c):
        for cmd, *files in COMMANDS:
            with self.subTest(cmd):
                yield c.run(cmd, files[0], *(c.path(f) for f in files[1:]))


class EntityCaseTest(Base):
    def test_the_statement_passes(self):
        res = self.shop().check(MAIN)
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def only(self, res, name, before, line, at):
        d = one(self, res, "vocab-head")
        self.assertEqual((os.path.basename(d["location"]["file"]), d["location"]["line"]), (VOCAB, at))
        self.assertIn(f"엔티티 {name} 의 이름이 {line}행의 엔티티 {before} 와(과) 대소문자만 다릅니다", d["message"])

    def test_every_command_and_order(self):
        """대상이 아닌 엔티티(Shelf)와 표의 대상(Cart)에서, 앞뒤를 바꿔도 오류는 뒤의 선언의 것 하나다."""
        for block, name, twin in ((SHELF, "Shelf", "SHELF"), (SHELF, "Shelf", "shelf"), (CART, "Cart", "CART")):
            for first in (False, True):
                other = OTHER.format(twin)
                c = self.shop((VOCAB, block, other + block if first else block + other))
                lines = read(c.path(VOCAB)).split("\n")
                mine, its = lines.index(f"entity {name}") + 1, lines.index(f"entity {twin}") + 1
                for res in self.run_all(c):
                    with self.subTest((twin, first)):
                        self.only(res, *((name, twin, its, mine) if first else (twin, name, mine, its)))

    def test_each_later_one(self):
        """셋이면 둘째와 셋째가 모두 첫째를 말한다. 다른 선언의 오류도 함께 알리고, 어느 쪽인지 몰라 틀릴 수 있는 범위와 기능의 오류는 내지 않는다."""
        c = self.shop((VOCAB, SHELF, SHELF + OTHER.format("SHELF") + OTHER.format("shelf")), (VOCAB, "event Pay(cart)", "evnt Pay(cart)"))
        res = c.check(MAIN)
        self.assertEqual((res["exit"], codes(res)), (2, ["vocab-head"] * 3))
        self.assertEqual([("6행의 엔티티 Shelf" in d["message"], "evnt" in d["message"]) for d in errors(res)], [(True, False), (True, False), (False, True)])

    def test_the_same_name_is_still_twice(self):
        c = self.shop((VOCAB, SHELF, SHELF + SHELF))
        self.assertIn("entity Shelf 은(는) 이미 앞에 선언되었습니다", errors(c.check(MAIN))[0]["message"])

    def test_functions_and_decisions(self):
        for name in ("put_box.goethe", "big.goethe", "heavy.goethe"):
            with self.subTest(name):
                c = folder(self, "kinds", "c111")
                self.assertEqual(c.check(name)["exit"], 0)
                c.edit("boxes.goethe", "entity Box\n", "entity BOX\n  held : Count\n\nentity Box\n")
                self.assertIn("대소문자만 다릅니다", one(self, c.check(name), "vocab-head")["message"])

    def test_other_names_are_read_as_before(self):
        """한 글자라도 다르면 다른 이름이다. 엔티티가 아닌 선언의 이름은 적은 그대로 찾으므로 대소문자만 달라도 받는다."""
        for name in ("Shelfs", "Shelf2", "Shel_f"):
            with self.subTest(name):
                self.assertEqual(self.shop((VOCAB, SHELF, SHELF + OTHER.format(name))).check(MAIN)["exit"], 0)
        c = self.shop((VOCAB, "type Big", "type BIG is integer, between 0 and 1 inclusive\ntype Big"))
        self.assertEqual(c.check(MAIN)["exit"], 0)


class PluralTest(Base):
    """한 엔티티의 모음의 이름이 다른 엔티티의 소문자 이름인 것(Cart 의 carts 와 Carts). 막지 않는다. 뜻은 자리가 정하고 선언의 차례는 보지 않는다."""
    LAW = "for every cart in carts: (count of Told(cart)) at most 1"

    def both(self, law):
        got = []
        for block in (CART + OTHER.format("Carts"), OTHER.format("Carts") + CART):
            res = self.shop((VOCAB, CART, block), (WORLD, "  cart c1", "  carts d1: held 3\n  cart c1"), (MAIN, self.LAW, law)).check(MAIN)
            got.append((res["exit"], codes(res)))
        self.assertEqual(*got)
        return got[0]

    def test_the_place_decides(self):
        for law, want in ((self.LAW, (0, [])), ("for every x in carts: x.n at most 1", (0, [])), ("for every x in carts: x.held at most 2", (2, ["unknown-field"])),
                          ("for every x in cartss: x.held at most 3", (0, [])), ("for every x in cartss: x.held at most 2", (1, ["invariant-broken"]))):
            with self.subTest(law):
                self.assertEqual(self.both(law), want)


class NumberLikeTest(Base):
    # (절, 이어 쓸 앞 문장의 마지막 줄, 번호, 글자)
    TYPED, AFTER = "      is the price the clerk typed\n", "      is the price the clerk typed\n      requires assumed\n"
    PLACES = (("assumes", TYPED, "A2", "A"), ("assumes", AFTER, "A2", "A"), ("delegated", "  D1  the order in which carts are paid\n", "D1", "D"), ("outside", "  O1  refunds: the clerk\n", "O1", "O"))

    def with_line(self, before, line):
        return self.shop((MAIN, before, before + line + "\n"))

    def test_every_shape(self):
        for sec, before, last, x in self.PLACES:
            for word, line in ((f"{x}3", f"{x}3: the label printer is never offline"), (f"{x}3", f"{x}3:"), (f"{x}3", f"{x}3:\tthe label printer"), (f"{x}3", f"{x}3. the label printer"), (f"{x}3", f"{x}3"),
                               (f"{x.lower()}3", f"{x.lower()}3  the label printer"), (f"{x.lower()}3", f"{x.lower()}3: the label printer"), (f"{x.lower()}3", f"{x.lower()}3"), ("z10", "z10.")):
                for indent in ("  ", "      "):
                    with self.subTest((sec, line, indent)):
                        c = self.with_line(before, indent + line)
                        d = one(self, c.check(MAIN), "no-statement-id")
                        at = d["location"]
                        self.assertEqual((os.path.basename(at["file"]), at["line"], at["section"], at["statement"]), (MAIN, read(c.path(MAIN)).split("\n").index(indent + line) + 1, sec, last))
                        self.assertIn(f"{last} 의 설명에 이어 쓴 줄이 문장 번호처럼 시작합니다: {line!r}", d["message"])
                        self.assertIn(f"다음 문장이면 '{word.upper()}  <글>'", d["message"])
                        self.assertIn(f"설명이면 줄이 {word} (으)로 시작하지 않게 줄을 바꿔 적습니다", d["message"])

    def test_every_command(self):
        for res in self.run_all(self.with_line(self.AFTER, "  A3: the label printer is never offline")):
            one(self, res, "no-statement-id")

    def test_what_the_message_says_works(self):
        """다음 문장으로 고치면 audit 이 그 번호를 적고, 줄을 바꿔 적으면 설명이다."""
        for line, listed in (("  A3  opaque: the label printer is never offline", True), ("      the note on A3: the label printer", False)):
            with self.subTest(line):
                c = self.with_line(self.AFTER, line)
                self.assertEqual(c.check(MAIN)["exit"], 0)
                self.assertEqual("A3" in [d["location"]["statement"] for d in errors(c.run("audit", MAIN)) if d["code"] == "requires-empty"], listed)

    def test_other_text_is_still_the_description(self):
        """막는 것은 결정 502 의 꼴뿐이다."""
        for sec, before, _, x in self.PLACES:
            for line in ("v2.0 of the price list", "a4:b7", f"{x}3:the label printer", f"{x}3.the label printer", f"({x}3) the label printer", "3: the label printer", "3", f"{x.lower()}3 the label printer", f"{x}3b: the label printer", "AB3: the label printer", "the label printer, see A3:", "-- A3: the label printer"):
                with self.subTest((sec, line)):
                    self.assertEqual(self.with_line(before, "      " + line).check(MAIN)["exit"], 0)

    def test_the_other_sections_are_as_before(self):
        """식을 적는 문장에서는 그런 줄이 전부터 읽지 못하는 식이다."""
        law = "(count of Told(cart)) at most 1\n"
        for line in ("I2: for every cart in carts: cart.n at most 3", "i2  for every cart in carts: cart.n at most 3", "I2"):
            with self.subTest(line):
                res = self.shop((MAIN, law, law + "  " + line + "\n")).check(MAIN)
                self.assertEqual(res["exit"], 2)
                self.assertNotIn("no-statement-id", codes(res))

    def test_the_first_line_of_a_section(self):
        d = one(self, self.shop((MAIN, "  O1  refunds", "  o1  refunds")).check(MAIN), "no-statement-id")
        self.assertIn("문장 번호 없이 시작한 줄: o1  refunds: the clerk", d["message"])


class GuideTest(unittest.TestCase):
    def test_the_guides(self):
        for name, wants in (("language/02-vocabulary.md", ("이름이 대소문자만 다른 두 엔티티",)), ("language/04-feature-file.md", ("문장 번호처럼 시작",)),
                            ("language/appendix-b-words.md", ("대소문자만 다른 이름",)), ("language/appendix-d-limits.md", ("이름이 대소문자만 다른 두 엔티티(2장 3절)", "문장 번호처럼 시작하는 이어 쓴 줄(4장 3절)")),
                            ("guide-ai.md", ("결정 501", "결정 502")), ("cheatsheet.md", ("대소문자만 다른", "문장 번호처럼 시작"))):
            text = read(os.path.join(DOCS, name))
            for want in wants:
                with self.subTest((name, want)):
                    self.assertIn(want, text)


if __name__ == "__main__":
    unittest.main()
