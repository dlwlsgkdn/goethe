# -*- coding: utf-8 -*-
"""평가 반복 3바퀴의 반영(C-43). 프로젝트 세션이 main a4d00f9 에서 한 평가의 발견과, C-37 라의 PR(PR #172)이
프로젝트 세션에 넘긴 멈춤 둘(가, 다).

  cd goethe-lang
  python3 -m unittest tests.test_c43_review_fixes

고친 오류(가)는 고치기 전의 틀린 판정, Traceback, 틀린 안내가 맞는 판정이나 오류 한 줄이 되는지 본다.
문법과 의미는 다르게 정하지 않았다. 판정을 바꾼 것은 오류 2(결정 161의 1대로 예·아니오 값의 오른쪽의 yes, no 를
값으로 읽음), 멈춤 가(새 꼴은 모음이 아닌 것을 도는 식을 읽을 때 막고, 옛 꼴은 예전에 Traceback 이던 것만 오류 한 줄),
멈춤 다(예전에 Traceback 이던 구현의 출력만 불일치)뿐이다. 오류 6은 안내의 코드와 글과 자리를, 7은 안내의 글만 고쳤다
(받지 않는 것은 그대로). 옛 꼴에서 예전에 멈추지 않던 입력의 판정은 그대로다(결정 140. PR 앞의 독립 검토와 그 고침의
검증이 찾은 것을 시험으로 박음).
문서 시험(다)은 제안 문서와 안내서에 더한 문장을 박는다. 출력째로 지키는 것은 적합성 사례 c43-* 이다.
"""
import os
import re
import shutil
import tempfile
import unittest

from tests import conformance
from tests.test_c42_review_fixes import Copy, DOCS, FIX37, ORDER, cli, codes, errors, one, read

FIX42 = os.path.join(conformance.GOETHE_LANG, "tests", "fixtures", "c42", "yesno")
FIX43 = os.path.join(conformance.GOETHE_LANG, "tests", "fixtures", "c43")
EXAMPLES = os.path.join(DOCS, "proposals", "goethe-2-examples")
VEND = ("vend.goethe", "wallet.goethe", "small.world")
WORD = ("vend_word.goethe", "vending_word.goethe", "vending_word.world")
ANSWER = "type Answer is one of yes, no\n"
I9 = "  I9  for every machine in machines: whenever machine.lit equals no: machine.credit equals 0\n      requires checked\n"
BELL = ("ring.goethe", "bell.goethe", "bell.world", "bell_list.py")
E9 = ("  E9  trace: Submit(o1), PaymentApproved(o1)\n"
      "      expect: whenever o1.state equals Cancelled: for every line in o1.lines: for every y in line.quantity: y at least 0\n")


def section(text, start, end):
    return text.split(start, 1)[1].split(end, 1)[0]


