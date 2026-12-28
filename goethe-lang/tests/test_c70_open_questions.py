# -*- coding: utf-8 -*-
"""C-70 의 시험. PR #232(C-67)가 남긴 질문 여섯과 검토가 찾은 하나를 고친 것이다(결정 383~387).

  cd goethe-lang
  python3 -m unittest tests.test_c70_open_questions

출력째로 지키는 것은 적합성 사례 c70-* 이다. 연습 9 의 고칠 자리(결정 388)는 goethe-playground/press/test_press.py 가 본다.
"""
import os
import re
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, read
from tests.test_c61_review_fixes import EXAMPLES, copy, messages
from tests.test_c63_review_fixes import FIX
from tests.test_c66_review_loop_18 import ORDER, found

from goethe_lang.expr import DEEPEST

C67, C70 = os.path.join(FIX, "c67"), os.path.join(FIX, "c70")
PLACE, VOCAB, WORLD = ORDER
PARCEL = ("parcel_fee.goethe", "parcel.goethe", "parcel.world")


class Order(unittest.TestCase):
    """주문 접수 예제에서 한 곳을 바꾼 사본."""

    def setUp(self):
        self.text, self.vocab = (read(os.path.join(conformance.PROTOTYPE, n)) for n in (PLACE, VOCAB))
        self.approval = self.text.split("\n")[1] + "\n"

    def put(self, old, new, name=PLACE):
        c = Copy(self, ORDER)
        text = read(c.path(name))
        self.assertIn(old, text)
        res = c.write(name, text.replace(old, new, 1)).check(PLACE, "--world", WORLD)
        return res["exit"], found(res)


