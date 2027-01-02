# -*- coding: utf-8 -*-
"""C-111 의 시험: 평가 반복 58바퀴의 되돌림 하나(58-1). 들여 쓴 vocabulary 줄을 말없이 버리지 않는다.

1. 어휘 파일의 첫 줄이 들여 쓰였으면 어느 명령이든 그 줄을 가리키는 오류 하나만 내고 종료 코드 2다.
2. 진술, 어휘, 범위의 줄마다 들여쓰기를 바꾸거나 앞에 글을 끼우면, 전과 같은 답이거나 통과하지 않는다. 같은 답인 곳은 여기에 적은 곳뿐이다.
3. 지금도 말없이 넘기는 둘은 부록 라 4절에 적은 대로다.

  cd goethe-lang
  python3 -m unittest tests.test_c111_review_loop_58
"""
import json
import os
import unittest

from tests.test_c42_review_fixes import codes, errors, one, read
from tests.test_c94_review_loop_32 import folder

DOCS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
BLANKS = {"빈칸 하나": " ", "빈칸 둘": "  ", "탭": "\t", "폼피드": "\f", "전각 빈칸": "\u3000", "줄바꿈하지 않는 빈칸": "\xa0"}
DOES = (("pay_cart.goethe", "| nothing | Told(k: 7)", "| cart.n becomes 2 | Told(k: 2)"), ("pay_cart.goethe", "Cart.state\n\n", "Cart.state, Cart.n\n\n"))
EFFECT = (("shop.goethe", "entity Cart", "entity Till\n  held : Num (changes)\n\nentity Cart\n  till  : Till"),
          ("shop.goethe", "k: Num)", "k: Num)\n  effect: cart.till.held increases by 1"), ("small.world", "  cart c1: n 1", "  till t1: held 0\n  cart c1: till t1, n 1"),
          ("pay_cart.goethe", "Cart.state\n\n", "Cart.state, Till.held\n\n"), ("pay_cart.goethe", "Told(k: 7)", "Told(k: 2)"))
LOG = "\n".join(json.dumps({"v": 2, "seq": i, "t": i + 1, "dir": way, "event": event, "args": args})
                for i, (way, event, args) in enumerate((("in", "Pay", {"cart": "c1"}), ("out", "Told", {"cart": "c1", "k": 2})))) + "\n"


class VocabularyLineTest(unittest.TestCase):
    def shop(self, blank="", edits=()):
        """고정 자료의 어휘는 첫 줄이 들여 쓰여 있다. 그 빈칸을 blank 로 바꾼다."""
        c = folder(self, "indent", "c111")
        c.write("shop.goethe", blank + read(c.path("shop.goethe")).lstrip())
        for name, old, new in edits:
            c.edit(name, old, new)
        return c.write("x.jsonl", LOG)

    def only(self, res, file="shop.goethe"):
        d = one(self, res, "vocabulary-form")
        self.assertEqual((os.path.basename(d["location"]["file"]), d["location"]["line"]), (file, 1))
        self.assertIn("줄의 맨 앞에서 시작합니다. 앞의 빈칸을 지웁니다: vocabulary ", d["message"])

    def test_every_blank(self):
        for name, blank in BLANKS.items():
            for edits in ((), DOES, EFFECT):
                for cmd in (("check",), ("questions",), ("audit",), ("monitor", "x.jsonl")):
                    with self.subTest((name, len(edits), cmd[0])):
                        c = self.shop(blank, edits)
                        self.only(c.run(cmd[0], "pay_cart.goethe", *(c.path(x) for x in cmd[1:])))

    def test_without_the_blank(self):
        """예전에는 들여 쓰면 첫째가 통과했고(0) 둘째가 Traceback 이었고 셋째가 효과의 줄을 탓했다."""
        for edits, want in (((), ["no-basis", "negative-reached", "vacuous", "vacuous"]), (DOES, []), (EFFECT, ["no-basis"])):
            with self.subTest(len(edits)):
                self.assertEqual(codes(self.shop("", edits).check("pay_cart.goethe")), want)

    def test_functions_and_decisions(self):
        for blank in BLANKS.values():
            for name in ("put_box.goethe", "big.goethe", "heavy.goethe"):
                with self.subTest((blank, name)):
                    c = folder(self, "kinds", "c111")
                    self.assertEqual(c.check(name)["exit"], 0)
                    self.only(c.write("boxes.goethe", blank + read(c.path("boxes.goethe"))).check(name), "boxes.goethe")

    def test_the_line_is_the_only_error(self):
        """뒤의 줄이 틀렸어도 그 줄부터 알린다. 빈칸을 지우면 뒤의 오류가 난다."""
        edits = (("shop.goethe", "event Pay(cart)", "evnt Pay(cart)"), ("shop.goethe", "  state : one of", "  state : one off"))
        self.only(self.shop(" ", edits).check("pay_cart.goethe"))
        self.assertNotIn("vocabulary-form", codes(self.shop("", edits).check("pay_cart.goethe")))