class YesNoBesideAnswerTest(unittest.TestCase):
    """오류 2: 어휘의 다른 선언이 yes, no 를 값 이름으로 쓰면(type Answer is one of yes, no) 맞는 machine.lit equals yes 가
    expr-kind 였다. 결정 161의 1대로 예·아니오 값의 오른쪽의 yes, no 는 다른 이름보다 먼저 예·아니오의 값이다.

    C-44(결정 196, PR #173 의 남은 질문 1의 (가))부터 새 꼴은 열거 값의 이름 yes, no 를 어휘의 오류로 막는다. 그래서
    Answer 를 더한 사본은 이제 그 선언의 오류 하나로 멈춘다(test_the_answer_type_*). 오류 2의 읽기(예·아니오 값의 자리의
    yes, no 는 예·아니오의 값)를 지키던 시험은 Answer 없는 사본에서 같은 판정을 본다."""

    def base(self):
        return Copy(self, VEND, FIX42).edit("wallet.goethe", "entity Machine\n", ANSWER + "entity Machine\n")

    def refused(self, res, line):
        """Answer 의 선언 줄 하나만 vocab-head 의 enum-yesno 다(결정 196). 뒤따르는 오류가 없다."""
        d = one(self, res, "vocab-head")
        self.assertEqual(res["exit"], 2)
        self.assertIn("열거 값의 이름으로 yes 을(를) 쓸 수 없습니다", d["message"])
        self.assertEqual(d["location"]["line"], line)

    def test_the_answer_type_is_refused_since_c44(self):
        self.refused(self.base().check("vend.goethe"), 10)

    def test_the_answer_type_before_or_after_the_entity(self):
        c = Copy(self, VEND, FIX42).append("wallet.goethe", "\n" + ANSWER)
        self.refused(c.check("vend.goethe"), len(read(os.path.join(FIX42, "wallet.goethe")).split("\n")) + 1)

    def test_a_false_statement_still_fails(self):
        """값으로 읽으므로 거짓인 문장은 여전히 실패한다(말없이 참이 되지 않는다)."""
        c = Copy(self, VEND, FIX42).edit("small.world", "lit yes", "lit no")
        res = c.check("vend.goethe")
        self.assertEqual(res["exit"], 1)
        self.assertIn("I7", [d["who"] for d in errors(res)], res["diagnostics"])

    def test_becomes_and_sent_values(self):
        """이웃: does 의 becomes yes 와 예·아니오 타입의 사건 값 yes 도 같은 까닭으로 막혔었다."""
        c = (Copy(self, WORD, FIX37)
             .edit("vending_word.goethe", "event Vended(machine)\n", "event Vended(machine)\nevent Glowed(machine, on: yes or no)\n")
             .edit("vend_word.goethe", "  emitted  : Vended, ChangeGiven\n", "  emitted  : Vended, ChangeGiven, Glowed\n")
             .edit("vend_word.goethe", "machine.lit becomes yes   | nothing                       ",
                   "machine.lit becomes yes   | Glowed(on: yes)               "))
        res = c.check("vend_word.goethe", "--world", "vending_word.world")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])

    def bell(self):
        """예·아니오 필드를 견주지 않는 새 꼴의 고정 자료(bell)에 Answer 를 더한 사본. 그대로인 동작을 지키는 시험이
        오류 2의 입력과 섞이지 않아, 고치기 전의 검사기에서도 통과한다."""
        return Copy(self, BELL, os.path.join(FIX43, "bell")).edit("bell.goethe", "entity Bell\n", ANSWER + "entity Bell\n")

    def test_an_answer_typed_sent_value_is_refused_at_the_type(self):
        """C-43 에서는 열거 타입(Answer)의 사건 값 yes 를 그 열거의 값으로 받았다. C-44(결정 196)부터는 Answer 의 선언이
        어휘의 오류이고, 그 값을 싣는 행은 뒤따르는 오류를 내지 않는다."""
        c = (self.bell()
             .edit("bell.goethe", "event Rang(bell)\n", "event Rang(bell)\nevent Replied(bell, reply: Answer)\n")
             .edit("ring.goethe", "  emitted  : Rang\n", "  emitted  : Rang, Replied\n")
             .edit("ring.goethe", "| nothing | Rang()     |", "| nothing | Rang(), Replied(reply: yes) |"))
        self.refused(c.check("ring.goethe", "--world", "bell.world"), 4)

    def test_since_on_yes_reads_the_same(self):
        """근거를 붙인 yes(yes since I1)도 갈래를 볼 때는 근거 없는 yes 와 같다(u 와 bare_enum 처럼 since 를 벗겨 봄): 갈래의
        오류가 없다. C-72 부터 그 근거는 읽는 것이 없다는 오류만 난다(결정 397). C-43 에서는 Answer 가 있을 때도 보았으나
        C-44(결정 196)부터 그 사본은 선언의 오류로 멈춘다."""
        old = "  I7  for every machine in machines: machine.lit equals yes\n"
        new = "  I7  for every machine in machines: machine.lit equals (yes since I1)\n"
        res = Copy(self, VEND, FIX42).edit("vend.goethe", old, new).check("vend.goethe")
        self.assertEqual((res["exit"], codes(res)), (2, ["since-unread"]), res["diagnostics"])

    def test_a_bound_variable_named_yes_stays_a_variable(self):
        """묶인 변수 yes 는 변수다. 개체에 묶였으므로 machine.lit equals yes 는 예·아니오 값과 개체를 견주는 expr-kind 다.
        (Answer 가 없는 밑 폴더라 고치기 전의 검사기에서도 같다. 예·아니오 값으로 먼저 읽는 것이 묶인 이름을 넘지 않음)"""
        c = Copy(self, VEND, FIX42).edit("vend.goethe", I9, I9 + "  I10 for every machine in machines: for every yes in machines: "
                                         "machine.lit equals yes\n      requires checked\n")
        d = one(self, c.check("vend.goethe"), "expr-kind")
        self.assertIn("machine.lit equals yes", d["message"])
        self.assertEqual(d["location"]["line"], 39)

    def test_an_answer_field_is_refused_at_the_type(self):
        """C-43 에서는 열거 타입의 자리(Answer 필드의 오른쪽)의 no 를 그 열거의 값으로 받았다. C-44(결정 196)부터는
        Answer 의 선언이 어휘의 오류이고, 그 필드를 견주는 문장은 뒤따르는 오류를 내지 않는다."""
        c = (self.bell().edit("bell.goethe", "  rung : yes or no\n", "  rung : yes or no\n  reply : Answer\n")
             .edit("bell.world", "rung no", "rung no, reply no")
             .edit("ring.goethe", "always\n  none\n",
                   "always\n  I1  for every bell in bells: bell.reply equals no\n      requires checked\n"))
        self.refused(c.check("ring.goethe", "--world", "bell.world"), 4)

    def test_names_called_yes_stay_blocked(self):
        """결정 186: 인스턴스 이름 yes, no 와 매개변수 없는 정의의 이름 yes, no 는 그대로 막는다."""
        c = Copy(self, VEND, FIX42).edit("small.world", "machine m1:", "machine yes:")
        self.assertIn("인스턴스 이름 yes", one(self, c.check("vend.goethe"), "world-field")["message"])
        c = Copy(self, VEND, FIX42).append("wallet.goethe", "\ndefine yes : yes or no\n  is 1 equals 1\n")
        self.assertIn("매개변수 없는 정의 yes", one(self, c.check("vend.goethe"), "vocab-head")["message"])