class RowTextTest(Order):
    """결정 383: 표의 글만 바뀌고 이전 범위에서 동작의 차이가 드러나지 않으면 기능의 diff 도 참고(rules-changed)를 낸다."""

    ROW3 = r"  \| 3  \| Draft .*\n"
    ROW7 = r"  \| 7  \| AwaitingPayment .*\n"
    ROW12 = r"  \| 12 \| Cancelled .*\n"
    STAY = "  | 7  | AwaitingPayment | Submit | any | AwaitingPayment | nothing | nothing |\n"

    def diff(self, new, old=None, vocab=None):
        c = Copy(self, ORDER)
        os.mkdir(c.path("new"))
        c.write("new/" + PLACE, new).write("new/" + VOCAB, vocab or self.vocab)
        if old is not None:
            c.write(PLACE, old)
        return c.run("diff", PLACE, c.path("new/" + PLACE), "--world", WORLD)

    def said(self, res):
        """(행의 글, 표의 이름). 참고가 없으면 None. rules_only 와 진단의 목록이 같은 말을 하는지도 본다."""
        told = [d for d in res["diagnostics"] if d["code"] == "rules-changed"]
        self.assertEqual([res["rules_only"]] if res["rules_only"] else [], told)
        return (told[0]["params"]["rows"], told[0]["params"]["table"]) if told else None

    def swap(self, pattern, new):
        text, n = re.subn(pattern, lambda _: new, self.text)
        self.assertEqual(n, 1)
        return text

    def test_what_is_told(self):
        for what, new, want in (
                ("조건을 넓힘", self.text.replace("| all_lines_reserved(order: order) equals yes |", "| any |"), "행 #6"),
                ("구속 변수의 이름", self.text.replace("for every line in order.lines: StockReserved(line: line)",
                                                "for every item in order.lines: StockReserved(line: item)"), "행 #1")):
            with self.subTest(what=what):
                self.assertNotEqual(new, self.text)
                res = self.diff(new)
                self.assertEqual((res["changed"], res["behaviour"], self.said(res)), (False, [], (want, "lifecycle")), messages(res))

    def test_a_row_that_is_gone_or_moved(self):
        """새 표에 같은 글이 없는 이전 표의 행도 적는다. 새 진술의 오류(빈칸, 겹침)와 함께 나온다."""
        for folder, name, world, old, new, want, code in (
                ("dose", "take_pill.goethe", "dose.world", "  | 9  | Planned, Late, Missed    | Nudge  | impossible since T1 |\n", "",
                 "이전 표의 행 #9", "empty-cell"),
                ("lamp", "set_brightness.goethe", "lamp.world", "  | 4 | On      | Dim ", "  | 4 | Off, On | Dim ", "행 #4", "overlap")):
            with self.subTest(name=name):
                src = os.path.join(EXAMPLES, folder)
                c = copy(self, src, *(n for n in sorted(os.listdir(src)) if n.endswith((".goethe", ".world"))))
                text = read(c.path(name))
                self.assertEqual(text.count(old), 1)
                c.write("new_one.goethe", text.replace(old, new))
                res = c.run("diff", name, c.path("new_one.goethe"), "--world", world)
                self.assertEqual((res["behaviour"], self.said(res)[0]), ([], want), messages(res))
                self.assertIn(code, [d["code"] for d in res["diagnostics"]])

    def test_what_is_not_told(self):
        """뜻이 늘 같은 글(칸의 폭, 남는 괄호, 차례, 행의 번호, 가만히 있는 전이와 ignored), 드러난 동작의 차이, 이미 적은 보증의 변화."""
        three, twelve = (re.search(x, self.text).group(0) for x in (self.ROW3, self.ROW12))
        events = "Submit, Cancel, PaymentDeclined, PaymentTimeout"
        for what, new, changed in (
                ("같은 글", self.text, False),
                ("칸의 폭", re.sub(r" +\|", " |", self.text), False),
                ("남는 괄호", self.text.replace("| all_lines_fit(order: order) equals yes ", "| (all_lines_fit(order: order) equals yes) "), False),
                ("행의 번호", self.text.replace("  | 12 |", "  | 13 |"), False),
                ("행을 가름", self.text.replace(twelve, twelve.replace(events, "Submit, Cancel") + twelve.replace(events, "PaymentDeclined, PaymentTimeout")
                                             .replace("| 12 |", "| 13 |")), False),
                ("가만한 전이", self.swap(self.ROW7, self.STAY), False),
                ("동작의 차이", self.swap(self.ROW3, re.sub(r"nothing( +)\|\n", r"OrderRejected()\1|\n", three)), True),
                ("넘기는 기능", self.text.replace("handled by RefundOrder", "handled by OtherOrder"), True),
                ("근거", self.text.replace("impossible since A1, T1, I4", "impossible since A1, T1"), True)):
            with self.subTest(what=what):
                res = self.diff(new)
                self.assertEqual((res["changed"], self.said(res)), (changed, None), messages(res))
        self.assertIsNone(self.said(self.diff(self.text, old=self.swap(self.ROW7, self.STAY))))

    def test_the_verdict_stays(self):
        """참고는 판정과 종료 코드를 바꾸지 않는다. 범위를 넓히면 참고가 말한 대로 동작이 갈린다."""
        c = copy(self, os.path.join(C67, "unused"), "door.goethe", "door.world", "knock.goethe")
        c.write("knock_wide.goethe", read(os.path.join(C70, "knock_wide.goethe")))
        run = lambda: c.run("diff", "knock.goethe", c.path("knock_wide.goethe"), "--world", "door.world")  # noqa: E731
        res = run()
        self.assertEqual((res["exit"], res["changed"], self.said(res)), (0, False, ("행 #1, #2", "reactions")))
        c.write("door.world", read(c.path("door.world")).replace("panes 2", "panes 3"))
        res = run()
        self.assertEqual((res["changed"], len(res["behaviour"]), self.said(res)), (True, 1, None))