class EveryLineTest(unittest.TestCase):
    """줄 하나를 들여 쓰거나 내어 쓰거나 그 앞에 글을 끼운다. 통과하는 진술에 쓰레기를 더해도 통과하면 그 글은 말없이 버려진 것이다."""
    FILES = {"boxes.goethe": "put_box.goethe", "put_box.goethe": "put_box.goethe", "small.world": "put_box.goethe", "big.goethe": "big.goethe", "heavy.goethe": "heavy.goethe"}
    # 전과 같은 답인 곳. 빈 줄과 주석은 어디서나 그렇다. 끼운 글은 없다
    SAME = {"들여 씀": {("big.goethe", "function"), ("heavy.goethe", "decision"), ("small.world", "world")}, "내어 씀": {("small.world", "shelf"), ("small.world", "box"), ("small.world", "values")}}

    def forms(self, lines, i):
        yield "들여 씀", lines[:i] + ["  " + lines[i]] + lines[i + 1:]
        if lines[i][:1].isspace():
            yield "내어 씀", lines[:i] + [lines[i].lstrip()] + lines[i + 1:]
        for junk in ("  zzz qqq", "zzz qqq"):
            yield "끼움", lines[:i] + [junk] + lines[i:]

    def test_nothing_is_dropped_in_silence(self):
        same = {"들여 씀": set(), "내어 씀": set(), "끼움": set()}
        for name, run in self.FILES.items():
            c = folder(self, "kinds", "c111")
            text = read(c.path(name))
            base = c.check(run)
            self.assertEqual(base["exit"], 0)
            lines = text.rstrip("\n").split("\n")
            for i, ln in enumerate(lines):
                if not ln.strip() or ln.startswith("--"):
                    continue
                for how, made in self.forms(lines, i):
                    with self.subTest((name, i + 1, how)):
                        res = c.write(name, "\n".join(made) + "\n").check(run)
                        self.assertNotIn("internal-error", codes(res))
                        self.assertIn(res["exit"], (0, 1, 2))
                        if res["exit"]:
                            self.assertTrue(errors(res))
                        elif how != "들여 씀" or not ln[:1].isspace():     # 들여 쓴 줄을 더 들여 쓴 것은 같은 글이다
                            self.assertEqual(res["summary"], base["summary"])
                            same[how].add((name, ln.split()[0]))
            c.write(name, text)
        self.assertEqual(same, dict(self.SAME, **{"끼움": set()}))


class LimitsTest(unittest.TestCase):
    """부록 라 4절에 적은, 지금도 말없이 넘기는 둘. 막을지는 정하지 않았다(PR 의 남은 질문). 막으면 부록의 글도 고친다."""

    def shop(self, *edits):
        c = folder(self, "indent", "c111")
        c.write("shop.goethe", read(c.path("shop.goethe")).lstrip())
        for name, old, new in (("pay_cart.goethe", "Told(k: 7)", "Told(k: 2)"), *edits):
            c.edit(name, old, new)
        return c

    def test_a_number_written_wrong_in_free_text(self):
        none = {"assumes": "assumes\n  none", "delegated": "delegated\n  none", "outside": "outside\n  none"}
        text = {"assumes": "assumes\n  A1  opaque: the clock is right\n", "delegated": "delegated\n  D1  the price\n", "outside": "outside\n  O1  the refund\n"}
        for sec, letter in (("assumes", "A"), ("delegated", "D"), ("outside", "O")):
            for line in (f"{letter}2: opaque: more", f"{letter.lower()}2  opaque: more", f"{letter}2"):
                with self.subTest((sec, line)):
                    res = self.shop(("pay_cart.goethe", none[sec], text[sec] + "  " + line)).check("pay_cart.goethe")
                    self.assertEqual((res["exit"], codes(res)), (0, []))
        for line in ("I2: for every cart in carts: cart.n at most 3", "i2  for every cart in carts: cart.n at most 3", "I2"):
            with self.subTest(line):
                law = "(count of Told(cart)) at most 1"
                self.assertEqual(self.shop(("pay_cart.goethe", law, f"{law}\n  {line}")).check("pay_cart.goethe")["exit"], 2)

    def test_two_entities_that_differ_in_case(self):
        big = "type Big is integer, between 0 and 9 inclusive\n\n"
        shelf, other = "entity Shelf\n  held : Num\n\n", "entity SHELF\n  held : Big\n\n"
        for first, second, want in ((shelf, other, 0), (other, shelf, 2)):      # 범위의 7 은 Num 밖이고 Big 안이다
            with self.subTest(second):
                c = self.shop(("shop.goethe", "entity Cart", big + first + second + "entity Cart"), ("small.world", "  cart c1", "  shelf s1: held 7\n  cart c1"))
                self.assertEqual(c.check("pay_cart.goethe")["exit"], want)

    def test_the_guide(self):
        text = read(os.path.join(DOCS, "language", "appendix-d-limits.md"))
        for want in ("번호를 잘못 적은 다음 문장(`A3:`, `d2`, 글 없이 번호만)은 앞 문장의 글에 이어 붙고", "범위 파일과 식의 `shelf`는 뒤에 선언한 것이고", "들여 쓴 `vocabulary` 줄(2장 7절)"):
            self.assertIn(want, text)


if __name__ == "__main__":
    unittest.main()