class EmittedNoneTest(unittest.TestCase):
    """오류 6: observes 의 emitted : none 을 사건 이름 none 으로 읽어 '송신 사건 none 을 내보내는 행이 없습니다'라고 했다.
    받지 않는 것은 그대로이고, 그 줄을 빼라고 안내한다(emitted-none)."""

    QUIET = ("toggle.goethe", "lamp.goethe", "lamp.world")

    def copy(self):
        return Copy(self, self.QUIET, os.path.join(FIX43, "quiet"))

    def test_none_and_nothing(self):
        for word in ("none", "nothing"):
            with self.subTest(word=word):
                c = self.copy().edit("toggle.goethe", "emitted  : none", f"emitted  : {word}")
                res = c.check("toggle.goethe", "--world", "lamp.world")
                self.assertEqual((res["exit"], codes(res)), (1, ["emitted-none"]))
                d = errors(res)[0]
                self.assertEqual(d["location"]["line"], 9)
                self.assertEqual(d["message"], f"observes 의 emitted 에 적은 {word} 은(는) 사건 이름이 아닙니다. "
                                               "내보내는 사건이 없으면 emitted 줄을 뺍니다")

    def test_without_the_line_it_passes(self):
        c = self.copy().edit("toggle.goethe", "  emitted  : none\n", "")
        res = c.check("toggle.goethe", "--world", "lamp.world")
        self.assertEqual((res["exit"], codes(res)), (0, []))

    def test_a_real_unused_event_is_still_unused_emitted(self):
        c = (self.copy().edit("toggle.goethe", "emitted  : none", "emitted  : Pressed")
             .append("lamp.goethe", "event Pressed(lamp)\n"))
        self.assertEqual(codes(c.check("toggle.goethe", "--world", "lamp.world")), ["unused-emitted"])

    def test_old_form(self):
        c = Copy(self, ORDER).edit("place_order.goethe", "  emitted  :", "  emitted  : none,")
        self.assertIn("emitted-none", codes(c.check("place_order.goethe")))

    def test_none_in_an_emits_cell_is_a_row_error(self):
        """옛 꼴은 emits 칸의 none 을 받아, 그 none 을 내보내는 행이 있으면 emitted 의 none 은 쓰인 것이었다(결정 140).
        1단계의 사부터 예시(prototype)가 새 꼴이고, 새 꼴의 emits 칸의 none 은 사건의 꼴이 아닌 row-form 이다."""
        row3 = "| Cancelled       | nothing | nothing "
        c = (Copy(self, ORDER).edit("place_order.goethe", "  emitted  :", "  emitted  : none,")
             .edit("place_order.goethe", row3, row3.replace("| nothing ", "| none    ", 2).replace("| none    ", "| nothing ", 1)))
        d = one(self, c.check("place_order.goethe"), "row-form")
        self.assertEqual(d["location"]["row"], "3")
        self.assertIn("내보냄 'none'", d["message"])


class WheneverAndTest(unittest.TestCase):
    """오류 7: whenever (A) and (B): … 가 "':' 가 필요함"만 말했다. 괄호를 한 겹 더 두르라고 안내한다. 판정은 그대로다."""

    I9 = "whenever machine.lit equals no: machine.credit equals 0"

    def run_i9(self, text):
        return Copy(self, VEND, FIX42).edit("vend.goethe", self.I9, text).check("vend.goethe")

    def test_and_on_either_side_points_at_the_parentheses(self):
        for text in ("whenever (machine.lit equals no) and (machine.credit at most 3000): machine.credit equals 0",
                     "whenever machine.lit equals no: (machine.credit equals 0) and (machine.credit at most 3000)"):
            with self.subTest(text=text):
                d = one(self, self.run_i9(text), "expr-syntax")
                self.assertIn("괄호를 한 겹 더 둘러 'whenever ((A) and (B)): C' 나 'whenever A: ((B) and (C))' 로 씀",
                              d["message"])

    def test_one_more_layer_is_read_as_before(self):
        for text in ("whenever ((machine.lit equals no) and (machine.credit at most 3000)): machine.credit equals 0",
                     "whenever machine.lit equals no: ((machine.credit equals 0) and (machine.credit at most 3000))"):
            with self.subTest(text=text):
                res = self.run_i9(text)
                self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])