class DeepExpressionTest(Order):
    """결정 384: 괄호가 상한보다 깊은 식은 읽을 때의 오류다. 예전에는 200겹쯤에서 검사기가 멈췄다(internal-error, 종료 코드 3)."""

    PLACES = [("정의", VOCAB, "  is available(stock: stock) at least line.quantity", "line.quantity", 0),
              ("불변식", PLACE, "stock.reserved at most stock.on_hand", "stock.reserved", 0),
              ("행의 조건", PLACE, "| all_lines_fit(order: order) equals yes ", "all_lines_fit(order: order) equals yes", 1)]

    def deep(self, place, n):
        what, name, old, inner, _ = place
        self.assertIn(old, self.vocab if name == VOCAB else self.text)
        return self.put(old, old.replace(inner, "(" * n + inner + ")" * n, 1), name)

    def test_the_limit(self):
        for place in self.PLACES:
            own = place[4]      # 그 식이 이미 가진 괄호(부름의 괄호)
            with self.subTest(place=place[0]):
                self.assertEqual(self.deep(place, DEEPEST - own), (0, []))
                for n in (DEEPEST - own + 1, 200, 3000):
                    code, got = self.deep(place, n)
                    self.assertEqual((code, {x[0] for x in got}), (2, {"expr-syntax"}), n)

    def test_other_words_that_nest(self):
        for more in ("not (" * 200 + "{0}" + ")" * 200, "whenever ({0}): (" * 100 + "{0}" + ")" * 100):
            with self.subTest(more=more[:12]):
                old = "stock.reserved at most stock.on_hand"
                self.assertEqual(self.put(old, more.replace("{0}", old))[0], 2)

    def test_a_function_and_a_table(self):
        for old in ("result at least 3000", "((weight times 500) as KRW) + 5000"):
            for n, want in ((20, 0), (3000, 2)):
                with self.subTest(old=old, n=n):
                    c = copy(self, os.path.join(EXAMPLES, "parcel"), *PARCEL)
                    text = read(c.path(PARCEL[0]))
                    self.assertIn(old, text)
                    first = old.split(" at ")[0] if " at " in old else old
                    res = c.write(PARCEL[0], text.replace(old, old.replace(first, "(" * n + first + ")" * n, 1), 1)).check(PARCEL[0], "--world", PARCEL[2])
                    self.assertEqual((res["exit"], {d["code"] for d in res["errors"]}), (want, {"expr-syntax"} if want else set()), messages(res)[:1])

    def test_the_message_is_short(self):
        """수천 겹의 식을 통째로 되풀이하지 않는다."""
        c = Copy(self, ORDER)
        old = "stock.reserved at most stock.on_hand"
        res = c.write(PLACE, self.text.replace(old, "(" * 3000 + old + ")" * 3000)).check(PLACE, "--world", WORLD)
        self.assertLess(len(res["errors"][0]["message"]), 300)
        self.assertIn(f"{DEEPEST}겹", res["errors"][0]["message"])


class ApprovalLineTest(Order):
    """결정 385: 승인 줄이 없는 기능. 결정 387의 2, 3: 글이 없는 approved: 와 unapproved 뒤의 글."""

    def test_a_feature_without_the_line(self):
        for new in ("", "\n", "-- unapproved\n"):
            with self.subTest(new=new):
                self.assertEqual(self.put(self.approval, new), (2, [("approval-line", "missing")]))

    def test_one_error_for_a_line_in_a_wrong_place(self):
        """들여 쓴 승인 줄은 그 줄만 알린다. 줄이 없다고 덧붙이지 않는다."""
        self.assertEqual(self.put(self.approval, "  unapproved\n"), (2, [("outside-section", None)]))

    def test_every_command_says_it(self):
        c = Copy(self, ORDER)
        c.write("bare.goethe", self.text.replace(self.approval, "")).write("x.jsonl", "")
        for argv in (("check", "bare.goethe"), ("questions", "bare.goethe"), ("audit", "bare.goethe"), ("expand", "bare.goethe"),
                     ("diff", PLACE, c.path("bare.goethe")), ("diff", "bare.goethe", c.path(PLACE)), ("monitor", "bare.goethe", c.path("x.jsonl"))):
            with self.subTest(argv=argv[:2]):
                res = c.run(*argv, "--world", WORLD)
                self.assertEqual((res["exit"], found(res)), (2, [("approval-line", "missing")]))

    def test_the_text_of_the_line(self):
        for line, want in (("approved:\n", "blank"), ("approved :  \n", "blank"), ("unapproved until Friday\n", "extra"), ("unapproved: draft\n", "extra"),
                           ("unapproved:\n", "extra")):
            with self.subTest(line=line):
                self.assertEqual(self.put(self.approval, line), (2, [("approval-line", want)]))
        for line in ("unapproved\n", "unapproved   \n", "unapproved -- 금요일까지\n", "approved: human\n", "approved: human, 3 questions\n"):
            with self.subTest(line=line):
                self.assertEqual(self.put(self.approval, line), (0, []))

    def test_a_function_and_a_table_already_need_it(self):
        """함수와 결정표는 머리줄 다음의 첫 줄이 승인 줄이어야 했다. 이번에 바꾼 것은 글이 없거나 덧붙은 꼴뿐이다."""
        for folder, name, world in (("parcel", "parcel_fee.goethe", "parcel.world"), ("park", "fare.goethe", None)):
            src = os.path.join(EXAMPLES, folder)
            world = world or next(n for n in sorted(os.listdir(src)) if n.endswith(".world"))
            for line in ("", "approved:\n", "unapproved for now\n"):
                with self.subTest(name=name, line=line):
                    c = copy(self, src, *(n for n in os.listdir(src) if n.endswith((".goethe", ".world"))))
                    text = read(c.path(name))
                    self.assertIn("\nunapproved\n", text)
                    res = c.write(name, text.replace("\nunapproved\n", "\n" + line, 1)).check(name, "--world", world)
                    self.assertEqual(res["exit"], 2, messages(res))