class CollectionTest(unittest.TestCase):
    """멈춤 가(PR #172가 넘긴 것): sum of … for x in <수> 가 탐색 중의 TypeError 였다. 새 꼴은 읽을 때 expr-kind,
    옛 꼴은 탐색이 그 식을 평가할 때 오류 한 줄(not-collection)이다. 옛 꼴에서 예전에 멈추지 않고 돌던 값(글자를 도는
    이름 필드, 개체 하나)은 예전처럼 돌았다(결정 140).
    1단계의 사부터 옛 꼴은 grammar-form 이고 예시(prototype)와 고정 자료 place_order_sum 이 새 꼴이라, 옛 꼴에서 보던
    자리는 새 꼴에서 본다. 새 꼴은 모두 읽을 때의 expr-kind 다(옛 꼴의 탐색 중 not-collection 은 옛 꼴에서만 났다)."""

    def new_form(self, line):
        return Copy(self, VEND, FIX42).edit("vend.goethe", I9, I9 + line + "\n      requires checked\n")

    def order_sum(self, text):
        """place_order_sum(처음에는 옛 꼴, 1단계의 사부터 새 꼴)에서 I11 이 도는 것을 text 로 바꾼 사본."""
        return (Copy(self, ("commerce.goethe", "small.world"))
                .write("place_order.goethe", read(os.path.join(FIX43, "place_order_sum.goethe")))
                .edit("place_order.goethe", "sum of 1 for x in stock.on_hand", f"sum of 1 for x in {text}"))

    def test_new_form_is_a_reading_error(self):
        for line in ("  I10 for every machine in machines: (sum of 1 for x in machine.credit) at least 0",
                     "  I10 for every machine in machines: for every x in machine.credit: machine.credit at least 0",
                     "  I10 for every machine in machines: for some x in machine.credit: machine.credit at least 0"):
            with self.subTest(line=line):
                d = one(self, self.new_form(line).check("vend.goethe"), "expr-kind")
                self.assertIn("machine.credit 은(는) 모음이 아닙니다", d["message"])
                self.assertEqual(d["location"]["line"], 39)

    def test_other_paths_that_are_not_collections(self):
        """필드가 아닌 경로(개체 하나, yes, 열거 값)도 읽을 때 막는다."""
        for text in ("machine", "yes", "Idle"):
            with self.subTest(text=text):
                line = f"  I10 for every machine in machines: for every x in {text}: machine.credit at least 0"
                d = one(self, self.new_form(line).check("vend.goethe"), "expr-kind")
                self.assertIn(f"{text} 은(는) 모음이 아닙니다", d["message"])

    def test_a_field_of_a_collection_that_is_not_a_list(self):
        """'<목록 필드> of <모음>' 의 이름이 그 모음의 엔티티에서 목록이 아닌 필드면 새 꼴은 읽을 때, 옛 꼴은 탐색에서
        오류 한 줄이다(예전에는 둘 다 TypeError). 다른 엔티티의 목록 필드와 이름이 같아 '… of …' 로 읽힌다."""
        new = (Copy(self, ("pantry.goethe", "pantry.world", "pick_table.goethe"), FIX37)
               .edit("pantry.goethe", "  reserved : Qty (changes)\n", "  reserved : Qty (changes)\n  lines    : Qty\n")
               .edit("pantry.world", "stock A: sku A, reserved 0", "stock A: sku A, reserved 0, lines 3")
               .edit("pantry.world", "stock B: sku B, reserved 0", "stock B: sku B, reserved 0, lines 2")
               .edit("pick_table.goethe", "      requires checked\n\nwithin",
                     "      requires checked\n  I2  (sum of 1 for l in lines of stocks) at least 0\n"
                     "      requires checked\n\nwithin"))
        d = one(self, new.check("pick_table.goethe", "--world", "pantry.world"), "expr-kind")
        self.assertIn("Stock.lines 은(는) 모음이 아닙니다", d["message"])
        new.edit("pick_table.goethe", "lines of stocks", "lines of orders")
        res = new.check("pick_table.goethe", "--world", "pantry.world")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])
        new.edit("pick_table.goethe", "lines of orders", "lines of order.picked") \
           .edit("pick_table.goethe", "  I2  (sum of 1", "  I2  for every order in orders: (sum of 1")
        d = one(self, new.check("pick_table.goethe", "--world", "pantry.world"), "expr-kind")
        self.assertIn("order.picked 은(는) 모음이 아닙니다", d["message"])
        order = (self.order_sum("lines of stocks")
                 .edit("commerce.goethe", "  max_per_line : Count\n", "  max_per_line : Count\n  lines        : Count\n")
                 .edit("small.world", "stock A: on_hand 3,", "stock A: on_hand 3, lines 4,")
                 .edit("small.world", "stock B: on_hand 1,", "stock B: on_hand 1, lines 2,"))
        d = one(self, order.check("place_order.goethe"), "expr-kind")
        self.assertIn("Stock.lines 은(는) 모음이 아닙니다", d["message"])

    def test_what_the_old_form_iterated_is_a_reading_error(self):
        """옛 꼴은 이름 필드의 글자와 개체 하나를 예전처럼 돌았다(결정 140). 새 꼴은 둘 다 읽을 때의 expr-kind 다."""
        for text in ("stock.sku", "stock"):
            with self.subTest(text=text):
                d = one(self, self.order_sum(text).check("place_order.goethe"), "expr-kind")
                self.assertIn(f"{text} 은(는) 모음이 아닙니다", d["message"])

    def priority(self):
        """Order 에 수 필드 priority 를 더한 예시의 사본."""
        return (Copy(self, ORDER)
                .edit("commerce.goethe", "  checkout : Checkout\n", "  checkout : Checkout\n  priority : Count\n")
                .edit("small.world", "order o1: checkout k1,", "order o1: checkout k1, priority 1,")
                .edit("small.world", "order o2: checkout k2,", "order o2: checkout k2, priority 1,")
                .edit("small.world", "order o3: checkout k3,", "order o3: checkout k3, priority 1,"))

    def test_example_is_one_line_not_a_conflict(self):
        """예시의 expect 가 모음이 아닌 것을 돌면 사람이 답한 예시와의 충돌(example-conflict)이 아니라 그 예시 자리의
        오류 한 줄이다(예전에는 TypeError). 옛 꼴은 탐색 중의 not-collection 을 E1 의 trace 줄에 두었고, 새 꼴은 읽을 때의
        expr-kind 를 E1 의 expect 줄에 둔다."""
        c = self.priority().edit("place_order.goethe", "      expect: o1.state equals AwaitingPayment\n",
                                 "      expect: 0 at most (sum of 1 for x in o1.priority)\n")
        d = one(self, c.check("place_order.goethe"), "expr-kind")
        self.assertIn("o1.priority 은(는) 모음이 아닙니다", d["message"])
        line = read(c.path("place_order.goethe")).splitlines().index(
            "      expect: 0 at most (sum of 1 for x in o1.priority)") + 1
        at = d["location"]
        self.assertEqual((os.path.basename(at["file"]), at["role"], at["line"], at.get("section"), at.get("statement")),
                         ("place_order.goethe", "feature", line, "examples", "E1"))

    def test_inside_a_define_it_is_at_the_define(self):
        """예시의 expect 가 부른 어휘의 정의 안에서 모음이 아닌 것을 돌면 자리는 그 정의다(발견 13의 관례). 새 꼴은
        정의를 읽을 때 막는다."""
        c = (self.priority()
             .append("commerce.goethe", "\ndefine has_priority(order) : yes or no\n"
                     "  is for some x in order.priority: 1 at least 0\n")
             .edit("place_order.goethe", "      expect: o1.state equals AwaitingPayment\n",
                   "      expect: has_priority(order: o1) equals yes\n"))
        d = one(self, c.check("place_order.goethe"), "expr-kind")
        self.assertIn("order.priority 은(는) 모음이 아닙니다", d["message"])
        line = read(c.path("commerce.goethe")).splitlines().index("define has_priority(order) : yes or no") + 1
        at = d["location"]
        self.assertEqual((os.path.basename(at["file"]), at["role"], at["line"], at.get("section"), at.get("statement")),
                         ("commerce.goethe", "vocabulary", line, None, None))

    def test_entities_still_iterate(self):
        res = self.new_form("  I10 (sum of machine.credit for machine in machines) at most 3000").check("vend.goethe")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])

    def test_order_sum_is_one_line_when_read(self):
        """처음에는 옛 꼴의 탐색 중 not-collection(43행). 1단계의 사부터 place_order_sum 이 새 꼴이라 읽을 때의 expr-kind 다."""
        c = Copy(self, ("commerce.goethe", "small.world")).write(
            "place_order.goethe", read(os.path.join(FIX43, "place_order_sum.goethe")))
        d = one(self, c.check("place_order.goethe"), "expr-kind")
        self.assertIn("stock.on_hand 은(는) 모음이 아닙니다", d["message"])
        self.assertEqual((d["location"]["line"], d["location"]["statement"]), (63, "I11"))


class DiffReplayTest(unittest.TestCase):
    """diff 는 이전 진술의 예시를 새 진술의 모형에서 돌린다(PR 앞의 독립 검토의 고침을 검증한 것이 찾음). 모음이 아닌 것을
    도는 식의 판정은 모형의 꼴을 가리지 않는다. 예시의 자리는 예시를 그 진술의 모형에서 돌리는 check 와 diff 의 자체
    검사만 붙이고, diff 의 다시 돌리기와 questions 는 다른 평가 오류처럼 거짓이다."""

    def test_an_old_example_on_its_grammar_2_version(self):
        """옛 꼴의 예시가 상태 필드의 글자를 돌아도(sum of 1 for x in o1.state) grammar: 2 판과의 diff 에서 충돌이
        없었다(결정 140). 1단계의 사부터 옛 꼴은 grammar-form 이라 diff 도 이전 쪽의 옛 꼴을 읽지 않는다. 고정 자료
        crossdiff/old 는 일부러 옛 꼴로 둔다(새 꼴로 옮기면 그 예시가 읽을 때의 expr-kind 다)."""
        d = tempfile.mkdtemp(prefix="goethe-c43-")
        self.addCleanup(shutil.rmtree, d, True)
        shutil.copytree(os.path.join(FIX43, "crossdiff"), os.path.join(d, "x"))
        # 범위의 이름이 small.world 가 아니라서 기본 범위로 읽히지 않는다(조판 시험이 저장소의 진술을 기본 범위로 읽음)
        res = cli.run(["diff", os.path.join(d, "x", "old", "pick.goethe"), os.path.join(d, "x", "new", "pick.goethe"),
                       "--world", os.path.join(d, "x", "new", "pantry.world")])
        e = one(self, res, "grammar-form")
        self.assertTrue(e["location"]["file"].endswith(os.path.join("old", "pick.goethe")), e["location"])

    def test_a_number_in_an_old_example_is_one_line_of_the_old_file(self):
        """이전 예시가 새 진술에서 수를 돌면 다른 평가 오류처럼 충돌이었다(옛 꼴은 whenever 뒤의 식을 그 갈래에 닿을
        때만 평가). 새 꼴은 그 예시(E9)를 읽을 때 막으므로 충돌까지 가지 않는다. diff 는 그 오류를 이전 파일의 줄에
        둔다(새 파일의 이름에 이전 파일의 줄을 붙이지 않는다)."""
        c = Copy(self, ORDER).append("place_order.goethe", E9)
        line = read(c.path("place_order.goethe")).splitlines().index(E9.split("\n")[1]) + 1
        d = one(self, c.check("place_order.goethe"), "expr-kind")
        self.assertEqual((d["location"]["line"], d["location"]["statement"]), (line, "E9"))
        row5 = ("| 5  | AwaitingPayment | PaymentApproved                                  | any                                         "
                "| Paid            | nothing | OrderConfirmed()                                                             |")
        assert row5 in read(c.path("place_order.goethe"))
        c.write("place_order2.goethe", read(c.path("place_order.goethe")).replace(row5, row5.replace(
            "| Paid            | nothing | OrderConfirmed()                                                             |",
            "| Cancelled       | nothing | for every line in order.lines: StockReleased(line: line)                     |")))
        res = c.run("diff", "place_order.goethe", c.path("place_order2.goethe"))
        d = errors(res)[0]
        self.assertEqual((d["code"], os.path.basename(d["location"]["file"]), d["location"]["line"]),
                         ("expr-kind", "place_order.goethe", line), res["diagnostics"])
        self.assertNotIn("not-collection", codes(res))

    def test_its_own_example_is_one_line_as_in_check(self):
        """diff 의 자체 검사는 그 진술의 예시를 그 진술의 모형에서 돌리므로 check 와 같이 그 예시 자리의 오류 한 줄이다
        (충돌이 아님. 예전에는 TypeError). 옛 꼴은 탐색 중의 not-collection 을 trace 줄에 두었고, 새 꼴은 읽을 때의
        expr-kind 를 expect 줄에 둔다."""
        c = Copy(self, ORDER)
        c.write("new.goethe", read(c.path("place_order.goethe")) + "  E3  trace: Submit(o1)\n"
                "      expect: for every s in stocks: (sum of 1 for y in s.on_hand) at least 0\n")
        line = read(c.path("new.goethe")).splitlines().index("  E3  trace: Submit(o1)") + 2
        for res in (c.check("new.goethe"), c.run("diff", "place_order.goethe", c.path("new.goethe"))):
            with self.subTest(command=res["command"]):
                d = one(self, res, "expr-kind")
                at = d["location"]
                self.assertEqual((os.path.basename(at["file"]), at["line"], at.get("statement")), ("new.goethe", line, "E3"))
                self.assertNotIn("example-conflict", codes(res))

    def test_questions_stops_at_reading(self):
        """questions 는 예시를 변이의 모형에서 돌린다. 옛 꼴은 변이가 그 식을 처음 평가하게 할 수 있어(E9 의 whenever 를
        뒤집은 변이) 다른 평가 오류처럼 그 예시를 거짓으로 셌다. 새 꼴은 그 예시를 읽을 때 막으므로 questions 도
        변이 전에 그 오류 한 줄로 멈춘다(Traceback 이 아님)."""
        c = Copy(self, ORDER).append("place_order.goethe", E9)
        res = c.run("questions", "place_order.goethe")
        d = one(self, res, "expr-kind")
        self.assertEqual(d["location"]["statement"], "E9")
        self.assertNotIn("not-collection", codes(res))