class UnusedDefineTest(unittest.TestCase):
    """결정 386: 쓰이지 않는 정의가 어휘에 없는 필드나 정의를 읽으면 읽을 때의 오류다. 예전에는 check 의 참고였다."""

    def door(self):
        c = copy(self, os.path.join(C67, "unused"), "door.goethe", "door.world", "knock.goethe")
        self.good = read(c.path("door.goethe"))
        return c.write("door.goethe", read(os.path.join(C70, "tidy.goethe")))

    def test_every_command_says_it(self):
        c = self.door().write("x.jsonl", "")
        for argv in (("check",), ("questions",), ("audit",), ("expand",), ("monitor", c.path("x.jsonl")), ("diff", c.path("knock.goethe"))):
            with self.subTest(argv=argv[:1]):
                res = c.run(argv[0], "knock.goethe", *argv[1:], "--world", "door.world")
                self.assertEqual((res["exit"], [(d["code"], d["params"]["name"], d["params"]["what"]) for d in res["errors"]]),
                                 (2, [("unused-define", "tidy", "엔티티 Door 의 필드 handle, 정의 quiet")]))
                at = res["errors"][0]["location"]
                self.assertEqual((os.path.basename(at["file"]), at["line"], at["role"]), ("door.goethe", 22, "vocabulary"))

    def test_the_used_one_has_its_own_error(self):
        c = self.door()
        c.write("knock.goethe", read(c.path("knock.goethe")).replace("always\n", "always\n  I2  for every door in doors: tidy(door: door) equals no\n"
                                                                                 "      requires checked\n"))
        res = c.check("knock.goethe", "--world", "door.world")
        self.assertEqual((res["exit"], [d["code"] for d in res["errors"]]), (2, ["unknown-field", "unknown-define"]))

    def test_a_define_with_a_numeric_result(self):
        c = self.door()
        c.write("door.goethe", self.good + "\ndefine height(door) : Count\n  is door.tall\n")
        res = c.check("knock.goethe", "--world", "door.world")
        self.assertEqual((res["exit"], [d["code"] for d in res["errors"]]), (2, ["unused-define"]))

    def test_an_unused_define_that_reads_what_is_there(self):
        c = self.door()
        c.write("door.goethe", self.good)
        res = c.check("knock.goethe", "--world", "door.world")
        self.assertEqual((res["exit"], [d["code"] for d in res["diagnostics"]]), (0, ["vocabulary-unused"]))