class ImplCompareTest(unittest.TestCase):
    """멈춤 다(PR #172가 넘긴 것): test --impl 에서 사건의 값에 목록을 실은 구현이 impl.compare 의 TypeError 였다.
    멈추지 않고 불일치로 보고한다. 이웃(수 하나나 빈 값을 사건 대신 내보냄, 견줄 것이 있는데 observe() 가 사전이 아님)도
    같다. 예전에 멈추지 않던 것(견줄 것이 없는 걸음의 사전이 아닌 observe())은 예전처럼 맞음이다."""

    def run_impl(self, name):
        c = Copy(self, ORDER)
        c.write(name, read(os.path.join(FIX43, "impl", name)))
        return c.run("test", "place_order.goethe", "--impl", name)

    def mismatch(self, res):
        self.assertEqual((res["exit"], codes(res)), (1, ["test-mismatch"]), res["diagnostics"])
        return errors(res)[0]["params"]["actual"]

    def test_a_list_value(self):
        self.assertIn("emits PaymentRequested(o1), StockReserved(o1, A, [2]), StockReserved(o1, B, [1])",
                      self.mismatch(self.run_impl("order_service_list.py")))

    def test_a_number_instead_of_an_event(self):
        self.assertIn("emits 5", self.mismatch(self.run_impl("order_service_scalar.py")))

    def test_empty_values_instead_of_an_event(self):
        self.assertIn('emits "", []', self.mismatch(self.run_impl("order_service_empty.py")))

    def test_observe_that_is_not_a_dict(self):
        self.assertIn("observe() 가 사전이 아닌 값 [1, 2] 을(를) 돌려줍니다",
                      self.mismatch(self.run_impl("order_service_observe.py")))

    def test_observe_with_nothing_to_compare_is_as_before(self):
        """상태 필드도 바뀌는 필드도 없는 reactions 표는 견줄 것이 없어, 빈 목록을 돌려주는 observe() 도 예전처럼 맞음이다."""
        c = Copy(self, ("ring.goethe", "bell.goethe", "bell.world", "bell_list.py"), os.path.join(FIX43, "bell"))
        res = c.run("test", "ring.goethe", "--world", "bell.world", "--impl", "bell_list.py")
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])

    def test_observe_that_does_not_take_in_is_a_mismatch(self):
        """견줄 것이 없어도 in 을 받지 않는 값(수)은 예전에 TypeError 로 멈췄으므로 불일치다."""
        c = (Copy(self, ("ring.goethe", "bell.goethe", "bell.world", "bell_list.py"), os.path.join(FIX43, "bell"))
             .edit("bell_list.py", "        return []\n", "        return 5\n"))
        res = c.run("test", "ring.goethe", "--world", "bell.world", "--impl", "bell_list.py")
        self.assertIn("observe() 가 사전이 아닌 값 5 을(를) 돌려줍니다", self.mismatch(res))

    def bell(self):
        return Copy(self, BELL, os.path.join(FIX43, "bell"))

    def test_observe_when_a_field_changes(self):
        """상태 필드가 없어도 바뀌는 필드가 있으면 견줄 것이 있어, 빈 목록의 observe() 는 불일치다(예전에는 AttributeError)."""
        c = (self.bell().edit("bell.goethe", "  rung : yes or no\n", "  rung : yes or no (changes)\n")
             .edit("ring.goethe", "| 1 | Ring | any  | nothing | Rang()     |", "| 1 | Ring | any  | bell.rung becomes yes | Rang() |")
             .edit("ring.goethe", "  state    : none\n", "  state    : Bell.rung\n"))
        res = c.run("test", "ring.goethe", "--world", "bell.world", "--impl", "bell_list.py")
        self.assertIn("observe() 가 사전이 아닌 값 [] 을(를) 돌려줍니다", self.mismatch(res))

    def test_observe_with_a_state_field(self):
        """바뀌는 필드가 없어도 상태 필드가 있으면 견줄 것이 있어, 빈 목록의 observe() 는 불일치다(예전에는 AttributeError)."""
        c = (Copy(self, EmittedNoneTest.QUIET, os.path.join(FIX43, "quiet"))
             .edit("toggle.goethe", "  emitted  : none\n", "")
             .write("lamp_list.py", "class Service:\n    def __init__(self, world):\n        pass\n\n"
                    "    def handle(self, event, i):\n        return []\n\n    def observe(self):\n        return []\n"))
        res = c.run("test", "toggle.goethe", "--world", "lamp.world", "--impl", "lamp_list.py")
        self.assertIn("observe() 가 사전이 아닌 값 [] 을(를) 돌려줍니다", self.mismatch(res))

    def test_observe_whose_list_holds_the_key(self):
        """견줄 것이 없어도 'order_state' 를 담은 목록은 예전에 obs["order_state"] 의 TypeError 로 멈췄으므로 불일치다."""
        c = self.bell().edit("bell_list.py", "        return []\n", '        return ["order_state"]\n')
        res = c.run("test", "ring.goethe", "--world", "bell.world", "--impl", "bell_list.py")
        self.assertIn('observe() 가 사전이 아닌 값 ["order_state"] 을(를) 돌려줍니다', self.mismatch(res))

    def service(self, old, new):
        """예시 구현(order_service.py)의 한 줄을 바꾼 사본으로 test --impl 을 돌린다."""
        c = Copy(self, ORDER + ("order_service.py",)).edit("order_service.py", old, new)
        return c.run("test", "place_order.goethe", "--impl", "order_service.py")

    def test_a_dict_or_nested_list_value(self):
        """사건의 값에 사전이나 목록 안의 목록을 실어도 멈추지 않고 불일치다(예전에는 TypeError). 타입이 다른 값은 JSON 으로 적는다(평가 반복
        54바퀴의 54-3, C-107. 예전에는 Python 의 글 {'q': 2} 였다)."""
        reserve = '            out.append(("StockReserved", oid, sku, qty))\n'
        for value, text in (('{"q": qty}', 'StockReserved(o1, A, {"q": 2})'), ("[[qty]]", "StockReserved(o1, A, [[2]])")):
            with self.subTest(value=value):
                res = self.service(reserve, reserve.replace("qty))", value + "))"))
                self.assertIn(text, self.mismatch(res))

    def test_a_dict_event_is_as_before(self):
        """사전으로 내보낸 사건은 예전처럼 열쇠로 나눈다. 열쇠가 사건을 적으면 예전처럼 맞음이다(고치기 전에도 통과)."""
        res = self.service('        out.append(("PaymentRequested", oid))\n', '        out.append({"PaymentRequested": 0, oid: 0})\n')
        self.assertEqual((res["exit"], codes(res)), (0, []), res["diagnostics"])

    def test_the_example_service_still_matches(self):
        res = Copy(self, ORDER + ("order_service.py",)).run("test", "place_order.goethe", "--impl", "order_service.py")
        self.assertEqual((res["exit"], codes(res)), (0, []))