class NeighbourTest(Order):
    """결정 387: 말없이 넘기던 이웃 꼴."""

    BROKEN = "      if broken: emit AssumptionAlert\n"
    A2 = "  A2  opaque: PaymentGateway charges at most once per idempotency key\n"

    def test_requires_with_nothing(self):
        for line in ("      requires assumed\n", "      requires checked\n", "  requires checked, tested\n"):
            for new in ("requires", "requires:", "requires "):
                with self.subTest(line=line, new=new):
                    blank = re.match(r" +", line).group(0) + new + "\n"
                    self.assertEqual(self.put(line, blank), (2, [("requires-blank", "empty")]))

    def test_none_again(self):
        c = copy(self, C70, "near.goethe")
        for name in ("within", "delegated", "outside", "examples", "assumes", "always"):
            body = re.search(rf"\n{name}\n((?:(?:  .*)?\n)+?)(?=\S|\Z)", self.text).group(1)
            for n in (2, 3):
                with self.subTest(section=name, n=n):
                    code, got = self.put(f"\n{name}\n{body}", f"\n{name}\n" + "  none\n" * n + "\n")
                    self.assertEqual((code, [x for x in got if x[0] == "section-none"]), (2, [("section-none", "twice")] * (n - 1)))
        self.assertTrue(c)

    def test_blank_items_of_if_broken(self):
        for old in (self.BROKEN, "      if broken: drop, emit AssumptionAlert\n"):
            words = old.split(": ")[1][:-1]
            for new in (words + ",", ", " + words, words.replace("emit", ", emit"), ","):
                with self.subTest(old=old, new=new):
                    self.assertEqual(self.put(old, f"      if broken: {new}\n"), (2, [("broken-action", "blank")]))

    def test_the_result_of_a_define(self):
        head = "define all_lines_fit(order)"
        for values, want in (("Draft Paid", 2), ("Draft Paid, Cancelled", 2), ("Draft;Paid", 2), ("Draft, AwaitingPayment, Paid, Cancelled", 0)):
            with self.subTest(values=values):
                new = f"define phase(order) : one of {values}\n  is order.state\n\n{head}"
                self.assertEqual(self.put(head, new, VOCAB), (want, [("vocab-head", None)] if want else []))

    def test_what_was_left_then(self):
        """그때 고르지 않은 꼴 둘은 결정 392와 393이, 계산하지 않는 식의 모르는 맨 이름은 결정 403이 오류로 정했다."""
        head = "define all_lines_fit(order)"
        self.assertEqual(self.put(head, f"define phase(order) : one of Draft, , Paid\n  is order.state\n\n{head}", VOCAB), (2, [("vocab-head", None)]))
        never = "always\n  I77 for every order in orders: whenever (count of Submit(order)) more than 9: order.weight equals 1\n      requires checked\n"
        self.assertEqual(self.put("always\n", never), (2, [("unknown-field", None)]))
        self.assertEqual(self.put("always\n", never.replace("order.weight equals 1", "order.state equals Paidd")), (2, [("unknown-name", None)]))

    def test_an_action_in_all_four_places(self):
        """opaque 가정에 따로 적은 동작의 줄: 문장 바로 다음(if broken 의 앞), if broken 없이, if broken 의 다음, requires 의 다음. 앞의 것은
        PR #232 의 검토가 찾았다. drop 은 결정 371의 7, emit 은 결정 387의 5 이다."""
        body = self.text[self.text.index(self.A2):]
        requires = re.search(r"      requires assumed\n", body).group(0)
        block = body[:body.index(requires) + len(requires)]
        said = block[:block.index(self.BROKEN)]
        places = {"문장의 다음": lambda x: said + x + self.BROKEN + requires, "if broken 없이": lambda x: said + x + requires,
                  "if broken 의 다음": lambda x: said + self.BROKEN + x + requires, "requires 의 다음": lambda x: said + self.BROKEN + requires + x}
        self.assertEqual(block, said + self.BROKEN + requires)
        for line, form in (("drop", "opaque-drop"), ("drop, emit AssumptionAlert", "opaque-drop"), ("emit AssumptionAlert", "opaque-next"),
                           ("emit AssumptionAlert, emit AssumptionAlert", "opaque-next"), ("then we drop the plan", None),
                           ("emit all of it at once", None), ("drop by drop", None)):
            for where, make in places.items():
                with self.subTest(line=line, where=where):
                    code, got = self.put(block, make(f"      {line}\n"))
                    self.assertEqual((code, got), (2, [("broken-action", form)]) if form else (0, []))


if __name__ == "__main__":
    unittest.main()