class DocsTest(unittest.TestCase):
    """오류 3, 4, 5, 6, 7의 문서. 제안 문서와 안내서에 더한 문장, 예시 파일의 자리를 박는다."""

    @classmethod
    def setUpClass(cls):
        cls.text = read(os.path.join(DOCS, "proposals", "goethe-2-core-grammar.md"))

    def test_mutations_are_in_stage_one(self):
        """오류 3: 16.3이 1단계에 둔 does 와 내보낸 값의 변이 연산자가 17.2의 할 일과 단위 표에 있다."""
        part = section(self.text, "### 17.2 ", "### 17.3 ")
        todo = re.search(r"^  13\. 판별 질문의 변이 연산자: (.*)$", part, re.M).group(1)
        for word in ("반올림의 방향", "`larger of`와 `smaller of`", "효과의 양", "사가 넣었습니다"):
            self.assertIn(word, todo)
        for n in (171, 172, 183, 184, 187):
            self.assertIn(f"결정 {n}", todo)
        row = re.search(r"^  \| 사\. 전환 \| (.*)$", part, re.M).group(1)
        self.assertIn("위 13의 남은 변이 연산자", row)

    def test_decisions_150_and_161_to_167(self):
        """오류 4: 15절의 표, 머리의 '고치지 않은 것', 부록의 덧붙임에 결정 150과 161~167이 있다."""
        head = next(line for line in self.text.split("\n") if line.startswith("- 고치지 않은 것:"))
        self.assertIn("C-42의 PR(PR #171)이", head)
        self.assertIn("결정 161~167", head)
        table = section(self.text, "## 15. ", "### 주문 접수를 옮기면")
        appendix = self.text.split("요약을 읽는 데 덧붙일 것은 다음과 같습니다.", 1)[1]
        for n in (150, 161, 162, 163, 164, 165, 166, 167):
            with self.subTest(n=n):
                self.assertRegex(table, rf"결정 [0-9, ]*\b{n}\b")
                self.assertRegex(appendix, rf"결정 [0-9, ]*\b{n}\b")

    def test_examples_are_pointed_at(self):
        """오류 5: 13절과 17.2의 완료 조건이 예시의 자리를 가리키고, 그 파일이 있다."""
        intro = section(self.text, "## 13. ", "### FizzBuzz")
        done = section(self.text, "### 17.2 ", "### 17.3 ").split("- **완료 조건.**", 1)[1]
        for part in (intro, done):
            self.assertIn("`docs/proposals/goethe-2-examples/`", part)
        for sub, names in (("counter", ("counter.goethe", "count_up_down.goethe", "counter.world")),
                           ("light", ("light.goethe", "cycle_light.goethe", "light.world")),
                           ("dispenser", ("dispenser.goethe", "issue_ticket.goethe", "dispenser.world"))):
            for fn in names:
                self.assertTrue(os.path.isfile(os.path.join(EXAMPLES, sub, fn)), (sub, fn))
            self.assertTrue(os.path.isdir(os.path.join(conformance.HERE, f"c43-example-{sub}")))

    def test_whenever_paren_rule(self):
        """오류 7: 10절의 괄호 규칙."""
        rules = section(self.text, "### 괄호 규칙", "### 식의 타입과 단위")
        self.assertIn("`whenever ((A) and (B)): C`, `whenever A: ((B) and (C))`라고 씁니다", rules)

    def test_emitted_line_guidance(self):
        """오류 6: guide-ai.md 와 치트북의 observes."""
        self.assertIn("내보내는 사건이 없으면 `emitted` 줄을 뺀다(`emitted-none`)", read(os.path.join(DOCS, "guide-ai.md")))
        self.assertIn("내보내는 사건이 없으면 이 줄을 뺍니다", read(os.path.join(DOCS, "cheatsheet.md")))


if __name__ == "__main__":
    unittest.main()
